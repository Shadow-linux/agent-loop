"""Small delivery state machine. Codex owns decisions, actions and checks. No tool execution here."""
from __future__ import annotations

from work_memory import entries, evidence as basis, fields, prepare_memory, project_memory, topic, words
from work_store import current, fingerprints, guarded_file, new_id, now, open_work, require


MAX_ATTEMPTS = 3
MAX_TASKS = 64


def _task(data, prior, knowledge):
    fields(data, "title check after uses")
    refs = {t["id"] for t in prior}
    after, uses = data.get("after", []), data.get("uses", [])
    for keys, allowed, label in (
        (after, refs, "依赖必须指向前序任务"),
        (uses, {m["id"] for m in knowledge if m["state"] == "active"}, "只可引用已核实的当前记忆"),
    ):
        require(isinstance(keys, list) and all(isinstance(k, str) and k in allowed for k in keys)
                and len(keys) == len(set(keys)), label)
    check = words(data.get("check"), "check")
    require(all(t["check"] != check for t in prior), "每项任务应有独立的可验收结果。")
    return dict(id=f"T{len(prior)+1:03d}", title=words(data.get("title", check), "title"),
                check=check, after=after, uses=uses, status="todo", attempts=0)


def plan(data, knowledge):
    fields(data, "goal kind tasks")
    goal = words(data.get("goal"), "goal")
    kind = data.get("kind", "general")
    require(kind in ("code", "media", "general"), "kind 应为 code、media 或 general。")
    tasks = []
    parts = data.get("tasks", [dict(title=goal, check=goal)])
    require(isinstance(parts, list) and 0 < len(parts) <= MAX_TASKS, "请按可独立验收的结果拆成 1 到 64 项。")
    for item in parts:
        tasks.append(_task(item, tasks, knowledge))
    created = now()
    return dict(id=new_id("W"), created=created, updated=created, goal=goal, kind=kind,
                revision=1, tasks=tasks, events=[])


def _task_states(root, work, knowledge, cache):
    states = {}
    known = {m["id"]: m["state"] for m in knowledge}
    # Keep prior proof for history and file checks. New criteria or knowledge
    # invalidate it even when every cited source is still current.
    changed = {event["task"]: rev for rev, event in enumerate(work["events"], 2)
               if event["result"] in {"reconcile", "revise"}}
    for t in work["tasks"]:
        require(set(t["uses"] + t.get("retired", [])) <= known.keys(), "交付引用的记忆记录缺失，请恢复原件后核对。")
        state = t["status"]
        if open_work(work):
            if not _references_current(t, known):
                state = "memory-review"
            elif state == "passed" and (
                t["proof"]["revision"] < changed.get(t["id"], 0) or
                not current(root, t["proof"]["files"], cache, t["proof"].get("removed", {})) or
                any(states[key] != "passed" or t["proof"]["revision"] < work_task(work, key)["proof"]["revision"]
                    for key in t["after"])
            ):
                state = "stale"
        states[t["id"]] = state
    return states


def _references_current(task, known):
    return (all(known.get(mid) == "active" for mid in task["uses"])
            and all(known.get(mid) == "retired" for mid in task.get("retired", [])))


def _next(work, states):
    def step(action, reason, task=None):
        return dict(action=action, task=task, reason=reason)

    if "cancelled" in work:
        return step("cancelled", "目标已按用户决定撤销，原记录留作历史。")
    if "handoff" in work:
        return step("done", "已交付，保留当时的验证记录。提交、发布和关闭仍需单独决定。")
    for task in work["tasks"]:
        key = task["id"]
        if any(states[k] != "passed" for k in task["after"]):
            continue
        state = states[key]
        if state == "failed":
            return step("repair", "诊断并修复，重跑原失败用例。", key)
        if state == "stale":
            return step("reverify", "依据已变化。复验当前结果并复核影响。", key)
        if state == "todo":
            return step("implement", "完成该结果并执行匹配的验证和复核。", key)
    for key, state in states.items():
        if state == "memory-review":
            return step("reconcile", "引用的记忆已过期或冲突，请核对来源并更新引用。", key)
        if state == "blocked":
            return step("resolve", work_task(work, key)["reason"], key)
    require(all(s == "passed" for s in states.values()), "任务依赖异常，不能交付。")
    return step("deliver", "复核整体结果和范围，交付成品、验证证据及必要的项目记忆。")


def work_task(work, key):
    for task in work["tasks"]:
        if task["id"] == key:
            return task
    raise ValueError("不存在该任务。")


def view(root, work, knowledge, cache=None):
    states = _task_states(root, work, knowledge, {} if cache is None else cache)
    nxt = _next(work, states)
    status = {"resolve": "blocked", "reconcile": "blocked", "done": "delivered", "cancelled": "cancelled",
              "deliver": "verified"}.get(nxt["action"], "running")
    tasks = []
    for t in work["tasks"]:
        row = {k: v for k, v in t.items() if k != "proof"}
        # Retain the original proof for history without presenting it as
        # acceptance of a withdrawn, possibly revised, criterion.
        row["status"] = "cancelled" if "cancelled" in work else states[t["id"]]
        if row["status"] == "cancelled":
            # The stored task and timeline still explain the earlier stop.
            row.pop("reason", None)
        if proof := t.get("proof"):
            row.update(files=list(proof["files"]), verification=proof["verification"],
                       before=proof.get("before", ""), recheck=proof.get("recheck", ""),
                       review=proof["review"], drift=proof["drift"])
            if proof.get("removed"):
                row["removed"] = list(proof["removed"])
        tasks.append(row)
    result = dict(id=work["id"], goal=work["goal"], kind=work["kind"], status=status, revision=work["revision"],
                  created=work["created"], updated=work["updated"], next=nxt, tasks=tasks)
    if h := work.get("handoff"):
        result["handoff"] = {k: v for k, v in h.items() if k != "memory"}
    if "cancelled" in work:
        result["cancelled"] = work["cancelled"]
    return result


def _finish(workspace, work, report, items):
    fields(report, "result summary verification review drift artifacts memory")
    require(report.get("drift") == "none", "整体偏差尚未解决。")
    h = {k: basis(report.get(k), k) for k in ("summary", "verification", "review")}
    h["drift"] = "none"
    tracked = {name for t in work["tasks"] for name in t["proof"]["files"]}
    files = report.get("artifacts")
    require(isinstance(files, list) and files and all(isinstance(p, str) and p in tracked for p in files)
            and len(files) == len(set(files)), "交付清单必须来自已验证的项目文件。")
    for name in files:
        require(guarded_file(workspace.root, name).stat().st_size, "请核对空产物。")
    h["artifacts"] = files
    h["memory"] = []
    notes = report.get("memory", [])
    require(isinstance(notes, list) and len(notes) <= 16, "请只保留有复用价值的项目记忆。")
    for data in notes:
        row = prepare_memory(workspace, data, items + h["memory"], origin=work["id"], defaults=files)
        if row:
            h["memory"].append(row)
    require(not any(m["replaces"] for m in h["memory"]),
            "先单独更新旧记忆并复核使用它的任务，再交付。")
    # A handoff may record fresh facts, but cannot silently create competing
    # versions of a topic or invalidate the authority behind this very work.
    topics = [topic(m) for m in items + h["memory"]]
    require(all(topics.count(topic(m)) == 1 for m in h["memory"]),
            "交付中有同范围的重复主题，请先核对冲突、更新引用并复验。")
    work["handoff"] = h
    return h["summary"]


def _proof(workspace, task, report, revision, kind, event):
    fields(report, "result task before files verification review drift recheck removed")
    require(report.get("drift") == "none", "仍有范围偏差，不能视为完成。")
    proof = dict(verification=basis(report.get("verification"), "verification"),
                 review=basis(report.get("review"), "review"), drift="none", revision=revision)
    if kind == "code" or "before" in report:
        proof["before"] = basis(report.get("before"), "before")
    if task["status"] == "failed" or "recheck" in report:
        proof["recheck"] = basis(report.get("recheck"), "recheck")
    proof["files"] = fingerprints(workspace.root, report.get("files"))
    prior = task.get("proof", {})
    missing = prior.get("files", {}).keys() - proof["files"].keys()
    explanations = report.get("removed", {})
    require(isinstance(explanations, dict) and missing == explanations.keys(),
            "复验需覆盖此前核对的文件。已移除路径要逐条说明原因。")
    absent = {name: sha for name, sha in prior.get("removed", {}).items() if name not in proof["files"]}
    if missing:
        event["removed"] = {}
        for name in sorted(missing):
            absent[name] = prior["files"][name]
            event["removed"][name] = dict(sha256=absent[name], evidence=basis(explanations[name], "移除依据"))
    if absent:
        require(all(guarded_file(workspace.root, name, allow_missing=True) is None for name in absent),
                "原路径仍存在，请保留在验证文件中。")
        proof["removed"] = absent
    if prior:
        # Keep the superseded check, review and file hashes with the transition.
        # Only the new task proof can authorize delivery.
        event["previous_proof"] = prior
    task.update(status="passed", proof=proof, attempts=0)
    task.pop("reason", None)
    return proof["verification"]


def _transition(ws, work, report, items):
    require(isinstance(report, dict), "回报应为一个 JSON 对象。")
    knowledge = project_memory(ws.root, items)
    states = _task_states(ws.root, work, knowledge, {})
    nxt = _next(work, states)
    result, key = report.get("result"), report.get("task")
    require(open_work(work), "该交付记录已结束。")
    extra = {}
    if result == "cancel":
        fields(report, "result authority evidence")
        require(report.get("authority") == "human", "撤销整个目标需要用户明确决定。")
        extra["authority"] = "human"
        evidence = work["cancelled"] = basis(report.get("evidence"), "明确撤销该目标的决定")
    elif result == "deliver":
        require(nxt["action"] == "deliver", "尚有未验证、过期或受阻的任务。")
        evidence = _finish(ws, work, report, items)
        # Recheck while the work is still locked. Handoff history is frozen on
        # success, so a last-minute source change must be caught before writing.
        cache = {}
        require(all(current(ws.root, t["proof"]["files"], cache, t["proof"].get("removed", {}))
                    for t in work["tasks"]),
                "交付前文件已改变，请重新核对。")
        known = {m["id"]: m["state"] for m in project_memory(ws.root, items, cache)}
        require(all(_references_current(t, known) for t in work["tasks"]), "交付前记忆发生变化。")
    elif result == "add":
        fields(report, "result item evidence")
        require(len(work["tasks"]) < MAX_TASKS, "交付任务过多，请检查目标边界。")
        evidence = basis(report.get("evidence"), "本目标内未覆盖的验收依据")
        task = _task(report.get("item"), work["tasks"], knowledge)
        work["tasks"].append(task)
        key = task["id"]
    else:
        task = work_task(work, key)
        if result == "revise":
            fields(report, "result task check title authority evidence")
            require(report.get("authority") == "human", "替换验收项需要用户明确决定。")
            evidence = basis(report.get("evidence"), "替换此项验收的决定")
            check = words(report.get("check"), "check")
            require(all(t["check"] != check for t in work["tasks"]), "新验收项必须与当前各项不同。")
            default = check if task["title"] == task["check"] else task["title"]
            title = words(report.get("title", default), "title")
            extra.update(authority="human", previous_check=task["check"], previous_title=task["title"],
                         check=check, title=title)
            task.update(check=check, title=title)
        elif result == "reconcile" and "add_uses" in report:
            fields(report, "result task add_uses evidence")
            require(states[key] != "memory-review", "请先核对失效的原引用，再补充新引用。")
            added = report["add_uses"]
            active = {m["id"] for m in knowledge if m["state"] == "active"}
            require(isinstance(added, list) and added and all(isinstance(mid, str) and mid in active for mid in added)
                    and len(set(added)) == len(added) and not set(added).intersection(task["uses"]),
                    "只能补充尚未引用的有效记忆，编号不能重复。")
            evidence = basis(report.get("evidence"), "补充引用的依据") + " · 补充引用 " + "、".join(added)
            task["uses"].extend(added)
        elif result == "reconcile":
            fields(report, "result task uses evidence retired")
            require(states[key] == "memory-review", "没有失效的记忆引用。")
            evidence = basis(report.get("evidence"), "重新核实的依据")
            used = report.get("uses")
            retired = report.get("retired", [])
            require(all(isinstance(group, list) and all(isinstance(m, str) for m in group)
                        and len(set(group)) == len(group) for group in (used, retired)),
                    "需要明确当前记忆编号。")
            index = {m["id"]: m for m in knowledge}
            previous = task["uses"] + task.get("retired", [])
            require(all(m in index and index[m]["state"] == "active" for m in used)
                    and all(m in index and index[m]["state"] == "retired" for m in retired)
                    and {topic(index[m]) for m in used + retired} == {topic(index[m]) for m in previous},
                    "请用同范围、同主题的有效版本或明确停用记录核对失效引用。")
            evidence += " · " + "、".join(previous) + " → " + "、".join(used + retired)
            task["uses"] = used
            task["retired"] = retired
            if task["status"] == "passed":
                task["status"] = "todo"
        elif result == "resolve":
            fields(report, "result task evidence")
            require(states[key] == "blocked", "该任务未处于阻塞状态。")
            evidence = basis(report.get("evidence"), "解除阻塞的具体依据")
            task.update(status=task.pop("prior"), attempts=0)
            task.pop("reason", None)
        elif result == "pass":
            require(key == nxt["task"] and nxt["action"] in {"implement", "repair", "reverify"},
                    "请先完成当前步骤并核对依赖。")
            evidence = _proof(ws, task, report, work["revision"] + 1, work["kind"], extra)
        else:
            fields(report, "result task evidence")
            # A downstream edit may invalidate a previously passed dependency
            # before its own failure reaches the ledger. Record the failure,
            # never a pass, then reverify from the earliest affected outcome.
            eligible = task["status"] == "passed" or (
                task["status"] in {"todo", "failed"}
                and all(work_task(work, dep)["status"] == "passed" for dep in task["after"]))
            require(result in ("fail", "blocked") and eligible,
                    "请按当前步骤回报结果。")
            evidence = basis(report.get("evidence"), "失败或阻塞依据")
            if result == "fail":
                task.update(attempts=task["attempts"]+1, status="failed", reason=evidence)
            if result == "blocked" or task["attempts"] >= MAX_ATTEMPTS:
                reason = "同一结果已连续失败三次，请先诊断根因。" if result == "fail" else ""
                task.update(prior="failed" if task["status"] == "failed" else "todo",
                            status="blocked", reason=reason + evidence)
    work["updated"] = now()
    work["revision"] += 1
    work["events"].append(dict(result=result, task=key, evidence=evidence, at=work["updated"], **extra))


def inspect_all(ws):
    records = ws.records()
    active = [row for row in records if open_work(row)]
    cache = {}
    knowledge = project_memory(ws.root, entries(ws, records), cache)
    # An imported conflict has no elected owner. Leave all candidates visible.
    current_record = (active or records)[-1] if records and len(active) <= 1 else None
    return records, knowledge, view(ws.root, current_record, knowledge, cache) if current_record else None


def update(ws, data, *, work_id=None, revision=None):
    """Plan in the owning session. Optimistic revision check rejects replays and stale sessions."""
    if work_id is None:
        plan(data, project_memory(ws.root, entries(ws, ws.records())))
    cancel = work_id is not None and isinstance(data, dict) and data.get("result") == "cancel"
    with ws.writer(cancel=cancel) as lock:
        records = ws.records()
        items = entries(ws, records)
        active = [row for row in records if open_work(row)]
        if work_id is None:
            require(not active, "已有未交付目标，请先用 start 核对并继续。")
            # Recheck all memory references while holding the writer lock.
            work = plan(data, project_memory(ws.root, items))
        else:
            work = next((row for row in active if row["id"] == work_id), None)
            require(work and type(revision) is int and work["revision"] == revision,
                    "交付编号或修订已变化。请只读核对进度，不要重复执行。")
            _transition(ws, work, data, items)
        knowledge = project_memory(ws.root, items + work.get("handoff", {}).get("memory", []))
        public = view(ws.root, work, knowledge)
        ws.save(work, lock, replace=work_id is not None)
        return dict(status=public["status"], work=public)
