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
    HEADING, heading_pattern, note_content, note_line, note_lines,
    reading_body, reading_hint, reading_line, visible_markdown,
)
from checker_support import discover_memory_root_authority
from legacy import add_history
from markdown_links import markdown_targets, split_definitions


_TITLE = heading_pattern("#")
_TASK = heading_pattern("##")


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


def _fields(text, label, document=None):
    """Display conventions only. Arbitrary prose remains valid."""
    body, hint, follow, progress = [], "", "", False
    prose, history = [], []
    in_history = False
    for raw in note_lines(text):
        if (boundary := _history_boundary(raw, 3)) is not None:
            in_history = boundary
        if in_history:
            # Preserve boundaries before redaction removes headings or flattens links.
            history.append("" if boundary else raw)
            continue
        content = note_content(raw)
        # A real progress marker still reopens work if its detail is private.
        if re.match(r"(?:进展|Progress)\s*[:：]\s*\S", content, re.I):
            progress = True
        line = note_line(raw)
        if not line:
            prose.append(raw)
            continue
        # A code example or link caption can quote a hint without asserting it.
        # A code span may wrap the label with or without its colon.
        content = re.sub(r"^`((?:下一步|Next)(?:\s*[:：])?)`", r"\1", content, flags=re.I)
        if re.match(r"(?:下一步|Next)\s*[:：]", content, re.I) and (
                m := re.fullmatch(r"(?:下一步|Next)\s*[:：]\s*(.+)", line, re.I)):
            follow = _with_previous(m[1], follow)
            if document is not None:
                document["next"] = _with_previous(reading_hint(content, m[1]), document.get("next"))
        elif re.match(rf"(?:{label})\s*[:：]", content, re.I) and (
                m := re.fullmatch(rf"(?:{label})\s*[:：]\s*(.+)", line, re.I)):
            hint = _with_previous(m[1], hint)
            progress = False  # Only a later progress note signals resumed work.
            if document is not None:
                document["proof"] = _with_previous(reading_hint(raw, m[1]), document.get("proof"))
        else:
            body.append(line)
            prose.append(raw)
    reading_body(prose, document)
    if history and document is not None:
        reading_body(history, document, field="history")
    return " ".join(body)[:1400], hint, follow, progress


def _goal(model, base, text):
    parts = _TASK.split(text)
    key, ref, rid = base["path"], base["ref"], base["id"]
    body, summary, follow, started = _fields(parts[0], "已交付|Delivered", base.get("document"))
    row = dict(**base, title=base["name"], work=ref, goal=body, source=key,
               handoff=dict(summary=summary), features=[], next=follow,
               state="已交付" if summary and not (follow or started) else "有进展" if started or summary else "待推进")
    model["needs"].append(row)
    yield row, parts[0]
    for number, (heading, section) in enumerate(zip(parts[1::2], parts[2::2]), 1):
        document = {} if "document" in base else None
        progress, proof, follow, started = _fields(section, "已核验|Verified", document)
        label = "已核验" if proof and not (follow or started) else "有进展" if started or proof else "待推进"
        if (started or proof) and row["state"] == "待推进":
            row["state"] = "有进展"
        elif row["state"] == "已交付" and (follow or started):
            # Keep the previous handoff visible when a task explicitly resumes.
            row["state"] = "有进展"
        task = dict(id=record_id("T", key, str(number)), ref=f"{ref} · {number}",
                    work=ref, note=True, path=key, date=base["date"], req=rid,
                    title=note_line(_heading_text(heading)) or f"任务 {number}", goal=progress, next=follow,
                    state=label, proof=proof, verification=proof, feature="", featureId="")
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
    for raw in note_lines(text):
        if (boundary := _history_boundary(raw, 2)) is not None:
            in_history = boundary
            pending_heading = raw if in_history and document is not None else None
            if in_history:
                continue
        if in_history and (item := re.fullmatch(r"(\d{4}-\d{2}-\d{2})[\s:：]+(.+)", note_content(raw))):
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
        if line := note_line(raw):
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
        line = row.get("next") or row.get("proof") or row.get("handoff", {}).get("summary")
        if line:
            model["events"].append(dict(id=row["id"], date=row["date"], label=row["title"],
                                        line=line, evidence=""))
    if (folder / "work").is_dir() or (folder / "knowledge").is_dir():
        model["warnings"].append("发现早期试用记录。请让 Codex 对照原件整理需要续接的内容。")
    add_history(model, folder)
    _link_notes(model, rows, definitions)
    return model


def summarize(model):
    return dict(project=model["project"], source=model["source"], warnings=model["warnings"],
                counts={key: len(model[key]) for key in ("needs", "tasks", "memory", "changes")})
