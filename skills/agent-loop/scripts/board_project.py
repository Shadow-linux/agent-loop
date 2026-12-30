"""Project notes -> disposable display data. Nothing here selects or runs work."""
from __future__ import annotations

from datetime import date, datetime, timezone
import os
from pathlib import Path
import posixpath
import re
import stat
from urllib.parse import unquote

from board_inventory import record_id
from board_text import (
    ACTION_TIME, HEADING, LOOSE_CLOCK, heading_pattern, next_detail, note_content, note_line, note_lines,
    protect_folded_headings, public_link_text, reading_body, reading_hint, reading_line,
    standalone_line, visible_markdown,
)
from checker_support import direct_exists, discover_memory_root_authority
from legacy import add_history
from markdown_links import markdown_targets, split_definitions


_TITLE = heading_pattern("#")
_TASK = heading_pattern("##")
_CREATED = re.compile(r"^(?:创建|Created)\s*[:：]\s*", re.I)
_ACTION = re.compile(r"^(更新|进展|已核验|已交付|Updated|Progress|Verified|Delivered)\s*[:：]\s*", re.I)
_ACTION_FIELDS = {"进展": "progressAt", "progress": "progressAt",
                  "已交付": "deliveredAt", "delivered": "deliveredAt",
                  "已核验": "verifiedAt", "verified": "verifiedAt"}
_EMPTY_RESULT = re.compile(
    r"(?:已核验|已交付|Verified|Delivered)\s*[:：]\s*"
    r"(?:" + LOOSE_CLOCK + r")?[\W_]*", re.I)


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
    combined = "\n".join(filter(None, (value, previous)))
    return combined if len(combined) <= 1400 else combined[:1399] + "…"


def _condition(lines, requirements, links):
    """A hidden line may introduce a secret or qualify the entire condition."""
    content = [note_content(lines[0]), *lines[1:]]
    mark = re.match(r"^\[([ xX])\]\s+", content[0])
    if mark:
        content[0] = content[0][mark.end():]
    detail = [note_line(line, limit=None) for line in content]
    if links:
        # A private continuation must not create a graph edge or a missing-link hint.
        yield "\n".join(lines) if all(detail) else "", False
    elif not all(detail):
        requirements.append(dict(text="请查看原始笔记中的要求。", met=None))
    else:
        requirements.append(dict(text=" ".join(detail), met=mark[1] != " " if mark else None))


def _conditions(text, requirements, *, links=False):
    """Extract only the goal's current requirements, leaving other notes intact."""
    active = False
    item = []
    for raw, embedded in note_lines(text, links=links):
        content = note_content(raw)
        # Indented metadata belongs to the condition, including its privacy scope.
        if (item and raw.startswith(("  ", "\t", " \t")) and content == raw.strip() and content
                and ((not embedded and next_detail(raw)) or
                     re.match(r"(?:创建|更新|Created|Updated)\s*[:：]", content, re.I))):
            item.append(raw)
            continue
        if item:
            yield from _condition(item, requirements, links)
            item = []
        if requirements is not None and (heading := HEADING.match(raw)) and len(heading[1]) <= 3:
            active = len(heading[1]) == 3 and _heading_text(heading[2]).casefold() in {"本期要求", "requirements"}
        if active and not embedded:
            if content != raw.strip() and content:
                item = [raw]
                continue
            if re.match(r"\s*(?:下一步|进展|已交付|已核验|Next|Progress|Delivered|Verified)\s*[:：]", raw, re.I):
                active = False
        yield raw, embedded
    if item:
        yield from _condition(item, requirements, links)


def _work_lines(text, history, requirements):
    """Keep checklists in source order within the newest-first view."""
    steps = None
    unchecked = []
    in_item = False
    in_history = False
    later = False
    saw_item = False
    for raw, embedded in _conditions(text, requirements):
        if (boundary := _history_boundary(raw, 3)) is not None:
            if steps is not None:
                yield from reversed(steps)
                steps = None
            in_history = boundary
            heading = HEADING.match(raw)
            title = _heading_text(heading[2]).casefold()
            later = title in {"后续工作", "future work"}
            if requirements is not None and len(heading[1]) == 3 and title in {"本期要求", "requirements"}:
                continue
        if in_history:
            # Historical checklists must remain verbatim, without current hint expansion.
            history.append("" if boundary else raw)
            continue
        if later:
            # Explicitly deferred items stay readable, never as current progress.
            yield raw, True
            continue
        content = note_content(raw)
        # Route unchecked items through the same privacy filter as explicit next steps.
        if not embedded and steps is None and re.match(r"\[\s\]\s+\S", content):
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
            # A standalone timestamp between Next: and its list is not a step
            # and does not terminate the list. Unmarked verbs remain prose.
            if not embedded and (_creation(content) or _dated_update(content)):
                yield raw, False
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


def _utc_stamp(stamp):
    offset = "+00:00" if stamp[3] == "Z" else stamp[3]
    when = datetime.fromisoformat(stamp[1] + "T" + stamp[2] + offset)
    return when.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _creation(content):
    """A standalone creation time has no action, result or other trailing text."""
    label = _CREATED.match(content)
    if label and (stamp := ACTION_TIME.fullmatch(content + " ", label.end())):
        try:
            return _utc_stamp(stamp)
        except (ValueError, OverflowError):
            return None


def _dated_update(content):
    label = re.match(r"(?:更新|Updated)\s*[:：]\s*", content, re.I)
    if label and (stamp := ACTION_TIME.match(content, label.end())):
        try:
            return _utc_stamp(stamp)
        except (ValueError, OverflowError):
            return None


def _record_event(content, line, hints):
    """Keep the record's own times separate from its children's activity."""
    action = _ACTION.match(content)
    if not action or not (stamp := ACTION_TIME.match(content, action.end())):
        return
    try:
        instant = _utc_stamp(stamp)
    except (ValueError, OverflowError):
        return
    key = _ACTION_FIELDS.get(action[1].casefold())
    # Hidden actions affect ordering only. Never export their time or text.
    if detail := line[stamp.end():].strip():
        hints["records"].append((instant, action[1] + " · " + detail))
        dates = hints["dates"]
        dates["updatedAt"] = max(instant, dates.get("updatedAt", ""))
        if key:
            dates[key] = max(instant, dates.get(key, ""))
    # A scope clarification can update the note without changing its status.
    return instant if key else None


def _fields(text, document=None, *, task=False):
    """Display conventions only. Arbitrary prose remains valid."""
    body, prose, history = [], [], []
    hints = {"next": "", "proof": "", "delivery": "", "records": [], "requirements": [], "dates": {}}
    state = "待推进"
    unverified = "有进展"
    latest = {}

    def current(key, instant):
        # Ties and undated legacy notes retain their original document order.
        if instant and instant < latest.get(key, ""):
            return False
        if instant:
            latest[key] = instant
        return True

    def record_state(value, instant):
        nonlocal state, unverified
        if value != "已核验" and current("work", instant):
            unverified = value
        if current("state", instant):
            state = value

    # Inspect a section as a whole. An undated result may precede or follow a
    # newer action, and must not resurface through the private-check fallback.
    rows = []
    timed_work = timed_hidden_check = False
    for raw, embedded in _work_lines(text, history, None if task else hints["requirements"]):
        content = "" if embedded else note_content(raw)
        line = note_line(raw) if content else ""
        if line and (created := _creation(content)):
            hints["dates"].setdefault("createdAt", created)
            continue
        # A date, local clock or placeholder alone cannot establish a result.
        if line and _EMPTY_RESULT.fullmatch(line):
            continue
        when = _record_event(content, line, hints)
        if when:
            if task and not line and re.match(r"(?:已核验|Verified)\s*[:：]", content, re.I):
                # A hidden check can retire old proof but cannot undo a
                # separate delivery when no other action has a known time.
                timed_hidden_check = True
            else:
                timed_work = True
        rows.append((raw, content, line, when))

    for raw, content, line, when in rows:
        if not content:
            prose.append(raw)
            continue
        # A real progress marker still reopens work if its detail is private.
        if re.match(r"(?:进展|Progress)\s*[:：]\s*\S", content, re.I):
            record_state("有进展", when)
        if not line:
            # Keep hidden checks in ordering, never in exported evidence or events.
            if task and re.match(r"(?:已核验|Verified)\s*[:：]\s*\S", content, re.I):
                if current("visibility", when):
                    hints["proofHidden"] = True
                continue
            # A redacted handoff cannot carry an earlier verification forward.
            if ((when or state in ("已核验", "已交付"))
                    and re.match(r"(?:已交付|Delivered)\s*[:：]\s*\S", content, re.I)):
                record_state("有进展", when)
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
            field = "delivery"
        elif task and re.match(r"(?:已核验|Verified)\s*[:：]", content, re.I) and (
                m := re.fullmatch(r"(?:已核验|Verified)\s*[:：]\s*(.+)", line, re.I)):
            field = "proof"
        else:
            body.append(line)
            prose.append(raw)
            continue
        if field != "next":
            if not when and (timed_work or (field == "proof" and timed_hidden_check)):
                history.append(raw)
                continue
            record_state("已交付" if field == "delivery" else "已核验", when)
        first = current(field, when)
        if field == "proof" and current("visibility", when):
            hints.pop("proofHidden", None)
        previous = hints[field]
        hints[field] = _with_previous(m[1], previous) if first else _with_previous(previous, m[1])
        if document is not None:
            # Goal documents have always put the handoff in the proof slot.
            key = "proof" if field == "delivery" and not task else field
            rendered = reading_hint(content if field == "next" else raw, m[1])
            previous = document.get(key)
            document[key] = _with_previous(rendered, previous) if first else _with_previous(previous, rendered)
    if hints.get("proofHidden"):
        # A visible, separate delivery remains one. An older check cannot verify the current work.
        state = unverified
        hints["proof"] = ""
        hints["dates"].pop("verifiedAt", None)
        if document is not None and (prior := document.pop("proof", "")):
            history[:0] = ["较早的核验记录", "", *prior.splitlines(), ""]
    reading_body(prose, document)
    if history and document is not None:
        reading_body(history, document, field="history")
    pending = [r["text"] for r in hints["requirements"] if not r["met"]]
    if pending:
        hints["next"] = _with_previous(hints["next"], "\n".join(pending))
    if hints["next"] and state != "待推进":
        state = "有进展"
    return " ".join(body)[:1400], hints, state


def _add_events(model, row, fields):
    row.update(fields["dates"])
    row["date"] = max(fields["dates"].values(), default="")
    for time, line in fields["records"]:
        model["events"].append(dict(id=row["id"], date=time, label=row["title"], line=line, evidence=""))


def _goal(model, base, text):
    parts = _TASK.split(protect_folded_headings(text))
    key, ref, rid = base["path"], base["ref"], base["id"]
    body, hints, state = _fields(parts[0], base.get("document"))
    row = dict(**base, title=base["name"], work=ref, goal=body, source=key, fileDate=base["date"],
               requirements=hints["requirements"],
               handoff=dict(summary=hints["delivery"]), features=[], next=hints["next"], state=state)
    _add_events(model, row, hints)
    model["needs"].append(row)
    source = parts[0]
    if hints["requirements"] and "[" in source:
        source = "\n".join(raw for raw, _ in _conditions(source, [], links=True))
    yield row, source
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
                    work=ref, note=True, path=key, req=rid,
                    title=note_line(_heading_text(heading)) or f"任务 {number}", goal=progress, next=fields["next"],
                    state=label, proof=proof, verification=proof, feature="", featureId="")
        if fields.get("proofHidden"):
            task["proofHidden"] = True
        if fields["delivery"]:
            task["handoff"] = dict(summary=fields["delivery"])
        if document is not None:
            task["document"] = document
        _add_events(model, task, fields)
        row["date"] = max(row["date"], task["date"])
        model["tasks"].append(task)
        yield task, "## " + heading + "\n" + section if "[" in heading else section


def _memory_summary(text, document=None, query=None, *, dates):
    """Display dated lines from an optional history section without guessing a lifecycle."""
    body, history, prose = [], [], []
    matches = set()
    in_history = False
    pending_heading = None
    for raw, embedded in note_lines(protect_folded_headings(text), memory=True):
        if (boundary := _history_boundary(raw, 2)) is not None:
            in_history = boundary
            pending_heading = raw if in_history and document is not None else None
            if in_history:
                continue
        content = note_content(raw)
        if not in_history and not embedded and (created := _creation(content)):
            dates.setdefault("createdAt", created)
            continue
        if in_history and not embedded and (item := ACTION_TIME.match(content) or
                re.match(r"(\d{4}-\d{2}-\d{2})(?!\s+\d{1,2}:\d\d)[\s:：]+", content)):
            # Strip the date before checking for commands at the start of the event.
            event = note_line(content[item.end():], limit=None)
            if not event or not re.search(r"[^\W_]", event):
                continue
            try:
                when = _utc_stamp(item) if item.re is ACTION_TIME else date.fromisoformat(item[1]).isoformat()
            except (ValueError, OverflowError):
                pass  # Keep ordinary prose, but never place an invalid date on the timeline.
            else:
                history.append([when, event[:480]])
                if query and query in (item[0] + event).casefold():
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
    if history:
        dates["updatedAt"] = history[-1][0]
    return " ".join(body)[:1800], history, sorted(matches)


def _linked_project(key, root):
    """Recognise a possible project entry, without looking up any destination."""
    if not key.startswith("../") or not key.endswith(".md"):
        return None
    # Key is relative to the notebook. Compare lexically, including paths
    # that leave the project and come back to it by name. Never resolve links.
    path = Path(os.path.normpath(root / key[3:]))
    if path.parent.name in ("goals", "memory") and path.parent.parent.name in (".agent-loop", "agent-loop"):
        return path.parent.parent.parent
    if path.name in ("AGENTS.md", "AGENTS.override.md"):
        return path.parent
    return None


def managed_links(text, path, root, links):
    """Read explicit current index entries. No traversal or permission inference."""
    if not path.startswith("memory/") or "- 管理子项目 [" not in text:
        return
    # A record belongs in the introduction or an explicit management section.
    # Other headings can contain proposed, historical or illustrative records.
    index_allowed = current = True
    for raw, embedded in note_lines(protect_folded_headings(text), links=True, memory=True):
        if heading := HEADING.match(raw):
            title = _heading_text(heading[2]).casefold()
            if heading[1] == "#":
                index_allowed = current = title not in {
                    "示例", "候选", "候选项目", "建议", "历史记录", "变更记录", "examples", "candidates", "history"
                }
            else:
                # A management heading in an example is still part of that example.
                current = index_allowed and heading[1] == "##" and title in {
                    "管理子项目", "子项目管理", "managed projects"
                }
            continue
        if not current or embedded:
            continue
        match = re.fullmatch(r"- 管理子项目 \[([^\[\]<>]+)\]\((\.\./\.\./[^\s()<>?#]+)\)[ \t]*", raw)
        if not match or match[2] not in links or not note_line(raw):
            continue
        name = note_line(match[1])
        target = unquote(match[2].removeprefix("../../"))
        if not name or "/" in name or re.search(r"[:\\\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]", target + name) or any(
            segment in ("", ".", "..") for segment in target.split("/")
        ):
            continue
        child = _linked_project("../" + target, root)
        if child and child != root and child.is_relative_to(root):
            yield child, root / target, dict(name=name, source=path)


def _link_notes(model, rows, definitions, root):
    targets = {row["path"]: row for row, _ in rows if "req" not in row}
    project_sources = set()
    managed = {}
    # Each recognized decision has its own file. A project history file can
    # contain many records, so a path alone cannot select one of those.
    targets.update((item["path"], item) for item in model["memory"] if item["path"].startswith("decisions/"))
    for row, text in rows:
        path = row["path"]
        seen = set()
        links = {link.strip("<>") for link in markdown_targets(public_link_text(text), definitions[path])}
        for child, _, entry in managed_links(text, path, root, links):
            managed.setdefault(child, entry)
        for link in sorted(links):
            raw = unquote(link.partition("#")[0].partition("?")[0])
            if not raw or raw.startswith("/") or ":" in raw or "\\" in raw:
                continue
            key = posixpath.normpath(posixpath.join(posixpath.dirname(path), raw))
            if key in seen:
                continue
            seen.add(key)
            target = targets.get(key)
            if not target:
                if (owner := _linked_project(key, root)) and owner != root:
                    project_sources.add(path)
                if key.startswith(("goals/", "memory/")) and key.endswith(".md") and note_line(key):
                    model["changes"].append(dict(
                        id=row["id"], path=path, title=row["name"] if "name" in row else row["title"],
                        kind="笔记链接", issue=f"未找到 {key}。", suggestion="核对来源或更新链接。"))
                continue
            if target is row:
                continue
            if "origin" not in row and key != path:
                kind = "linkedMemory" if "origin" in target else "linkedGoals"
                row.setdefault(kind, []).append(key)
            if "req" in row and "uses" in target:
                if row["id"] not in target["uses"]:
                    target["uses"].append(row["id"])
            elif "origin" in row:
                if target["id"] not in row["origin"]:
                    row["origin"].append(target["id"])
            else:
                model["relations"].append({"from": row["id"], "to": target["id"], "tag": "引用",
                                           "back": "被引用", "reason": path, "style": ""})
    if project_sources:
        model["projectLinkSources"] = sorted(project_sources)
    if managed:
        model["managedProjects"] = list(managed.values())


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
            text, definitions[path] = split_definitions(text, public_link_text)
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
                desc, history, matches = _memory_summary(text, base.get("document"), memory_query, dates=base)
                note = dict(**base, desc=desc, state="项目笔记", kind="项目记忆", why="",
                            history=history, origin=[], uses=[])
                if memory_query:
                    note["matched_in"] = matches
                model["memory"].append(note)
                rows.append((note, text))
    if (folder / "work").is_dir() or (folder / "knowledge").is_dir():
        model["warnings"].append("发现早期试用记录。请让 Agent 对照原件整理需要续接的内容。")
    add_history(model, folder)
    _link_notes(model, rows, definitions, root.absolute())
    return model


def summarize(model):
    return dict(project=model["project"], source=model["source"], warnings=model["warnings"],
                counts={key: len(model[key]) for key in ("needs", "tasks", "memory", "changes")})
