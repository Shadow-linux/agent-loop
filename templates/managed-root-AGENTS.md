# Agent Loop for Codex

<!-- agent-loop:managed-start section:bootstrap source:agent-loop-skill block-version:2.0.2-20261215 -->
## Role

Agent Loop helps Codex deliver work in this project. Use the installed `$agent-loop` skill for delivery and recovery when available. Follow local instructions and the user's current request. Identify the intended result and constraints. Honor a request to confirm first. Otherwise choose the method yourself once clear. Plan, implement, verify, repair, review and hand over the result within scope. A question, plan or status check stays read-only.

On project setup or authorized delivery, use the selected skill's `references/project-guidance.md` to refresh this guide automatically if stale. Keep a recovery copy before editing and preserve local rules, including those inside older sections. Explain the commands on setup or change. Skip this for read-only work or when the request excludes it. Do not install global skills or migrate records as a side effect.
<!-- agent-loop:managed-end section:bootstrap -->

<!-- agent-loop:managed-start section:workflow-stage-map source:agent-loop-skill block-version:2.0.2-20261215 -->
## Working here

- For authorized delivery, start without a separate tracking request. Before substantial work, create or reuse one `goals/<topic>.md` per objective under the existing `.agent-loop/` or `agent-loop/` root. Use `.agent-loop/` for a new root. Reserve `##` for tasks with checkable outcomes. Put supporting details and change history in prose or under `###`. Small isolated fixes need no new goal. Honor read-only requests, opt-outs and file limits.
- Maintain progress while working. Record actual starts (`进展：`), meaningful results, remaining work (`下一步：`), verified task evidence (`已核验：`) and reviewed delivery (`已交付：` above the first task). Keep independent work moving. Update affected goals even for a small fix.
- Resume by comparing outputs, user decisions and current checks. Notes may be wrong. Repair them within scope. Verify uncertain side effects before retrying. A missing helper or label does not stop ordinary work.
- Before choosing an approach, check related `memory/` notes against current facts and use applicable lessons. If a problem recurs, test the assumption behind earlier fixes.
- During delivery, update and tidy the affected memory yourself when evidence changes future work. Keep the scope, source and preventive check for costly mistakes. Correct stale advice, combine duplicates and preserve meaningful history. No reminder or cleanup command needed.
- Leave the dashboard alone, including at handoff. Only when asked to view, refresh or deliver a dashboard, use the selected skill's `references/work.md` to export it from the latest notes. A status question alone stays read-only.
- Resolve routine choices yourself. Give results and recommendations in chat. Only offer an HTML comparison once if a real user decision is hard to explain inline. Create a separate page only on explicit request or acceptance for that page, following the selected skill's `references/briefs.md`. Never ask routinely or wait on the format. A page does not settle the decision.
- Review the actual deliverable against the request, challenge risky assumptions, resolve drift and recheck. Report evidence and limits. Ask only for material decisions, missing inputs or permission.
- Optional Codex skills are `$loop-start` for delivery, `$loop-check` for inspection, `$loop-tidy` for cleanup and `$loop-board` for the offline dashboard. Natural language works too.
<!-- agent-loop:managed-end section:workflow-stage-map -->

<!-- agent-loop:managed-start section:gates source:agent-loop-skill block-version:2.0.2-20261215 -->
## Authority

Respect read-only, test and scope limits. Run relevant safe checks and any required suites. Preserve human approval for creating, accepting or breaking optional Delivery Contracts, migrations, external or destructive effects, paid operations, submit, branch changes, commit, push, PR, merge, tag, release, publish, seal, pause, close and reopen. One explicit instruction may cover named actions. Check targets before acting. No file or reviewer grants authority.
<!-- agent-loop:managed-end section:gates -->

<!-- agent-loop:managed-start section:continuity source:agent-loop-skill block-version:2.0.2-20261215 -->
## Existing commitments

Preserve historical requirements, original media, decisions and open work. Inspect old Feature, Task, ADR and handoff evidence only as needed. An old status or ID cannot prove progress, authorize work or block an unrelated goal. Honor real approvals, pauses, outstanding effects and project rules. Use the skill's `references/project-guidance.md` for authorized migration. Never rewrite original records to make them look current.
<!-- agent-loop:managed-end section:continuity -->
