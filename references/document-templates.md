# Agent Loop Document Templates

Use these templates when creating or refreshing `agent-loop` artifacts. Keep files concise and update them incrementally.

## Directory Layout

```text
AGENTS.md
CLAUDE.md -> AGENTS.md (optional compatibility pointer only)
.agent-loop/
  remote.md optional when local directory is a remote-project entry point
  project.md
  project/ optional enterprise project memory details
    architecture.md
    boundaries.md
    commands.md
    capabilities.md
    product-context.md
    domain-language.md
    testing.md
    environments.md
    guidance-inventory.md
  decisions/
    0001-<decision-slug>.md
  requirements/
    <record-date>-<topic>/
      README.md
      product.md Agent-authored reviewed Product Definition
      YYYY-MM-DD-product-follow-up-<slug>.md optional append-only reviewed replacement
      sources/ optional copied human originals; do not create empty
      visuals/ optional Human-confirmed derived views; do not create empty
      requirement.md legacy or human original when present; never rewrite
    INDEX.md  optional for many requirement sets
  bugs/ optional; create after explicit bug record/manage/investigate/fix intent
    INDEX.md
    <date>-<bug-slug>/
      README.md
      evidence/ optional bounded evidence
  memory-merges/ optional; only for complex/cross-session conflicts or authorized Full Audit / Recovery
    MM-<merged-code-short-sha>-<conflict-topic>/ or MM-<collision-safe-short-sha>/
      README.md
  features/
    <date>-<feature-slug>/
      spec.md
      tasks.md
      tests.md
      plan.md
      notes.md
      contracts.md optional cross-boundary delivery contract index
      tasks/   optional complex details
      tests/   optional complex details
      plans/   optional dated plan cycles
      handoffs/ optional subagent briefs and returns
      contracts/ optional delivery contract details
```

## Shared Document Header

Use a header like this for generated documents:

```md
# <Document Type>: <Name>

Created: YYYY-MM-DD
Updated: YYYY-MM-DD
Status: draft | active | paused | closed

Source Requirements:
- Requirement: <path or Original: path>
- Prototype: <path or Original: path>

Summary:
- <one-line summary>
- <one-line summary>
```

Omit `Source Requirements` when not relevant.

## Lightweight Execution Card

Use `templates/lightweight-execution-card.md` for a clearly eligible Lightweight Change Lane request. Persist one fully authored, parser-valid card under the active memory root at `changes/YYYY-MM/YYYY-MM-DD-<topic>.md` before the first target write. The card file is the execution source of truth and remains in its creation month.

Do not duplicate the full card here or add Change README/INDEX/archive/move/rehydrate/restore artifacts, a shared counter/backlog, a Feature substitute, or a helper-native path. If planned durable recovery, handoff, Subagent execution, long observation, or complex tracking is required, promote the work to Feature construction.

## Human Review Summary

Use `references/human-review-summary.md` before asking the human to approve non-trivial stage output.

For normal Post-Merge Memory Reconciliation, handle a small conflict and any bounded Human choice directly in the conversation. Use `templates/memory-merge-report.md` only for several coupled conflicts, cross-session handoff, substantial rollback/recovery evidence, or an explicit Human request. It records only the conflict boundary, minimum evidence, targeted changes, verification/rollback, and unresolved choices. No conflict means `reconciliation-not-needed` and no report. For explicitly authorized Full Memory Audit / Recovery, use `templates/full-memory-audit-report.md`; only that template owns the all-path ledger and exact plan block. Do not copy either report's details into `project.md`.

Rules:

- the approval view should usually be a Markdown table
- include artifact paths, evidence, risk/blockers, explicit human decision, and next stage
- keep full source-of-truth content in the owning artifact files
- use a short 3-line summary only for trivial changes

## Requirement Rules

Human files do not need correct names. Ask before copying, moving, or renaming.

Requirement archive dates are archive dates only. They are not deadlines, feature duration, or implementation lifecycle dates.

Preferred requirement-set layout:

```text
.agent-loop/requirements/2026-05-26-login/
  README.md
  requirement.md
  prototype.png
  feedback.md
  design-link.md
```

Use `templates/requirement-set-README.md` for the set README.

## Bug Management Rules And Templates

Use `templates/bug-index.md` and `templates/bug-README.md` after explicit bug record/manage/investigate/fix intent. Ordinary chat does not create this directory. `bugs/INDEX.md` is inventory/backlog/locator; each README is the Bug detail source of truth. Bug artifacts never own Feature tasks, tests, plans, or code execution, and `project.md` never stores Bug backlog rows.

Bug Index:

```md
# Bug Index

This is an inventory, backlog, and locator. Each Bug README is the detail source of truth. Do not store Bug backlog rows in `project.md`.

| Bug ID | Title | Status | Resolution | Severity | Priority | Resolution Path | Target | Last Updated |
|---|---|---|---|---|---|---|---|---|
```

Bug README normative fields:

```md
# Bug: <title>

Bug ID:
Created:
Last Updated:
Status: reported | triaging | confirmed | in-progress | verifying | deferred | closed
Resolution: unresolved | fixed | duplicate | not-a-bug | cannot-reproduce | accepted-risk | superseded

## Summary

## Report Origin
- Origin Type: person | customer | group | qa | monitoring | automated-test | agent | external-ticket | other | unknown
- Origin Reference:
- Intake Channel: chat | issue | ticket | test-run | alert | api | other | unknown
- Source Link:

## Observed Behavior

## Expected Behavior
- Expected Behavior:
- Expected Behavior Evidence:

## Impact And Triage
- Affected Users / Scope:
- Environment:
- Severity: unknown | low | medium | high | critical
- Priority: unset | low | medium | high | urgent
- Reproduction Status: not-attempted | reproducible | intermittent | cannot-reproduce

## Relationships
- Related Bugs:
- Duplicate Of:
- Related Requirements:
- Requirement Impact: none | violates-accepted-behavior | ambiguity-found | change-required
- Affected Delivery Phase:
- Related Features:
- Related Decisions / ADRs:
- Related Contracts:

## Resolution Path
- Path: investigate-first | flow-back | linked-feature | maintenance-fix | requirement | no-fix
- Target:
- Human Decision:
- Decision Evidence:
- Target Release Context:

## Evidence

## Verification And Close
- Fix Feature:
- Fix Revision / Commit:
- Verification Evidence:
- Review Evidence:
- Drift Result:
- Resolution:
- Close Decision:

## Status History
| Time | From | To | Resolution | Reason | Evidence | Human Decision |
|---|---|---|---|---|---|---|

## Reopen History
| Time | Prior Close | Trigger Report | New Evidence | Return Status | Human Decision |
|---|---|---|---|---|---|
```

Keep Report Origin optional and provenance-only. Requirement relationships are optional `0..N`; the Bug does not rewrite Requirement sources or auto-change lifecycle. Passing Feature tests moves a repair Bug only to `verifying`; Bug Close and Feature Close remain separate Human decisions. Reopen history is append-only and restores `Resolution: unresolved`.

An `in-progress` Bug requires `flow-back | linked-feature | maintenance-fix` plus one Human-confirmed Fix Feature Target. `investigate-first`, `requirement`, and `no-fix` must use another valid Status.

## Project Decision Rules

Use `.agent-loop/decisions/` for Human-gated project / cross-feature Decision And Design Records. Creating this directory does not require or enable enterprise memory mode.

Use `templates/decision.md` when the human explicitly confirms drafting a project / cross-feature decision file. A new draft starts as `Status: proposed`; `accepted` status still requires explicit human acceptance of the decision itself. Requirement README and `product.md` may list Decision Candidates / Applicable Decisions; Feature `spec.md` lists Applicable Decisions and Feature-local design decisions. Legacy Feature `product.md` remains readable but receives no new writes.

Do not create ADR files from ordinary chat, early fuzzy requirements discussion, or feature-local implementation preferences. Keep early signals as Design Readiness evidence and Decision Candidates until Decision & Design, its Decision Scan / Placement method, and human confirmation decide the destination.

New requirements should be grouped by requirement set directory. Do not create flat files directly under `requirements/`.

Never silently modify original human requirements. If the human declines normalization, reference the original path in feature docs.

Human original source files such as `requirement.md` are byte-stable. Lifecycle/status updates belong in Requirement Set `README.md` and optional `requirements/INDEX.md`. A confirmed Product Definition is replaced only by an append-only follow-up after Human Review.

When requirements change, add a new file to the requirement set or create a new requirement set. Do not overwrite the old source requirement material.

After record/archive, Requirement Set README `Effective Product Definition` points to the current human-reviewed `product.md` or append-only follow-up. It records Profile, Product Review, previous source, confirmation date, and reopen trigger without duplicating product meaning. Legacy `Effective Concept Foundation` remains a reader-only compatibility form and must not coexist with the new pointer.

Future/deferred work and backlog items belong in requirement sets and optional `requirements/INDEX.md`, not in `project.md`.

Use `Delivery Phases` in requirement set `README.md` when the requirement is too large for one feature, has MVP/later scope, crosses multiple boundaries, or needs staged human delivery confirmation:

```md
## Delivery Phases

| Phase | Goal | Scope | Out Of Scope | Acceptance Direction | Status | Feature Mapping | Source Notes |
|---|---|---|---|---|---|---|---|
| Phase 1: <name> |  |  |  |  | proposed | none | none |
```

Before an accepted requirement enters feature construction, add or update this requirement README summary:

```md
## Effective Product Definition

Source: product.md | YYYY-MM-DD-product-follow-up-<slug>.md | none
Profile: brief | standard | none
Product Review: pending | confirmed | none
Previous Source: none
Last Confirmed: YYYY-MM-DD | none
Reason / Reopen Trigger:

## Design Readiness

Status: not-scanned | design-not-needed | candidate | required | completed
Signals:
-
Shared Design Needs:
-
Recommended Next Stage: Product Human Review | Decision & Design If Needed | Feature Spec with Product Slice
Decision Records:
-
Coverage Status: not-applicable | unassigned | planned | complete
```

Phase notes are optional source files when one phase needs detailed accepted direction:

```text
notes.phase-<n>-<slug>.md
```

Recommend `templates/requirements-index.md` only when there are more than 10 requirement sets, many external paths, shared source requirements, frequent supersession, or the human asks for an inventory/backlog view.

## Legacy Requirement Document Compatibility

Read this historical shape when resuming older Requirement Sets. New Requirements Discussion uses `templates/product.md` and the Adaptive Product Definition rules. Do not bulk-migrate this legacy source or create a second effective pointer.

```md
# Requirement: <topic>

Status: proposed | accepted | deferred | rejected | reference-only
Created: YYYY-MM-DD
Source: conversation | file | link | prototype | mixed

## Background

## Problem

## Users / Operators

## Goals

## Concept Foundation

Concept Foundation Status: candidate | accepted | reopened | concept-foundation-not-needed

Not-Needed Reason:

### Evidence And Scenarios

- Success scenario:
- Failure / cancel / recovery scenario:
- Project Domain Language / source / code / test / historical feature evidence:

## Concept Candidate Inventory

| Concept ID | Candidate Name | Kind | Evidence / Example | Ambiguity / Conflict | Status |
|---|---|---|---|---|---|
| C-EXAMPLE |  | entity / action / result / role / value |  |  | candidate / accepted / rejected |

## Concept Definitions

Use only fields that affect the current requirement. Write `n/a` plus a reason instead of inventing facts.

| Concept ID | Canonical Name | Definition / Non-example | Identity | Owner | Lifecycle Boundary / State-bearing | Invariants | Product Fact Owner | Evidence |
|---|---|---|---|---|---|---|---|---|
| C-EXAMPLE |  |  |  |  |  |  |  |  |

## Concept Relationships

| Relationship ID | From Concept ID | Relationship | To Concept ID | Cardinality / Boundary | Invariant | Evidence |
|---|---|---|---|---|---|---|
| REL-01 | C-EXAMPLE |  | C-OTHER |  |  |  |

### Blocking Ambiguities

| Blocking Question | Recommended Definition | Evidence | Accept Impact | Reject Impact | Status |
|---|---|---|---|---|---|
|  |  |  |  |  | open / resolved |

### Human Confirmation

- Confirmed Concept IDs:
- Human decision:
- Confirmed at:
- Remaining non-blocking unknowns:

Do not continue to the derived product sections while status is `candidate` or `reopened`.

## Requirements

## Terminology / Domain Language

Derive canonical terms from accepted Concept IDs. This section may record display wording or aliases, but must not redefine accepted meaning.

| Concept ID | Canonical Term | Allowed Alias / Display Wording | Avoid / Ambiguity | Promote To Project Domain Language |
|---|---|---|---|---|
| C-EXAMPLE |  |  |  | yes / no / pending |

## Role / Permission Matrix

| Permission Rule ID | Role Concept ID | Product Object Concept ID | Read | Create | Advance / Decide | Cancel / Withdraw | Recover | Boundary / Evidence |
|---|---|---|---|---|---|---|---|---|
| PERM-01 | C-ACTOR | C-EXAMPLE | yes / no | yes / no |  |  |  |  |

## Commands / Events

| Action ID | Type | Name | Actor / Producer Concept ID | Target Concept ID | Preconditions / Guard | Result / Event | Evidence |
|---|---|---|---|---|---|---|---|
| CMD-01 | command / event |  | C-ACTOR | C-EXAMPLE |  | EVT-01 |  |

## Primary Business Flow

Describe the normal business path in human-readable steps. Every step cites Action IDs and accepted Concept IDs and closes to a defined product terminal.

| Flow Step ID | Actor Concept ID | Action ID | Input / Target Concept IDs | Product State Change | Result / Next Step |
|---|---|---|---|---|---|
| FLOW-01 | C-ACTOR | CMD-01 | C-EXAMPLE |  |  |

## Product State Model

| State Model ID | State-bearing Concept ID | From | Action / Event ID | Guard / Invariant | To | Terminal / Recovery | Forbidden Transition |
|---|---|---|---|---|---|---|---|---|
| STATE-01 | C-EXAMPLE | initial | CMD-01 |  | active | no |  |

## Requirement Product Model

This is a conceptual product model, not a table, document, topic, ledger, provider, or technical schema design.

| Product Model ID | Product Object / Fact | Concept IDs | Identity / Relationship | Owner / Allowed Changer | Product Invariant | Product Fact Meaning |
|---|---|---|---|---|---|---|
| PM-01 |  | C-EXAMPLE |  |  |  |  |

## Exception Paths

| Scenario ID | Concept / State / Action IDs | Trigger | Expected Handling | Recovery / Responsible Actor | Observable Result | Acceptance Direction |
|---|---|---|---|---|---|---|
| EX-01 |  |  |  |  |  |  |

## Data / Source of Truth

Record product fact ownership or a Decision Candidate. Do not select a table/store/provider here.

| Product Model ID | Product Fact | Product Fact Owner | Who Can Change It | Timing / Consistency Need | Decision Candidate |
|---|---|---|---|---|---|
| PM-01 |  |  |  |  | none / candidate |

## Concept-To-Product Traceability

Every derived row in this legacy shape cites accepted Concept IDs. Legacy Product Brief and Feature Spec consume these IDs instead of creating replacement definitions.

| Trace ID | Accepted Concept IDs | Derived Model IDs / Sections | Product Rule / Meaning | Downstream Legacy Product Brief / Feature Spec Use |
|---|---|---|---|---|
| TRACE-01 | C-EXAMPLE | REL-01 / PERM-01 / CMD-01 / FLOW-01 / STATE-01 / PM-01 / EX-01 |  |  |

## Historical Behavior / Prior Conflicts

Use this when prior features, code, docs, or project memory define related behavior.

| Prior Source | Existing Rule / Behavior | Current Requirement Says | Human Decision |
|---|---|---|---|
|  |  |  | reuse / override / new scope / unresolved |

## Acceptance Scenarios

Use concrete examples that show the requirement is understood, not just a broad acceptance direction.

| Scenario | Given | When | Then | Notes |
|---|---|---|---|---|
|  |  |  |  |  |

## Decision Candidates

Only list candidates. Do not mark ADRs accepted here.

| Candidate | Why It Matters | Signal | Suggested Destination | Status |
|---|---|---|---|---|
|  |  | cross-feature / shared-design / hard-to-reverse / real-trade-off | product.md / spec.md / tests.md / notes.md / Decision & Design | proposed |

## Non-goals

## Out Of Scope And Why

| Out Of Scope | Why | Revisit Trigger |
|---|---|---|
|  |  |  |

## Constraints / Assumptions

## Acceptance Direction

## Delivery Phases

Use only when staged delivery has been discussed and human-reviewed. If used, mirror or summarize the accepted phase table in the requirement set `README.md`, because README owns lifecycle and mapping updates.

| Phase | Goal | Scope | Out Of Scope | Acceptance Direction | Status |
|---|---|---|---|---|---|
| Phase 1: <name> |  |  |  |  | proposed |

## Open Questions

## Product / Feature Mapping

| Downstream Artifact | Mapping Direction | Status |
|---|---|---|
| product.md |  | not-created / proposed / created |
| spec.md |  | not-created / proposed / created |
| Design Readiness |  | design-not-needed / candidate / required / completed |

## Source Conversation Summary
```

When Requirement/Product Grill was used, do not leave these sections as empty headings. Fill the applicable sections with concrete concepts, relationships, roles, actions/events, flows, states, product-model facts, exceptions, trace rows, historical conflicts, scenarios, and candidates; for non-applicable sections, write `Not applicable` plus a short reason. A triggered Concept Foundation must be `accepted` before derived product sections are written. A simple requirement uses `concept-foundation-not-needed` and a concrete reason instead of a large empty model.

This inline document remains a legacy reader shape. For new work, draft `templates/product.md`, write it as `.agent-loop/requirements/<record-date>-<topic>/product.md` only after Product Human Review plus Requirement Record / Archive disclosure, and have Feature `spec.md` consume a Product Slice. Do not create a new Feature `product.md`.

## Phase Note

Use this shape for requirement set phase notes:

```md
# Phase <N> Note: <Title>

Recorded: YYYY-MM-DD
Status: proposed | accepted | deferred | superseded
Feature: not created | .agent-loop/features/<feature>/
Activation Gate:

## Goal

## Human Decisions

## Scope Direction

## Out Of Scope

## Acceptance Direction

## Conversion Rule
```

## Root `AGENTS.md`

Use `templates/managed-root-AGENTS.md`.

Purpose:

- teach future agents to use `agent-loop`
- tell future agents that they own workflow steering instead of waiting for the human to name every next step
- state stable startup rules and core commands
- point task state back to `.agent-loop/`
- explain normal Feature construction's Gate 1 definition review and Gate 2 readiness review
- explain that Strict Mode is explicit stage-by-stage control, Gate 2 may start Feature Auto-Loop, and Task Auto-Run remains one bounded accepted execution unit
- explain what package preparation and autonomous execution may do without bypassing independent gates

Do not put task logs, feature progress, or raw requirements in `AGENTS.md`.

## Root `CLAUDE.md`

Only use `templates/root-CLAUDE.md` when the project requires a pointer or a user requests it. An absent file never blocks Codex entry.

Purpose:

- direct an interested reader to the maintained `AGENTS.md`
- avoid maintaining duplicated root guidance
- preserve existing user-owned instructions until an explicit migration decision

If an existing `CLAUDE.md` contains independent rules, read it, summarize conflicts, and ask the human before replacing or converting it.

## Directory `AGENTS.md`

Use `templates/directory-AGENTS.md` only for long-lived boundaries with distinct rules.

Create after human confirmation. Prefer no file over a duplicated or low-information file.

## Delivery Contracts

Use `templates/contracts.md` only after human confirmation when work crosses a durable producer-consumer boundary such as API, event, public data, UI state/behavior, SDK/library, or runtime behavior.

Use `templates/delivery-contract.md` for detailed contracts under `contracts/`.

Keep Subagent briefs and returned summaries response-local in one reliable session. Use `handoffs/` only for cross-session recovery, complex handoff, or explicit audit value. Delivery Contracts are durable interface handoffs for downstream consumers.

Human confirmation is required before creating/updating contract files, before a contract becomes `accepted`, and before breaking changes to accepted contracts.

Do not create Delivery Contract files for simple single-person tasks, pure internal logic, or changes with no downstream consumer.

## `remote.md`

Use `templates/remote.md` only when the local directory is a remote-project entry point or local/remote/container execution is ambiguous.

Purpose:

- remember how future agents should find the remote project from the same local directory
- record remote host/path/access, command locations, browser URL, sync model, and permission boundaries
- decide whether project memory lives remotely or in local-shadow mode

Do not put feature execution logs in `remote.md`. Put them in the owning feature `notes.md`.

## `project.md`

```md
# Project Memory

Created: YYYY-MM-DD
Updated: YYYY-MM-DD
Status: active
Memory Mode: simple | enterprise

## Project Summary

Purpose:
Primary users:
Current maturity:
Guidance Language: follow project | English | Chinese | other
Language Evidence:

## Project Memory Index

Mode: simple | enterprise

If simple:
- This file is the main long-term project memory body.

If enterprise:
- Architecture: .agent-loop/project/architecture.md | none
- Boundaries: .agent-loop/project/boundaries.md | none
- Commands: .agent-loop/project/commands.md | none
- Capabilities: .agent-loop/project/capabilities.md | none
- Product Context: .agent-loop/project/product-context.md | none
- Domain Language: .agent-loop/project/domain-language.md | none
- Testing: .agent-loop/project/testing.md | none
- Environments: .agent-loop/project/environments.md | none
- Guidance Inventory: .agent-loop/project/guidance-inventory.md | none

Memory Mode Evidence:
-

## Product Context

Product Positioning:
Target Users:
Core Workflows:
Business Rules:
Cross-Feature Product Constraints:
Out of Scope Across Product:

## Tech Stack

- Runtime:
- Frameworks:
- Package manager:
- Data/storage:
- Test tools:

## Architecture Profile

Project Shape: frontend | backend | fullstack | worker | cli/library | unknown
Language Adapter: java | python | node-ts | go | csharp | rust | cpp | other | unknown
Framework Adapter: spring-boot | fastapi | django | nestjs | express | aspnet-core | rails | laravel | none | other | unknown
DDD Intensity: light | standard | enterprise | unknown
Layout Status: existing reality | proposed scaffold | mixed | unknown
Scaffold Rule:
- Governance scaffold is relatively stable.
- Code layout is a stack-adapted recommendation, not a mandate.
- Existing project structure is not changed without explicit human approval.
Evidence:
Confidence: high | medium | low

## Project Principles

## Domain Language

- `<term>`: <project-specific meaning>

## Development Rules

## Testing Rules

## Branch Strategy

Adoption Status: accepted | declined | not-needed
Profile: existing-project | human-guided-release | not-applicable
Decline Reason: required when Adoption Status is declined | not-applicable
Main Branch:
Standard Release Pattern:
Customer Release Pattern:
Development Pattern:
Release Immutability:
Customer Isolation:
Deletion Policy:
Human Confirmed:
Evidence:

Recording Rules:
- An unanswered recommendation is not `accepted`.
- `declined` records `Profile: not-applicable` and a concrete Decline Reason without copying the proposed profile as current policy.
- `not-needed` records why a simple or existing project remains lightweight.
- Changing durable strategy requires Drift Check and a Human Gate.

## Current Work

Active Feature:
Paused Features:
Target Release Context: <standard-or-customer-release pointer> | none
Next Suggested Action:
Gate Mode: Strict Mode | Feature Auto-Loop | Task Auto-Run
Gate Mode Scope:
Gate Mode Stop Conditions:
Current Memory Merge Report: `<memory-root>/memory-merges/MM-<short-sha>-<topic>/README.md` | `<memory-root>/memory-merges/MM-<short-sha>/README.md` for Full Audit / Recovery | none
Current Memory Merge Status: 待处理 | 待人类决定 | 已解决 | 待确认 | 已完成 | 已恢复 | none
Current Memory Merge Blocker: `<exact blocker>` | none
Memory Conflict Pointer Rule: keep only an unresolved/material conflict report locator, status, and blocker here. Do not persist `reconciliation-not-needed`; targeted/full-audit evidence stays in its owning report.

## Remote Entry

Mode: none | remote-entry | local-shadow
Remote Entry File: .agent-loop/remote.md | none
Remote Project Memory:
- Location: remote | local-shadow | undecided | none
- Path:
- Status: unknown | active | blocked

## Environment Map

Local Workspace:
- Path:
- Purpose: primary | remote-entry | mirror | docs-only | edit-workspace | unknown
- Evidence:
- Confidence: high | medium | low

Remote Workspace:
- Host:
- Path:
- Purpose: source-of-truth | runtime | test | deploy | unknown
- Access:
- Evidence:
- Confidence: high | medium | low

Execution Locus:
- Install:
- Build:
- Unit Tests:
- API Tests:
- E2E Tests:
- Dev Server:
- Database:
- Evidence:
- Confidence: high | medium | low

Sync Model:
- Method: direct remote edit | git push/pull | rsync | mounted volume | remote-only | local-only | unknown
- Source of truth:
- Stale risk:

## Capabilities

- `<capability>`:
  - Status: implemented | partial | unknown
  - Evidence:
  - Confidence: high | medium | low

## Directory Map

- `<path>`:
  - Responsibility:
  - Constraints:
  - Useful commands:
  - Evidence:
  - Confidence: high | medium | low
  - Guidance: root only | has AGENTS.md | propose AGENTS.md | not needed | deferred

## Directory Guidance

Root Guidance:
- `AGENTS.md`: present | created | stale | missing | human-deferred
- `CLAUDE.md` (optional): not-applicable | points-to-AGENTS | created-pointer | stale | missing | human-deferred
- Sync Rule: `AGENTS.md` guides Codex. Preserve unrelated client files by default.

Directory-Level Guidance:
- `<path>/AGENTS.md`: present | proposed | not needed

Creation Rule:
- When creating a new long-lived boundary directory, propose a directory-level `AGENTS.md` and ask for human confirmation before writing it.

## Test Commands

- `<command>`:
  - Verifies:
  - Evidence:
  - Confidence: high | medium | low

## E2E Environment

App Start:
- Command:
- URL:
- Evidence:
- Confidence: high | medium | low

Browser Automation:
- Framework: Playwright | Cypress | none | unknown
- Config:
- Fallback Tool: browser | chrome | computer-use | manual | unknown
- Evidence:
- Confidence: high | medium | low

Auth / Test Data:
- Test Account:
- Seed Command:
- Session Strategy:
- Cleanup:
- Evidence:
- Confidence: high | medium | low

External Services:
- Mocked:
- Real:
- Required Env:
- Evidence:
- Confidence: high | medium | low

## Project Entry Scan

Last Scan:

Read:
- Startup docs:
- Manifests / scripts:
- CI / test configs:
- Boundary files:

Confidence:
- Project purpose:
- Tech stack:
- Capabilities:
- Test commands:
- Directory boundaries:

## Project Entry Uncertainties

- `<uncertainty>`:
  - Evidence:
  - Confidence: low
  - Recommended follow-up:

## Known Constraints

## Long-Term Decisions
```

## Requirement `product.md`

Use `templates/product.md` inside Requirements Discussion to draft the one effective Requirement Product Definition. Keep it response-local until Product Human Review and Requirement Record / Archive disclosure pass.

Purpose:

- choose and record `brief | standard` depth
- preserve source evidence, product outcome, scope, non-goals, acceptance direction, and Human Review
- adaptively model applicable concepts, rules, flows, state, permissions, facts, exceptions, and Decision Candidates
- provide one source for ADR and Feature Product Slice

Do not use Requirement `product.md` as an engineering execution plan, technical schema, Feature task list, Git authorization, or replacement for human original bytes. Do not create Feature `product.md` for new work.

## `spec.md`

```md
# Feature Spec: <Feature Name>

Created: YYYY-MM-DD
Updated: YYYY-MM-DD
Status: draft
Feature Type: normal | maintenance-fix | follow-up

Source Requirements:
- Requirement:
- Prototype:
- Delivery Phase / Phase Slice:
- Phase Note:

## Feature Authority

Authority Type: <descriptive authority label>
Primary Authority Reference: <project-relative artifact, stable external/ticket locator, or Human decision locator>
Supporting Authority References: none | <semicolon-separated references>
Authority Summary:
Agent Authority Assessment: current | changed | unresolved

Requirement Product Definition is a compatible Feature Authority sub-adapter. An explicit Requirement Product Definition primary authority must identify the same Requirement Set README; applicable ADRs and contracts remain supporting evidence. Existing Product Requirement Source-only Features remain readable; Bug, Human, and custom authorities do not fabricate Requirement fields or execution authorization.

## Product Requirement Source

Use only when Requirement Product Definition applies.

- Requirement Set:
- Effective Product Definition:
- Product Definition Profile:
- Product Review Evidence:
- Applicable Decisions:

## Feature Context Snapshot

Authority Type:
Authority Adapter: <detected open family or named custom adapter>
Primary Authority Reference:
Supporting Authority References: none | <references>
Authority Applicability: applicable | advisory | not-applicable
Authority Facts: <resolver-emitted facts in deterministic semicolon-separated order, including Authority Summary>
Authority Source SHA-256: none | <project-local source>=<sha256>

Requirement Product Definition fields when applicable:

Requirement Set: .agent-loop/requirements/<requirement-id>/README.md
Requirement Lifecycle: accepted | in-progress | partially-implemented | implemented
Resolved Product Source: .agent-loop/requirements/<requirement-id>/product.md
Product Definition Profile: brief | standard | legacy
Product Review: confirmed | accepted | concept-foundation-not-needed
Product Source SHA-256:
Applicable Decisions: none | .agent-loop/decisions/<decision>.md
Decision Source SHA-256: none | .agent-loop/decisions/<decision>.md=<sha256>
Product Slice References:

Bug Authority fields when applicable:

Bug ID:
Expected Behavior Evidence Locator:
Resolution Path / Fix Feature Locator:
Feature Location: flat | archived:<YYYY-MM>

Human/custom authority fields when applicable:

Evidence Locator:
Agent Review Required: yes | no

Verified At: <ISO-8601 timestamp with timezone>
Freshness: current | changed | blocked

### Product Outcome

### Actors And Core Journey

### Applicable Product Rules And Invariants

### Applicable States, Exceptions, And Recovery

### Feature Boundary And Acceptance Context

This Snapshot is derived execution context, not authority or authorization. Declared local paths are project-root-relative; external/ticket/Human locators remain evidence strings. `scripts/check-feature-context.py` reports objective `CURRENT | CHANGED | NOT_APPLICABLE | BLOCKED` facts for Agent assessment.

## Product Slice

Use only when Requirement Product Definition applies.

| Source Section / Model ID | Feature Responsibility | Acceptance Mapping | Coverage |
|---|---|---|---|
| FLOW-... / STATE-... / product.md#... |  |  | in-scope / out-of-scope / not-applicable |

The Product Slice narrows Feature responsibility without redefining Requirement product meaning. Bug/Human/custom authorities use their accepted Feature boundary without inventing Product IDs. Legacy Feature `product.md` remains reader-only when already present.

Related Bugs:
Bug Resolution Path: none | flow-back | linked-feature | maintenance-fix

Related Feature:
Flow-back Decision: none | flow-back | linked-new-feature | maintenance-fix | investigate-first | declined-reopen | defer

Bug references point to the owning Bug README and do not copy full Report Origin, reproduction, or evidence into this Feature Spec. Feature acceptance does not authorize Bug close.

Summary:
- 

## Problem / Goal

## Applicable Decisions

-

## Maintenance Fix Scope

Use this section only when `Feature Type: maintenance-fix`.

Problem:

Why this is not flow-back to a recent feature:

Why this is not a new product feature:

Regression / safety risk:

Long-term project memory impact: none | possible | required

## Follow-up / Continuity

Use this section only when this feature is a follow-up, linked new feature, or maintenance fix related to earlier work.

Related Feature:

Original Feature Status:

Why this is not direct reopen / flow-back:

Acceptance / tests / evidence inherited or linked:

Affected paths / APIs / models / jobs:

## Scope

## Stories

### US1: <story title>

Why this matters:

Independent test:

Acceptance scenarios:
- Given ..., when ..., then ...

## Acceptance Criteria

## Behavior Changes

### Added

### Modified

### Removed

## Dependencies

## Implements Decisions

| Decision | Design Slice ID | Responsibility | Verification | Coverage Status |
|---|---|---|---|---|
|  | DS-00 |  |  | planned / implemented / verified |

## Design Decisions

Feature-local decisions that do not need standalone project ADR files:

- Decision:
  - Reason:
  - Applies To:
  - Placement: feature-local / Decision & Design candidate / project-decision-not-needed

## Out of Scope

## Open Questions
```

Generate Product and Decision Markdown SHA-256 values after canonicalizing `CRLF` and lone `CR` to `LF`. Readers accept legacy raw LF/CRLF digests; other content changes still require refresh.

## Optional `context.md`

Use `templates/feature-context.md` only for a complex Feature whose complete Snapshot would make `spec.md` no longer locally understandable, and only after the Complex Artifact Human Gate. It must record:

```md
Derived Context: yes
Authority: resolved Feature Authority -> applicable source facts
Independent Product Truth: no

Authority Type:
Authority Adapter: <detected open family or named custom adapter>
Primary Authority Reference:
Supporting Authority References: none | <references>
Authority Applicability: applicable | advisory | not-applicable
Authority Facts: <resolver-emitted facts in deterministic semicolon-separated order, including Authority Summary>
Authority Source SHA-256: none | <project-local source>=<sha256>

Requirement Product Definition fields when applicable:

Requirement Set: .agent-loop/requirements/<requirement-id>/README.md
Requirement Lifecycle: accepted | in-progress | partially-implemented | implemented
Resolved Product Source: .agent-loop/requirements/<requirement-id>/product.md
Product Definition Profile: brief | standard | legacy
Product Review: confirmed | accepted | concept-foundation-not-needed
Product Source SHA-256:
Applicable Decisions: none | .agent-loop/decisions/<decision>.md
Decision Source SHA-256: none | .agent-loop/decisions/<decision>.md=<sha256>
Product Slice References:

Bug Authority fields when applicable:

Bug ID:
Expected Behavior Evidence Locator:
Resolution Path / Fix Feature Locator:
Feature Location: flat | archived:<YYYY-MM>

Human/custom authority fields when applicable:

Evidence Locator:
Agent Review Required: yes | no

Verified At: <ISO-8601 timestamp with timezone>
Freshness: current | changed | blocked
```

Keep exact applicable authority/source/digest parity with `spec.md`. This file expands derived context only; it owns no independent product, Requirement/Bug lifecycle, approval, Task, Test, Plan, code-fact, or execution meaning.
Generate applicable local Markdown SHA-256 values after canonicalizing `CRLF` and lone `CR` to `LF`; reader compatibility with legacy raw LF/CRLF digests does not permit any other content drift.

## `tasks.md`

Use vertical slices / tracer bullets by default, with linear, parallel, and barrier structure instead of a graph.
In complex artifact mode, keep `tasks.md` as the ledger and link detail files under `tasks/`.

```md
# Tasks: <Feature Name>

Created: YYYY-MM-DD
Updated: YYYY-MM-DD
Status: active

## Execution Mode

Mode: linear | parallel | barrier
Default Split: vertical-slice

## Task Mode Legend

- Agent-ready: scope, acceptance, boundaries, and verification are clear enough for autonomous execution.
- Human-gated: product, design, architecture, security, data, or approval decisions are needed before execution.

## Status Rules

- Do not mark a task `done` from code changes alone.
- After implementation and fresh verification, use `Status: review` until Task Done Gate passes.
- Task Done Gate: implementation complete, Task Completion Review passes accepted authority/scope/diff/risk/rollback, required tests or substitute verification run fresh, evidence is recorded in `notes.md`, Standards Review is recorded when triggered, drift has a disposition, and the current evidence pointer is named below.
- A later bounded Review Repair may preserve `done` without repeating formal Task Completion Review only after fresh proof refreshes this Task's review evidence pointer/currentness. A stale or missing pointer returns the Task to `review`.
- A Feature No-Plan path records the current Task ID in `notes.md` and `No-Plan Decision: accepted` in the selected task row/detail; the Agent still proves that no Plan trigger applies.

## Split Rules

- Prefer vertical slices / tracer bullets.
- Use horizontal foundation tasks only when a product slice is not yet possible.
- For every horizontal task, explain why and name the future vertical slices that will prove it.

## Stories to Tasks

- US1: T001, T002

## Stage 1: Foundation

- [ ] T001 [US1] <task title>
  - Status: todo
  - Mode: Agent-ready | Human-gated
  - No-Plan Decision: accepted | not-applicable
  - Slice Type: vertical | horizontal-foundation
  - Parent:
  - Depends on:
  - Blocked By:
  - Covers Stories: US1
  - Design Slices:
  - Human Gate:
  - Acceptance:
  - Verification:
  - Evidence:
  - Task Completion Review:
  - Task Completion Review Currentness: current | stale
  - Drift:
  - Detail: tasks/US1/T001-<slug>.md
  - Proved By Future Slices:

Barrier:
- Verification:
- Human confirmation:

## Stage 2: <Name>

Parallel:
- [ ] T002 [US1] <task title>
- [ ] T003 [US2] <task title>

Barrier:
- Verification:
```

## `tests.md`

In complex artifact mode, keep `tests.md` as the matrix and link detail files under `tests/`.

```md
# Test Design: <Feature Name>

Created: YYYY-MM-DD
Updated: YYYY-MM-DD
Status: active

## Requirement Checklist

- [ ] Requirements are testable and unambiguous.
- [ ] Success criteria are measurable.
- [ ] Edge cases are identified.

## Core Invariants

| Invariant ID | Invariant | Source (Spec / Requirement / ADR) | Verified By |
|---|---|---|---|
| INV-00 |  |  |  |

## Test Oracle

| Case | Expected (Oracle) | Oracle Source | Oracle Quality Check |
|---|---|---|---|
|  |  |  |  |

## Design Slice Verification Matrix

| Design Slice ID | Required Verification | Test / Evidence | Status |
|---|---|---|---|
| DS-00 |  |  | planned / verified / blocked |

## Bug Verification Matrix

Use only when this Feature resolves one or more Bug Records.

| Bug ID | Expected Behavior Evidence | Original Reproduction | Regression / Safety Verification | Result | Evidence Link |
|---|---|---|---|---|---|

## Functional Test Cases

- TC001 [US1] <case title>
  - Type:
  - Related Task:
  - Detail: tests/US1/TC001-<slug>.md

## Module Tests

## API Tests

## Web E2E Cases

## E2E Environment Discovery

Project E2E Capability:
- Source: `project.md` `E2E Environment`
- Status: known | partial | unknown

Feature E2E Cases:
- E2E001 [US1] <case title>
  - URL:
  - Preconditions:
  - Test Data:
  - Steps:
  - Assertions:
  - Automation: existing-framework | browser | chrome | computer-use | manual | blocked
  - Detail: tests/e2e/E2E001-<slug>.md
  - Evidence:

Blocked / Manual:
- Case:
- Reason:
- Needed setup:

## Regression Tests

## Manual Verification

## Test Commands
```

## `plan.md`

`plan.md` is the active execution plan for one task or one story. It is not the default whole-feature plan.
In complex artifact mode, keep `plan.md` as the current active pointer and place the full dated plan under `plans/`.

If `plan.md` exists, it must be construction-grade. Load `references/implementation-planning.md` first. Do not write vague implementation notes or placeholders.

```md
# Execution Plan

Plan ID: YYYY-MM-DD-<task-or-story>-<slug>
Created: YYYY-MM-DD
Updated: YYYY-MM-DD
Active Since: YYYY-MM-DD
Status: active
Supersedes:

Bug Context Evidence: none | .agent-loop/bugs/YYYY-MM-DD-<bug-slug>/README.md
Related Bug IDs: none | BUG-...

Bug context is evidence only. This Feature plan does not own Bug lifecycle and authorizes no Bug close, Feature creation/reopen, Requirement change, or Git action.

Plan Scope:
- Type: task | story
- ID:
- Title:
- Included Tasks:
- Design Slices:

Branch Context Evidence:
- Branch Strategy Status / Profile:
- Target Release Context:
- Target Branch:
- Current Branch Context Evidence: `notes.md#current-branch-context`
- Sealed Check:
- Customer Isolation Check:
- Git actions authorized by this plan: none

For a confirmed simple `not-needed` path, set branch-specific fields to `not-applicable`; do not invent Target Release Context or Target Branch.

Plan Detail:
- Path: plans/YYYY-MM-DD-TNNN-<slug>.md

## Goal

## Architecture Summary

## Technical Context

- Language/Version:
- Frameworks/Libraries:
- Runtime:
- Storage/Data:
- Testing:
- Target Platform:
- Constraints:
- Scale/Scope:

## Source Structure Decision

- Existing structure followed:
- New structure, if any:
- Why this structure:

## Files

- Create:
- Modify:
- Test:
- Read:

## Code Context

Existing functions/classes/modules:
- `<name>` in `<path>`:
  - Signature:
  - Current behavior:
  - Existing callers:

Existing patterns to follow:
- 

Call chain:

Data flow:

Authorization / validation / side effects:

## Interface Contracts

### `<function-or-endpoint-or-component>`

Location:
Kind: function | class | endpoint | component | hook | schema | command
Signature:
Parameters:
- `<name>`:
Return:
Errors:
Side effects:
Existing callers:
New callers:
Tests proving contract:

## Data / API Contract

Request:
Response:
Validation:
Persistence:
Migration:

## Steps

Each step must be bite-sized and executable. If a step changes code, include the actual code or exact edit shape. Do not use placeholders.

- [ ] Step 1: Write failing test

File:

```text
<actual test code>
```

Run:

```text
<exact command>
```

Expected RED:

```text
<expected failure output>
```

- [ ] Step 2: Implement minimal code

File:

```text
<actual implementation code or exact edit shape>
```

- [ ] Step 3: Verify GREEN

Run:

```text
<exact command>
```

Expected GREEN:

```text
<expected passing output>
```

## TDD Plan

### RED

### Verify RED

### GREEN

### Verify GREEN

### Refactor

## Commands

## Expected Outputs

## Risks / Rollback

## Self Review

- Spec coverage:
- Placeholder scan:
- Type/signature consistency:
- Command specificity:
- Risk/rollback coverage:
- Branch context / sealed / customer isolation check:

## Handoff

Next action:
Stop condition:
Evidence to record in notes.md:
```

## Detail Templates

Use copy-ready files:

```text
templates/task-detail.md
templates/test-case.md
templates/plan-cycle.md
templates/subagent-brief.md
templates/product.md
templates/requirement-set-README.md
templates/requirements-index.md
```

## `notes.md`

```md
# Notes: <Feature Name>

Created: YYYY-MM-DD
Updated: YYYY-MM-DD
Status: active
Implementation Readiness: preparing | review-ready | accepted
Gate 1 Decision: pending | accepted | revise | pause
Verification Profile: pending | focused | full | high-assurance
Profile Rationale: pending | <risk judgment citing concrete evidence>
Profile Floor: none | <applicable hard-floor categories>
Escalation Triggers: <Feature-specific trigger subset>
Profile Recomputed At: none | <ISO-8601, only before Gate 2 acceptance>
Gate 2 Decision: pending | package-only | approve-and-start | revise | pause
Gate 2 Package Files: pending | <comma-separated Feature-relative paths>
Gate 2 Agent-ready Tasks: pending | <comma-separated task IDs>
Gate 2 Accepted Stories: pending | <comma-separated Story IDs>
Active Plan Scope: pending | <accepted task/story ID>
Gate 2 Plan Evidence: pending | plan.md | plans/<detail>.md | no-plan:<accepted task ID>
No-Plan Decision: none | <accepted task ID>
Feature Auto-Loop: disabled | enabled
Gate 2 Reviewed At: pending | <ISO-8601>
Later Start Decision: none | approved
Later Start Authorized At: none | <ISO-8601>
Later Start Evidence: none | <Human instruction evidence>

The Gate 2 decision/Auto-Loop/time fields are the original durable review baseline, not the live execution-mode pointer. A package-only later start preserves that baseline, records the three Later Start fields, and updates current project `Gate Mode`; it does not create or repeat Gate 2. Pause clears project `Gate Mode` and records the transition without rewriting accepted baseline or later-start evidence; Resume requires a newly confirmed applicable mode. AI owns Human provenance, complete Package Files coverage, Gate/action pairing, timestamps, Task/Story/Plan/No-Plan meaning, risk, rollback, verification, and every Gate Drift Assessment. Only the two approval choices set readiness accepted; Feature Gate acceptance and continuation require no local digest or Feature review Checker.

## Gate Drift Assessments

| Feature ID | Gate | Classification | Changed Areas | Evidence | Reason | Assessed At |
|---|---|---|---|---|---|---|

Add a row only after AI Semantic Review. `Classification` is `within-approved-boundary | feature-definition-change | implementation-boundary-change | unresolved`.

## Profile Escalation Log

| Trigger | Old Tier | New Tier | Evidence | Recorded At |
|---|---|---|---|---|

Add one row per automatic execution-time escalation and per Human-accepted post-Gate 2 downgrade. Direct triggers (auth/permission contact, public API/schema change, weak Test Oracle, unknown regression failure) always land on `high-assurance`.

## Human Decisions

## Current Branch Context

Branch Class: main | standard-release | customer-release | development | unknown
Work Type: feature | bugfix | hotfix | not-applicable
Target Kind: standard | customer | not-applicable
Target Version:
Customer Slug:
Topic:
Source Branch:
Target Branch:
Lifecycle State: proposed | open | aggregating | release-candidate | released / sealed | retained | active | blocked | review-ready | merged | abandoned | deleted | unknown
Source Evidence:
Last Checked:
Human Decision:

This context does not authorize create, switch, merge, delete, push, tag, release, publish, or seal.

## Follow-up Intake

- Date:
- Source: human report | test failure | E2E | API verification | production/QA feedback | other
- Report:
- Candidate Features:
- Related Bugs:
- Bug Status At Start:
- Bug Resolution Path:
- Classification: same-feature-bug | same-feature-adjustment | regression-from-feature | new-feature | maintenance-fix | unclear
- Lookback Window: 90 days | outside-default-window
- Match Evidence:
- Related Feature:
- Flow-back Decision: flow-back | linked-new-feature | maintenance-fix | investigate-first | declined-reopen | defer
- Declined Flow-back Reason:
- Human Decision:
- Artifact Updates:
- Next Stage:

## Plan History

- YYYY-MM-DD `<Plan ID>`:
  - Scope:
  - Result:
  - Evidence:
  - Next:

## Analyze Consistency

- Date:
- Scope:
- Requirement Coverage:
- Task / Spec Mapping:
- Test Coverage:
- Plan Scope Check:
- Code Reality Check:
- Decision: proceed | revise-spec | revise-tasks | revise-tests | revise-plan | investigate-first | human-gated
- Next Stage:

## TDD Cycles

## Verification Evidence

## Bug Verification / Close Linkage

- Related Bugs:
- Bug Status After Feature Verification: verifying | in-progress | triaging | not-applicable
- Original Reproduction / Substitute Evidence:
- Regression / Safety Evidence:
- Candidate Bug Resolution:
- Bug Close Decision: pending | confirm | revise | keep-verifying
- Feature Close Decision: pending | confirm | continue | pause | revise-scope
- Evidence Links:

Feature verification does not close a Bug automatically. Bug Close and Feature Close remain separately named Human decisions.

## Diagnosis

## Task Completion Reviews

| Date | Task / Story | Accepted Authority / Boundary | Required Verification | Existing Checks | Diff / Rollback / Drift | Result | Evidence Pointer | Currentness |
|---|---|---|---|---|---|---|---|---|

## Final Review

- Final Reviewer: subagent:<id> | controller-fallback
- Coordination Helper Resolution:
- Reviewer Helper Resolution:
- Reviewed Inputs:
- Reviewed Input Identity / Digests:
- Feature-wide Verification:
- Final Review Findings:
- Finding Dispositions:
- Finding Disposition Rule: blocking defect / verification gap cannot be accepted-residual; semantic/boundary conflict routes to owner; only non-blocking improvement may be accepted/deferred with owner/evidence and any required Human decision
- Post-Repair Freshness: current | fresh-review-required
- Residual Risk:

### Spec Review

### Standards Review

### Feature-Level Spec Review Findings

- Date:
- Scope:
- Findings:
- Accepted fixes:

### Feature-Level Standards Review Findings

- Date:
- Trigger: required | not-triggered
- Scope:
- Findings:
- Accepted fixes:

## Submit / Integrate

- Git Path: full-worktree-fast-path | normal-submit
- Worktree Scope: entire current worktree | selected normal-submit scope
- Verification Truth: not run for this Git action; no completion or release-readiness claim | <exact fresh evidence / Human precondition>
- Source Branch:
- Branch Class:
- Target Release Context:
- Target Branch:
- Sealed Check:
- Customer Isolation Check:
- Requested Authorization:
- Explicitly Not Authorized:
- Commit Decision:
- Push Decision / Remote / Ref:
- Merge Evidence / Cleanup Decision:

## Spec Drift

## Feature Completion Check

- Date:
- Result: recommend-close | continue | pause-before-new-feature | update-scope | blocked
- Evidence:
- Final Review:
- Finding Dispositions:
- Post-Repair Freshness:
- Remaining Work:
- Drift:
- Project Memory:
- Submit Status:
- Recommendation:
- Human Decision:

## Checkpoints

## Pause / Resume Point

## Close Record

Closed At: <YYYY-MM-DD>
Human Decision: <confirmed-by-human>

## Archive Readiness

Closed At: <same YYYY-MM-DD as Close Record>
Delivered Summary: <one concrete line describing delivered behavior>
Verification: complete
Final Review: complete
Drift: resolved
Project Memory Impact: complete | none
Open Follow-up: none | <FU-001, FU-002>
```
