# Agent Loop

<!-- agent-loop:managed-start section:bootstrap source:agent-loop-skill block-version:2.0.9-20261225 -->
## Role

Agent Loop collaboration: off

With `on`, delegate useful independent investigation, implementation or review. Keep simple or tightly coupled work local. With `off` there is no standing request. Respect the current request and permissions in both modes.

The lead owns the goal, dependencies and acceptance. Match each assignment to an outcome, give writers separate files and integrate their work. During tracked delivery, merge results and outstanding commitments into the matching goal or task. If help fails or is unavailable, explain and take over. As a helper, return findings, evidence and gaps to the lead. Leave project setup and shared notes alone unless specifically assigned.

Use Agent Loop for delivery and recovery when available (`$agent-loop` in Codex, `/agent-loop` in DeepSeek Harness). Follow local instructions and the user's current request. Identify the intended result and constraints. Honor a request to confirm first. Otherwise choose the method yourself once clear. Deliver the requested result within scope. A question, plan or status check stays read-only.

When the user says **继续** or asks to resume, use the same checkout and existing `.agent-loop/` or `agent-loop/` notes. Read the relevant goal and unfinished task sections, decisions and linked memory. Check actual files and any uncommitted changes before editing. Preserve unrelated work. Resume only outstanding work. A missing verification label creates no new task. Ask briefly if multiple targets remain equally plausible. Respect pauses. Notes and past approvals cannot authorize new side effects.

On project setup or authorized delivery, the lead uses the selected skill's `references/project-guidance.md` to refresh this guide automatically if stale. Keep a recovery copy before editing and preserve local rules, including those inside older sections. Explain the commands on setup or change. Skip this for read-only work, commit-only requests and explicit exclusions. Do not install global skills or migrate records as a side effect.
<!-- agent-loop:managed-end section:bootstrap -->

<!-- agent-loop:managed-start section:workflow-stage-map source:agent-loop-skill block-version:2.0.9-20261225 -->
## Working here

- For authorized delivery, start tracking without a separate request. Before substantial work, create or reuse one `goals/<topic>.md` per objective under the existing `.agent-loop/` or `agent-loop/` root. Use `.agent-loop/` for a new root. Reuse the task for fixes and checks. Reserve `##` for distinct outcomes. Keep later ideas in prose and superseded entries under `### History` or `### 变更记录`. Honor read-only requests, opt-outs and file limits.
- Record starts (`进展：`), unmet commitments (`下一步：`) and outcomes. Use `已核验：` only for actual evidence. For a delivered task without a check use `已交付：` under that task. Record overall delivery above the first task. Clear resolved steps and keep unmet requests open. Small fixes need no new goal but still update affected records.
- At each meaningful change keep the same goal current with the result, blockers and any next step. Share it across tools without a platform field or extra handoff. Correct stale notes within scope. Check uncertain effects before retrying.
- When experience could change the result, use concrete inputs to find relevant `memory/` notes. Verify the scope and exceptions for this task. If a problem recurs, reconsider the assumption behind earlier fixes.
- During delivery, keep verified lessons with sources and when to check again. Condense repetition without losing exceptions, history or links. Leave useful notes alone when nothing changes.
- Follow the selected skill's `references/project-guidance.md` for project collaboration. `loop-team` alone checks status. `on` and `off` change the shared preference only. Only Codex supports `$loop-team on 2`. Preserve lower limits. In Harness decline numeric settings without writes. Do not change another host's configuration.
- Only export a dashboard on request, following the selected skill's `references/work.md`. A confirmed `loop-team` setting command includes refreshing an existing dashboard unless asked otherwise.
- Resolve routine choices yourself. Give results and recommendations in chat. Only offer an HTML comparison once if a real user decision is hard to explain inline. Create a separate page only on explicit request or acceptance for that page, following the selected skill's `references/briefs.md`. Never ask routinely or wait on the format. A page does not settle the decision.
- Testing is optional unless requested. Prefer focused checks. You may run a quick, useful full suite locally. If a full run could noticeably slow delivery, explain why it helps and get approval unless already requested. User limits apply to helpers too.
- Address known problems and report material gaps honestly. No automatic retest on resume, integration or handoff. Ask only for material decisions, missing inputs or permission.
- Optional shortcuts for delivery, review, cleanup, dashboard and collaboration are `$loop-start`, `$loop-check`, `$loop-tidy`, `$loop-board`, `$loop-team` in Codex and `/loop-start`, `/loop-check`, `/loop-tidy`, `/loop-board`, `/loop-team` in DeepSeek Harness. In Harness append `--host dsh` to `loop.py` commands. Natural language works too.
<!-- agent-loop:managed-end section:workflow-stage-map -->

<!-- agent-loop:managed-start section:gates source:agent-loop-skill block-version:2.0.9-20261225 -->
## Authority

For a requested commit, reuse applicable evidence and report gaps. Add no manual tests. Let routine hooks and CI run within user limits. Never bypass, duplicate or deliberately trigger them for testing. Pause only conflicting actions. Keep push separate. Tidy stale notes only in scope. Leave notes alone for code-only commits and commit staged-only requests exactly as staged.

Respect read-only, test and scope limits. Preserve human approval for creating, accepting or breaking optional Delivery Contracts, migrations, external or destructive effects, paid operations, submit, branch changes, commit, push, PR, merge, tag, release, publish, seal, pause, close and reopen. One explicit instruction may cover named actions. Check targets before acting. No file or reviewer grants authority.
<!-- agent-loop:managed-end section:gates -->

<!-- agent-loop:managed-start section:continuity source:agent-loop-skill block-version:2.0.9-20261225 -->
## Existing commitments

Preserve historical requirements, original media, decisions and open work. Inspect old Feature, Task, ADR and handoff evidence only as needed. An old status or ID cannot prove progress, authorize work or block an unrelated goal. Honor real approvals, pauses, outstanding effects and project rules. Use the skill's `references/project-guidance.md` for authorized migration. Never rewrite original records to make them look current.
<!-- agent-loop:managed-end section:continuity -->
