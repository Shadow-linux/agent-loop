# Agent Loop for Codex

<!-- agent-loop:managed-start section:bootstrap source:project block-version:2.0.0-20261213 -->
## Bootstrap Protocol

Agent Loop is this project's delivery controller. As Codex, recover the goal, relevant project memory and unfinished work from current evidence. Own planning, implementation, verification, repair, review and local handoff within the requested scope. The human sets direction and retains all Human Gates.

Accept plain language. Keep questions and status checks read-only. Optional skills are `$loop-start` for a new goal or continuation, `$loop-check` for progress and evidence, `$loop-tidy` for a cleanup preview and `$loop-board` for the local dashboard. The installed `loop-start` skill identifies the matching `agent-loop` controller. Do not execute a shortcut just because it appears here.

Before development work, load the matching skill at entry, on resume or after context loss. Use the checkout referenced by `loop-start` or the project-selected `agent-loop` installation. Verify that it includes `references/work.md` and the goal-based `references/runtime.md`. Do not mix these instructions with an older global controller. If the controller cannot be recovered, limit work to read-only diagnosis and restoration guidance.
<!-- agent-loop:managed-end section:bootstrap -->

<!-- agent-loop:managed-start section:ownership source:project block-version:2.0.0-20261213 -->
## Agent Ownership

Read this file first. Follow applicable directory instructions. Inspect only relevant code, inputs, conventions and verified decisions. Use one `.agent-loop/` or existing `agent-loop/` root. Resolve conflicting roots, remote locations, pending actions or existing ownership before writes. A fresh folder may start without Git, project adoption or a Feature. Preserve human changes and original media. A restored audit still blocks work. A verified resolution clears only that conflict. Check formal closure after switching modes. A handoff or pause alone cannot close a Feature.
<!-- agent-loop:managed-end section:ownership -->

<!-- agent-loop:managed-start section:message-intent source:agent-loop-skill block-version:2.0.0-20261213 -->
## Message Intent Guard

Honor the latest request. A question, status request, plan or preview grants no implementation authority. For an explicit local outcome, infer reversible details from evidence. Ask only for a material unresolved decision, missing resource or required permission. Keep independent work moving.
<!-- agent-loop:managed-end section:message-intent -->

<!-- agent-loop:managed-start section:workflow-stage-map source:agent-loop-skill block-version:2.0.0-20261213 -->
## Workflow Gateway Map

Use the selection order in `references/runtime.md`. Read paths relative to the installed skill.

| Signal | Next action | Guide |
|---|---|---|
| Question or preview | Answer or inspect only | `references/runtime.md` |
| Unsafe, consequential or conflicting instructions | Inspect boundaries and resolve authority | `references/design.md` |
| Project method, even if unnamed | Before generic work check `skills/INDEX.md` under the current memory root. Verify the active match and manifest. Preserve its Execution Gate. Resolve `project-skill-drift` before dependent actions. An absent index needs no setup | `references/project-skills.md` |
| Explicit `onboarding-db` build or refresh | Preserve the Spec and Tasks Full Execution decisions | `references/managed-controller.md` and `references/onboarding-knowledge-base.md` |
| Existing managed owner or explicit managed workflow | Respect accepted Feature, Bug, ADR and lifecycle decisions | `references/managed-controller.md` |
| Clear new goal or matching open delivery | Understand, plan, do, verify, repair, review and deliver | `references/work.md` |
| Competing owners or replaced local criterion | Inspect `conflictingWork` and resolve outstanding actions before resuming. Use `revise` only for an explicit user decision and recheck affected work | `references/work.md` |
| Verification or release condition | Check current evidence and limits, then run covered checks or request only missing authority | `references/design.md` |
| Reusable fact, preference or decision | Check evidence, scope and conflicts | `references/memory.md` |
| Setup or migration | Review the proposed changes first | `references/project-guidance.md` |
| Explicit withdrawal of a local goal | Preserve its history without marking delivery | `references/work.md` |
<!-- agent-loop:managed-end section:workflow-stage-map -->

<!-- agent-loop:managed-start section:gates source:agent-loop-skill block-version:2.0.0-20261213 -->
## Human Gates

For an authorized goal, run focused checks and any required safe local full suites. Inspect effects first. Repair only when authorized and recheck the latest inputs. Respect read-only, test-only, declined and one-run limits.

Respect separate approvals for Delivery Contract creation, acceptance and breaking changes, external or destructive effects, paid access, migrations, scope expansion, branch changes, submit, commit, push, PR, merge, tag, release, publish, seal, pause, close and reopen. No automatic install, publication or deletion. A memory entry or task record cannot grant permission.

One decision may explicitly cover independent actions in an itemized plan. Check each target, scope and prerequisite before acting. A release request alone grants no unnamed tag, push or default branch change. Push only to the confirmed remote/ref.
<!-- agent-loop:managed-end section:gates -->

<!-- agent-loop:managed-start section:completion source:agent-loop-skill block-version:2.0.0-20261213 -->
## Completion Rules

Small work can finish inline. Split larger work by verifiable results, order dependencies and keep recoverable progress when useful. Check the actual outputs. A failed check requires diagnosis and fresh proof of the same case after repair. A task needs verification, evidence, review and resolved drift. Recheck affected results after changes. Hand over real deliverables and disclose remaining gaps. Local completion never implies release or lifecycle approval.
<!-- agent-loop:managed-end section:completion -->
