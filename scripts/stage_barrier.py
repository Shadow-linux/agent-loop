"""Read-only formatting for legacy checklists shown as historical reference."""
from __future__ import annotations

import re


TASK_ROW = re.compile(r"^ {0,3}[-*+] \[([ xX])\][ \t]+(T[0-9]+)\b[ \t]*"
                      r"(?:\[(US[^\]]+)\][ \t]*)?[:：]?[ \t]*(.*)$")


def checklist_rows(text: str):
    """Read live checklist rows with only their own indented metadata."""
    rows = []
    fields = None
    history = False
    for line in text.splitlines():
        if re.match(r"^ {0,3}#{1,2}[ \t]", line):
            history = bool(re.match(r"^ {0,3}#{1,2} (?:Task )?History\b", line, re.I))
            fields = None
        elif not history and (match := TASK_ROW.match(line)):
            fields = []
            rows.append((*match.groups(), fields))
        elif fields is not None and line.startswith((" ", "\t")):
            fields.append(line)
        elif line.strip():
            fields = None
    return rows


def drift_resolved(value: str) -> bool:
    """Free-form findings need owner review before the compact record can say done."""
    return value.strip().casefold() in {"none", "no drift", "resolved", "无偏差", "已解决"}


_GATE_NAMES = {k.casefold(): k for k in ("Detail", "Task ID", "Status", "Mode", "Human Gate", "Blocked By",
                                         "Depends on", "Covers Stories", "Acceptance", "Scope Removal")}


def task_fields(fields: dict) -> dict:
    """Keep alternate capitalization from hiding a gate in older records."""
    return {_GATE_NAMES.get(k.casefold(), k): v for k, v in fields.items()}


def detail_issue(key: str, row: dict, detail: dict) -> str:
    """An optional detail cannot silently lift a stop or grant new authority."""
    if detail.get("Task ID") != key:
        return "任务详情缺失或编号不符"
    if "Mode" in detail and "Mode" in row and detail["Mode"] != row["Mode"]:
        return "任务与详情中的执行方式不同"
    # A frozen completion can outlive revalidation, repair and a stop on the
    # live row. It never starts a new task or lifts a blocked/skipped detail.
    old, live = detail.get("Status"), row.get("Status")
    if (old is not None and live is not None and old != live
            and old not in {"todo", "in-progress", "review"}
            and not (old == "done" and live in {"review", "in-progress", "blocked"})):
        return "请核对任务详情中的状态"
    if row.get("Mode") == "Agent-ready" and detail.get("Human Gate", "") not in {"", "none", "not-applicable"}:
        return "请核对任务详情中的 Human Gate"
    if row.get("Status") not in (None, "blocked") and detail.get("Blocked By", "") not in {"", "none"}:
        return "请核对任务详情中的阻塞条件"
    return ""


def scope_removed(task: dict, tasks: list[dict]) -> bool:
    """A skipped row needs the original ID's approved removal and no live obligations."""
    return bool(task["status"] == "skipped" and task.get("removal") and not task["outcomes"]
                and all(task["id"] not in other["depends_on"] for other in tasks))


def barrier_start(line: str) -> bool:
    """A stage barrier can be a label or a Markdown subsection."""
    return bool(re.fullmatch(r"(?:#{2,6}[ \t]+Barrier[ \t]*:?|Barrier:)", line.strip(), re.I))


def stage_barrier(line: str) -> str | None:
    """Interpret the top-level Stage fields, never an indented Task verification method."""
    if re.match(r"^ {1,3}[-*+][ \t]+Human confirmation[ \t]*:", line, re.I):
        line = line.lstrip()
    match = re.match(r"^(?:[-*+][ \t]+)?(Human confirmation|Verification)[ \t]*:[ \t]*(.*)$", line, re.I)
    if not match:
        return None
    value = match[2].strip().strip('`').strip()
    if value.casefold() in {"", "none", "not-applicable", "n/a"}:
        return ""
    label = "确认" if match[1].casefold() == "human confirmation" else "验证"
    return f"请核对 tasks.md 阶段{label}记录 · {value}"
