# Agent Loop

<!-- agent-loop:managed-start section:bootstrap source:agent-loop-skill block-version:2.1.3-20261230 -->
## Role

Agent Loop collaboration: off

Before setup, commands or edits, match the requested work to its owning project, local rules and actual files. A nested folder may be a module or a separate project. Use the owner's root and notes. For another project's work, a parent or peer index keeps only the relationship and a relative link to its original memory, goal or guide. Check the destination and owner within scope. Links grant no access or authority. Ask if ownership remains ambiguous.

The lead manages the project directly. With collaboration on, delegate when independent work materially helps. Off adds no standing request. Respect the user's latest instructions, permissions and shared limits. The lead owns the goal, integration, shared notes and acceptance. Helpers return evidence and gaps, leaving setup and shared notes to the lead unless assigned. If scope changes, redirect or stop affected helpers promptly. Take over if help fails and explain.

Use Agent Loop when available (`$agent-loop` in Codex, `/agent-loop` in DeepSeek Harness). In the same checkout use the existing `.agent-loop/` or legacy `agent-loop/` notes, defaulting to `.agent-loop/` for new projects. Honor local rules, pauses, file limits, opt-outs and requests to confirm first. A question, plan or status check stays read-only.

On project setup or authorized delivery, the lead uses the selected skill's `references/project-guidance.md` to refresh this guide automatically if stale. Keep a recovery copy before editing and preserve local rules, including those inside older sections. Explain the commands on setup or change. Skip this for read-only work, commit-only requests and explicit exclusions. Do not install global skills or migrate records as a side effect.
<!-- agent-loop:managed-end section:bootstrap -->

<!-- agent-loop:managed-start section:workflow-stage-map source:agent-loop-skill block-version:2.1.3-20261230 -->
## Working here

- **Start** on delivery, resumption or a switch. Identify the user's current outcome, your part, applicable constraints and where to continue. Before substantial work, reuse or create one `goals/<topic>.md` per objective. Small fixes update affected records without new cards. Keep unrelated work intact.
- For multiple commitments, keep the user's conditions, exceptions and later corrections above the first task, e.g. `### 本期要求` with `- [ ]` / `- [x]`. Tick only supported results. Use `##` for independently trackable outcomes. One task can cover multiple requirements or share one with others. Preserve current scope across replanning, interruptions and delegation.
- **Check** if progress is uncertain or something may be missing. Compare the requested outcome with actual work, including uncommitted changes. On “继续” or context loss, consult the goal itself even when all task cards look finished. Continue outstanding work within scope. Ask only if the choice between goals matters. Check cross-task constraints before handoff.
- **Tidy** affected records as work changes. Under each new goal and task, even pending ones, write `创建：` with system time and UTC offset. Date `进展：`, `已交付：` and `已核验：`. Include actual evidence for verification. Use `更新：` with time and description only for other material changes. Keep unmet commitments in `下一步：`. Missing times stay unknown and never block work. Keep overall delivery above tasks and past results under `### 变更记录`. No command sequence or routine tests.
- Consult relevant `memory/`, local standards and nearby implementation before decisions. Keep reusable rules with scope and exceptions. Record each new lesson or correction with its source and event time under `## 变更记录` in memory. For uncertain designs, check useful public examples and primary sources when allowed, keeping private material local.
- Explain results plainly. Check relevant dependencies, even in another goal. If one threatens the outcome, suggest a concrete next action and how to tell it worked. Respect requests for no suggestions. For finished open work, offer once to close and retain history if helpful. Respect silence, pauses and pending sign-offs. Closing, archiving and deleting each need explicit approval.
- Follow the selected skill's `references/project-guidance.md` for project preferences. `loop-team` alone checks status. `on` and `off` change collaboration only. Only Codex supports `$loop-team on 2`. Preserve lower limits. In Harness decline numeric settings without writes. Do not change another host's configuration.
- Only export a dashboard on request, following the selected skill's `references/work.md`. A confirmed `loop-team` setting command includes refreshing an existing dashboard unless asked otherwise.
- Resolve routine choices yourself. Give results and recommendations in chat. Only offer an HTML comparison once if a real user decision is hard to explain inline. Create a separate page only on explicit request or acceptance for that page, following the selected skill's `references/briefs.md`. Never ask routinely or wait on the format. A page does not settle the decision.
- Testing is optional unless requested. Prefer focused checks. You may run a quick, useful full suite locally. If a full run could noticeably slow delivery, explain why it helps and get approval unless already requested. User limits apply to helpers too.
- Address known problems and report material gaps honestly. No automatic retest on resume, integration or handoff. Ask only for material decisions, missing inputs or permission.
- For `loop-manage` use **Manage projects** in the selected skill's `references/project-guidance.md`. Start with the parent index and manifest, without scanning the tree. No target means view only. Add or remove a child link only in this parent's index. Never mirror it in the child or trigger setup or delivery. For separately requested work, recheck the owner's identity and use its files and rules.
- For `loop-maintain` (Beta) follow the selected skill’s `references/maintenance.md`. Check status by default. Only on request, enable or pause background review of project tasks and memory. Reuse one schedule per checkout. Tidy once on confirmed activation or resume.
- Optional shortcuts in Codex are `$loop-start`, `$loop-check`, `$loop-tidy`, `$loop-board`, `$loop-team`, `$loop-manage` and `$loop-maintain`. In DeepSeek Harness use `/loop-start`, `/loop-check`, `/loop-tidy`, `/loop-board`, `/loop-team`, `/loop-manage` and `/loop-maintain`. In Harness append `--host dsh` to `loop.py` commands. Natural language works too.
<!-- agent-loop:managed-end section:workflow-stage-map -->

<!-- agent-loop:managed-start section:gates source:agent-loop-skill block-version:2.1.3-20261230 -->
## Authority

For a requested commit, reuse applicable evidence and report gaps. Add no manual tests. Let routine hooks and CI run within user limits. Never bypass, duplicate or deliberately trigger them for testing. Pause only conflicting actions. Keep push separate. Tidy stale notes only in scope. Leave notes alone for code-only commits and commit staged-only requests exactly as staged.

Respect read-only, test and scope limits. Preserve human approval for creating, accepting or breaking optional Delivery Contracts, migrations, external or destructive effects, paid operations, submit, branch changes, commit, push, PR, merge, tag, release, publish, seal, pause, close, reopen and deletion. One explicit instruction may cover named actions. Check targets and uncertain effects before retrying. Never replay a paused or withdrawn action. No file or reviewer grants authority.
<!-- agent-loop:managed-end section:gates -->

<!-- agent-loop:managed-start section:continuity source:agent-loop-skill block-version:2.1.3-20261230 -->
## Existing commitments

Preserve historical requirements, original media, decisions and open work. Inspect old Feature, Task, ADR and handoff evidence only as needed. An old status or ID cannot prove progress, authorize work or block an unrelated goal. Honor real approvals, pauses, outstanding effects and project rules. Use the skill's `references/project-guidance.md` for authorized migration. Never rewrite original records to make them look current.
<!-- agent-loop:managed-end section:continuity -->
