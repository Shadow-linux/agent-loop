"""Local work records. Missing Git, project.md or a Feature is normal for a new goal."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PureWindowsPath
import re
import secrets
import stat

from checker_support import (CheckFailure, atomic_write_bytes, canonical_json_bytes,
                             discover_memory_root_authority, sha256_bytes)
from delivery_project import (_fields, _header, _ids, _outcomes, _package, _section, _tasks,
                              approved_removal, feature_paused, project_access, STORY, visible_markdown)
from delivery_store import DirectoryLock, Store
from stage_barrier import scope_removed
from feature_archive_support import (ArchiveContractError, FEATURE_ID_RE, _concrete_summary,
                                     _current_close_notes, _current_final_review_blockers,
                                     parse_archive_index, resolve_feature_location)


MAX_RECORD = 2 * 1024 * 1024
RECORD = re.compile(r"[WM][0-9a-f]{16}")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def new_id(prefix):
    return prefix + secrets.token_hex(8)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parse_json(raw):
    def unique(pairs):
        obj = dict(pairs)
        require(len(pairs) == len(obj), "JSON 对象不能包含重复字段。")
        return obj

    def invalid(_):
        raise ValueError("需要标准 JSON 数值。")

    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid)


def _plain(path, *, directory=False):
    info = path.lstat()
    ok = stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    require(ok and not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
            "记录和证据只接受项目内的普通目录及文件。")
    return info


def _small(path):
    require(_plain(path).st_size <= MAX_RECORD, "项目记录过大，请核对原件。")
    return path.read_bytes()


def guarded_file(root, name, *, allow_missing=False):
    """Do not follow links in any component, including on Windows."""
    require(isinstance(name, str) and 0 < len(name) <= 1024 and "\\" not in name and
            not PureWindowsPath(name).drive and ":" not in name and all(ord(c) >= 32 for c in name),
            "请使用项目内的相对路径和正斜杠。")
    parts = name.split("/")
    for part in parts:
        folded = part.casefold()
        require(part not in {"", ".", ".."} and part == part.rstrip(" .")
                and folded not in {".git", ".agent-loop", "agent-loop", ".ssh", ".env"}
                and not folded.startswith(".env.") and not folded.endswith((".pem", ".key")),
                "不能使用管理目录、密钥或非规范路径作为交付证据。")
    path = root
    for i, part in enumerate(parts):
        path /= part
        try:
            _plain(path, directory=i != len(parts) - 1)
        except FileNotFoundError:
            if allow_missing:
                return None
            raise
    require(path.resolve(strict=True).is_relative_to(root), "证据必须位于当前项目中。")
    return path


def fingerprints(root, files):
    require(isinstance(files, list) and 0 < len(files) <= 256 and all(isinstance(p, str) for p in files)
            and len(files) == len(set(files)), "请列出实际产物、相关输入和测试文件，路径不能重复。")
    result = {}
    for name in files:
        path = guarded_file(root, name)
        digest = hashlib.sha256()
        before = path.stat()
        with path.open("rb") as handle:
            while chunk := handle.read(1024 * 1024):
                digest.update(chunk)
        after = path.stat()
        require((before.st_ino, before.st_size, before.st_mtime_ns, before.st_mode) ==
                (after.st_ino, after.st_size, after.st_mtime_ns, after.st_mode), "验证文件正在变化，请重新核对。")
        if executable := before.st_mode & 0o111:
            # Keep ordinary file hashes compatible. Executability is part of a runnable deliverable.
            digest = hashlib.sha256(b"executable\0" + bytes([executable]) + digest.digest())
        result[name] = digest.hexdigest()
    return result


def current(root, previous, cache, removed=()):
    """Cache only within a single read. A missing or unreadable file invalidates the proof."""
    try:
        for name, digest in previous.items():
            if name not in cache:
                cache.update(fingerprints(root, [name]))
            if cache[name] != digest:
                return False
        return all(guarded_file(root, name, allow_missing=True) is None for name in removed)
    except (OSError, ValueError, RuntimeError):
        return False


def _valid_row(row, group):
    """A digest catches accidental edits. It is not a schema or an approval."""
    def strings(data, names):
        return all(isinstance(data[k], str) and data[k].strip() for k in names.split())

    def refs(values, pattern):
        return isinstance(values, list) and all(isinstance(x, str) and re.fullmatch(pattern, x)
                                                for x in values) and len(set(values)) == len(values)

    def file_map(data):
        return isinstance(data, dict) and all(isinstance(d, str) and re.fullmatch(r"[a-f0-9]{64}", d)
                                              for d in data.values())

    def memory(entry, origin):
        return (strings(entry, "id key text created scope kind evidence") and entry["origin"] == origin
                and re.fullmatch(r"M[0-9a-f]{16}", entry["id"]) and refs(entry["replaces"], r"M[0-9a-f]{16}")
                and entry["authority"] in ("observed", "human") and type(entry["retire"]) is bool
                and entry["kind"] in ("rule", "preference", "decision", "observation", "lesson", "fact")
                and file_map(entry["files"])
                and (not entry["retire"] or entry["replaces"])
                and (entry["kind"] not in ("fact", "lesson") or entry["retire"] or entry["files"])
                and (entry["authority"] == "human" or
                     not entry["retire"] and entry["kind"] not in ("rule", "preference", "decision")))

    if group == "knowledge":
        return memory(row, "")
    if not (strings(row, "id created updated goal") and row["kind"] in ("code", "media", "general")
            and isinstance(row["tasks"], list) and 0 < len(row["tasks"]) <= 64
            and isinstance(row["events"], list) and type(row["revision"]) is int
            and row["revision"] == len(row["events"]) + 1):
        return False
    tasks, files = set(), set()
    for i, t in enumerate(row["tasks"], 1):
        if not (strings(t, "id title check") and t["id"] == f"T{i:03d}"
                and refs(t["after"], r"T\d{3}") and set(t["after"]) <= tasks
                and refs(t["uses"], r"M[0-9a-f]{16}") and refs(t.get("retired", []), r"M[0-9a-f]{16}")
                and not set(t["uses"]).intersection(t.get("retired", []))
                and t["status"] in ("todo", "failed", "blocked", "passed")
                and type(t["attempts"]) is int and 0 <= t["attempts"] <= 3):
            return False
        if t["status"] == "blocked" and (not strings(t, "reason") or t["prior"] not in ("todo", "failed")):
            return False
        if "proof" in t or t["status"] == "passed":
            p = t["proof"]
            if not (strings(p, "review verification") and p["drift"] == "none" and p["files"]
                    and file_map(p["files"]) and file_map(p.get("removed", {}))
                    and not set(p.get("removed", {})).intersection(p["files"])
                    and type(p["revision"]) is int and 1 < p["revision"] <= row["revision"]
                    and (row["kind"] != "code" or strings(p, "before"))
                    and row["events"][p["revision"] - 2]["result"] == "pass"
                    and row["events"][p["revision"] - 2]["task"] == t["id"]):
                return False
            files.update(p["files"])
        tasks.add(t["id"])
    revisions = {}
    for i, event in enumerate(row["events"], 2):
        if not (strings(event, "at evidence result") and event["result"] in
                ("pass", "fail", "resolve", "add", "revise", "reconcile", "blocked", "deliver", "cancel")):
            return False
        if event["result"] == "cancel":
            if (event["task"] is not None or i != row["revision"] or "handoff" in row
                    or row.get("cancelled") != event["evidence"] or event.get("authority") != "human"):
                return False
        elif event["result"] == "deliver":
            if event["task"] is not None or i != row["revision"] or "handoff" not in row:
                return False
        elif event["task"] not in tasks:
            return False
        elif event["result"] == "revise":
            key = event["task"]
            if (event.get("authority") != "human" or not strings(event, "previous_check previous_title check title")
                    or event["previous_check"] == event["check"]):
                return False
            if key in revisions and revisions[key][:2] != (event["previous_check"], event["previous_title"]):
                return False
            revisions[key] = (event["check"], event["title"], i)
    for task in row["tasks"]:
        if revised := revisions.get(task["id"]):
            if revised[:2] != (task["check"], task["title"]):
                return False
            if "handoff" in row and task["proof"]["revision"] <= revised[2]:
                return False
    if "cancelled" in row:
        return bool(row["events"] and row["events"][-1]["result"] == "cancel")
    if "handoff" not in row:
        return True
    h = row["handoff"]
    return (row["events"] and row["events"][-1]["result"] == "deliver"
            and all(t["status"] == "passed" for t in row["tasks"])
            and strings(h, "summary verification review") and h["drift"] == "none"
            and isinstance(h["artifacts"], list) and h["artifacts"] and set(h["artifacts"]) <= files
            and isinstance(h["memory"], list) and all(memory(m, row["id"]) for m in h["memory"]))


def open_work(record):
    return "handoff" not in record and "cancelled" not in record


def _closed_feature(memory, feature, checkpoint):
    """Read the exact Feature's formal close, including after a monthly archive."""
    index = memory / "features/archive.md"
    if index.exists() or index.is_symlink():
        _plain(index)
    location = resolve_feature_location(memory, feature)
    folder = memory / location.relative_path
    _plain(folder, directory=True)
    notes = visible_markdown(_small(folder / "notes.md").decode("utf-8-sig"))
    header = _header(notes)
    if header.get("Status") != "closed":
        return False
    round_notes = _current_close_notes(notes)
    if not round_notes:
        return False
    if checkpoint.get("memory") and round_notes == notes:
        # A completed automatic round carries its own proof until a reopening.
        # Legacy specs can retain the accepted snapshot after Notes is closed.
        spec = visible_markdown(_small(folder / "spec.md").decode("utf-8-sig"))
        return _header(spec).get("Status") in {"accepted", "closed"}
    close = _fields(_section(round_notes, "Close Record"))
    readiness = _fields(_section(round_notes, "Archive Readiness"))
    completion = _fields(_section(round_notes, "Feature Completion Check"))
    _fields(_section(round_notes, "Final Review"))  # Ambiguous records cannot establish currentness.
    closed_at = close.get("Closed At", "")
    if (close.get("Human Decision") not in {"confirmed", "confirmed-by-human"}
            or datetime.strptime(closed_at, "%Y-%m-%d").date().isoformat() != closed_at
            or readiness.get("Closed At") != closed_at or readiness.get("Verification") != "complete"
            or readiness.get("Final Review") != "complete" or readiness.get("Drift") != "resolved"
            or readiness.get("Project Memory Impact") not in {"complete", "none"}
            or not _concrete_summary(readiness.get("Delivered Summary", ""))
            or completion.get("Result") != "recommend-close" or not _concrete_summary(completion.get("Evidence", ""))
            or _current_final_review_blockers(round_notes)):
        return False
    if location.layout == "archived":
        entry = next((row for row in parse_archive_index(memory) if row.feature_id == feature), None)
        if not entry or entry.closed_at != closed_at or readiness.get("Open Follow-up") != "none":
            return False
    package = _package(folder, header, {})
    spec = visible_markdown(package["spec.md"])
    if _header(spec).get("Status") != "closed":
        return False
    stories = _ids(header.get("Gate 2 Accepted Stories", ""), STORY, "Gate 2 Accepted Stories")
    outcomes = _outcomes(spec, stories)
    tasks = _tasks(visible_markdown(package["tasks.md"]), dict(outcomes=outcomes, accepted_stories=stories),
                   header, notes, package)
    # A reference to an absent, empty or duplicate evidence heading is stale.
    parts = re.split(r"(?m)^#{1,6}[ \t]+([^\n]+)$", notes)
    proofs = {}
    for i in range(1, len(parts), 2):
        anchor = "notes.md#" + parts[i].strip().lower()
        proofs[anchor] = "" if anchor in proofs else parts[i + 1].strip()
    # A reported scheduling stop can be superseded in Strict Mode, but a
    # different task or outcome cannot silently take over its identity.
    subject = checkpoint.get("stop_subject", {})
    waiting = set(checkpoint.get("deferred", {}))
    if subject.get("task"):
        waiting.add(subject["task"])
    if checkpoint.get("blocked_task"):
        waiting.add(checkpoint["blocked_task"]["id"])
    approved = (header.get("Gate 1 Decision") == "accepted"
                and header.get("Gate 2 Decision") in {"approve-and-start", "package-only"})
    covered = set()
    for task in tasks:
        if approved and scope_removed(task, tasks):
            waiting.discard(task["id"])
            continue
        if task["status"] != "done" or not task["current"]:
            return False
        for pointer in (task["evidence"], task["review"]):
            if pointer.startswith("notes.md#") and not re.search(rf"\b{task['id']}\b", proofs.get(pointer, "")):
                return False
        waiting.discard(task["id"])
        covered.update(task["outcomes"])
    if waiting or not outcomes or covered != {item["id"] for item in outcomes}:
        return False
    stopped = subject.get("outcome")
    if not stopped or stopped in covered:
        return True
    # A blocked replan has no task to mark skipped. Only the current
    # completion's explicit decision can retire that unmapped criterion.
    pointer = completion.get("Scope Removal", "")
    return (approved and not subject.get("task") and approved_removal(round_notes, pointer, stopped)
            and pointer in proofs and bool(proofs[pointer]))


class Workspace:
    def __init__(self, root: Path):
        self.root = root.resolve(strict=True)
        try:
            authority = discover_memory_root_authority(self.root, allow_missing=True)
        except CheckFailure as exc:
            raise ValueError("请先核对唯一的项目记忆目录，不能创建第二份。") from exc
        self.memory = authority.resolved if authority else self.root / ".agent-loop"
        self.logical = authority.logical.name if authority else ".agent-loop"
        self.git = Store(self.root) if (self.root / ".git").exists() or (self.root / ".git").is_symlink() else None

    def _check_owner(self, *, cancel=False):
        """Do not divert an unfinished managed Feature into a new work record."""
        path = self.memory / "project.md"
        text = ""
        if path.exists() or path.is_symlink():
            text = visible_markdown(_small(path).decode("utf-8-sig"))
            active = project_access(text)
            require(cancel or not active or active == ["none"],
                    "已有 Active Feature 或归属不明。请先由原流程核对，保留已有进度与授权。")
        if cancel:
            # Withdrawing one local record can resolve competing ownership,
            # but cannot resolve a merge, a remote entry or an outstanding action.
            self._check_transactions()
        else:
            self.check_feature_owners()
        if self.git:
            previous = self.git.read()
            require(not previous or (cancel and "pending" not in previous) or self._managed_finished(previous, text),
                    "检测到旧交付进度，请先核对待回报工作和原授权。")

    def _managed_finished(self, checkpoint, project):
        """An explicit Strict Mode handoff may outlive its last automatic step."""
        if any(checkpoint.get(k) for k in ("pending", "rechecks", "finding", "held_review", "escalation_due")):
            return False
        if checkpoint.get("memory") and any(checkpoint.get(k) for k in ("stop", "blocked_task", "deferred")):
            return False
        # Retirement records non-acceptance, never proof. The current Markdown
        # must independently identify and close this very Feature.
        directory = checkpoint.get("directory", "")
        if not isinstance(directory, str):
            return False
        feature = directory.split("/")[-1]
        if directory != f"{self.logical}/features/{feature}" or not FEATURE_ID_RE.fullmatch(feature):
            return False
        try:
            # project_access has already rejected another active owner. Some
            # historical completed rounds have an empty Current Work section.
            if checkpoint.get("memory"):
                current = re.split(r"(?im)^ {0,3}##[ \t]+Current Work[ \t]*$", project)[-1]
                current = re.split(r"(?m)^ {0,3}#{1,2}[ \t]+", current, maxsplit=1)[0]
            else:
                current = _section(project, "Current Work", children=True)
                fields = _fields(current)
                if fields.get("Active Feature") != "none" or fields.get("Gate Mode") not in {"Strict Mode", "none", ""}:
                    return False
            return not feature_paused(current, feature) and _closed_feature(self.memory, feature, checkpoint)
        except (ArchiveContractError, CheckFailure, OSError, RuntimeError, ValueError, AttributeError, KeyError, TypeError):
            return False

    def _check_transactions(self):
        """An interrupted write can remove the project pointer before restore."""
        def check_empty(path):
            if path.exists() or path.is_symlink():
                _plain(path, directory=True)
                require(not any(path.iterdir()), "发现未完成的项目记忆事务，请先核对并恢复原事务。")

        features = self.memory / "features"
        if features.exists() or features.is_symlink():
            _plain(features, directory=True)
            check_empty(features / ".archive-txn")
        reports = self.memory / "memory-merges"
        if reports.exists() or reports.is_symlink():
            _plain(reports, directory=True)
            for folder in reports.iterdir():
                if folder.name.startswith("MM-") and (folder.is_symlink() or folder.is_dir()):
                    _plain(folder, directory=True)
                    check_empty(folder / ".memory-reconciliation-txn")

    def check_feature_owners(self, current=None):
        self._check_transactions()
        # A partial checkout can retain either lifecycle header. Task lists may
        # still say active after a Feature has closed, so never infer from them.
        features = self.memory / "features"
        if features.exists() or features.is_symlink():
            _plain(features, directory=True)
            for folder in features.iterdir():
                require(not folder.is_symlink(), "功能目录含链接，请先核对归属。")
                if folder.name == current or not folder.is_dir():
                    continue
                _plain(folder, directory=True)
                for path in (folder / "spec.md", folder / "notes.md"):
                    if not (path.exists() or path.is_symlink()):
                        continue
                    text = visible_markdown(_small(path).decode("utf-8-sig"))
                    header = re.split(r"(?m)^ {0,3}##[ \t]+", text, maxsplit=1)[0]
                    status = [v.strip().strip(chr(96)).strip().casefold() for v in re.findall(
                        r"(?im)^[ \t]*(?:[-*+] )?Status:[ \t]*(.*)$", header)]
                    require(not any(s in {"active", "in-progress", "blocked"} for s in status),
                            "功能规格或笔记仍有未完成的工作，请核对项目指针和原授权。")

    def lock(self):
        if self.git:
            return self.git
        return DirectoryLock(self.memory / ".local")

    @contextmanager
    def writer(self, *, cancel=False):
        self._check_owner(cancel=cancel)
        self.memory.mkdir(mode=0o700, exist_ok=True)
        _plain(self.memory, directory=True)
        lock = self.lock()
        with lock.locked():
            self._check_owner(cancel=cancel)
            if not cancel:
                require(sum(open_work(row) for row in self.records()) <= 1,
                        "存在多个未完成的交付记录，请先核对归属。")
            yield lock

    def records(self, group="work"):
        folder = self.memory / group
        if not folder.exists() and not folder.is_symlink():
            return []
        _plain(folder, directory=True)
        records = []
        for file in sorted(folder.glob("*.json")):
            require(RECORD.fullmatch(file.stem) and file.stem.startswith("W" if group == "work" else "M"),
                    "发现未知的交付或记忆文件，已保留原文。")
            try:
                obj = parse_json(_small(file))
                row = obj["data"]
                require(obj["format"] == "agent-loop/1" and row["id"] == file.stem
                        and obj["sha256"] == sha256_bytes(canonical_json_bytes(row)), "交付记录校验失败。")
                require(_valid_row(row, group), "未识别的记录结构。")
                records.append(row)
            except (KeyError, ValueError, TypeError, IndexError, RecursionError) as exc:
                raise ValueError(f"{group}/{file.name} 已损坏或版本不兼容，已保留原件。") from exc
        return sorted(records, key=lambda row: (row["created"], row["id"]))

    def save(self, record, lock, *, group="work", replace=False):
        lock.require_lock()
        require(RECORD.fullmatch(record["id"]) and _valid_row(record, group), "记录结构或编号无效。")
        folder = self.memory / group
        folder.mkdir(mode=0o700, exist_ok=True)
        _plain(folder, directory=True)
        target = folder / (record["id"] + ".json")
        if target.exists() or target.is_symlink():
            _plain(target)
            require(replace, "记录编号已存在。")
        else:
            require(not replace, "原记录已被移除，不能覆盖。")
        envelope = dict(format="agent-loop/1", sha256=sha256_bytes(canonical_json_bytes(record)), data=record)
        raw = (json.dumps(envelope, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()
        require(len(raw) <= MAX_RECORD, "记录超过 2 MiB，请缩短证据摘要。")
        atomic_write_bytes(target, raw)
