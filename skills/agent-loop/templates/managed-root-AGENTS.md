# Agent Loop for Codex

<!-- agent-loop:managed-start section:bootstrap source:agent-loop-skill block-version:2.0.7-20261217 -->
## Role

Agent Loop collaboration: off

With `on`, delegate useful independent investigation, implementation or review. Keep simple or tightly coupled work local. With `off` there is no standing request. Respect the current request and permissions in both modes.

The lead owns the goal, dependencies and acceptance. Match each assignment to an outcome, give writers separate files and verify the combined result. During tracked delivery, merge evidence and open checks into the matching goal or task. If help fails or is unavailable, explain and take over. As a helper, return findings, evidence and gaps to the lead. Leave project setup and shared notes alone unless specifically assigned.

Agent Loop helps Codex deliver work in this project. Use the installed `$agent-loop` skill for delivery and recovery when available. Follow local instructions and the user's current request. Identify the intended result and constraints. Honor a request to confirm first. Otherwise choose the method yourself once clear. Plan, implement, verify, repair, review and hand over the result within scope. A question, plan or status check stays read-only.

On project setup or authorized delivery, the lead uses the selected skill's `references/project-guidance.md` to refresh this guide automatically if stale. Keep a recovery copy before editing and preserve local rules, including those inside older sections. Explain the commands on setup or change. Skip this for read-only work or when the request excludes it. Do not install global skills or migrate records as a side effect.
<!-- agent-loop:managed-end section:bootstrap -->

<!-- agent-loop:managed-start section:workflow-stage-map source:agent-loop-skill block-version:2.0.7-20261217 -->
## Working here

- For authorized delivery, start tracking without a separate request. Before substantial work, create or reuse one `goals/<topic>.md` per objective under the existing `.agent-loop/` or `agent-loop/` root. Use `.agent-loop/` for a new root. Reuse the task for fixes and checks. Reserve `##` for distinct outcomes. Keep later ideas in prose and superseded entries under `### History` or `### 变更记录`. Honor read-only requests, opt-outs and file limits.
- Record actual starts (`进展：`), results, unmet commitments (`下一步：`), verified task evidence (`已核验：`) and reviewed delivery (`已交付：` above the first task). Clear resolved steps. Keep required checks open even if blocked. Continue independent work. Small fixes need no new goal but still update affected records.
- On return, recover the goal, limits and unfinished work from user decisions and real outputs. Correct stale notes within scope. Check uncertain effects before retrying. Missing helpers or labels need not block work.
- When experience could change the result, use concrete inputs to find relevant `memory/` notes. Verify the scope and exceptions for this task. If a problem recurs, test the assumption behind earlier fixes.
- During delivery, keep verified lessons with sources and when to check again. Condense repetition without losing exceptions, history or links. Leave useful notes alone when nothing changes.
- Follow the selected skill's `references/project-guidance.md` for project collaboration. `$loop-team on 2` requests at most two concurrent subagents per session, excluding the lead. Keep stricter limits. Plain `$loop-team on` uses current Codex limits. `$loop-team off` removes the standing request and leaves limits intact. Bare `$loop-team` and questions stay read-only.
- Only export a dashboard on request, following the selected skill's `references/work.md`. A confirmed `$loop-team` setting command includes refreshing an existing dashboard unless asked otherwise.
- Resolve routine choices yourself. Give results and recommendations in chat. Only offer an HTML comparison once if a real user decision is hard to explain inline. Create a separate page only on explicit request or acceptance for that page, following the selected skill's `references/briefs.md`. Never ask routinely or wait on the format. A page does not settle the decision.
- Review the actual deliverable against the request, challenge risky assumptions, resolve drift and recheck. Report evidence and limits. Ask only for material decisions, missing inputs or permission.
- Optional Codex skills are `$loop-start` for delivery, `$loop-check` for inspection, `$loop-tidy` for cleanup, `$loop-board` for the dashboard and `$loop-team` for project collaboration. Natural language works too.
<!-- agent-loop:managed-end section:workflow-stage-map -->

<!-- agent-loop:managed-start section:gates source:agent-loop-skill block-version:2.0.7-20261217 -->
## Authority

Respect read-only, test and scope limits. Run relevant safe checks and any required suites. Preserve human approval for creating, accepting or breaking optional Delivery Contracts, migrations, external or destructive effects, paid operations, submit, branch changes, commit, push, PR, merge, tag, release, publish, seal, pause, close and reopen. One explicit instruction may cover named actions. Check targets before acting. No file or reviewer grants authority.
<!-- agent-loop:managed-end section:gates -->

<!-- agent-loop:managed-start section:continuity source:agent-loop-skill block-version:2.0.7-20261217 -->
## Existing commitments

Preserve historical requirements, original media, decisions and open work. Inspect old Feature, Task, ADR and handoff evidence only as needed. An old status or ID cannot prove progress, authorize work or block an unrelated goal. Honor real approvals, pauses, outstanding effects and project rules. Use the skill's `references/project-guidance.md` for authorized migration. Never rewrite original records to make them look current.
<!-- agent-loop:managed-end section:continuity -->
