"""Build a read-only, offline Agent Loop delivery snapshot."""

from datetime import datetime
from html import escape
from pathlib import Path
from string import Template


TEMPLATE = Path(__file__).resolve().parents[1] / "templates" / "delivery-console.html"
STATUS = {
    "idle": ("等待接手", "quiet"),
    "running": ("进行中", "active"),
    "in-flight": ("等待执行回报", "active"),
    "needs-human": ("需要你确认", "watch"),
    "blocked": ("推进受阻", "error"),
    "exhausted": ("预算已用尽", "watch"),
    "ready-for-review": ("等待验收", "pass"),
}
OUTCOME = {
    "unmapped": ("待映射", "watch"),
    "missing": ("未覆盖", "watch"),
    "pending": ("待验证", "quiet"),
    "verified": ("已验证", "pass"),
    "failed": ("未通过", "error"),
    "stale": ("需复验", "watch"),
    "blocked": ("受阻", "error"),
}
RESULT = {
    "present": ("已有实现", "quiet"),
    "restored": ("环境已恢复，待复验", "watch"),
    "pass": ("通过", "pass"), "fail": ("失败", "error"),
    "blocked": ("受阻", "error"), "deferred": ("暂缓", "watch"),
}
ACTION = {
    "map": "核对原有项目记录",
    "start": "核对启动依据",
    "prepare": "校准计划", "replan": "调整计划", "implement": "实施任务",
    "verify": "验证任务", "repair": "修复", "review": "审查任务",
    "record": "记录结果", "verify-feature": "验证整体目标", "final-review": "最终审查",
    "handoff": "交接", "reconcile": "核对执行结果", "stop": "暂停推进",
    "memory": "更新项目记忆", "resume": "续接任务", "assess": "校准变化",
    "review-freshness": "核对复验与评审覆盖", "diagnose": "诊断失败",
    "scan": "调查影响范围", "pause": "评估暂停", "ask": "核对人工决定",
}
TASK = {
    "todo": "待开始", "in-progress": "进行中", "review": "待审查",
    "blocked": "受阻", "done": "已完成", "skipped": "已跳过",
}
MODE = {"Agent-ready": "可自主执行", "Human-gated": "需人工确认"}


def _text(value, fallback="") -> str:
    return escape(str(value)) if value is not None and str(value).strip() else fallback


def _stamp(value) -> str:
    if not value:
        return "时间未记录"
    stamp = _text(value)
    try:
        raw = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        local = raw.astimezone().isoformat(sep=" ", timespec="seconds")
        display = local[:-6] + " UTC" + local[-6:]
    except (ValueError, OverflowError, OSError):
        display = stamp
    return f'<time datetime="{stamp}">{display}</time>'


def _refs(*values) -> str:
    return " · ".join(_text(value) for value in values if value)


def _trace(refs: str, evidence, *, show_missing=False) -> str:
    identifiers = f'<span class="meta">{refs}</span>'
    if evidence and evidence.strip():
        return (
            f'<details><summary>{identifiers}<span>查看证据</span></summary>'
            f'<pre>{_text(evidence)}</pre></details>'
        )
    if show_missing:
        return f'<div class="row">{identifiers}<span class="meta">暂无证据</span></div>'
    return identifiers if refs else ""


def _outcome(row: dict) -> str:
    state = row.get("state")
    label, tone = OUTCOME.get(state, (_text(state, "未标记"), "quiet"))
    group = "verified" if state == "verified" else "open"
    refs = _refs(row.get("id"), *row.get("tasks", []))
    return (
        f'<li class="criterion {group} {tone}">'
        f'<div class="row"><h3>{_text(row.get("title"), "未命名验收项")}</h3>'
        f'<span class="badge">{label}</span></div>'
        f'{_trace(refs, row.get("evidence"), show_missing=True)}</li>'
    )


def _event(row: dict) -> str:
    result, action = row.get("result"), row.get("action")
    label, tone = RESULT.get(result, (_text(result, "未记录"), "quiet"))
    repair = "repair" if action == "repair" else ""
    title = _text(ACTION.get(action, action), "未命名操作")
    refs = _refs(row.get("task"), row.get("outcome"))
    return (
        f'<li class="event {tone} {repair}">'
        f'<div class="row"><h3>{title}</h3><span class="badge">{label}</span></div>'
        f'<div class="meta">#{_text(row.get("step"), "—")} · {_stamp(row.get("at"))}</div>'
        f'<p>{_text(row.get("summary"))}</p>{_trace(refs, row.get("evidence"))}</li>'
    )


def _task(row: dict) -> str:
    mode, status = row.get("mode"), row.get("status")
    label = "已记录完成 · 需复验" if row.get("proof_state") == "stale" else TASK.get(status, status)
    refs = _refs(row.get("id"), *row.get("outcomes", []))
    deps = "、".join(_text(item) for item in row.get("depends_on", []))
    return (
        f'<li class="task"><div class="row"><h3>{_text(row.get("title"), "未命名任务")}</h3>'
        f'<span>{_text(label, "未标记")}</span></div>'
        f'<div class="meta">{refs} · {_text(MODE.get(mode, mode), "未标记")}'
        f'{" · 依赖 " + deps if deps else ""}</div></li>'
    )


def _filter(name: str, options: list[tuple[str, str, int]]) -> str:
    """Only the fixed local option names below become selectors."""
    controls = []
    for key, title, count in options:
        state = "checked" if key == "all" else "disabled" if count == 0 else ""
        controls.append(
            f'<input type="radio" name="{name}" id="{name}-{key}" {state}>'
            f'<label for="{name}-{key}">{title}<span>{count}</span></label>'
        )
    return "".join(controls)


def _meter(label: str, used, limit) -> str:
    numbers = f'{_text(used, "—")} / {_text(limit, "—")}'
    bar = ""
    if type(limit) is int and limit > 0 and type(used) is int:
        bar = f'<progress aria-label="{label}" value="{max(0, used)}" max="{limit}"></progress>'
    return f'<div class="row">{label}<strong>{numbers}</strong></div>{bar}'


def _highlights(events):
    """Connect accepted reports by step, so unrelated successes cannot resolve a failure."""
    rows, failures, reviews = [], {}, set()
    for i, event in enumerate(events):
        action, key = event["action"], event.get("task")
        if event.get("result") == "fail":
            failures[event["step"]] = i
        if event.get("result") != "pass":
            continue
        source = failures.get(event.get("recheck"))
        if source is not None:
            failed = events[source]
            if (failed["action"], failed.get("task")) != (action, key):
                continue
            chain = [failed, *(r for r in events[source + 1:i] if r["action"] == "repair"
                              and r.get("result") == "pass" and (not key or r.get("task") == key)), event]
            steps = " → ".join("#" + _text(r["step"]) for r in chain)
            proof = "\n".join(f"#{r['step']}  {r.get('evidence', '')}" for r in chain)
            message = " ".join(_text(r.get("summary")) for r in chain[:-1])
            rows.append(f'<li><h3>{_refs("复验通过", key)}</h3><p>{message}</p>{_trace(steps, proof)}</li>')
        elif action == "replan" or (action == "review" and key in reviews):
            label = "补齐验收项" if action == "replan" else "刷新旧任务证据"
            refs = _refs(label, event.get("outcome"), key)
            rows.append(f'<li><h3>{refs}</h3><p>{_text(event.get("summary"))}</p></li>')
        if action == "review":
            reviews.add(key)
    if not rows:
        return ""
    return ('<section class="panel highlights"><h2>自主处理记录</h2><ul>'
            + "".join(rows[-5:]) + '</ul></section>')


def render(snapshot: dict) -> str:
    """Return a self-contained page, reading only the bundled template."""
    status = snapshot.get("status")
    label, tone = STATUS.get(status, (_text(status, "状态未记录"), "quiet"))
    if snapshot.get("preview"):
        label, tone = "原文预览", "quiet"
    pending = snapshot.get("pending") if status == "in-flight" else None
    next_step = pending or snapshot.get("next") or {}
    action = next_step.get("action")
    tasks = snapshot.get("tasks", [])
    task = next_step.get("task")
    title = next((t.get("title") for t in tasks if t.get("id") == task), None)
    action_line = _refs(ACTION.get(action, action), task, title, next_step.get("outcome"))
    outcomes = snapshot.get("outcomes", [])
    verified = sum(item.get("state") == "verified" for item in outcomes)
    events = snapshot.get("events", [])
    errors = sum(item.get("result") in ("fail", "blocked") for item in events)
    repairs = sum(item.get("action") == "repair" for item in events)
    budget = snapshot.get("budget") or {}
    if snapshot.get("checkpoint_feature"):
        limits = '<p class="meta">已有其他功能的进度，先核对原执行记录。</p>'
    elif snapshot.get("preview") or snapshot.get("revision") == 0:
        limits = '<p class="meta">未启动 · 尚未分配执行额度</p>'
    else:
        limits = ('<div class="row meter-label"><strong>执行预算</strong><span>已用 / 上限</span></div>'
                  f'<div class="meter active">{_meter("执行步数", budget.get("steps"), budget.get("max_steps"))}</div>'
                  f'<div class="meter active">{_meter("修复次数", budget.get("repairs"), budget.get("max_repairs"))}</div>')
    risks = snapshot.get("risks", [])

    # Single substitution pass: evidence can itself contain template syntax.
    return Template(TEMPLATE.read_text(encoding="utf-8")).substitute(
        feature=_text(snapshot.get("feature"), "未命名功能"),
        revision=_text(snapshot.get("revision"), "—"),
        updated=_stamp(snapshot.get("updated_at")),
        goal=_text(snapshot.get("goal"), "交付目标未记录"),
        status=label, tone=tone,
        action=(("当前动作" if pending else "下一步") + f" · {action_line}") if action_line else "下一步未记录",
        reason=("已派发，等待执行结果。若进程已中断，先核对实际改动再恢复。" if pending
                else _text(next_step.get("reason"), "未记录下一步原因")),
        progress=_meter("已验证", verified, len(outcomes)),
        limits=limits,
        highlights=_highlights(events),
        outcome_filters=_filter("outcomes", [
            ("all", "全部", len(outcomes)), ("open", "待跟进", len(outcomes) - verified),
            ("verified", "已验证", verified),
        ]) if outcomes else "",
        outcomes="".join(map(_outcome, outcomes)) or '<li class="empty">暂无验收项</li>',
        event_filters=_filter("events", [
            ("all", "全部", len(events)), ("errors", "失败与阻塞", errors), ("repair", "修复", repairs),
        ]) if events else "",
        events="".join(map(_event, reversed(events))) or '<li class="empty">暂无执行记录</li>',
        risks="".join(f'<li>{_text(risk)}</li>' for risk in risks)
        or '<li class="empty">暂无风险记录</li>',
        task_count=len(tasks),
        tasks="".join(map(_task, tasks)) or '<li class="empty">暂无任务</li>',
    )
