"""Migrate one project by explicit preview. No original project document becomes executable."""
from __future__ import annotations

import difflib
import json
import os
from pathlib import Path
import re
import stat
import tempfile

from board_inventory import inventory
from board_memory import project_memory
from checker_support import atomic_write_bytes, canonical_json_bytes, sha256_bytes
from delivery_project import visible_markdown
from root_agents_support import parse_blocks
from work_memory import SENSITIVE
from work_store import Workspace, _plain, _small, open_work, parse_json, require

TEMPLATE = Path(__file__).resolve().parents[1] / "templates/root-AGENTS.md"
# SHA-256 of the contiguous, unmodified managed span, normalized to LF.
# 1.5.9 stable and both Codex previews, each with both memory root spellings.
KNOWN_GUIDES = {
    "0f3acf1c317f0cfbf859a33b49d778e429a6777b1c072e568d9dc63bc2142412",
    "c829881f72e326c69e7ce8f81fdedc923d4825a4e11caa6509a25f6390174327",
    "ef406669b81dcdb7eb38f78edb6911e6bd829801efbcd4b7c5177f1a2f7d1f7a",
    "be70ff030e39015d386f546e040c9a0df5d64c3367d31d0db843b24d29213a89",
    "a18decf0aeb55e6799da3525ac36cddbf14a7e90e0f7aa7652ea4851e61f1db7",
    "0525b06a5e5fe776479b1a0aa475bfd74ef54d8b38caceceda9df8e9044aa1f6",
}
HISTORY = "agent-loop/history/1"
MAX_HISTORY = 16 * 1024 * 1024
TABLES = {
    "needs": "id ref title goal features state path source",
    "features": "id ref title req goal scope criteria stories decisions decisionIds path state",
    "tasks": "id ref title req feature featureId path detail goal acceptance stories depends state recordedState archived",
    "memory": "id ref name kind desc why path state origin uses",
}


# Read only recognized records. In particular, do not sweep repository code, remote
# entry files, the environment map, private checkpoint payloads or arbitrary links.
_DOCUMENT = re.compile(
    r"tasks\.md|project\.md|project/(?:architecture|boundaries|capabilities|domain-language|product-context|testing)\.md"
    r"|decisions/(?:[^/]+/)*[^/]+\.md|requirements/(?:[^/]+/)*[^/]+\.md"
    r"|features/archive\.md|features/(?:\d{4}-\d{2}/)?[^/]+/(?:spec|tasks|notes|tasks/(?:[^/]+/)*[^/]+)\.md"
    r"|changes/\d{4}-\d{2}/[^/]+\.md"
)
_TREES = {"project", "decisions", "requirements", "features", "changes"}


def documents(memory: Path, warnings: list[str], hashes=None) -> dict[str, str]:
    docs = {}

    def unreadable(_):
        warnings.append("部分目录无法读取，列表可能不完整。")

    for folder, dirs, files in os.walk(memory, onerror=unreadable, followlinks=False):
        base = Path(folder)
        accepted = []
        for name in sorted(dirs):
            if (base == memory and name not in _TREES) or name.startswith("."):
                continue
            item = base / name
            if item.is_symlink() or item.resolve() != item:
                warnings.append(f"已跳过外部或链接目录 {item.relative_to(memory).as_posix()}。")
            else:
                accepted.append(name)
        dirs[:] = accepted
        for name in sorted(files):
            item = base / name
            key = item.relative_to(memory).as_posix()
            if not _DOCUMENT.fullmatch(key):
                continue
            try:
                info = item.lstat()
                if not stat.S_ISREG(info.st_mode) or item.resolve() != item or info.st_size > 8 * 1024 * 1024:
                    warnings.append(f"已跳过链接、特殊文件或大于 8 MiB 的记录 {key}。")
                    continue
                raw = item.read_bytes()
                docs[key] = visible_markdown(raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n"))
                if hashes is not None:
                    hashes[key] = sha256_bytes(raw)
            except (OSError, UnicodeError):
                warnings.append(f"无法读取 UTF-8 记录 {key}，列表可能不完整。")
    return docs


def projection(docs):
    content = inventory(docs)
    needs, tasks = content["needs"], content["tasks"]
    facts = project_memory(docs, needs, tasks)
    # Reuse only the graph's resolved spec citations. A feature-wide decision
    # never implies that every task in that Feature used it.
    features = content["features"]
    by_spec = {row["path"]: row for row in features}
    for edge in facts["relations"]:
        source = facts["sources"].get(edge["from"])
        if source and source[2] in by_spec:
            decisions = by_spec[source[2]]["decisionIds"]
            if edge["to"] not in decisions:
                decisions.append(edge["to"])
    return content, facts


def _exists(path):
    return path.exists() or path.is_symlink()


def _digest(data):
    return sha256_bytes(canonical_json_bytes(data))


def _create(path, raw):
    """Publish a complete new file, never replacing a file created after the preview."""
    handle, temporary = tempfile.mkstemp(prefix=".loop-", dir=path.parent)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
    finally:
        os.unlink(temporary)


def _read_snapshot(path):
    require(_plain(path).st_size <= MAX_HISTORY, "旧数据索引过大，已保留原件。")
    data = parse_json(path.read_bytes())
    require(isinstance(data, dict) and data.get("format") == HISTORY
            and path.name == "legacy-" + _digest(data) + ".json"
            and isinstance(data.get("sources"), dict)
            and all(isinstance(data.get(k), list) and all(isinstance(x, dict) for x in data[k]) for k in TABLES)
            and all(m.get("state") == "review" and isinstance(m.get("id"), str)
                    and isinstance(m.get("legacyState"), str) for m in data["memory"]),
            "迁移索引不完整或已被改动，请核对原始资料。")
    return data


def attach_history(model, memory, hashes, details=False):
    folder = memory / "history"
    if not _exists(folder):
        return
    try:
        _plain(folder, directory=True)
        versions = []
        invalid = 0
        for path in folder.glob("legacy-*.json"):
            if re.fullmatch(r"legacy-[a-f0-9]{64}\.json", path.name):
                try:
                    versions.append((_plain(path).st_mtime_ns, path.name, path))
                except (OSError, ValueError):
                    invalid += 1
        if not versions and not invalid:
            return
        # Keep one coherent snapshot for --history. For memory lookup a stable
        # ID can have several distinct revisions across imported snapshots.
        selected = None
        revisions = {}
        for _, _, path in sorted(versions, reverse=True):
            try:
                data = _read_snapshot(path)
            except (OSError, ValueError, RecursionError):
                invalid += 1
                continue
            current = data["sources"] == hashes and data.get("root") == model["source"]
            if not selected or (current and not selected[2]):
                selected = path, data, current
            if details:
                for row in data["memory"]:
                    revisions.setdefault(_digest(row), dict(row, snapshot="history/" + path.name))
            elif current:
                break
        require(selected, "没有可核对的旧数据索引。")
        if invalid:
            model["warnings"].append(f"已跳过 {invalid} 份无法核对的旧数据索引，仍可查阅原始文档和其他索引。")
        path, data, current = selected
        model["migration"] = dict(status="current" if current else "stale", versions=len(versions),
                                  path="history/" + path.name, counts={k: len(data[k]) for k in TABLES})
        if details:
            model["history"] = {k: data[k] for k in (*TABLES, "links", "origins") if k in data}
            model["historyMemory"] = list(revisions.values())
        if not current:
            model["changes"].append(dict(kind="迁移记录", title="历史索引需要核对", id="",
                                         path="history/" + path.name, issue="原始资料与历史快照有差异。",
                                         suggestion="核对变化后重新预览。旧记录不作为新的执行依据。"))
    except (OSError, ValueError, RecursionError):
        model["warnings"].append("无法核对旧数据索引，仍可查阅原始文档。")
        model["migration"] = dict(status="invalid")


def _history(ws):
    warnings, hashes = [], {}
    docs = documents(ws.memory, warnings, hashes)
    require(not warnings, "部分旧记录无法安全读取，请核对文件类型、链接和编码。")
    require(docs, "没有找到可迁移的旧版项目文档。")
    index, facts = projection(docs)
    index["memory"] = facts["memory"]
    data = {"format": HISTORY, "root": ws.logical, "sources": hashes}
    for name, keys in TABLES.items():
        data[name] = [{key: row[key] for key in keys.split() if key in row} for row in index[name]]
    for memory in data["memory"]:
        # Keep the sanitized reason from the board projection. Without one,
        # preserve the original history/1 row and its content-addressed ID.
        if not memory.get("why"):
            memory.pop("why", None)
        memory.update(legacyState=memory["state"], state="review")
    data["links"] = [{k: e[k] for k in ("from", "to", "tag")} for e in facts["relations"]]
    data["origins"] = {k: v[2] for k, v in facts["sources"].items()}
    raw = (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()
    require(len(raw) <= MAX_HISTORY, "索引过大，请先核对原件。")
    require(not SENSITIVE.search(raw.decode()), "检测到疑似敏感值，停止建立索引。请先核对源文件。")
    target = ws.memory / "history" / ("legacy-" + _digest(data) + ".json")
    if _exists(target.parent):
        _plain(target.parent, directory=True)
    present = _exists(target)
    if present:
        require(_read_snapshot(target) == data, "目标位置已有不同的文件。")
    board = ws.lock().directory / "dashboard.html"
    info = dict(counts={k: len(data[k]) for k in TABLES}, files=sorted(hashes),
                reviewItems=len(index["changes"]) + len(facts["changes"]),
                refreshBoard=str(board) if _exists(board) else "",
                effects="新增历史索引，刷新已有看板。保留原文、决策和证据。无新授权，不启动任务。")
    return target, raw, raw if present else None, info


def _span(text):
    blocks, errors = parse_blocks(text)
    require(blocks and not errors, "引导缺少清晰的托管标记，保留原文，需逐段复核。")
    lines = text.splitlines(keepends=True)
    first = min(b.start_line for b in blocks.values()) - 1
    last = max(b.end_line for b in blocks.values())
    return ("".join(lines[:first]), "".join(lines[first:last]).rstrip("\r\n").replace("\r\n", "\n"),
            lines[last-1][len(lines[last-1].rstrip("\r\n")):] + "".join(lines[last:]))


def _backup(ws, raw):
    directory = ws.git.directory if ws.git else ws.memory / ".local"
    if _exists(directory):
        _plain(directory, directory=True)
    return directory / ("AGENTS-before-" + sha256_bytes(raw) + ".md")


def _guide(ws, restore):
    target = ws.root / "AGENTS.md"
    require(not _exists(ws.root / "AGENTS.override.md"), "存在更高优先级的 AGENTS.override.md，保留原文件。")
    old = _small(target) if _exists(target) else None
    require(old is None or len(old) <= 32768, "引导可能被截断，先核对指令预算。")
    template = TEMPLATE.read_text(encoding="utf-8")
    current = (old or b"").decode("utf-8")
    extra = {}
    if restore:
        require(old is not None, "缺少可恢复的引导。")
        backup = _backup(ws, old)
        require(_exists(backup), "当前引导没有匹配的迁移前备份。保留后续修改。")
        raw = _small(backup)
        # Recompute the forward transformation. A modified backup cannot be applied.
        require(_replace(raw.decode("utf-8"), template).encode() == old, "备份与当前引导不匹配。")
        extra["backup"] = str(backup)
    elif old is None:
        raw = template.encode()
    else:
        raw = _replace(current, template).encode()
        if raw != old:
            backup = _backup(ws, raw)
            if _exists(backup):
                require(_small(backup) == old, "已有不同版本的引导备份。保留原文件。")
            extra["backup"] = str(backup)
    require(len(raw) <= 32768, "合并后可能超过默认项目指令预算。")
    delta = "".join(difflib.unified_diff(current.splitlines(keepends=True),
                                           raw.decode().splitlines(keepends=True),
                                           fromfile="AGENTS.md", tofile="AGENTS.md", n=0))
    require(not SENSITIVE.search(delta), "差异中有疑似敏感信息，请在本地核对。")
    return target, raw, old, dict(diff=delta, effects="仅处理根引导。重新打开 Codex 会话后核对实际指令。", **extra)


def _replace(current, template):
    prefix, span, suffix = _span(current)
    _, fresh, _ = _span(template)
    if span == fresh:
        return current
    # Older projects could change only the source markers while keeping the
    # published body. Require one consistent spelling across all project blocks.
    sources = re.sub(r"(?m)^(<!-- agent-loop:managed-start section:\S+ source:)agent-loop/",
                     r"\1.agent-loop/", span) if " source:.agent-loop/" not in span else span
    require(sha256_bytes(span.encode()) in KNOWN_GUIDES or sha256_bytes(sources.encode()) in KNOWN_GUIDES,
            "旧引导存在自定义内容或未知修订，需人工比较，未改动原件。")
    newline = "\r\n" if "\r\n" in current else "\n"
    return prefix + fresh.replace("\n", newline) + suffix


def _plan(ws, part):
    ws._check_owner()
    require(not any(open_work(row) for row in ws.records()), "先核对并完成进行中的交付。")
    if part == "history":
        target, raw, old, info = _history(ws)
    else:
        target, raw, old, info = _guide(ws, part == "restore")
    require(not target.is_symlink(), "不能通过链接写入目标。")
    digest = _digest(dict(part=part, target=str(target), root=str(ws.root), logical=ws.logical,
                          before=sha256_bytes(old) if old is not None and part != "history" else None,
                          after=sha256_bytes(raw), board=info.get("refreshBoard")))
    result = dict(command="migrate", part=part, status="unchanged" if old == raw else "preview",
                  path=str(target), digest=digest, **info)
    return result, target, raw, old


def migrate(root, part, apply):
    ws = Workspace(root)
    plan, target, raw, old = _plan(ws, part)
    if apply is None or plan["status"] == "unchanged":
        return plan
    require(apply == plan["digest"], "迁移预览已变化，请重新核对本次输入和差异。")
    if part == "guidance" and old is None and not ws.memory.exists():
        # Fresh adoption creates only the requested file. Exclusive publication
        # prevents a concurrently created root file from being overwritten.
        _create(target, raw)
    else:
        with ws.writer():
            plan, target, raw, old = _plan(Workspace(root), part)
            if plan["status"] == "unchanged":
                return plan
            require(apply == plan["digest"], "迁移输入发生变化，未应用旧方案。")
            if part == "history":
                target.parent.mkdir(mode=0o700, exist_ok=True)
                _plain(target.parent, directory=True)
            if old is None:
                _create(target, raw)
            else:
                if part == "guidance":
                    backup = _backup(ws, raw)
                    if not _exists(backup):
                        _create(backup, old)
                require(_small(target) == old, "原文件已改变，请重新预览。")
                atomic_write_bytes(target, raw)
    require(target.read_bytes() == raw, "写入后核对失败，请检查实际文件，不要自动重试。")
    return dict(plan, status="applied")
