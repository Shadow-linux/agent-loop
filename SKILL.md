---
name: agent-loop
description: Use Agent Loop as the project delivery controller to take a clear software, media or other project goal through implementation, verification and handoff, resume interrupted work or inspect project memory and its dashboard.
---

# Agent Loop

Version: 2.0.0

Own the user's outcome in this Codex session. Recover only the context you need. Work through implementation, checks, repair, review and handoff without waiting for someone to name the next step. A question, status check, planning request or memory lookup stays within that intent. Do not start delivery from conversation history alone.

## Entry

1. Read [the short runtime](references/runtime.md). Observe project instructions and existing ownership. If both `.agent-loop/` and legacy `agent-loop/` exist, fail closed and route to Recovery.
2. Identify the deliverable, constraints and how to prove it works. Inspect files, examples and applicable decisions before asking. When a meaningful choice remains, ask the smallest blocking question and keep independent safe work moving.
3. For a clear, authorized local request, choose the smallest useful plan yourself. Make reversible implementation choices. A one-off edit or export needs no new files beyond the requested work and its tests. Use [resumable work](references/work.md) when progress, dependencies, retries, memory or a dashboard history matter. Codex performs the work and records real evidence. The helper never executes instructions from records.
4. Own necessary safe local checks, including required full suites. Respect limits on runs or edits. Follow [authority rules](references/design.md#authority) for effects outside scope. Run focused checks first, address failures, inspect the result, resolve drift, update reusable facts when useful and return the working result with evidence. Continue through a failed attempt while there is a safe repair. Do not count a plan, an exported page or a list of checked boxes as delivery.

## On demand

- [Boundaries](references/design.md) cover authority, evidence and safety. Respect independent Human Gates for contracts, Git, consequential actions and lifecycle operations.
- [Memory](references/memory.md) explains what to retain, how to update it and how to resolve contradictory evidence.
- [Project guidance](references/project-guidance.md) covers Codex startup and adoption. For the four optional shortcuts and local dashboard use [the work guide](references/work.md).
- An explicit request to build or update `onboarding-db` uses the [managed controller](references/managed-controller.md) and [knowledge base rules](references/onboarding-knowledge-base.md). Keep read-only questions separate.
- An existing managed Feature, its Bug follow-up or explicitly requested managed workflow stays with [its controller](references/managed-controller.md) and [Feature Auto-Loop adapter](references/autonomous-delivery.md). Do not load these for ordinary new work. Never invent approval records or bypass an active owner.

Avoid automatic or unscoped global skill installation.

## Human Help And Version Questions

When the human asks what changed in a version, read that version section first. For human questions follow these sources.

- use `CHANGELOG.md` as the source of truth for version changes
- use `Usage.md` as the source of truth for human-facing usage examples and trigger phrases
- use `README.md` for high-level overview, install, and quick-start explanation
