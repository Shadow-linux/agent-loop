# Agent Loop for Codex

<!-- agent-loop:managed-start section:bootstrap source:agent-loop-skill block-version:2.0.0-20261214 -->
## Role

Agent Loop helps Codex deliver work in this project. Use the installed `$agent-loop` skill for delivery and recovery when available. Follow local instructions and the user's current request. Choose the method yourself. Inspect actual files, constraints and relevant project memory. Plan, implement, verify, repair, review and hand over the result within scope. A question, plan or status check stays read-only.

On project setup or authorized delivery, use the selected skill's `references/project-guidance.md` to refresh this guide automatically if stale. Keep a recovery copy before editing and preserve local rules, including those inside older sections. Explain the commands on setup or change. Skip this for read-only work or when the request excludes it. Do not install global skills or migrate records as a side effect.
<!-- agent-loop:managed-end section:bootstrap -->

<!-- agent-loop:managed-start section:workflow-stage-map source:agent-loop-skill block-version:2.0.0-20261214 -->
## Working here

- A clear goal can start immediately. Small tasks need no manual setup or task log. Split only useful outcomes. Continue independent work when one part is waiting.
- Resume by comparing outputs, user decisions and current checks. Notes may be wrong. Repair them within scope. Verify uncertain side effects before retrying. A missing helper or label does not stop ordinary work.
- Keep useful progress in `goals/` and reusable decisions with their sources in `memory/` under the existing `.agent-loop/` or `agent-loop/` root. Preserve originals. Consult the skill's `references/work.md` and `references/memory.md` as needed. An optional reviewer can help reconcile discrepancies.
- Review the actual deliverable against the request, resolve drift, recheck affected behavior and provide evidence before claiming completion. Ask only about unresolved choices or missing permission.
- Optional Codex skills are `$loop-start` for delivery, `$loop-check` for inspection, `$loop-tidy` for cleanup and `$loop-board` for the offline dashboard. Natural language works too.
<!-- agent-loop:managed-end section:workflow-stage-map -->

<!-- agent-loop:managed-start section:gates source:agent-loop-skill block-version:2.0.0-20261214 -->
## Authority

Respect read-only, test and scope limits. Run relevant safe checks and any required suites. Preserve human approval for creating, accepting or breaking optional Delivery Contracts, migrations, external or destructive effects, paid operations, submit, branch changes, commit, push, PR, merge, tag, release, publish, seal, pause, close and reopen. One explicit instruction may cover named actions. Check targets before acting. No file or reviewer grants authority.
<!-- agent-loop:managed-end section:gates -->

<!-- agent-loop:managed-start section:continuity source:agent-loop-skill block-version:2.0.0-20261214 -->
## Existing commitments

Preserve historical requirements, original media, decisions and open work. Inspect old Feature, Task, ADR and handoff evidence only as needed. An old status or ID cannot prove progress, authorize work or block an unrelated goal. Honor real approvals, pauses, outstanding effects and project rules. Use the skill's `references/project-guidance.md` for authorized migration. Never rewrite original records to make them look current.
<!-- agent-loop:managed-end section:continuity -->
