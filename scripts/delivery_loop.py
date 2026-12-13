"""Checkpointed execution inside a host-confirmed Feature Auto-Loop grant.

The controller schedules one bounded assignment at a time. The host owns the
actual implementation, semantic judgments and edits to existing project memory.
"""

from __future__ import annotations

import hashlib
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from delivery_planner import ROUTES, in_plan, snapshot
from delivery_project import legacy_preview, read_project, visible_markdown
from delivery_store import Store
from work_store import Workspace, open_work


LOCAL_CONFLICT = "已有未完成的本地交付，请先核对归属，禁止重复派发。"


class DeliveryError(Exception):
    """No new work may be issued until the current discrepancy is resolved."""


def require(condition, message):
    if not condition:
        raise DeliveryError(message)


def text(value, name):
    require(isinstance(value, str) and 0 < len(value.strip()) <= 4096
            and value.strip().lower() not in {"none", "n/a", "unknown", "pending", "-", "todo", "null"}
            and "\x00" not in value, f"请填写有效的 {name}，限 4096 字符。")
    return value.strip()


def _grant(reference):
    return hashlib.sha256(text(reference, "grant-ref").encode()).hexdigest()


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _initial(max_steps=48, max_repairs=3):
    require(type(max_steps) is int and 1 <= max_steps <= 256 and
            type(max_repairs) is int and 0 <= max_repairs <= 32, "步数应在 1–256，修复次数应在 0–32。")
    return dict(schema=1, revision=0, work={}, events=[], deferred={}, rechecks={}, updated_at=_now(),
                max_steps=max_steps, max_repairs=max_repairs, steps=0, repairs=0)


def _tasks(project):
    return {t["id"]: t for t in project["tasks"]}


def _reset_proof(state):
    if state.get("finding", {}).get("action") == "final-review":
        # The owner needs current whole-feature verification before assessing
        # this review. A second verification failure can have its own finding.
        state["held_review"] = state.pop("finding")
    for key in ("verify-feature", "final-review", "memory", "review_refresh"):
        state.pop(key, None)


def _repair_candidate(work, fingerprint):
    original = work.get("failed_fingerprint")
    return fingerprint if original and original != fingerprint else ""


def _stale_repair(state, view, fingerprint):
    """Only the selected repair can be reassessed on an unchanged restart."""
    if view["status"] == "running" and view["next"]["action"] == "repair":
        work = state["work"][view["next"]["task"]]
        # An upstream repair can also be the first change since this failure.
        # Require a new assessment both for that case and a superseded patch.
        if work.get("repair_candidate", "") != _repair_candidate(work, fingerprint):
            return work
    return None


def _invalidate(state, fingerprint, *, repaired_task=None):
    """Preserve unresolved failures and all budgets while retiring stale proof."""
    for key, work in list(state["work"].items()):
        if work["stage"] == "failed":
            work["needs_plan"] = True
            if state["fingerprint"] != fingerprint and repaired_task in (None, key):
                work["repair_candidate"] = _repair_candidate(work, fingerprint)
        elif work["stage"] in ("implemented", "tested"):
            work["stage"] = "implemented"
        else:
            del state["work"][key]
    _reset_proof(state)


def _records(path):
    body = visible_markdown(path.read_text(encoding="utf-8"))
    sections = re.split(r"(?m)^#{1,6}[ \t]+([^\n]+)$", body)
    records = {}
    for i in range(1, len(sections), 2):
        key = "notes.md#" + sections[i].strip().lower()
        records[key] = "" if key in records else sections[i + 1].strip()
    return records


def _digest(body):
    return hashlib.sha256(body.encode()).hexdigest()


def _log_slot(path):
    """Where a single Stage Helper Resolution may be appended, without storing note text."""
    content = path.read_bytes()
    start = re.search(rb"(?m)^## Stage Helper Resolutions[ \t]*\r?$", content)
    end = re.search(rb"(?m)^#{1,2}[ \t]+", content[start.end():]) if start else None
    offset = start.end() + end.start() if end else len(content)
    return {"offset": offset, "size": len(content), "section": bool(start)}


def _helper_only(path, state, project, item):
    """Accept administrative helper evidence only. No changed task, scope or other note."""
    slot = item.get("log_slot")
    if not slot or state.get("non_notes_digest") != project["non_notes_digest"]:
        return False
    data = path.read_bytes()
    left, added = slot["offset"], len(data) - slot["size"]
    if added <= 0 or hashlib.sha256(data[:left] + data[left + added:]).hexdigest() != state["notes_digest"]:
        return False
    block = data[left:left + added].decode("utf-8").strip()
    if not slot["section"]:
        if not block.startswith("## Stage Helper Resolutions\n") and not block.startswith("## Stage Helper Resolutions\r\n"):
            return False
        block = block.split("\n", 1)[1].strip()
    lines = [row for row in block.splitlines() if row.strip()]
    if not lines or not lines[0].startswith("### "):
        return False
    fields = {}
    for line in lines[1:]:
        if line.startswith("  - ") and fields:
            continue
        match = re.fullmatch(r"- (Requested Helper|Invocation Scope|Execution Unit|Resolved At|First Stage Action At|"
                             r"Candidate Results|Resolved Helper|Resolution Status|Fallback Used|Fallback Source|"
                             r"Method Used|Agent-loop Overrides|Evidence|Persistence):[ \t]*(.*)", line)
        if not match or match[1] in fields:
            return False
        fields[match[1]] = match[2]
    return bool(fields.get("Requested Helper") and fields.get("Evidence")
                and fields.get("Execution Unit") == item["task"]
                and fields.get("Resolution Status") in ("loaded", "unavailable", "load-failed")
                and not re.search(r"<!--|-->|^\s*(?:~~~|\x60{3})", block, re.M))


def _withdrawn_review(item, before, after):
    """Only the affected completion may be retired, even after entering review."""
    key = item["task"]
    return (item["action"] in ("verify", "review") and key in before and before[key]["status"] in ("done", "review")
            and after == {**before, key: {**before[key], "status": "review", "current": False}})


def _stop(state, item, before, after, report, event):
    """A real stop can preserve partial work, never a new proof or scope."""
    key = item["task"]
    route = report.get("route") or ("ask" if report.get("scope") == "unresolved" else "reconcile")
    require(isinstance(route, str) and route in ROUTES, "请说明解除阻塞的下一步。")
    if before != after and not _withdrawn_review(item, before, after):
        require(key in before and before.keys() == after.keys()
                and all(before[k] == after[k] for k in before if k != key),
                "阻塞不能更改其他任务。")
        old, new = before[key], after[key]
        allowed = {old["status"]} & {"todo", "in-progress", "review"}
        if item["action"] == "implement" and old["status"] == "todo":
            allowed.add("in-progress")
        prior = new.get("prior_status") if new["status"] == "blocked" else new["status"]
        require(prior in allowed and {k: v for k, v in new.items()
                if k not in {"blocked_by", "prior_status", "route"}} == {**old, "status": new["status"]},
                "阻塞回报不能更改任务范围或既有评审凭据。请核对现场。")
        if new["status"] == "blocked":
            require(prior == report.get("prior_status") and new["blocked_by"] not in ("", "none")
                    and new.get("route") in ("", route), "请记录相符的阻塞原因和原非终态。")
            state["blocked_task"] = {"id": key, "prior": prior}
            event["prior_status"] = prior
    state["stop_route"] = event["route"] = route
    state["stop"] = event["summary"]
    state["stop_subject"] = {name: item.get(name) for name in ("task", "outcome")}


def _recorded(records, pointer: str, *facts: str, baseline=None):
    """The heading itself must be fresh. Touching unrelated notes isn't proof."""
    require(re.fullmatch(r"notes\.md#[a-z0-9][a-z0-9-]*", pointer), "证据必须指向 notes.md#小写标识。")
    entry = records.get(pointer)
    require(entry and all(re.search(r"(?<!\w)" + re.escape(fact) + r"(?!\w)", entry) for fact in facts),
            "请在 notes.md 中记录唯一证据标题和本次验证、复核原始凭据。")
    if baseline is not None:
        require(baseline.get(pointer) != _digest(entry), "请更新本次新验证对应的证据段落。")
    return _digest(entry)


def _rebind(state, project, fingerprint, pointer, evidence, path):
    """Owner-only escalation after the pending assignment has been reconciled."""
    old, new = state.get("binding"), project["binding"]
    require(old and new and old["authority"] == new["authority"] and state["directory"] == project["directory"]
            and state["fingerprint"] == fingerprint and state["project_digest"] == project["project_digest"],
            "重新绑定只允许收紧验证要求。请核对授权、代码、项目记忆和验收范围。")
    levels = ("focused", "full", "high-assurance")
    low, high = old["tier"], new["tier"]
    require(low in levels and high in levels and (levels.index(high) > levels.index(low) or high == "high-assurance"),
            "验证等级不能通过此操作降级或跳过提升。")
    previous_floor = {s.strip() for s in old["floor"].split(",")} - {"", "none", "not-applicable"}
    require(previous_floor <= {s.strip() for s in new["floor"].split(",")},
            "不能移除原有的验证等级下限。")
    require(all(new["tasks"].get(key) == digest for key, digest in old["tasks"].items())
            and all(t["mode"] == "Agent-ready" and t["status"] == "todo" and t["outcomes"]
                    for t in project["tasks"] if t["id"] not in old["tasks"]),
            "不得删除或改写既有任务，只能在现有验收内补充验证任务。")
    rows = project["escalations"][len(old["entries"]):]
    require(new["entries"][:len(old["entries"])] == old["entries"] and rows,
            "请保留旧记录并追加 Profile Escalation Log。")
    for trigger, before, after, proof, at in rows:
        require(before == low and after == high and proof == pointer and trigger and at,
                "请核对升级触发条件、原档位、新档位、依据与记录时间。")
        try:
            datetime.fromisoformat(at.replace("Z", "+00:00"))
        except ValueError as error:
            raise DeliveryError("请记录有效的升级时间。") from error
        if re.search(r"weak test oracle|unknown regression|auth|permission|public api|schema", trigger, re.I):
            require(high == "high-assurance", "此项需要直接提升到 high-assurance。")
        if re.search(r"weak test oracle", trigger, re.I):
            require(old.get("design") and new["design"] != old["design"], "测试判据过弱时须更新对应测试设计。")
    records = _records(path)
    _recorded(records, pointer, "within-approved-boundary", "Analyze Consistency", "Test Design", "Plan", evidence)
    state["boundary"] = project["boundary"]
    state.pop("escalation_due", None)


class Controller:
    def __init__(self, root: Path):
        self.store = Store(root)
        self.root = self.store.root

    def _facts(self, *, for_retirement=False):
        project = read_project(self.root, for_retirement=for_retirement)
        if not project["issues"]:
            try:
                workspace = Workspace(self.root)
                workspace.check_feature_owners(project["feature"])
                if any(open_work(row) for row in workspace.records()):
                    project["issues"].append(LOCAL_CONFLICT)
            except (UnicodeError, OSError):
                project["issues"].append("请核对其他未完成的 Feature 及本地交付记录，确认唯一归属再继续。")
            except ValueError as error:
                project["issues"].append(str(error))
        return project, self.store.fingerprint(), self.store.identity()

    def _view(self, state, project, fingerprint, identity):
        changes = []
        idle = state is None
        if state is None:
            state = _initial()
        elif state["boundary"] != project["boundary"] or state["directory"] != project["directory"]:
            project["issues"].append("当前验收范围或启动记录变化，请重新核实功能和授权。")
            if state["directory"] != project["directory"]:
                state = dict(state, work={}, events=[], deferred={})
        elif (state["trace"], state["fingerprint"], state["identity"]) != (
                project["trace"], fingerprint, identity):
            fingerprint = ""  # Effects of a pending action have not been reviewed yet.
            if not state.get("pending"):
                changes.append("上次记录后代码或项目记忆有变化，先核对差异再续接。")
        if state.get("retired"):
            project["issues"].insert(0, "旧动作已记录为未通过。核对变更与遗留证据，取得当前实施包的新授权后另起一轮。")
        if changes or project["issues"]:
            fingerprint = ""  # Never show stale evidence as current.
        view = snapshot(project, state, fingerprint, changes)
        # An intervening repair can change the tree after a blocked patch
        # was assessed. Do not reserve or charge a stale adoption ticket.
        if _stale_repair(state, view, fingerprint):
            view["status"] = "blocked"
            view["next"].update(action="reconcile", reason="失败后代码有变化，主管先核对当前修复并续接。")
        if state.get("directory") and state["directory"] != project["directory"]:
            # Keep the real revision for explicit reconciliation, never attach the
            # prior run's budget or actions to another Feature in the UI.
            view["checkpoint_feature"] = Path(state["directory"]).name
        if idle and view["status"] == "running":
            view.update(status="idle", next=dict(action="start", task=None, outcome=None,
                        reason="已读取项目，等待主 Agent 核实启动依据并接手。"))
        if state.get("pending"):
            view["pending"] = {k: state["pending"][k] for k in ("ticket", "action", "task", "outcome")}
            if view["status"] != "in-flight":
                feature = Path(state["directory"]).name
                warning = f"{feature} 仍有未回报动作。请先核对原执行者和实际改动，禁止重复派发。"
                view["risks"].insert(0, warning)
                view["pending_warning"] = warning
            output = self.store.candidate(state["pending"]["ticket"])
            if output.is_file():
                view["pending"]["candidate"] = str(output)
        return view

    def inspect(self):
        state = self.store.read()
        view = self._view(state, *self._facts())
        if not state and view["risks"] and not view["outcomes"]:
            if preview := legacy_preview(self.root):
                view.update(preview)
                view["next"].update(action="map", reason="仅展示原文。先核对验收与任务的对应关系和启动依据。")
        return view

    def _save(self, state, project, fingerprint, identity):
        state.update(revision=state["revision"] + 1, updated_at=_now(),
                     trace=project["trace"], fingerprint=fingerprint, identity=identity,
                     plan_digest=project["plan_digest"], project_digest=project["project_digest"],
                     notes_digest=project["notes_digest"], non_notes_digest=project["non_notes_digest"],
                     binding=project["binding"])
        self.store.save(state)

    def _existing(self):
        state = self.store.read()
        require(state and state.get("schema") == 1, "请先核实人类授权并启动交付。")
        return state

    @staticmethod
    def _consistent(state, project, *, releasing=False):
        # A restored local record blocks work, but cannot require its own
        # withdrawal before an unchanged, abandoned ticket can be discharged.
        issues = project["issues"]
        require(not issues or (releasing and issues == [LOCAL_CONFLICT]), " ".join(issues))
        require(state["directory"] == project["directory"] and state["boundary"] == project["boundary"],
                "功能、验收或授权记录已变，不能复用原进度。")
        for failure in state["rechecks"].values():
            if failure["task"]:
                require(failure["task"] in _tasks(project), f"待复验任务 {failure['task']} 已失联，请核对原任务。")

    def start(self, grant_ref, *, max_steps=48, max_repairs=3, replace=None, ticket=None, evidence=None):
        state = _initial(max_steps, max_repairs)
        state["grant"] = _grant(grant_ref)
        with self.store.locked():
            old = self.store.read()
            project, fingerprint, identity = self._facts()
            require(not project["issues"], " ".join(project["issues"]))
            if old:
                require(replace == old["revision"], "已存在交付进度，请先查看或续接。")
                require(old.get("pending", {}).get("ticket") == ticket, "先核对未回报动作及其 ticket。")
                if old.get("pending"):
                    require((old["directory"], old["boundary"], old["trace"], old["fingerprint"], old["identity"])
                            == (project["directory"], project["boundary"], project["trace"], fingerprint, identity)
                            and not self.store.candidate(ticket).exists(),
                            "原动作的记录或文件已有变化，请核实并按原 ticket 回报后再申请新轮次。")
                state["events"].append(dict(action="resume", step=0, at=_now(), task=None,
                                            outcome=None, result="pass", summary="复核授权后另起一轮。",
                                            evidence=text(evidence, "重新启动依据")))
                self.store.archive()
                state["revision"] = old["revision"]
            else:
                require(replace is None and ticket is None, "没有可替换的进度。")
            state.update(directory=project["directory"], boundary=project["boundary"])
            self._save(state, project, fingerprint, identity)
            return self._view(state, project, fingerprint, identity)

    def resume(self, grant_ref, evidence, *, ticket=None, rebind_profile=None, retire_ticket=False,
               resolve_deferred=None):
        """Explicit reconciliation after checking the worktree. No budget refill."""
        with self.store.locked():
            state = self._existing()
            project, fingerprint, identity = self._facts(for_retirement=retire_ticket)
            require(_grant(grant_ref) == state["grant"], "请使用原来的启动依据，变更授权需要另起一轮。")
            require(state.get("pending", {}).get("ticket") == ticket, "请核对未回报动作及其 ticket。")
            if resolve_deferred is not None:
                require(isinstance(resolve_deferred, str) and resolve_deferred in state["deferred"]
                        and not (ticket or rebind_profile or retire_ticket or state.get("stop")),
                        "只可单独解除指定任务的暂缓，请先核对待回报动作或其他阻塞。")
            require(not state.get("retired"), "旧动作已终止，不能重放。请核实当前授权后另起一轮。")
            require(state["identity"] == identity, "分支、提交或暂存区已变化，请重新核实授权边界。")
            if retire_ticket:
                require(ticket and not rebind_profile and project["issues"] in ([], [LOCAL_CONFLICT]) and project["boundary"]
                        and state["directory"] == project["directory"] and state["boundary"] != project["boundary"],
                        "仅可在同一功能的原验收或实施授权已变化时终止旧票据。")
                # Record a non-acceptance against the original authority. Do not
                # adopt new inputs, discard worker output or dispatch new work.
                facts = text(evidence, "原执行者已退出、候选结果与现场差异的核对依据")
                pending = state.pop("pending")
                state["retired"] = dict(ticket=ticket, boundary=project["boundary"], fingerprint=fingerprint,
                                        trace=project["trace"], candidate=self.store.candidate(ticket).exists())
                state["events"].append(dict(action=pending["action"], step=state["steps"], at=_now(),
                                            task=pending["task"], outcome=pending["outcome"], result="blocked",
                                            summary="原验收或授权变化。终止旧动作，未接受任何结果。", evidence=facts))
                self.store.archive()
                state.update(revision=state["revision"] + 1, updated_at=_now())
                self.store.save(state)
                return self._view(state, project, fingerprint, identity)
            require(not ticket or not self.store.candidate(ticket).exists(),
                    "已保存待核对的执行结果，请先核实并按原 ticket 回报。")
            if rebind_profile is not None:
                require(not ticket and not project["issues"], "先处理未回报动作并确认当前功能。")
                _rebind(state, project, fingerprint, text(rebind_profile, "升级证据指针"), text(evidence, "核对记录"),
                        self.root / project["directory"] / "notes.md")
            self._consistent(state, project, releasing=bool(ticket))
            require(not state.get("escalation_due"), "先诊断原失败、记录验证升级并以 --rebind-profile 核对新验证包。")
            changed = state["trace"] != project["trace"] or state["fingerprint"] != fingerprint
            require(not (ticket and changed), "待回报期间已有改动，请按原 ticket 核实并回报，不能重放。")
            if stopped := state.get("blocked_task"):
                require(_tasks(project).get(stopped["id"], {}).get("status") == stopped["prior"],
                        "请先记录解除依据并回到该任务的原非终态。")
                state.pop("blocked_task")
            state["events"].append(dict(action="resume", step=state["steps"], at=_now(), task=None,
                                        outcome=None, summary="核对现场后重新评估剩余工作。", result="pass",
                                        evidence=text(evidence, "续接依据")))
            if rebind_profile:
                state["events"][-1].update(summary="已核实更严格的验证要求，保留原失败记录与执行额度。",
                                          evidence=rebind_profile + " · " + evidence)
            reassess = None if ticket else _stale_repair(
                state, snapshot(project, state, fingerprint, []), fingerprint)
            if changed:
                _invalidate(state, fingerprint)
            elif reassess:
                reassess["repair_candidate"] = _repair_candidate(reassess, fingerprint)
            if ticket and state["pending"]["action"] == "implement":
                state["work"].pop(state["pending"]["task"], None)
            # Releasing a ticket, rebinding a profile or resolving a shared
            # stop says nothing about unrelated side-effect-free deferrals.
            deferred = state["deferred"]
            if reassess:
                require(resolve_deferred is None, "先核对当前修复，再单独解除局部暂缓。")
            elif deferred and not (ticket or rebind_profile or state.get("stop")):
                if resolve_deferred is None and not changed:
                    require(len(deferred) == 1, "有多个局部暂缓，请用 --resolve-deferred 指定已解除的任务。")
                    resolve_deferred = next(iter(deferred))
                    require(_tasks(project).get(resolve_deferred, {}).get("status") not in (None, "skipped"),
                            f"原任务已替换或移除，请核对原暂缓并用 --resolve-deferred {resolve_deferred} 解除。")
                if resolve_deferred:
                    del deferred[resolve_deferred]
                    state["events"][-1].update(task=resolve_deferred,
                                               summary=f"已核实 {resolve_deferred} 的局部阻塞解除。")
            for name in ("stop", "stop_route", "stop_subject", "pending"):
                state.pop(name, None)
            self._save(state, project, fingerprint, identity)
            return self._view(state, project, fingerprint, identity)

    def claim(self, grant_ref):
        """Persist the ticket before dispatch. Do not hold the lock across agent work."""
        with self.store.locked():
            state = self._existing()
            require(state["grant"] == _grant(grant_ref), "启动依据与当前进度不一致，请核对授权。")
            project, fingerprint, identity = self._facts()
            view = self._view(state, project, fingerprint, identity)
            if view["status"] != "running":
                return None
            item = dict(view["next"], ticket=secrets.token_hex(16))
            state["pending"] = {**item, "before": _tasks(project)}
            if item["action"] in ("prepare", "implement", "verify"):
                state["pending"]["log_slot"] = _log_slot(self.root / project["directory"] / "notes.md")
            if item["action"] in ("review", "memory", "replan", "assess", "review-freshness", "repair"):
                records = _records(self.root / project["directory"] / "notes.md")
                state["pending"]["anchors"] = {k: _digest(v) for k, v in records.items()}
            state["steps"] += 1
            if item["action"] == "repair":
                state["repairs"] += 1
            self._save(state, project, fingerprint, identity)
            return {
                **item, "directory": project["directory"], "goal": project["goal"],
                "context": project["context"], "plan": project["active_plan"],
                "outcomes": view["outcomes"], "tasks": view["tasks"],
                "previous": state["events"][-1] if state["events"] else None,
                "proof": state["work"].get(item["task"]),
                "finding": state.get("finding"),
                "recheck": state["rechecks"].get("final-review/None" if item["action"] == "review-freshness"
                                                else f"{item['action']}/{item['task']}"),
                "verification": state.get("verify-feature"), "review": state.get("final-review"),
                "step": state["steps"], "max_steps": state["max_steps"],
            }

    def finish(self, report, *, grant_ref=None):
        """Accept exactly one report against the live project, or keep the ticket open."""
        with self.store.locked():
            state = self._existing()
            if grant_ref is not None:
                require(state["grant"] == _grant(grant_ref), "回报的授权依据不一致。")
            item = state.get("pending")
            require(item and isinstance(report, dict) and item["ticket"] == report.get("ticket"),
                    "没有匹配的待回报动作，拒绝重复或过期的结果。")
            project, fingerprint, identity = self._facts()
            self._consistent(state, project)
            require(identity == state["identity"], "执行中分支、提交或暂存区发生变化。")
            event = dict(step=state["steps"], at=_now(), action=item["action"], task=item["task"],
                         outcome=item["outcome"], result=report.get("result"),
                         summary=text(report.get("summary"), "结果说明"),
                         evidence=text(report.get("evidence"), "证据"))
            self._apply(state, project, fingerprint, item, report, event)
            if state["notes_digest"] != project["notes_digest"]:
                records = _records(self.root / project["directory"] / "notes.md")
                for prior in state["events"]:
                    if "record_digest" in prior:
                        require(prior["record_digest"] == _digest(records.get(prior["evidence"], "")),
                                "原复核裁定记录已变化或不唯一，请恢复依据并核对实际结论。")
                for key, work in state["work"].items():
                    if work["stage"] == "proved":
                        _recorded(records, work["evidence"], key, work["verified_by"],
                                  baseline=item.get("anchors") if key == item["task"] else None)
            state["events"].append(event)
            del state["pending"]
            output = self.store.candidate(item["ticket"])
            self._save(state, project, fingerprint, identity)
            # Never discard the only response until the transition is durable.
            try:
                output.unlink(missing_ok=True)
            except OSError:
                pass  # A private orphan cannot be reused by a different ticket.
            view = self._view(state, project, fingerprint, identity)
            if event["result"] == "fail":
                view.update(owner_required=True, failure_review=True)
            return view

    def _apply(self, state, project, fingerprint, item, report, event):
        action, key, result = item["action"], item["task"], event["result"]
        before, after = item["before"], _tasks(project)
        changed = state["fingerprint"] != fingerprint
        require(result in ("pass", "fail", "blocked", "deferred", "present", "restored"), "无法识别执行结果。")
        if result == "restored":
            require(action == "repair" and not changed and before == after,
                    "只有主管核实的环境恢复可以在实现不变时转入原项复验。")
            event["record_digest"] = _recorded(
                _records(self.root / project["directory"] / "notes.md"), event["evidence"],
                key, "environment-restored", state["work"][key]["evidence"], event["summary"],
                baseline=item["anchors"])
        if result == "present":
            adopted = action == "repair" and state["work"].get(key, {}).get("repair_candidate") == fingerprint
            require(not changed and (action == "implement" or adopted),
                    "仅可接手未改动的现有实现或主管续接时核对过的修复。")
        require(not changed or action in ("implement", "repair"), "只允许实施和修复动作修改代码。")
        require(state["plan_digest"] == project["plan_digest"] or action in ("replan", "prepare"),
                "只有补齐缺口或校准计划时可以轮换计划。")
        require(state["project_digest"] == project["project_digest"] or action == "memory",
                "项目记忆只能在交接前更新。")
        if action == "final-review":
            require(state["trace"] == project["trace"], "独立复核必须只读。")
        if result == "blocked":
            _stop(state, item, before, after, report, event)
            # Remember an interrupted patch before saving its fingerprint as
            # the new baseline. The owner must resume, adopt and recheck it.
            if (action == "repair" and changed) or (action == "memory" and
                    state["binding"].get("handoff_inputs") != project["binding"]["handoff_inputs"]):
                _invalidate(state, fingerprint, repaired_task=key)
            return
        require(report.get("scope") == "within-approved-boundary", "范围未确定，必须阻塞并交由主管判断。")
        if result == "deferred":
            require(key and action in ("prepare", "implement", "verify") and not changed
                    and (state["trace"] == project["trace"] or _helper_only(
                        self.root / project["directory"] / "notes.md", state, project, item)),
                    "只可暂缓无副作用的局部问题。")
            state["deferred"][key] = event["summary"]
            return
        check_key = f"{action}/{key}"
        if previous := state["rechecks"].pop(check_key, None):
            require(type(report.get("recheck")) is int and report["recheck"] == previous["step"],
                    "补上原失败项的复验并指明对应的 recheck 步号。")
            event["recheck"] = previous["step"]
        if result == "fail":
            require(before == after or _withdrawn_review(item, before, after),
                    "失败时只可将本任务退回或保留在 review 并标记旧评审已失效，保留原证据和验证要求。")
            state["rechecks"][check_key] = event
            if previous:
                state["stop_route"] = "diagnose"
                state["escalation_due"] = True
                state["stop"] = "复验再次失败。先诊断原因并核对验证等级，不得直接重试。" + event["summary"]
            if action in ("verify-feature", "final-review"):
                # Keep the failed tree private and bound to the original step.
                # A held review can coexist with a later verification failure.
                state.setdefault("finding_inputs", {})[str(event["step"])] = fingerprint
                state["finding"] = event
                return
            require(action in ("verify", "review"), "本阶段不能自行重试，请回报阻塞原因。")
            state["work"][key] = {"stage": "failed", "evidence": event["evidence"],
                                   "failed_fingerprint": fingerprint}
            return
        if action == "replan":
            ac = item["outcome"]
            require(result == "pass" and before.keys() <= after.keys()
                    and all(after[k] == {**t, "outcomes": after[k]["outcomes"]}
                            and set(after[k]["outcomes"]) in (set(t["outcomes"]), set(t["outcomes"]) | {ac})
                            for k, t in before.items())
                    and any(ac in task["outcomes"] for task in after.values()),
                    f"调整分工不能遗漏旧任务或验收项，缺口 {ac} 尚未补齐。")
            for task_id, task in after.items():
                if task_id in before and task == before[task_id]:
                    continue  # Preserve approved scope removals, including their original Mode.
                require(task["mode"] == "Agent-ready" and task["status"] != "skipped"
                        and ac in task["outcomes"] and (task_id in before or task["status"] == "todo"),
                        "只可将验收补给范围内的自主任务。新增任务须尚未开始。")
            anchor = "notes.md#gate drift assessments"
            entry = _records(self.root / project["directory"] / "notes.md").get(anchor, "")
            require(_digest(entry) != item["anchors"].get(anchor) and "within-approved-boundary" in entry
                    and re.search(rf"(?<!\w){ac}(?!\w)", entry),
                    f"请在 notes.md 的 Gate Drift Assessments 中记录 {ac} 的范围核对结果。")
            return

        require(before.keys() == after.keys(), "任务增减必须先核对验收覆盖。")
        for task_id, task in after.items():
            if key == task_id and action == "verify" and result == "pass":
                allowed = {before[key]["status"]}
                if before[key]["status"] in ("in-progress", "done"):
                    allowed.add("review")
                require(_withdrawn_review(item, before, after) or (task["status"] in allowed and
                        task == {**before[key], "status": task["status"], "evidence": task["evidence"]}),
                        "验证通过后只能更新验证指针和进入 review，不能自行完成任务。")
            elif key == task_id and action in ("implement", "repair", "review"):
                require(all(task.get(k) == before[key].get(k) for k in
                            ("mode", "outcomes", "stories", "title", "depends_on", "requirements")), "任务范围已变化。")
            else:
                require(task == before[task_id], f"不应更改任务 {task_id}。")
        if action == "review-freshness":
            original = state["rechecks"].get("final-review/None")
            freshness = report.get("freshness")
            require(original and type(report.get("recheck")) is int and report["recheck"] == original["step"],
                    "请复验原始发现并给出对应步号。")
            require(freshness in ("current", "fresh-review-required"), "请记录修复后原复核覆盖是否仍然有效。")
            event["record_digest"] = _recorded(
                _records(self.root / project["directory"] / "notes.md"), event["evidence"],
                original["evidence"], state["verify-feature"]["evidence"], event["summary"],
                "fixed-and-verified", freshness, baseline=item["anchors"])
            event.update(freshness=freshness, recheck=original["step"])
            if freshness == "fresh-review-required":
                state["review_refresh"] = fingerprint
            else:
                state["rechecks"].pop("final-review/None")
                state["final-review"] = dict(fingerprint=fingerprint, evidence=event["evidence"])
            return
        if action == "assess":
            target = report.get("target")
            # Older checkpoints cannot prove that a fix predated assessment.
            failed_at = state.get("finding_inputs", {}).pop(str(state["finding"]["step"]), fingerprint)
            if disposition := report.get("disposition"):
                # Only an owner-validated non-blocking improvement or a disproved
                # claim may be resolved here. A failed test always needs rechecking.
                original = state["finding"]
                allowed = {"unsupported": ("rejected-as-unsupported",),
                           "non-blocking": ("deferred-improvement", "accepted-residual")}
                kind = report.get("finding_type")
                require(not target and original["action"] == "final-review"
                        and state.get("verify-feature", {}).get("fingerprint") == fingerprint
                        and isinstance(kind, str) and disposition in allowed.get(kind, ()),
                        "阻断缺陷、缺失验证或证据已过期时不可直接结案。")
                event["record_digest"] = _recorded(
                    _records(self.root / project["directory"] / "notes.md"), event["evidence"],
                    original["evidence"], disposition, event["summary"], baseline=item["anchors"])
                event.update(disposition=disposition, finding_type=kind)
                state.pop("finding")
                state["rechecks"].pop("final-review/None")
                state["final-review"] = dict(fingerprint=fingerprint, evidence=event["evidence"])
                return
            require(isinstance(target, str) and target in after and after[target]["status"] != "skipped",
                    "复核修复必须绑定范围内的现有任务。")
            notes = self.root / project["directory"] / "notes.md"
            require(state["notes_digest"] != project["notes_digest"] and
                    state["finding"]["evidence"] in visible_markdown(notes.read_text(encoding="utf-8")),
                    "请先在 notes.md 持久化实际发现与复核凭据。")
            event["task"] = target
            state.pop("finding")
            _reset_proof(state)
            work = {"stage": "failed", "evidence": event["evidence"],
                    "failed_fingerprint": failed_at, "needs_plan": not in_plan(project, after[target])}
            if candidate := _repair_candidate(work, fingerprint):
                work["repair_candidate"] = candidate
            state["work"][target] = work
            return
        if key:
            task = after[key]
            require(in_plan(project, task), f"计划尚未覆盖任务 {key}。")
            if action == "prepare":
                previous = state["work"].get(key, {})
                if previous.get("stage") in ("failed", "implemented", "tested"):
                    previous["needs_plan"] = False
                    if previous["stage"] == "tested" and previous["fingerprint"] != fingerprint:
                        previous["stage"] = "implemented"
                    return
            if action in ("implement", "repair"):
                require(task["status"] == "in-progress" or
                        (action == "repair" and task["status"] == before[key]["status"] in ("review", "done")),
                        "实施阶段不能自行标记完成。")
                require(changed or result in ("present", "restored"), "没有可验证的实现变化，请诊断或回报阻塞。")
                _reset_proof(state)
            if action == "review":
                require(task["status"] == "done" and task["current"] and task["drift"]
                        and task["evidence"] == task["review"] == event["evidence"],
                        "任务完成需要当前验证、评审指针与偏差结论。")
                require(state["notes_digest"] != project["notes_digest"], "本次评审缺少新的证据记录。")
            stage = {"prepare": "prepared", "implement": "implemented", "repair": "implemented",
                     "verify": "tested", "review": "proved"}[action]
            previous = state["work"].get(key, {})
            state["work"][key] = dict(stage=stage, fingerprint=fingerprint, evidence=event["evidence"])
            if stage == "proved":
                state["work"][key]["verified_by"] = previous["evidence"]
            return
        if action == "memory":
            old, new = state["binding"], project["binding"]
            require(old.get("handoff_inputs") == new["handoff_inputs"],
                    "交接时项目规则或索引内容已变，请先核对原验证条件。")
            require(state["notes_digest"] != project["notes_digest"] and new["next_action"]
                    and old.get("next_action") != new["next_action"],
                    "交接前须记录整体验证、复核结论并更新项目 Current Work 的 Next Suggested Action。")
            _recorded(_records(self.root / project["directory"] / "notes.md"), event["evidence"],
                      state["verify-feature"]["evidence"], state["final-review"]["evidence"],
                      baseline=item["anchors"])
        if action == "verify-feature" and state.get("held_review"):
            state["finding"] = state.pop("held_review")
        state[action] = dict(fingerprint=fingerprint, evidence=event["evidence"])

    def drive(self, grant_ref: str, worker: Callable[[dict], dict]):
        """A failed check returns to the owner before another assignment is reserved."""
        while (item := self.claim(grant_ref)) is not None:
            view = self.finish(worker(item), grant_ref=grant_ref)
            if view.get("failure_review"):
                return view
        return self.inspect()
