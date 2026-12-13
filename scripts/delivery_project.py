"""Read one active Feature. Facts and change detection never confer execution authority."""
from __future__ import annotations

import re
from datetime import datetime
from importlib import import_module
from pathlib import Path

from checker_support import (
    CheckFailure, canonical_json_bytes, discover_memory_root_authority,
    sha256_bytes, strip_code_span,
)
from feature_archive_support import FEATURE_ID_RE, ArchiveContractError, _references_feature, resolve_feature_location
from lightweight_change_support import _mask_fenced_code
from stage_barrier import barrier_start, detail_issue, drift_resolved, scope_removed, stage_barrier, task_fields


# Reuse the existing classifier directly. CHANGED also has a successful CLI exit code.
classify_context = import_module("check-feature-context").classify
TASK = r"T[0-9]+"
STORY = r"US[0-9]+"
OUTCOME = r"AC[0-9]+"
HEADING = r"(?m)^ {0,3}#{1,6}[ \t]+"
TASK_ROW = re.compile(rf"- \[([ xX])\] ({TASK}) \[([^\]]+)\] (.+)")


class _Unclear(ValueError):
    """A source locator or record needs clarification by its owner."""


def _require(condition, message: str) -> None:
    if not condition:
        raise _Unclear(message)


def _read(base: Path, name: str, trace: dict) -> str:
    path = base
    for part in name.split("/"):
        _require(part not in {"", ".", ".."} and not re.search(r"[:\\\x00]", part),
                 "请在 Gate 2 Package Files 使用 Feature 内的相对路径。")
        path /= part
        _require(not path.is_symlink(), f"请核对 {name} 的符号链接。")
    _require(path.is_file(), f"请核对缺失的 {name}。")
    raw = path.read_bytes()
    trace[f"{base.name}/{name}"] = sha256_bytes(raw)
    text = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    _require(text.strip(), f"请补齐 {name} 内容。")
    return text


def visible_markdown(text: str) -> str:
    """Hide fenced examples and HTML comments before reading live fields or evidence."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"<!--.*?(?:-->|\Z)", "", _mask_fenced_code(text), flags=re.S)


def feature_paused(current: str, feature: str) -> bool:
    blocks = re.finditer(r"(?im)^[ \t]*(?:[-*+] )?Paused Features:[^\n]*"
                         r"(?:\n(?:[ \t]*\n)*[ \t]*[-*+][ \t]+(?![A-Za-z -]+:)[^\n]*)*", current)
    return any(_references_feature(row[0], feature) for row in blocks)


def project_access(project: str) -> list[str]:
    """Return live Feature pointers only after checking shared project-wide stops."""
    parts = re.split(r"(?m)^ {0,3}##[ \t]+([^\n]+)$", project)

    def section(title):
        blocks = [parts[i + 1] for i in range(1, len(parts), 2)
                  if parts[i].strip().casefold() == title.casefold()]
        _require(len(blocks) <= 1, "项目当前状态区块重复，请先核对归属。")
        return blocks[0] if blocks else ""

    def values(body, name):
        return [v.strip().strip("`").strip().casefold() for v in re.findall(
            rf"(?im)^[ \t]*(?:[-*+] )?{name}:[ \t]*(.*)$", body)]

    status = values(parts[0], "Status")
    _require("remote-entry" not in status, "这是远程入口。先核对远程项目的实际工作区和可用权限，本地记录不代表远端进度。")
    _require(not status or status == ["active"], "请核对远程入口、项目状态和授权。")
    modes = values(section("Remote Entry"), "Mode")
    _require(not modes or modes == ["none"], "请先核对实际工作区和远程权限。")
    current = section("Current Work") or parts[0]
    merge = values(current, "Current Memory Merge Status")
    blocker = values(current, "Current Memory Merge Blocker")
    # Restoring an audit only rolls back its writes. It cannot resolve the original conflict.
    _require((not merge or len(merge) == 1 and merge[0] in {"none", "已完成", "已解决"})
             and (not blocker or blocker == ["none"]), "请先核对未完成的项目记忆归并。")
    return values(current, "Active Feature")


def _section(text: str, name: str, *, children=False) -> str:
    blocks = re.split(rf"(?m)^ {{0,3}}##[ \t]+{re.escape(name)}[ \t]*$", text)
    _require(len(blocks) == 2, f"请保留唯一的 ## {name}。")
    end = r"(?m)^ {0,3}#{1,2}[ \t]+" if children else HEADING
    body = re.split(end, blocks[1], maxsplit=1)[0].strip("\n")
    _require(body.strip(), f"请补齐 ## {name}。")
    return body


def _fields(text: str) -> dict[str, str]:
    fields = {}
    seen = set()
    pattern = r"(?m)^( {0,3})(?:[-*+] )?([A-Za-z][A-Za-z0-9 -]*?):[ \t]*(.*)$"
    for indent, key, value in re.findall(pattern, text):
        key = " ".join(key.split())
        _require(key.casefold() not in seen, f"请消除重复的 {key} 字段。")
        seen.add(key.casefold())
        if indent:
            continue
        fields[key] = strip_code_span(value) if value.count("`") == 2 else value.strip()
    return fields


def _preamble(text: str) -> str:
    top = re.sub(r"\A(?:[ \t]*\n)*# [^\n]*\n", "", text)
    return re.split(HEADING, top, maxsplit=1)[0]


def _header(text: str) -> dict[str, str]:
    return _fields(_preamble(text))


def _ids(value: str, pattern: str, field: str, *, optional=False) -> list[str]:
    if optional and value in {"", "none"}:
        return []
    ids = [strip_code_span(s) for s in value.split(",")]
    _require(len(ids) == len(set(ids)) and all(re.fullmatch(pattern, i) for i in ids),
             f"请将 {field} 写成逗号分隔的唯一编号。")
    return ids


def _handoff_binding(project, work, trace, memory):
    """Allow progress notes, never a change of the inputs just verified."""
    inputs = {k: v for k, v in trace.items() if k != f"{memory.name}/project.md"}
    outside = re.sub(r"(?ms)^ {0,3}##[ \t]+Current Work[ \t]*$.*?(?=^ {0,3}#{1,2}[ \t]+|\Z)", "", project)
    outside = re.sub(r"(?m)^Updated:[^\n]*\n?", "", outside, count=1).strip()
    action = " ".join(work.get("Next Suggested Action", "").casefold().split())
    if action in {"", "none", "pending", "unknown", "n/a", "-", "tbd", "todo", "待定", "待填写"} or action.startswith("<"):
        action = ""
    return dict(handoff_inputs=sha256_bytes(canonical_json_bytes([outside, inputs])),
                next_action=sha256_bytes(action.encode()) if action else "")


def _active_feature(root: Path, trace: dict, *, preview=False, for_retirement=False) -> tuple[Path, dict, dict]:
    memory = discover_memory_root_authority(root).logical
    project = visible_markdown(_read(memory, "project.md", trace))
    if not preview:
        project_access(project)
    if not preview and _header(project).get("Memory Mode") == "enterprise":
        # Track indexed delivery inputs only. Do not crawl operational or
        # environment files, and never include their raw contents in a response.
        index = _section(project, "Project Memory Index", children=True)
        names = r"(?:architecture|boundaries|capabilities|domain-language|product-context|testing)"
        for prefix, name in set(re.findall(
                rf"(?<![\w./-])((?:\.?agent-loop/)?)(project/{names}\.md)(?![\w./-])", index)):
            _require(not prefix or prefix == memory.name + "/", "请核对项目记忆索引所指的实际根目录。")
            _read(memory, name, trace)
    current = _section(project, "Current Work")
    work = _fields(current)
    pointer = work.get("Active Feature", "").removesuffix("/")
    feature = pointer.split("/")[-1]
    relative = f"features/{feature}"
    _require(pointer in {relative, f"{memory.name}/{relative}"} and FEATURE_ID_RE.fullmatch(feature),
             "请在 Current Work 指向唯一、未归档的 Active Feature 目录。")
    if not preview:
        modes = ("Feature Auto-Loop", "Strict Mode") if for_retirement else ("Feature Auto-Loop",)
        _require(_header(project).get("Status", "active") == "active" and
                 work.get("Gate Mode") in modes, "请核对当前项目状态和 Gate Mode。")
        scope = work.get("Gate Mode Scope", "").removesuffix("/")
        _require(scope in {"", feature, relative, f"{memory.name}/{relative}"} and
                 not feature_paused(current, feature), "请核对 Gate Mode Scope 和暂停记录。")
    features = memory / "features"
    _require(not any(p.is_symlink() for p in (features, features / "archive.md", features / feature)),
             "请核对 Feature 目录或归档索引的符号链接。")
    location = resolve_feature_location(memory, feature)
    _require(location.layout == "flat", "请先核对归档 Feature 的恢复状态。")
    return memory / location.relative_path, work, _handoff_binding(project, work, trace, memory)


def _timestamp(value: str) -> datetime:
    try:
        moment = datetime.fromisoformat(re.sub(r"Z$", "+00:00", value))
    except ValueError as error:
        raise _Unclear("请核对 Gate 2 和 Later Start 的带时区决策时间。") from error
    _require(moment.tzinfo, "请核对决策时间的时区。")
    return moment


def _gate(notes: dict, *, for_retirement=False) -> None:
    _require(notes.get("Status") == "active" and notes.get("Gate 1 Decision") == "accepted"
             and notes.get("Implementation Readiness") == "accepted",
             "请核对 notes.md 顶层 Feature 状态、Gate 1 和实施就绪记录。")
    reviewed = _timestamp(notes.get("Gate 2 Reviewed At", ""))
    pair = notes.get("Gate 2 Decision"), notes.get("Feature Auto-Loop")
    later = ("Later Start Decision", "Later Start Authorized At", "Later Start Evidence")
    if pair == ("approve-and-start", "enabled"):
        _require(not any(k in notes for k in later) or all(notes.get(k) == "none" for k in later),
                 "请核对 Gate 2 与 Later Start 记录是否矛盾。")
        return
    _require(pair == ("package-only", "disabled"), "请核对 Gate 2 决策与 Feature Auto-Loop 记录。")
    if for_retirement and all(notes.get(k, "none") == "none" for k in later):
        return  # A disabled package can identify an old ticket, never authorize execution.
    evidence = notes.get("Later Start Evidence", "")
    _require(notes.get("Later Start Decision") == "approved" and
             evidence.casefold() not in {"", "none", "pending", "unknown", "n/a", "-"}
             and not evidence.startswith("<") and _timestamp(notes.get("Later Start Authorized At", "")) >= reviewed,
             "仅接受实施包，请核对后续启动决定、时间和人类指令证据。")


def _outcomes(spec: str, accepted: list[str]) -> list[dict]:
    if re.search(r"(?m)^## Stories[ \t]*$", spec):
        stories = _section(spec, "Stories", children=True)
        declared = re.findall(rf"(?m)^### ({STORY}):[ \t]*\S", stories)
        _require(set(accepted) <= set(declared) and len(set(declared)) == len(declared),
                 "请核对 ## Stories 的唯一故事标题和 Gate 2 已接受故事。")
    outcomes = {}
    for line in _section(spec, "Acceptance Criteria", children=True).splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(rf"- \[({OUTCOME})\] \[({STORY})\] (.+)", line.rstrip())
        _require(match, "请将每项 Acceptance Criteria 标为 - [AC1] [US1] 验收文字。")
        key, story, title = match.groups()
        _require(key not in outcomes and story in accepted, f"请核对 {key} 的唯一编号和已接受故事。")
        outcomes[key] = dict(id=key, title=title.strip(), story=story)
    return list(outcomes.values())


def _task_rows(text: str, *, preview=False) -> list[tuple]:
    rows = []
    stage = history = barrier_section = subsection = False
    fields = None
    for line in text.splitlines():
        if not preview and stage and barrier_start(line):
            fields = None
            barrier_section = subsection = True
        elif re.match(r"^ {0,3}#{1,2}[ \t]", line):
            stage = bool(re.match(r"^## Stage [0-9]+(?:[: \t]|$)", line))
            history = bool(re.match(r"^## (?:Task )?History\b", line))
            barrier_section = subsection = False
            fields = None
        elif re.match(r"^ {0,3}#{3,6}[ \t]", line):
            # A subsection ends the row but keeps its enclosing Stage or History.
            subsection = True
            fields = None
        elif not preview and stage and (barrier := stage_barrier(line.lstrip() if barrier_section else line)) is not None:
            _require(not barrier, f"{barrier}。由主管按原流程核实阶段条件，不能仅凭任务依赖跨阶段派发。")
        elif not history and re.match(r"^\s*[-*+]\s+\[(?:[ xX]\]|[^\]]*\]\s+T[0-9])", line):
            match = TASK_ROW.fullmatch(line.rstrip())
            _require(stage and not subsection and match, "请在 tasks.md 的 ## Stage 章节按 - [ ] T001 [US1] 标题 编写任务。")
            fields = []
            rows.append((*match.groups(), fields))
        elif stage and re.match(r"^\s+[-*+] ", line):
            _require(fields is not None and line.startswith("  - ") and not line.startswith("  - #"),
                     "请将任务字段紧跟所属任务，使用两个空格缩进。")
            fields.append(line[2:])
        elif line.strip():
            fields = None
    _require(rows, "请在 tasks.md 的 ## Stage 章节提供当前任务及字段。")
    return rows


def legacy_preview(root: Path) -> dict:
    """Untrusted display text only. Never feed this partial projection into planning."""
    try:
        feature, _, _ = _active_feature(root, {}, preview=True)
        spec = visible_markdown(_read(feature, "spec.md", {}))
        goal = _section(spec, "Problem / Goal", children=True).strip()
        criteria = _section(spec, "Acceptance Criteria", children=True).strip()
        lines = [s.strip() for s in criteria.splitlines() if s.strip()]
        if not all(s.startswith("- ") for s in lines):
            lines = [criteria]
        outcomes = [dict(id=f"#{i}", title=line.removeprefix("- "), state="unmapped",
                         tasks=[], evidence="") for i, line in enumerate(lines, 1)]
        tasks = []
        raw = visible_markdown(_read(feature, "tasks.md", {}))
        for _, key, _, title, fields in _task_rows(raw, preview=True):
            status = _fields("\n".join(fields)).get("Status", "unknown")
            tasks.append(dict(id=key, title=title, status=status, mode="未经授权",
                              proof_state="stale" if status == "done" else "unknown",
                              outcomes=[], depends_on=[]))
        return dict(preview=True, feature=feature.name, goal=goal, tasks=tasks, outcomes=outcomes)
    except (CheckFailure, ArchiveContractError, OSError, RuntimeError, ValueError):
        return {}


def approved_removal(log: str, pointer: str, key: str) -> bool:
    """Bind one explicit scope decision to a Task or an unmapped acceptance ID."""
    if not re.fullmatch(r"notes\.md#[a-z0-9][a-z0-9-]*", pointer):
        return False
    parts = re.split(rf"(?m)^### {re.escape(pointer.split('#')[1])}[ \t]*$", log)
    if len(parts) != 2:
        return False
    proof = re.split(HEADING, parts[1], maxsplit=1)[0]
    fields = _fields(proof)
    if fields.get("Scope Removal") != "human-approved" or not re.search(
            r"(?m)^- Scope Removal: human-approved[ \t]*$", proof):
        return False
    if re.fullmatch(OUTCOME, key):
        return fields.get("Removed Acceptance") == key
    return bool(re.fullmatch(TASK, key) and re.search(rf"\b{key}\b", proof))


def _tasks(text: str, data: dict, notes: dict, log: str, package: dict) -> list[dict]:
    tasks = {}
    derived_from = {}
    by_id = {item["id"]: item["story"] for item in data["outcomes"]}
    initial = set(_ids(notes.get("Gate 2 Agent-ready Tasks", ""), TASK, "Gate 2 Agent-ready Tasks"))
    accepted = set(data["accepted_stories"])
    for check, key, covered, title, lines in _task_rows(text):
        fields = task_fields(_fields("\n".join(lines)))
        status, mode = fields.get("Status"), fields.get("Mode")
        _require(key not in tasks, f"请消除重复的任务编号 {key}。")
        _require(status in {"todo", "in-progress", "review", "blocked", "done", "skipped"}
                 and (check == " " or status in {"done", "skipped"}), f"请核对 {key} 的勾选和 Status。")
        _require(mode in {"Agent-ready", "Human-gated"}, f"请明确 {key} 的 Mode。")
        detail = fields.get("Detail", "").removeprefix("./")
        if detail not in {"", "none", "not-applicable", "n/a"}:
            # Resolve against the already-confined package, never a new path.
            body = package.get(detail, "") if detail.startswith("tasks/") else ""
            header = _preamble(visible_markdown(body))
            info = task_fields(_fields("\n".join(line.lstrip() for line in header.splitlines())))
            issue = detail_issue(key, fields, info)
            _require(not issue, f"{key} · {issue}。")
        if mode == "Agent-ready":
            _require(fields.get("Human Gate", "") in {"", "none", "not-applicable"},
                     f"请确认 {key} 的 Human Gate 是否仍生效。")
        _require(status == "blocked" or fields.get("Blocked By", "") in {"", "none"},
                 f"请核对 {key} 的阻塞条件。")
        stories = _ids(fields.get("Covers Stories", ""), STORY, f"{key} Covers Stories")
        outcomes = _ids(fields.get("Acceptance", ""), OUTCOME, f"{key} Acceptance", optional=True)
        _require(set(_ids(covered, STORY, key)) == set(stories)
                 and all(by_id.get(ac) in stories for ac in outcomes),
                 f"请核对 {key} 的故事、验收编号和 Gate 2 已接受范围。")
        derived_from[key] = _ids(fields.get("Derived From", ""), TASK, f"{key} Derived From", optional=True)
        if notes.get("No-Plan Decision") == key:
            _require(fields.get("No-Plan Decision") == "accepted", f"请核对 {key} 的 No-Plan Decision。")
        evidence, review = fields.get("Evidence", ""), fields.get("Task Completion Review", "")
        drift = fields.get("Drift", "")
        current = fields.get("Task Completion Review Currentness") == "current"
        if status == "done":
            placeholders = {"", "none", "pending", "unknown", "n/a", "-", "stale", "failed"}
            current = (current and check != " " and
                       all(v.casefold() not in placeholders and not v.startswith("<") for v in (evidence, review))
                       and drift_resolved(drift))
        tasks[key] = dict(
            id=key, title=title.strip(), status=status, mode=mode, stories=stories, outcomes=outcomes,
            depends_on=_ids(fields.get("Depends on", ""), TASK, f"{key} Depends on", optional=True),
            evidence=evidence, review=review, drift=drift, current=current,
        )
        # Keep the compact shape for older tasks. Bind additional obligations
        # without exposing raw project data to the dispatcher or the UI.
        obligations = {k: v for k, v in fields.items() if k not in {
            "Acceptance", "Status", "Blocked By", "Prior Status", "Unblock Route", "Evidence", "Drift",
            "Task Completion Review", "Task Completion Review Currentness", "Mode", "Covers Stories", "Depends on"}}
        if obligations:
            tasks[key]["requirements"] = sha256_bytes(canonical_json_bytes(obligations))
        if status == "blocked":
            tasks[key].update(blocked_by=fields.get("Blocked By", ""), prior_status=fields.get("Prior Status", ""),
                              route=fields.get("Unblock Route", ""))
        if status == "skipped":
            pointer = fields.get("Scope Removal", "")
            if approved_removal(log, pointer, key):
                tasks[key]["removal"] = pointer
    # A reapproved scope can retire an entire story, including the original
    # task that a skipped row was derived from. Check all dependencies first.
    rows = list(tasks.values())
    for task in rows:
        if scope_removed(task, rows):
            continue
        key = task["id"]
        _require(set(task["stories"]) <= accepted, f"请核对 {key} 的故事、验收编号和 Gate 2 已接受范围。")
        _require(set(derived_from[key]) <= initial, f"请将 {key} 的 Derived From 指向初审任务。")
    return rows


def _package(feature: Path, notes: dict, trace: dict) -> dict[str, str]:
    names = [strip_code_span(s) for s in notes.get("Gate 2 Package Files", "").split(",")]
    required = {"spec.md", "tasks.md", "tests.md"}
    for name in ("plan.md", "context.md", "contracts.md"):
        if (feature / name).exists() or (feature / name).is_symlink():
            required.add(name)
    for name in ("tasks", "tests", "plans", "contracts"):
        folder = feature / name
        _require(not folder.is_symlink(), f"请核对 {name} 目录的符号链接。")
        for item in folder.rglob("*"):
            _require(not item.is_symlink(), f"请核对 {name} 详情中的符号链接。")
            if item.is_file():
                required.add(item.relative_to(feature).as_posix())
    _require(len(set(names)) == len(names) and required <= set(names),
             "请核对 Gate 2 Package Files 中的实施包清单。")
    return {name: _read(feature, name, trace) for name in names}


def _plan(package: dict, notes: dict, data: dict) -> list[str]:
    scope = data["active_plan"]
    tasks = {task["id"]: task for task in data["tasks"]}
    _require(scope in tasks or scope in data["accepted_stories"], "请核对 Active Plan Scope 的绑定。")
    evidence = notes.get("Gate 2 Plan Evidence", "")
    if evidence == f"no-plan:{scope}":
        _require(scope in tasks and notes.get("No-Plan Decision") == scope,
                 "请核对 No-Plan Decision 与当前任务。")
        return [scope]
    _require(evidence in package and re.fullmatch(r"(?:plan|plans/[^/]+)\.md", evidence)
             and notes.get("No-Plan Decision") == "none", "请核对 Gate 2 Plan Evidence 的当前计划。")
    preamble = _preamble(visible_markdown(package[evidence]))
    block = re.search(r"(?m)^Plan Scope:[ \t]*\n((?:- .+(?:\n|$))+)", preamble)
    _require(block and _fields(preamble).get("Status") == "active", "请核对当前计划状态和 Plan Scope。")
    plan = _fields(block[1])
    _require(plan.get("ID") == scope
             and plan.get("Type") == ("task" if scope in tasks else "story"),
             "请核对当前计划状态和 Plan Scope 的类型与编号。")
    included = _ids(plan.get("Included Tasks", ""), TASK, "Included Tasks")
    _require(set(included) <= tasks.keys() and
             (scope in included if scope in tasks else all(scope in tasks[t]["stories"] for t in included)),
             "请核对当前计划 Included Tasks 与任务、故事的绑定。")
    return included


def _boundary(package: dict, notes: dict, work: dict, *, exclude_validation=False) -> str:
    # Compare acceptance inputs between reads, never mutable Task/Plan progress or evidence logs.
    files = {k: v for k, v in package.items() if k not in {"tasks.md", "plan.md", "notes.md"}
             and not k.startswith("plans/")}
    records = {k: v for k, v in notes.items() if k.startswith(("Gate 1 ", "Gate 2 ", "Later Start ",
                                                               "Verification Profile", "Profile Floor"))
               and k not in {"Gate 2 Package Files", "Gate 2 Plan Evidence"}}
    mode = {k: v for k, v in work.items() if k.startswith("Gate Mode") or k == "Active Feature"}
    if exclude_validation:
        files = {k: v for k, v in files.items() if k != "tests.md" and not k.startswith("tests/")}
        records.pop("Verification Profile", None)
        records.pop("Profile Floor", None)
    return sha256_bytes(canonical_json_bytes([files, records, notes["Feature Auto-Loop"], mode]))


def _profile_binding(package, notes, work, tasks, log):
    """A stricter verification package may never silently replace the approved scope."""
    entries = []
    if re.search(r"(?m)^## Profile Escalation Log[ \t]*$", log):
        section = _section(log, "Profile Escalation Log")
        for line in section.splitlines():
            if not line.startswith("|"):
                continue
            values = [strip_code_span(x.strip()) for x in line.strip("|").split("|")]
            if len(values) == 5 and values[0] != "Trigger" and not re.fullmatch(r"[-: ]+", values[0]):
                entries.append(values)
    binding = dict(authority=_boundary(package, notes, work, exclude_validation=True),
                   tier=notes.get("Verification Profile", "full"), floor=notes.get("Profile Floor", ""),
                   design=sha256_bytes(canonical_json_bytes(
                       {name: body for name, body in package.items() if name == "tests.md" or name.startswith("tests/")})),
                   tasks={t["id"]: sha256_bytes(canonical_json_bytes(t)) for t in tasks},
                   entries=[sha256_bytes(canonical_json_bytes(values)) for values in entries])
    return binding, entries


def read_project(root: Path, *, for_retirement=False) -> dict:
    """Read the live project. Retirement tolerates revoked execution only to record non-acceptance."""
    result = dict(feature="", directory="", goal="", outcomes=[], tasks=[], issues=[],
                  project_digest="", notes_digest="", plan_digest="",
                  accepted_stories=[], active_plan="", plan_tasks=[], trace="", boundary="", context="BLOCKED",
                  non_notes_digest="", binding={}, escalations=[])
    trace = {}
    try:
        root = Path(root).resolve()
        feature, work, handoff = _active_feature(root, trace, for_retirement=for_retirement)
        result.update(feature=feature.name, directory=feature.relative_to(root).as_posix())
        result["project_digest"] = (trace[f"{feature.parent.parent.name}/project.md"] if len(trace) == 1
                                    else sha256_bytes(canonical_json_bytes(trace)))
        log = visible_markdown(_read(feature, "notes.md", trace))
        notes = _header(log)
        result["notes_digest"] = trace[f"{feature.name}/notes.md"]
        _gate(notes, for_retirement=for_retirement)
        result["accepted_stories"] = _ids(notes.get("Gate 2 Accepted Stories", ""),
                                          STORY, "Gate 2 Accepted Stories")
        result["active_plan"] = notes.get("Active Plan Scope", "")
        package = _package(feature, notes, trace)
        result["trace"] = sha256_bytes(canonical_json_bytes(trace))
        result["non_notes_digest"] = sha256_bytes(canonical_json_bytes(
            {name: digest for name, digest in trace.items() if name != f"{feature.name}/notes.md"}
        ))
        plans = {name: trace[f"{feature.name}/{name}"] for name in package
                 if name == "plan.md" or name.startswith("plans/")}
        result["plan_digest"] = sha256_bytes(canonical_json_bytes(
            [result["active_plan"], notes.get("Gate 2 Plan Evidence"), plans]
        ))
        spec = visible_markdown(package["spec.md"])
        tasks = visible_markdown(package["tasks.md"])
        tests = visible_markdown(package["tests.md"])
        sources = r"(?m)^##[ \t]+(?:Feature Authority|Product Requirement Source|Feature Context Snapshot|Product Slice)[ \t]*$"
        visible = re.findall(sources, spec)
        _require(visible == re.findall(sources, package["spec.md"]) and len(visible) == len(set(visible)),
                 "请清理 spec.md 中重复或位于示例内的来源章节。")
        _require(_header(spec).get("Status") in {"active", "accepted"} and
                 _header(tasks).get("Status") == _header(tests).get("Status") == "active",
                 "请核对 spec.md、tasks.md 和 tests.md 顶层状态。")
        result["context"] = classify_context(root, feature / "spec.md").status.upper()
        if result["context"] != "CURRENT":
            result["issues"].append(f"请核对 Feature Context（{result['context']}）和当前来源。")
        result["boundary"] = _boundary(package, notes, work)
        result["goal"] = _section(spec, "Problem / Goal", children=True).strip()
        result["outcomes"] = _outcomes(spec, result["accepted_stories"])
        result["tasks"] = _tasks(tasks, result, notes, log, package)
        result["plan_tasks"] = _plan(package, notes, result)
        result["binding"], result["escalations"] = _profile_binding(package, notes, work, result["tasks"], log)
        result["binding"].update(handoff)
    except _Unclear as error:
        result["issues"].append(str(error))
    except CheckFailure:
        result["issues"].append("请确认项目内只有一个有效的 .agent-loop 或 agent-loop 目录。")
    except ArchiveContractError:
        result["issues"].append("请核对 Active Feature 的目录编号、唯一位置和归档索引。")
    except (OSError, RuntimeError, ValueError):
        result["issues"].append("请核对项目路径、读取权限和文件的 UTF-8 编码。")
    return result
