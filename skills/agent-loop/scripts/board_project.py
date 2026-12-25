"""Project notes -> disposable display data. Nothing here selects or runs work."""
from __future__ import annotations

from datetime import date
from pathlib import Path
import posixpath
import re
import stat
from urllib.parse import unquote

from board_inventory import record_id
from board_text import (
    HEADING, heading_pattern, next_detail, note_content, note_line, note_lines,
    reading_body, reading_hint, reading_line, standalone_line, visible_markdown,
)
from checker_support import direct_exists, discover_memory_root_authority
from legacy import add_history
from markdown_links import markdown_targets, split_definitions


_TITLE = heading_pattern("#")
_TASK = heading_pattern("##")


def _collaboration_mode(text):
    """Only the project-owned switch inside the real bootstrap counts, never an example."""
    if "\0" in text:
        return "unknown"
    # Protect complete source lines. Removing comments must never join fragments into a value.
    marked = re.sub(r"(?m)^<!-- (agent-loop:managed-(?:start|end) section:[^\n]*?) -->[ \t]*$",
                    lambda m: "\0" + m[1], text)
    marked = re.sub(r"(?m)^Agent Loop collaboration: (on|off)[ \t]*$", lambda m: "\0" + m[1], marked)
    visible = visible_markdown(marked, skip_indented_examples=True, guide=True)
    # Managed sections are siblings. Check the enclosing markers too, so a
    # pasted bootstrap inside another section cannot set project policy.
    section = None
    fields = []
    rows = list(note_lines(visible, fields_only=True))
    for index, (line, embedded) in enumerate(rows):
        if embedded:
            continue
        if marker := re.fullmatch(r"\0agent-loop:managed-(start|end) section:(\S+).*", line):
            if marker[1] == "start":
                if section is not None:
                    return "unknown"
                section = marker[2]
            elif section == marker[2]:
                section = None
            else:
                return "unknown"
            if marker[2] == "bootstrap":
                fields.append(line.rstrip())
        elif line in ("\0on", "\0off") and section == "bootstrap":
            # Inside a bootstrap there is always a preceding marker or line.
            if index + 1 < len(rows) and standalone_line(rows[index - 1][0], rows[index + 1][0]):
                fields.append(line)
        elif line.startswith("\0") or line.lstrip().casefold().startswith("agent loop collaboration:"):
            return "unknown"
    if section is not None:
        return "unknown"
    if not fields:
        return "unset"
    start = "\0agent-loop:managed-start section:bootstrap source:"
    if fields[-1] != "\0agent-loop:managed-end section:bootstrap":
        return "unknown"
    if len(fields) == 2 and re.fullmatch(start + r"\.?agent-loop/project\.md block-version:1\.[\d.-]+", fields[0]):
        return "unset"
    if not re.fullmatch(start + r"agent-loop-skill block-version:\d+\.\d+\.\d+-\d{8}", fields[0]):
        return "unknown"
    if len(fields) == 2:
        return "unset"  # Older managed guides carry no preference.
    match = re.fullmatch(r"\x00(on|off)", fields[1])
    return match[1] if len(fields) == 3 and match else "unknown"


def _project_agent_limit(root):
    """Expose only a saved project limit. Codex resolves trust and session overrides."""
    folder = root / ".codex"
    config = folder / "config.toml"
    try:
        if not direct_exists(folder, directory=True) or not direct_exists(config):
            return None
        if config.stat().st_size > 1024 * 1024:
            return None
        import tomllib  # Python 3.10 omits the optional hint.
        with config.open("rb") as source:
            agents = tomllib.load(source).get("agents")
    except (ImportError, OSError, ValueError, RecursionError):
        return None
    if isinstance(agents, dict):
        limits = [agents[k] for k in ("max_concurrent_threads_per_session", "max_threads") if k in agents]
        if len(limits) == 1 and type(limits[0]) is int and 0 < limits[0] <= 2**53 - 1:
            return limits[0]
    return None


def project_collaboration(root, *, host="codex"):
    """Read the host's root preference. The active session resolves any additional rules."""
    root = root.resolve()
    identity = root.stat()
    revision = ""
    mode = "unset"
    large = False
    guides = ("AGENTS.md",) if host == "dsh" else ("AGENTS.override.md", "AGENTS.md")
    for guide in guides:
        path = root / guide
        try:
            if not direct_exists(path):
                continue
            info = path.lstat()
            large = info.st_size > (64 if host == "dsh" else 32) * 1024
            if info.st_size > 1024 * 1024:
                mode = "unknown"
                break
            text = path.read_text(encoding="utf-8-sig")
            revision = record_id("", str(info.st_ino), str(info.st_mtime_ns), text)
            # Even an empty override can shadow AGENTS.md. Never pick the other file on error.
            mode = "unknown" if not text.strip() and guide == "AGENTS.override.md" else _collaboration_mode(text)
        except (OSError, ValueError, RuntimeError):
            mode = "unknown"
        break
    # A stale or copied request can be checked without publishing a path or guide contents.
    home = record_id("", root.as_posix())
    key = record_id("", home, str(identity.st_dev), str(identity.st_ino), guide, revision, mode)
    result = dict(mode=mode, guide=guide, key=key, workspace=home, largeGuide=large)
    limit = _project_agent_limit(root) if host == "codex" else None
    if limit is not None:
        result["projectLimit"] = limit
    return result


def _heading_text(text):
    """Closing hashes require a separator. 'History#' is a different title."""
    text = text.rstrip(" \t")
    bare = text.rstrip("#")
    return (bare if bare.endswith((" ", "\t")) else text).strip()


def _history_boundary(raw, level):
    """Return None inside a section. Only a peer or higher heading changes it."""
    heading = HEADING.match(raw)
    if not heading or len(heading[1]) > level:
        return None
    title = _heading_text(heading[2]).casefold()
    return len(heading[1]) == level and title in {"变更记录", "历史记录", "history"}


def notes(folder, warnings):
    """Read only plain Markdown in this folder. Never open destinations of links."""
    try:
        if folder.is_symlink() or folder.resolve() != folder:
            warnings.append(f"已跳过链接目录 {folder.name}。")
            return
        paths = sorted(folder.iterdir())
    except FileNotFoundError:
        return
    except (OSError, RuntimeError):
        warnings.append(f"无法读取目录 {folder.name}。")
        return
    for path in paths:
        if path.name.startswith(".") or path.suffix.lower() != ".md":
            continue
        key = f"{folder.name}/{path.name}"
        try:
            info = path.lstat()
            if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                    or info.st_size > 8 * 1024 * 1024 or path.resolve(strict=True) != path):
                warnings.append(f"未展示链接、特殊文件或过大的记录 {key}。")
                continue
            text = visible_markdown(path.read_text(encoding="utf-8-sig"), skip_indented_examples=True)
            yield key, text, info.st_mtime
        except (OSError, UnicodeError, RuntimeError):
            warnings.append(f"无法读取 {key}，请核对原件。")


def _with_previous(value, previous):
    """Keep the last hint first, without dropping parallel checks on the same card."""
    if not previous:
        return value
    combined = value + "\n" + previous
    return combined if len(combined) <= 1400 else combined[:1399] + "…"


def _work_lines(text, history):
    """Keep checklists in source order within the newest-first view."""
    steps = None
    unchecked = []
    in_item = False
    in_history = False
    later = False
    saw_item = False
    for raw, embedded in note_lines(text):
        if (boundary := _history_boundary(raw, 3)) is not None:
            if steps is not None:
                yield from reversed(steps)
                steps = None
            in_history = boundary
            later = _heading_text(HEADING.match(raw)[2]).casefold() in {"后续工作", "future work"}
        if in_history:
            # Historical checklists must remain verbatim, without current hint expansion.
            history.append("" if boundary else raw)
            continue
        content = note_content(raw)
        # Route unchecked items through the same privacy filter as explicit next steps.
        if not embedded and not later and steps is None and re.match(r"\[\s\]\s+\S", content):
            unchecked.append(("下一步：" + raw.strip(), False))
            continue
        if unchecked and content and not re.match(r"\[[xX]\]\s", content):
            yield from reversed(unchecked)
            unchecked.clear()
        if steps is not None:
            if not raw.strip():
                in_item = False
                continue
            if not embedded and content != raw.strip():
                saw_item = in_item = True
                if re.match(r"\[[xX]\]\s", content):
                    yield raw, False  # The checked item stays in the readable note.
                else:
                    steps.append(("下一步：" + content, False))
                continue
            if in_item and not HEADING.match(raw):
                # Preserve explanatory lines without ending a checklist early.
                yield raw, embedded
                continue
            if not saw_item and not embedded and next_detail(raw):
                # A standalone Next: may introduce a plain line instead of bullets.
                raw = "下一步：" + content
            yield from reversed(steps)
            steps = None
        if not embedded and re.fullmatch(r"(?:下一步|Next)\s*[:：]", content, re.I):
            steps = []
            saw_item = in_item = False
        else:
            yield raw, embedded
    if steps:
        yield from reversed(steps)
    yield from reversed(unchecked)


def _fields(text, document=None, *, task=False):
    """Display conventions only. Arbitrary prose remains valid."""
    body, prose, history = [], [], []
    hints = {"next": "", "proof": "", "delivery": ""}
    state = "待推进"
    for raw, embedded in _work_lines(text, history):
        if embedded:
            prose.append(raw)
            continue
        content = note_content(raw)
        # A real progress marker still reopens work if its detail is private.
        if re.match(r"(?:进展|Progress)\s*[:：]\s*\S", content, re.I):
            state = "有进展"
        line = note_line(raw)
        if not line:
            # A redacted handoff cannot carry an earlier verification forward.
            if state in ("已核验", "已交付") and re.match(r"(?:已交付|Delivered)\s*[:：]\s*\S", content, re.I):
                state = "有进展"
            prose.append(raw)
            continue
        # A code example or link caption can quote a hint without asserting it.
        # A code span may wrap the label with or without its colon.
        content = re.sub(r"^`((?:下一步|Next)(?:\s*[:：])?)`", r"\1", content, flags=re.I)
        if re.match(r"(?:下一步|Next)\s*[:：]", content, re.I) and (
                m := re.fullmatch(r"(?:下一步|Next)\s*[:：]\s*(.+)", line, re.I)):
            field = "next"
        elif re.match(r"(?:已交付|Delivered)\s*[:：]", content, re.I) and (
                m := re.fullmatch(r"(?:已交付|Delivered)\s*[:：]\s*(.+)", line, re.I)):
            # Keep earlier evidence, but it cannot verify a subsequent delivery.
            field, state = "delivery", "已交付"
        elif task and re.match(r"(?:已核验|Verified)\s*[:：]", content, re.I) and (
                m := re.fullmatch(r"(?:已核验|Verified)\s*[:：]\s*(.+)", line, re.I)):
            field, state = "proof", "已核验"
        else:
            body.append(line)
            prose.append(raw)
            continue
        hints[field] = _with_previous(m[1], hints[field])
        if document is not None:
            # Goal documents have always put the handoff in the proof slot.
            key = "proof" if field == "delivery" and not task else field
            rendered = reading_hint(content if field == "next" else raw, m[1])
            document[key] = _with_previous(rendered, document.get(key))
    reading_body(prose, document)
    if history and document is not None:
        reading_body(history, document, field="history")
    if hints["next"] and state != "待推进":
        state = "有进展"
    return " ".join(body)[:1400], hints, state


def _goal(model, base, text):
    parts = _TASK.split(text)
    key, ref, rid = base["path"], base["ref"], base["id"]
    body, hints, state = _fields(parts[0], base.get("document"))
    row = dict(**base, title=base["name"], work=ref, goal=body, source=key,
               handoff=dict(summary=hints["delivery"]), features=[], next=hints["next"], state=state)
    model["needs"].append(row)
    yield row, parts[0]
    for number, (heading, section) in enumerate(zip(parts[1::2], parts[2::2]), 1):
        document = {} if "document" in base else None
        progress, fields, label = _fields(section, document, task=True)
        proof = fields["proof"]
        # A goal's earlier delivery cannot establish the outcome of a later task.
        if label != "待推进" and row["state"] == "待推进":
            row["state"] = "有进展"
        elif row["state"] == "已交付" and label not in ("已交付", "已核验"):
            row["state"] = "有进展"
        task = dict(id=record_id("T", key, str(number)), ref=f"{ref} · {number}",
                    work=ref, note=True, path=key, date=base["date"], req=rid,
                    title=note_line(_heading_text(heading)) or f"任务 {number}", goal=progress, next=fields["next"],
                    state=label, proof=proof, verification=proof, feature="", featureId="")
        if fields["delivery"]:
            task["handoff"] = dict(summary=fields["delivery"])
        if document is not None:
            task["document"] = document
        model["tasks"].append(task)
        yield task, section


def _memory_summary(text, document=None, query=None):
    """Display dated lines from an optional history section without guessing a lifecycle."""
    body, history, prose = [], [], []
    matches = set()
    in_history = False
    pending_heading = None
    for raw, embedded in note_lines(text):
        if (boundary := _history_boundary(raw, 2)) is not None:
            in_history = boundary
            pending_heading = raw if in_history and document is not None else None
            if in_history:
                continue
        if in_history and not embedded and (item := re.fullmatch(r"(\d{4}-\d{2}-\d{2})[\s:：]+(.+)", note_content(raw))):
            # Strip the date before checking for commands at the start of the event.
            event = note_line(item[2], limit=None)
            if not event:
                continue
            try:
                date.fromisoformat(item[1])
            except ValueError:
                pass  # Keep ordinary prose, but never place an invalid date on the timeline.
            else:
                history.append([item[1], event[:480]])
                if query and query in f"{item[1]} {event}".casefold():
                    matches.add("history")
                continue
        # Search before display truncation. Keep only the location of a hit.
        if query and query in reading_line(raw).casefold():
            matches.add("history" if in_history else "body")
        # Keep undated history under its own heading, without an empty section
        # when every entry went to the timeline or was withheld.
        if pending_heading and reading_line(raw):
            prose.append(pending_heading)
            pending_heading = None
        prose.append(raw)
        if not in_history and (line := note_line(raw)):
            body.append(line)
    reading_body(prose, document)
    history.sort(key=lambda row: row[0])
    return " ".join(body)[:1800], history, sorted(matches)


def _link_notes(model, rows, definitions):
    targets = {row["path"]: row for row, _ in rows if "req" not in row}
    # Each recognized decision has its own file. A project history file can
    # contain many records, so a path alone cannot select one of those.
    targets.update((item["path"], item) for item in model["memory"] if item["path"].startswith("decisions/"))
    for row, text in rows:
        path = row["path"]
        links = {link.strip("<>") for link in markdown_targets(text, definitions[path])}
        for link in sorted(links):
            raw = unquote(link.partition("#")[0].partition("?")[0])
            if not raw or raw.startswith("/") or ":" in raw or "\\" in raw:
                continue
            key = posixpath.normpath(posixpath.join(posixpath.dirname(path), raw))
            target = targets.get(key)
            if not target:
                if key.startswith(("goals/", "memory/")) and key.endswith(".md"):
                    model["changes"].append(dict(
                        id=row["id"], path=path, title=row["name"] if "name" in row else row["title"],
                        kind="笔记链接", issue=f"未找到 {key}。", suggestion="核对来源或更新链接。"))
                continue
            if target is row:
                continue
            if "req" in row and "uses" in target:
                if row["id"] not in target["uses"]:
                    target["uses"].append(row["id"])
            elif "origin" in row:
                if target["id"] not in row["origin"]:
                    row["origin"].append(target["id"])
            else:
                model["relations"].append({"from": row["id"], "to": target["id"], "tag": "引用",
                                           "back": "被引用", "reason": path, "style": ""})


def build_project(root: Path, *, documents=False, memory_query=None):
    source = discover_memory_root_authority(root, allow_missing=True)
    model = dict(schema=1, notebook=True, project=root.name, source=source.logical.name if source else "",
                 needs=[], tasks=[], features=[], memory=[], sources={}, relations=[],
                 changes=[], warnings=[], events=[], delivery={})
    if not source:
        return model
    folder = source.resolved
    rows = []
    definitions = {}
    for group in ("goals", "memory"):
        files = notes(folder / group, model["warnings"])
        for path, text, stamp in sorted(files, key=lambda x: -x[2]):
            text, definitions[path] = split_definitions(text)
            title = _TITLE.search(text)
            ref = Path(path).stem
            day = date.fromtimestamp(stamp).isoformat()
            base = dict(id=record_id("R" if group == "goals" else "M", "note", path),
                        ref=ref, name=(note_line(_heading_text(title[1])) if title else "") or ref,
                        path=path, date=day, note=True)
            if documents:
                base["document"] = {}
            if group == "goals":
                rows.extend(_goal(model, base, text))
            else:
                desc, history, matches = _memory_summary(text, base.get("document"), memory_query)
                note = dict(**base, desc=desc, state="项目笔记", kind="项目记忆", why="",
                            history=history, origin=[], uses=[])
                if memory_query:
                    note["matched_in"] = matches
                model["memory"].append(note)
                rows.append((note, text))
    for row, _ in rows:
        delivery = row.get("handoff", {}).get("summary")
        line = row.get("next") or (delivery if row["state"] == "已交付" else row.get("proof") or delivery)
        if line:
            model["events"].append(dict(id=row["id"], date=row["date"], label=row["title"],
                                        line=line, evidence=""))
    if (folder / "work").is_dir() or (folder / "knowledge").is_dir():
        model["warnings"].append("发现早期试用记录。请让 Agent 对照原件整理需要续接的内容。")
    add_history(model, folder)
    _link_notes(model, rows, definitions)
    return model


def summarize(model):
    return dict(project=model["project"], source=model["source"], warnings=model["warnings"],
                counts={key: len(model[key]) for key in ("needs", "tasks", "memory", "changes")})
