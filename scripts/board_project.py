"""Project-wide, disposable view of Agent Loop records. Never an execution input."""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from checker_support import CheckFailure, discover_memory_root_authority, optional_section, strip_code_span
from delivery_console import ACTION, OUTCOME, RESULT, STATUS
from delivery_loop import Controller, DeliveryError
from delivery_project import project_access
from delivery_store import StoreError
from lightweight_change_support import LightweightChangeContractError, build_scan
from work_board import join_work
from work_store import Workspace
from legacy import attach_history, documents, projection

_GAP = {"failed", "missing", "unmapped", "stale", "blocked"}


def _delivery(controller: Controller | None, docs: dict, warnings: list) -> dict:
    try:
        active = project_access(docs.get("project.md", ""))
    except ValueError as exc:
        active = []
        warnings.insert(0, str(exc))
    if not controller:
        return {}
    # A project with no current Feature still has a browsable history.
    try:
        if not active or active == ["none"]:
            if controller.store.read() is None:
                return {}
            try:
                Workspace(controller.root)._check_owner()
            except (OSError, ValueError):
                pass  # Preserve the original ticket and its diagnostics below.
            else:
                return {}
        view = controller.inspect()
        if view.get("pending_warning"):
            warnings.insert(0, view["pending_warning"])
        return view
    except (StoreError, DeliveryError, OSError, ValueError, KeyError, TypeError):
        warnings.append("无法核实当前交付进度。请核对 Git 工作树和交付记录，勿重复派发。")
        return {}


def _project_delivery(view: dict, tasks: list, changes: list) -> tuple[dict, list]:
    """Map only this Feature's unambiguous IDs. Never serialize tickets or grants."""
    if not view:
        return {}, []
    matching = {}
    for task in tasks:
        if task["feature"] == view["feature"] and not task["archived"]:
            ref = task["ref"]
            matching[ref] = task if ref not in matching else None

    def identify(ref):
        return (matching.get(ref) or {}).get("id", "")

    confirmed = set()
    for info in view["tasks"]:
        task = matching.get(info["id"])
        if task:
            task["proofState"] = info["proof_state"]
            if info["proof_state"] == "stale":
                task["state"] = "待核对"
            elif (info["proof_state"] == "verified" and task["recordedState"] == "done"
                  and task["state"] == "待复核" and task["proof"] == info["evidence"]):
                # The live owner verified this exact pointer. Its notes may also
                # record a failing RED baseline that the history reader flags.
                task.update(state="已完成", next="")
                confirmed.add(task["id"])
            if info.get("outcomes"):
                task["acceptance"] = info["outcomes"]
    if confirmed:
        changes[:] = [c for c in changes if not (c["kind"] == "任务记录" and c["id"] in confirmed)]
    next_step = view["next"]
    focus = identify(next_step.get("task"))
    outcomes = []
    for outcome in view["outcomes"]:
        key = outcome["state"]
        ids = [identify(ref) for ref in outcome["tasks"] if identify(ref)]
        outcomes.append(dict(id=outcome["id"], title=outcome["title"], state=key,
                             label=OUTCOME[key][0], tasks=ids, evidence=outcome["evidence"]))
        if key in {"missing", "unmapped"}:
            changes.append(dict(kind="验收映射", title=outcome["id"] + " · " + outcome["title"],
                                issue=OUTCOME[key][0], suggestion="保留原始验收文字，核对故事与任务编号后再补齐映射。",
                                id=ids[0] if ids else ""))
    target = " · ".join(filter(None, (next_step.get("task"), next_step.get("outcome"))))
    description = (target + " · " if target else "") + next_step["reason"]
    foreign = view.get("checkpoint_feature")
    delivery = dict(status=view["status"], label=STATUS[view["status"]][0], feature=view["feature"],
                    goal=view["goal"], action=ACTION.get(next_step["action"], next_step["action"]),
                    focus={k: next_step.get(k) for k in ("action", "task", "outcome")},
                    next=view.get("pending_warning", description), task=focus, risks=view["risks"], outcomes=outcomes,
                    revision=0 if foreign else view["revision"],
                    updated=view["updated_at"] if view["revision"] and not foreign else "",
                    budget={} if foreign else view["budget"])
    events = []
    for event in reversed(view["events"]):
        label = ACTION.get(event["action"], "交付记录")
        result = RESULT.get(event["result"], ("",))[0]
        events.append(dict(date=event["at"],
                           id=identify(event.get("task")), label=f"{label} · {result}",
                           line=event["summary"], evidence=event.get("evidence", "")))
    return delivery, events


def _entry_diagnostics(docs, source, changes, warnings):
    work = optional_section(docs.get("project.md", ""), "Current Work") or ""
    pointer = re.search(r"(?m)^(?:- )?Active Feature:[ \t]*(.*)$", work)
    if not pointer:
        return
    declared = strip_code_span(pointer[1]).rstrip("/")
    root, _, feature = declared.partition("/")
    if root in {".agent-loop", "agent-loop"} and root != source:
        issue = f"project.md 的 Active Feature 指向 {declared}，实际目录为 {source}/。"
        if feature + "/spec.md" in docs:
            issue += f"存在同名记录 {source}/{feature}，需核对是否为同一功能。"
        warnings.append(issue)
        changes.append(dict(kind="当前工作", title="Active Feature", issue=issue, path="project.md", id="",
                            suggestion="核实原记录的归属与启动依据，再决定是否更新路径。"))


def _change_scan(root, authority, docs, warnings):
    if not authority:
        return {}
    folder = authority.resolved / "changes"
    if not (folder.exists() or folder.is_symlink()):
        return {}
    try:
        scan = build_scan(root, as_of=date.today()).to_payload()
    except LightweightChangeContractError:
        warnings.append("轻量变更目录无法安全核对。请检查目录与文件类型，暂不使用这些卡片。")
        for name in [name for name in docs if name.startswith("changes/")]:
            del docs[name]
        return {"validation_result": "BLOCKED", "result": "unknown"}
    # Retain good history when an unrelated card is malformed. Do not publish
    # arbitrary diagnostic values or use invalid lifecycle fields as proof.
    invalid = {row["path"].removeprefix(authority.logical.name + "/") for row in scan["record_findings"]}
    if invalid:
        warnings.append(f"轻量变更中有 {len(invalid)} 份记录需要核对。有效卡片和整理提醒已保留。")
    return {**{k: scan[k] for k in ("validation_result", "result", "counts", "trigger_reasons")},
            "invalid": sorted(invalid)}


def build_project(root: Path, controller: Controller | None, *, include_history=False) -> dict:
    root = root.resolve(strict=True)
    warnings = []
    try:
        authority = discover_memory_root_authority(root, allow_missing=True)
    except CheckFailure as exc:
        raise ValueError("请核对 .agent-loop 或 agent-loop 目录。两者不能共存，链接必须指向项目内部。") from exc
    hashes = {}
    docs = documents(authority.resolved, warnings, hashes) if authority else {}
    scan = _change_scan(root, authority, docs, warnings)
    changes_only = bool(scan) and all(key.startswith("changes/") for key in docs)
    if changes_only:
        warnings.insert(0, "当前仅有轻量变更卡片。先核对变更记录和项目现状，不能据此推定已有项目记忆。")
    content, facts = projection(docs)
    needs, tasks = content["needs"], content["tasks"]
    for item in tasks:
        if item["path"] in scan.get("invalid", ()):
            item.update(state="待核对", next="先核对轻量变更扫描结果和原始记录。")
    features = content["features"]
    changes = content["changes"] + facts["changes"]
    if scan.get("result") == "triggered":
        changes.append(dict(kind="轻量变更", title="待整理的项目经验", id="", path="changes/",
                            issue="待整理的记录已达到数量或时间阈值。", suggestion="核对变更卡片后提炼长期有效的规则。"))
    for path in scan.get("invalid", ()):
        changes.append(dict(kind="轻量变更", title=path, id="", path=path, issue="变更卡片结构或字段需要核对。",
                            suggestion="保留历史记录，按变更卡模板核对日期、状态和证据。"))
    local_records = authority and any((authority.resolved / name).exists() or (authority.resolved / name).is_symlink()
                                      for name in ("work", "knowledge"))
    if authority and not local_records and not changes_only and not docs.get("project.md", "").strip():
        changes.append(dict(kind="项目入口", title="project.md", issue="缺少可读取的项目摘要。",
                            suggestion="先核对现有任务、项目状态与下一步，再补齐摘要。", id=""))
    if authority:
        _entry_diagnostics(docs, authority.logical.name, changes, warnings)
    view = _delivery(controller, docs, warnings)
    delivery, events = _project_delivery(view, tasks, changes)
    paths = {row["id"]: row["path"] for row in needs + tasks + facts["memory"]}
    paths.update({key: source[2] for key, source in facts["sources"].items()})
    for change in changes:
        fallback = "project.md" if change["kind"] in {"当前工作", "项目入口"} else ""
        change.setdefault("path", paths.get(change.get("id"), fallback))
    model = dict(schema=1, project=root.name, source=authority.logical.name if authority else "",
                needs=needs, features=features, tasks=tasks, memory=facts["memory"], sources=facts["sources"],
                relations=facts["relations"], changes=changes, warnings=warnings,
                delivery=delivery, events=events, changeScan=scan)
    if authority:
        attach_history(model, authority.resolved, hashes, include_history)
    return join_work(model, root) if local_records else model


def summarize(model: dict, command: str) -> dict:
    current = model["delivery"]
    counts = {name: len(model[name]) for name in ("needs", "tasks", "memory", "changes")}
    status = current.get("status") or ("new" if not model["source"] else "overview")
    next_step = current.get("next") or ("先了解项目结构和目标，再选择合适的工作流。" if status == "new"
                                        else "查阅项目记忆与当前需求，核对是否已有可续接的功能。")
    # The owner already projects blocking conditions and pending tickets.
    # Keep unrelated inventory warnings separate from its current action.
    if model["warnings"] and not current.get("next"):
        next_step = model["warnings"][0]
    result = dict(command=command, project=model["project"], status=status, counts=counts,
                  warnings=model["warnings"], feature=current.get("feature", ""),
                  next=next_step, risks=current.get("risks", []), changeScan=model.get("changeScan", {}),
                  focus=current.get("focus", {}))
    if model.get("conflictingWork"):
        result["conflictingWork"] = model["conflictingWork"]
    if command in ("check", "start"):
        result["gaps"] = [row for row in current.get("outcomes", [])
                          if row["state"] in _GAP or (model.get("work") and row["state"] == "pending")]
        result["attention"] = [{k: row[k] for k in ("ref", "feature", "title", "state", "recordedState", "path", "next")}
                               for row in model["tasks"] if not row["archived"] and
                               row["state"] in {"受阻", "执行中", "待复核", "待核对"}]
    if command == "check":
        result["outcomes"] = current.get("outcomes", [])
        result["pendingReview"] = [m["ref"] for m in model["memory"] if m["state"] == "待核实"]
    if command == "tidy":
        result.update(changes=model["changes"], written=0)
    if model.get("migration"):
        result["migration"] = model["migration"]
    if model.get("work"):
        result["work"] = model["work"]
    if model.get("knowledge"):
        result["knowledge"] = model["knowledge"][:20]
        result["knowledgeCount"] = len(model["knowledge"])
    return result
