"""Join independent deliveries and their memory to the existing read-only project view."""
from __future__ import annotations

from board_inventory import record_id
from delivery_store import StoreError
from work import inspect_all, view
from work_memory import summary
from work_store import Workspace, open_work


STATES = {"todo": "待执行", "failed": "执行中", "blocked": "受阻", "passed": "已完成",
          "stale": "待复核", "memory-review": "受阻", "cancelled": "已撤销"}
STATUS = {"running": "交付中", "blocked": "受阻", "verified": "待交付", "delivered": "已交付", "cancelled": "已撤销"}
MEMORY = {"active": "生效中", "review": "待核实", "superseded": "已替代", "retired": "已停用"}
KINDS = {"preference": "用户偏好", "fact": "项目事实", "lesson": "验证经验", "decision": "项目决策",
         "rule": "业务规则", "observation": "待核实观察"}
ACTIONS = {"pass": "验证与复核通过", "fail": "验证失败", "blocked": "受阻", "resolve": "恢复工作",
           "deliver": "已交付", "add": "补充任务", "revise": "替换验收项", "reconcile": "核对记忆", "cancel": "撤销目标"}


def _memory(model, items, uses):
    for row in reversed(items):
        mid = row["id"]
        work = row["origin"]
        source = record_id("R", work) if work else record_id("S", mid)
        path = f"work/{work}.json" if work else f"knowledge/{mid}.json"
        reason = row.get("reason", "")
        if not work:
            label = (next(iter(row["files"])) + " · " + next(iter(row["files"].values()))[:5]
                     if row["files"] else "依据 · " + row["key"])
            model["sources"][source] = [label,
                                        "记忆依据", path, row["evidence"]]
        day = row["created"][:10]
        links = uses.get(mid, {})
        # The renderer builds one edge for each origin and use. An additional
        # relation for the same pair would double every link and its count.
        event = "停用" if row["retire"] else "更新" if row["replaces"] else "收录"
        model["memory"].append(dict(
            id=mid, ref=row["key"], name=row["text"], desc=row["evidence"], why=reason,
            kind=KINDS[row["kind"]], state=MEMORY[row["state"]], date=day, path=path,
            scope=row["scope"], files=list(row["files"]), authority=row["authority"],
            origin=[source, *row["replaces"]], uses=list(links), useEvidence=links,
            history=[[row["created"], event + " · " + row["evidence"]]], successor=row.get("successor", "")))
        if row["state"] == "review":
            model["changes"].append(dict(kind="记忆核对", title=row["key"], id=mid, path=path, issue=reason,
                                         suggestion="先查原始依据，再决定补证、替代或停用。"))


def _work(model, record, work, uses):
    wid = work["id"]
    rid = record_id("R", wid)
    path = f"work/{wid}.json"
    date = work["updated"][:10]
    done = work["status"] == "delivered"
    cancelled = work["status"] == "cancelled"
    nxt = work["next"]
    handoff = work.get("handoff", {})
    model["needs"].append(dict(
        id=rid, ref=wid, title=work["goal"], state="已撤销" if cancelled else "已交付" if done else "执行中", date=date,
        archived=cancelled,
        goal=handoff.get("summary", work["goal"]), rule=" · ".join(t["check"] for t in work["tasks"]),
        features=[], path=path, source=path, work=wid, handoff=handoff, kind=work["kind"]))
    outcomes = []
    for i, t in enumerate(work["tasks"], 1):
        ref = t["id"]
        tid = record_id("T", wid, ref)
        current = ref == nxt["task"]
        state = t["status"]
        label = "执行中" if current and state == "todo" else STATES[state]
        proof = t.get("verification", "")
        if cancelled:
            proof_state = "historical" if proof else "cancelled"
        else:
            proof_state = "verified" if state == "passed" else "stale" if proof else "pending"
        original = (nxt["reason"] if nxt["action"] == "recover" else
                    "引用记忆需要核对，先确认适用版本并重新验证。" if state == "memory-review" else
                    "输入或依赖已改变，需重新验证。" if state == "stale" else "")
        model["tasks"].append(dict(
            id=tid, ref=ref, req=rid, title=t["title"], state=label, recordedState=state, date=date,
            proof=proof, next=original or t.get("reason") or (nxt["reason"] if current else ""), path=path, work=wid,
            proofState=proof_state,
            feature="", featureId="", archived=cancelled, detail="", acceptance=[],
            review=t.get("review", ""), before=t.get("before", ""), recheck=t.get("recheck", ""),
            goal=t["check"], stories=[], depends=t["after"], prerequisite="", sliceType="", provedBy="",
            relatedTests="", derived=[], parent=[], mode="Agent-ready", verification=proof, files=t.get("files", [])))
        for memory in t["uses"]:
            uses.setdefault(memory, {})[tid] = f"{wid} · {ref} · {t['check']}"
        for memory in t.get("retired", []):
            uses.setdefault(memory, {})[tid] = f"{wid} · {ref} · 已核对停用记录"
        outcomes.append(dict(id=f"AC{i}", title=t["check"], tasks=[tid], evidence=proof,
                             state={"passed":"verified", "memory-review":"blocked", "todo":"pending"}.get(state, state),
                             label="已验证" if state == "passed" else "验证失败" if state == "failed" else label))
    for e in reversed(record["events"]):
        change = f'{e["previous_check"]} → {e["check"]}' if e["result"] == "revise" else ""
        model["events"].append(dict(date=e["at"], id=record_id("T", wid, e["task"]) if e["task"] else rid,
                                    label=ACTIONS[e["result"]], line=e["evidence"], evidence=change))
    if model.get("work", {}).get("id") == wid and not model["delivery"]:
        model["delivery"] = dict(status=work["status"], label=STATUS[work["status"]], feature="",
                                 goal=work["goal"], action=STATUS[work["status"]], focus=nxt, next=nxt["reason"],
                                 task=record_id("T", wid, nxt["task"]) if nxt["task"] else "",
                                 risks=[t["reason"] for t in work["tasks"] if t.get("reason")],
                                 outcomes=outcomes, updated=work["updated"], revision=work["revision"],
                                 need=rid, artifacts=handoff.get("artifacts", []))


def join_work(model, root):
    ws = Workspace(root)
    records, knowledge, selected = inspect_all(ws)
    uses = {}
    opened = [r for r in records if open_work(r)]
    managed = model["delivery"]
    reason = ""
    if managed and opened:
        reason = "存在两份活动交付，请先核对归属，禁止并行续接。"
        model["warnings"].append(reason)
    if not managed:
        try:
            ws._check_owner()
            if len(opened) > 1:
                reason = "存在多个未完成的交付记录，请先核对归属。"
        except (OSError, StoreError, ValueError) as exc:
            reason = str(exc) if isinstance(exc, ValueError) else "暂时无法核对项目归属，请恢复来源。"
        if reason and reason not in model["warnings"]:
            model["warnings"].insert(0, reason)
        if selected:
            model["work"] = selected
        if reason and not opened or len(opened) > 1:
            # Keep the historical handoff intact without recommending it as today's action.
            model["delivery"] = dict(status="blocked", label=STATUS["blocked"], feature="", goal="",
                                     action="核对归属", focus=dict(action="recover", task=None),
                                     next=reason, task="", risks=[reason], outcomes=[], updated="", revision=0)
    if reason and opened:
        model["conflictingWork"] = [{k: r[k] for k in ("id", "revision", "goal")} for r in opened]
    for record in reversed(records):
        row = selected if selected and record["id"] == selected["id"] else view(root, record, knowledge)
        if reason and open_work(record):
            row.update(status="blocked", next=dict(action="recover", reason=reason, task=None))
            # A local pass cannot establish the state of a remote or disputed
            # workspace. Keep proof and records intact for later reconciliation.
            for task in row["tasks"]:
                if task["status"] == "passed":
                    task["status"] = "stale"
        _work(model, record, row, uses)
    if knowledge:
        _memory(model, knowledge, uses)
        model["knowledge"] = [summary(m) for m in reversed(knowledge)]
    return model
