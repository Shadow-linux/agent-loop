"""Pure next-action selection for one accepted Feature. No grants or filesystem I/O."""

from __future__ import annotations

from stage_barrier import drift_resolved, scope_removed


def in_plan(project, task):
    return (task["id"] in project["plan_tasks"]
            and project["active_plan"] in [task["id"], *task["stories"]])


ROUTES = {
    "diagnose": "先诊断失败原因，保留现场与原始验证。",
    "verify": "先补跑可在现有权限内执行的验证。",
    "ask": "需要人工决定或取得权限后才能继续。",
    "scan": "先调查代码归属和影响范围。",
    "pause": "外部条件尚未具备，请评估是否暂停，勿自行变更生命周期。",
    "reconcile": "主管先核实阻塞原因，再选择可执行的解除步骤。",
}


def _proof(task: dict, work: dict, fingerprint: str) -> bool:
    return bool(
        task["status"] == "done" and task["current"] and task["review"]
        and drift_resolved(task["drift"]) and task["evidence"] and work.get("stage") == "proved"
        and work.get("fingerprint") == fingerprint
        and task["review"] == task["evidence"] == work["evidence"]
    )


def _coverage(project, work, proved, deferred):
    rows = []
    for item in project["outcomes"]:
        owners = [t for t in project["tasks"] if item["id"] in t["outcomes"]]
        ids = [t["id"] for t in owners]
        if not owners:
            state = "missing"
        elif all(t in proved for t in ids):
            state = "verified"
        elif any(work.get(t, {}).get("stage") == "failed" for t in ids):
            state = "failed"
        elif any(t["id"] in deferred or t["mode"] == "Human-gated"
                 or t["status"] == "blocked" for t in owners):
            state = "blocked"
        elif any(t["status"] == "done" and t["id"] not in proved for t in owners):
            state = "stale"
        else:
            state = "pending"
        evidence = [f"{t} · {work[t]['evidence']}\n{work[t].get('verified_by', '')}".strip()
                    for t in ids if t in proved]
        rows.append({**item, "tasks": ids, "state": state, "evidence": "\n".join(evidence)})
    return rows


def _invalid_graph(tasks):
    remaining = {t["id"]: set(t["depends_on"]) for t in tasks}
    missing = {d for deps in remaining.values() for d in deps} - remaining.keys()
    if missing:
        return "依赖的任务不存在，请先核对 " + "、".join(sorted(missing))
    while remaining:
        ready = {t for t, deps in remaining.items() if not deps}
        if not ready:
            return "任务依赖成环，请先核对 " + "、".join(remaining)
        for task in ready:
            remaining.pop(task)
        for deps in remaining.values():
            deps.difference_update(ready)
    return None


def snapshot(project: dict, state: dict, fingerprint: str, changes: list[str]) -> dict:
    """Project a decision for both the dispatcher and the read-only human console."""
    tasks, work, deferred = project["tasks"], state["work"], state["deferred"]
    proved = {t["id"] for t in tasks if _proof(t, work.get(t["id"], {}), fingerprint)}
    rows = _coverage(project, work, proved, deferred)
    display_tasks = [
        {**t, "proof_state": "verified" if t["id"] in proved else
         "stale" if t["status"] == "done" else "pending"} for t in tasks
    ]
    issues = list(project["issues"])
    risks = issues + changes + [f"{t} · {reason}" for t, reason in deferred.items()]

    def decision(action, reason, task=None, outcome=None, status="running"):
        if status == "running":
            if state["steps"] >= state["max_steps"]:
                status, action, reason = "exhausted", "stop", "执行步数已用完，请核对进展与剩余工作。"
            elif action == "repair" and state["repairs"] >= state["max_repairs"]:
                status, action, reason = "exhausted", "stop", "修复次数已用完，请复核失败证据与修复路径。"
        return {
            "schema": 1, "feature": project["feature"], "goal": project["goal"],
            "context": project.get("context"), "plan": project.get("active_plan"),
            "revision": state["revision"], "updated_at": state["updated_at"], "status": status,
            "next": {"action": action, "task": task, "outcome": outcome, "reason": reason},
            "outcomes": rows, "tasks": display_tasks, "risks": risks,
            "budget": {k: state[k] for k in ("steps", "max_steps", "repairs", "max_repairs")},
            "events": state["events"],
        }

    if issues:
        return decision("stop", issues[0], status="needs-human")
    if state.get("pending"):
        current = state["pending"]
        return decision("reconcile", "上一步尚未回报。先核对现场和执行凭据，禁止重复派发。",
                        current.get("task"), current.get("outcome"), status="in-flight")
    if changes:
        return decision("reconcile", changes[0], status="blocked")
    if state.get("stop"):
        if route := state.get("stop_route"):
            subject = state.get("stop_subject", {})
            return decision(route, ROUTES[route] + " " + state["stop"], subject.get("task"), subject.get("outcome"),
                            status="needs-human" if route == "ask" else "blocked")
        return decision("stop", state["stop"], status="needs-human")
    if not rows or {a["story"] for a in rows} != set(project["accepted_stories"]):
        return decision("stop", "验收项与已接受的故事范围不一致，请核对功能定义。", status="needs-human")
    for task in tasks:
        if task["status"] == "skipped":
            if not scope_removed(task, tasks):
                return decision("reconcile", "核对已移除范围的人类决定、当前验收映射与任务依赖。",
                                task["id"], status="blocked")
            continue
        if task["mode"] != "Agent-ready":
            return decision("ask", "任务需要人工决定，先核对授权或范围。", task["id"], status="needs-human")
        if task["status"] == "blocked":
            route = task.get("route") or "reconcile"
            if route not in ROUTES:
                route = "reconcile"
            reason = " ".join(filter(None, (ROUTES[route], task.get("blocked_by"))))
            return decision(route, reason, task["id"], status="needs-human" if route == "ask" else "blocked")
    tasks = [t for t in tasks if t["status"] != "skipped"]
    orphaned = deferred.keys() - {t["id"] for t in tasks}
    if orphaned:
        key = min(orphaned)
        return decision("reconcile", f"原暂缓任务 {key} 已替换或移除。核对去向和阻塞依据后，"
                        f"用 --resolve-deferred {key} 单独解除。", key, status="blocked")
    if not tasks:
        return decision("reconcile", "没有仍在范围内的任务。请核实现有验收与获准移除的范围。", status="blocked")
    if error := _invalid_graph(tasks):
        return decision("stop", error, status="blocked")

    if finding := state.get("finding"):
        return decision("assess", "先判断复核发现是否能在已有授权内修复。", finding.get("task"))
    for item in rows:
        if item["state"] == "missing":
            return decision("replan", "验收项还没有对应任务，在已接受的故事内补齐分工。",
                            outcome=item["id"])
    for task in tasks:
        if not task["outcomes"]:
            return decision("stop", "任务尚未绑定任何验收项，请先核对现有范围与对应关系。",
                            task["id"], status="blocked")

    # Dependencies must have current proof. Finish work in progress, then prefer
    # new delivery over rechecking independent completed tasks after every edit.
    candidates = [t for t in tasks if t["id"] not in proved and t["id"] not in deferred
                  and set(t["depends_on"]) <= proved]
    if candidates:
        def priority(t):
            stage = work.get(t["id"], {}).get("stage")
            return (stage in (None, "proved"), t["status"] == "done")

        task = min(candidates, key=priority)
        key = task["id"]
        item = work.get(key, {})
        stage = item.get("stage")
        if not in_plan(project, task):
            return decision("prepare", "先将计划切回当前任务，保留已完成的实施进度。", key)
        if stage == "failed" and not item.get("needs_plan"):
            return decision("repair", "检查失败原因，按授权范围修复，再运行原验证。", key)
        if stage == "tested" and item["fingerprint"] == fingerprint:
            return decision("review", "核对验证、评审、回滚和偏差，更新任务证据。", key)
        if stage == "implemented" or (stage == "prepared" and task["status"] in ("review", "done")):
            return decision("verify", "对当前实现运行任务验证和已有的必测项。", key)
        if stage == "prepared":
            return decision("implement", "在已核对的计划内完成任务，保留测试先行证据。", key)
        reason = ("任务已记录完成，当前代码还需复验。先核对任务与计划。"
                  if task["status"] == "done" else "检查任务、验收和计划是否一致，确认执行边界仍有效。")
        return decision("prepare", reason, key)
    if len(proved) < len(tasks):
        return decision("stop", "独立工作已推进完。核对局部阻塞，确认解决后用 resume --resolve-deferred 指定任务并记录依据。",
                        status="blocked")
    rechecks = state.get("rechecks", {})
    for failed in rechecks.values():
        if failed["task"]:
            return decision("stop", "仍有未解决的任务复验记录。", failed["task"], status="blocked")
    for action, reason in (
        ("verify-feature", "逐项核对整体验收、回归和剩余风险。"),
        ("final-review", "任务证据和整体验证已齐，请独立只读复核。"),
        ("memory", "记录复核结果和偏差，更新项目记忆与交接内容。"),
    ):
        if (action == "final-review" and "final-review/None" in rechecks
                and state.get("review_refresh") != fingerprint):
            return decision("review-freshness", "主管先复验原发现，核对本轮修复是否影响原复核覆盖。")
        if state.get(action, {}).get("fingerprint") != fingerprint or f"{action}/None" in rechecks:
            return decision(action, reason)
    if rechecks:
        return decision("stop", "仍有未处理的复验记录，请核实交接条件。", status="blocked")
    return decision("handoff", "验收证据已齐，请审阅交付结果。提交、发布与关闭仍需单独确认。",
                    status="ready-for-review")
