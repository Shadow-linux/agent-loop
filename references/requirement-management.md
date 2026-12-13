# Requirement Management

Use this file before copying, moving, renaming, indexing, or referencing human-provided source material.

## Core Rule

`.agent-loop/requirements/` stores original human source material or references to it, the Agent-authored reviewed Product Definition, and lifecycle/index facts grouped into Requirement Set directories.

It is not a Feature working spec, task plan, engineering design, or execution log. `requirements/<record-date>-<topic>/product.md` is the one new-work PRD/Product Definition owner; human originals remain separate sources.

```text
human source requirement -> adaptive Requirement product.md -> Product Human Review -> Requirement Record / Archive -> ADR if needed -> Feature spec Product Slice
```

Never silently modify, rewrite, summarize over, or replace original human requirements.

Requirement source files are immutable by default. Do not overwrite, rewrite, summarize over, or edit `requirement.md` or any other human-owned source for lifecycle, Product Review, or follow-up changes.

Human original source materials remain byte-stable. Agent-authored `product.md` may normalize and trace their confirmed meaning, but it never overwrites an original file.

Feature Monthly Archive preserves the stable Feature ID when a completed implementation directory moves between flat and month archive paths. Requirement `Feature Mapping`, `Implemented By`, and lifecycle-owned README/index locators may update to the Human-reviewed current path, but original human requirement source files remain byte-stable. `features/archive.md` is only a locator and never becomes requirement or implementation authority.

Only the set's own `README.md` and `requirements/INDEX.md` can receive these locator edits in the requirements tree. Preserve nested README files, `sources/` and original legacy material, including relative Markdown references. Review their skipped references against the archive index.

Bug relationships are optional `0..N`. Requirement artifacts continue to own product goals and Expected Behavior; Bug Records only link accepted evidence and record `Requirement Impact: none | violates-accepted-behavior | ambiguity-found | change-required`. A Bug link never rewrites a Requirement source or automatically changes Requirement or Delivery Phase lifecycle.

Run Requirement Reconciliation only when current Bug/Feature verification proves the recorded delivery truth is inaccurate. Present the affected Requirement/Phase, current lifecycle evidence, proposed legal state transition, and human decision. Until the human confirms, preserve the current status. Product semantic changes use an append-only follow-up or a new/superseding Requirement Set, never an in-place source rewrite.

Post-Merge Memory Reconciliation consumes Requirement sources and accepted product meaning as question-specific authority. It may preserve or introduce original source bytes and rebuild mappings, but it cannot rewrite original material, redefine product meaning, or change Requirement lifecycle without the existing Requirement Reconciliation Human Gate.

`.agent-loop/requirements/` is canonical. Do not create or maintain legacy `inputs/` archives in current-version projects.

## Requirement Lifecycle / Backlog

`.agent-loop/requirements/` also owns requirement memory: what humans proposed, accepted, deferred, rejected, superseded, or had implemented.

Project memory must not be used as a backlog. Future work, deferred requirements, and unimplemented planned capabilities belong in requirement sets and optional `requirements/INDEX.md`, not in `project.md`.

Requirement set status values:

```text
proposed | accepted | deferred | in-progress | partially-implemented | implemented | superseded | rejected | reference-only
```

| Status | Meaning |
|---|---|
| `proposed` | Human mentioned it, but it is not confirmed as work to do |
| `accepted` | Confirmed requirement, not yet in a feature |
| `deferred` | Deferred future work |
| `in-progress` | Entered an active feature |
| `partially-implemented` | A verified phase or phase slice has been delivered and some agreed scope remains unimplemented |
| `implemented` | Implemented by a feature |
| `superseded` | Replaced by a newer requirement |
| `rejected` | Explicitly not doing it |
| `reference-only` | Background material only |

Use future/deferred intake when the human says or implies "先记一下", "后面做", "之后补", "下一轮做", "暂时不做", "以后加", "backlog", "defer this", "follow-up later", or "not in this feature".

Default behavior:

1. Recommend creating or updating a requirement set after human confirmation.
2. Set status to `proposed`, `accepted`, or `deferred` based on the human decision.
3. Update `requirements/INDEX.md` only when it already exists, index triggers apply, or the human asks for a backlog/requirements inventory.
4. If discovered during a feature, link the requirement set from feature `notes.md`.
5. Do not write future TODO, backlog, deferred requirements, or unimplemented planned capability details into `project.md`.

## Requirements Discussion Intake

Use requirements discussion intake when the human is exploring product needs, business goals, capability ideas, constraints, tradeoffs, or user scenarios without authorizing implementation.

Default behavior:

1. Use Brainstorm / Clarify and inspect available evidence before drafting.
2. Load `product-definition.md`, run Product Definition Depth Scan, and recommend `brief` or `standard`.
3. Keep the Agent-authored `product.md` draft response-local until Product Human Review and the Requirement Record / Archive Gate.
4. At that gate, disclose original sources, the generated Product Definition, README pointer, and unchanged-source boundary.
5. Set Requirement lifecycle to `proposed`, `accepted`, `deferred`, `rejected`, or `reference-only` only from the separate human lifecycle decision.
6. Do not create a feature workspace unless the human separately authorizes Feature construction.

Before drafting detailed flow, state, or product-data sections in Standard, classify the internal Concept Foundation route. Triggered meanings must pass the Human Grill Contract inside Requirement/Product Grill. A Brief does not create empty Concept/Product Model placeholders.

The reviewed Agent draft becomes the effective Product Definition only after the Requirement Record / Archive Gate. Human-provided PRDs, prototypes, screenshots, recordings, and notes remain original sources, even when the Agent uses them to normalize `product.md`.

Reviewed/recorded does not mean accepted for implementation.

Do not move the requirement source or Product Definition into a feature workspace when implementation starts. Features reference Requirement Sets; Requirements own sources, product meaning, and lifecycle.

New Feature work does not create `product.md`. Feature `spec.md` records one Product Slice derived from the Effective Product Definition. Existing Feature `product.md` remains legacy-compatible and does not replace Requirement ownership.

## Internal Concept Foundation Status And Legacy Compatibility

When Standard product semantics require it, the response-local Product Definition draft tracks one internal method state:

```text
candidate | accepted | reopened | concept-foundation-not-needed
```

- `candidate`: evidence and candidate concepts exist, but one or more product meanings can still change downstream flow/state/data.
- `accepted`: the human confirmed every blocking concept definition; Requirement Product Model derivation may proceed.
- `reopened`: later requirement evidence invalidated accepted product meaning; stop downstream synthesis and return to the Human Grill Contract.
- `concept-foundation-not-needed`: a simple change has no product-semantic impact; record the specific reason.

Before the first Human Review, status belongs inside the Requirements Discussion method. For new work, accepted concepts and Product Model rows are sections of the effective `product.md`; README points to `Effective Product Definition`. Product Review does not convert Requirement lifecycle, and Requirement acceptance does not repair an unresolved internal Concept Foundation.

For a triggered foundation, preserve this order:

```text
evidence and scenarios
-> Concept Candidate Inventory
-> one recommended blocking definition
-> Human Confirmation
-> Requirement Product Model derivation
-> cumulative Product Human Review
-> downstream ADR / Feature Product Slice references
```

Do not edit original human source files to manufacture Concept Foundation evidence. Write accepted definitions only into the Agent-authored Product Definition after Human Review.

### Effective Product Definition And Reopen

For a new Requirement Set, record this pointer in README after human confirmation:

```text
Effective Product Definition:
  Source: product.md
  Profile: brief | standard
  Product Review: confirmed
  Last Confirmed: YYYY-MM-DD
  Previous Source: none
```

When later evidence invalidates accepted product meaning:

1. classify the affected internal concept/product meaning as `reopened` response-locally and stop ADR, Feature Spec, and other downstream synthesis immediately;
2. preserve the previous effective Product Definition and all original human sources unchanged;
3. run Requirement Conflict Review to choose append-to-existing-set or a linked/superseding requirement set;
4. after human confirmation, write an append-only Product Definition follow-up such as `YYYY-MM-DD-product-follow-up-<slug>.md`, or create the confirmed replacement Requirement Set for a material conflict;
5. advance README `Effective Product Definition` to the newly confirmed source, preserving `Previous Source` and `Last Confirmed`;
6. require downstream artifacts to resolve the README pointer and cite the effective human-reviewed source.

The README pointer is an index and safety-routing fact, not a second copy of product meaning. An older Requirement Set may keep `Effective Concept Foundation`; read it through the legacy path and do not add a second pointer or bulk-migrate it.

An append-only Product Definition follow-up may clarify or supersede product semantics inside the same Requirement Set only when Requirement Conflict Review says the original user goal and scope remain recognizable. A changed goal, reversed core business rule, or substantially invalid acceptance requires a new linked Requirement Set under the existing conflict rules.

## Requirement/Product Grill

Use Requirement/Product Grill during requirements discussion when terminology, business rules, flows, boundaries, exception paths, or historical feature behavior need clarification.

Rules:

- Load `requirement-product-grill.md` before asking grill-style questions.
- Ask one blocking question at a time and include the recommended answer.
- Inspect project memory, source requirements, code/docs/tests, and targeted prior feature artifacts before asking when those sources may already answer the question.
- Record accepted local terminology, scenarios, open questions, and conflicts in the Product Definition draft. Keep Requirement README to source pointer, lifecycle, Delivery Phase, Feature Mapping, and decision-link summaries.
- When Concept Foundation triggers, follow the Human Grill Contract: evidence first, candidate inventory, one recommended definition with impact, then exactly one downstream-blocking question.
- Do not write detailed Business Flow, Product State Model, or Requirement Product Model while status is `candidate` or `reopened`.
- After internal `accepted`, derive only applicable relationships, roles/permissions, commands/events, business flow, state, product facts, invariants, exceptions, and recovery from stable Concept IDs inside Standard `product.md`.
- Do not persist grill output to `product.md`, project memory, Feature `spec.md`, or decisions without the owning Human Review / Record gate.
- Record cross-feature, shared design, hard-to-reverse, surprising, or real-trade-off signals as Design Readiness evidence and Decision Candidates, not accepted ADRs.
- Do not create `CONTEXT.md`, `CONTEXT-MAP.md`, or `docs/adr/`.

## Requirement Delivery Phases

Use Delivery Phases when a requirement is too large to turn directly into one clear feature, or when humans need to confirm delivery order before implementation.

Recommend Delivery Phases when any are true:

- one requirement will likely become multiple features
- the requirement has MVP / later enhancement / Post-MVP scope
- multiple user journeys, roles, permissions, tenants, or business objects are involved
- multiple technical boundaries are involved, such as frontend, backend, payment, permissions, jobs, operations, or reporting
- the human says or implies "先做核心闭环", "后面再补", "下一轮做", "暂时不做", "以后加", or similar staged delivery language
- feature scope is growing too broad before Feature Spec or Work Breakdown
- the requirement README is becoming a long roadmap instead of a readable status view

Do not force Delivery Phases for small bugfixes, clear single-feature technical tasks, source-material archiving, or one user story that can be delivered in a single feature.

Delivery Phases belong in requirement set `README.md`, not in `project.md`:

```md
## Delivery Phases

| Phase | Goal | Scope | Out Of Scope | Acceptance Direction | Status | Feature Mapping | Source Notes |
|---|---|---|---|---|---|---|---|
| Phase 1: MVP |  |  |  |  | accepted | none | none |
```

Field meanings:

| Field | Meaning |
|---|---|
| `Phase` | human-readable phase number and name |
| `Goal` | business/product outcome for this phase |
| `Scope` | capabilities included in this phase |
| `Out Of Scope` | explicitly excluded from this phase |
| `Acceptance Direction` | human-readable completion direction, not a full test plan |
| `Status` | `proposed | accepted | deferred | in-progress | partially-implemented | implemented | superseded | rejected` |
| `Feature Mapping` | feature spec path when converted, otherwise `none` |
| `Source Notes` | phase note, prototype, feedback, or change request that shapes the phase |

Phase status uses the same vocabulary as requirement lifecycle where possible.

Phase slice means a smaller scope inside one accepted Delivery Phase. It is not a bundle of multiple phases.

Phase notes are optional source files for phase-specific human decisions:

```text
notes.phase-<n>-<slug>.md
```

Use a phase note when a phase has detailed product direction, references, screenshots, constraints, or accepted follow-up decisions. A feature created from that phase must list the phase note under `Source Requirements`.

Phase to feature rules:

- A phase may map to one feature when scope is clear.
- A phase may map to multiple features when one feature would be too broad.
- A normal feature should implement one accepted phase or one phase slice by default. Do not combine multiple phases into one feature just because the human asks to move quickly.
- If the human wants to implement multiple phases together, stop and ask whether to merge/rewrite the Delivery Phases first, or choose one phase/slice for the current feature.
- A deferred phase must not create a feature until the human chooses to start it.
- A phase that changes substantially should be updated only after human confirmation; if the old direction is replaced, mark it `superseded` and link the new phase or requirement set.
- Feature `spec.md` should name the requirement set and Delivery Phase it implements.
- When a feature starts or closes, update `Feature Mapping` and phase status in the requirement set `README.md` after human confirmation.

## Delivery Phase Status Roll-up

After each human-approved phase or Feature Mapping update, assess the requirement-set `Status` across all Delivery Phases. When no Delivery Phases exist, use the ordinary requirement lifecycle table. A single Feature cannot establish delivery of scope owned by other Features.

```text
any phase is `implemented` and any other phase is not terminally implemented -> `partially-implemented`
```

Only verified delivery counts toward implementation. A `partially-implemented` phase requires fresh verification and review evidence for a delivered slice with remaining scope. Human-approved `superseded` and `rejected` phases are terminal for the agreed scope and provide no delivery evidence.

Use the first matching row to propose a status. Preserve an explicit whole-requirement decision before considering individual phases.

| Phase State | Requirement Status |
|---|---|
| Requirement is superseded/rejected/reference-only as a whole | preserve that explicit terminal status |
| Phase evidence is insufficient or contradictory | Preserve the current status and route to Requirement Reconciliation |
| Only `rejected` or `superseded` phases remain | Preserve the current status and route to Requirement Reconciliation |
| Any phase is `partially-implemented` | `partially-implemented` |
| At least one phase is `implemented` and every other phase is `implemented`, `superseded`, or `rejected` | `implemented` |
| At least one phase is `implemented` and another is `proposed`, `accepted`, `deferred`, or `in-progress` | `partially-implemented` |
| Every phase is `proposed` | `proposed` |
| Every phase is `deferred` | `deferred` |
| No phase is implemented and at least one phase is `in-progress` | `in-progress` |
| No phase is implemented and at least one phase is `accepted` | `accepted` |
| Any other combination, including `proposed` with `deferred` | Preserve the current status and route to Requirement Reconciliation |

For an unresolved roll-up, inspect the phase decisions, Feature mappings and current verification evidence first. Keep the existing status pending resolution and withhold any delivery claim. Apply lifecycle changes only after Human confirmation through Requirement Reconciliation. Record the roll-up evidence in the requirement README and optional requirements index.

## Design Readiness

Before an accepted Requirement with a confirmed Effective Product Definition enters Feature Spec construction, load `project-decisions.md` and run Design Readiness Check.

Record the result in requirement README `Design Readiness`. Multiple features, end-to-end business closure, shared domain/state/source-of-truth rules, consistency/concurrency/recovery needs, measurable non-functional goals, or cross-system/durable boundaries route to `Decision & Design If Needed` even when no technology choice is disputed.

Deferred, rejected, and reference-only requirements do not need Design Readiness until the human chooses to move them toward implementation.
- If Drift Check finds a completed or active feature that implements a phase but the phase still has `Feature Mapping: none`, treat that as requirement memory drift and propose a README backfill.
- Mark a phase `implemented` only after the implementing feature has fresh verification/review evidence for the accepted phase scope; feature close still requires its separate close confirmation.

Ask before creating, reordering, accepting, deferring, rejecting, superseding, or converting Delivery Phases. Agent may draft a phase table as a proposal, but the human owns the delivery order and scope decision.

## Source File Immutability

Human original source files and confirmed Product Definition history are immutable by default.

Do not overwrite, rewrite, summarize over, or edit a human original such as `requirement.md`, an external PRD, screenshot, prototype, recording, or feedback file. Do not edit confirmed `product.md` in place for a material semantic change.

Write lifecycle and status updates to Requirement Set `README.md` and optional `requirements/INDEX.md`. Append new human material as a new source file. Append a reviewed product-semantic change as `YYYY-MM-DD-product-follow-up-<slug>.md` and advance the Effective Product Definition pointer, or create a new Requirement Set when the follow-up materially conflicts with the original goal.

Legacy Agent-authored `requirement.md` remains immutable after review and stays readable. Do not copy it into a new `product.md` merely to modernize the layout.

## Date Meaning

Requirement archive dates mean archive date only.

Do not infer:

- requirement duration
- feature lifecycle
- deadline
- implementation start date
- implementation end date
- business priority

Example:

```text
.agent-loop/requirements/2026-05-26-login/
```

Means:

```text
login source materials were archived on 2026-05-26
```

It does not mean the login feature must finish on that date.

## Requirement Set Layout

For new archives, use requirement set directories. Do not create new flat files directly under `.agent-loop/requirements/`.

A Requirement Set is one human intake package plus one Agent-authored effective Product Definition: human requirements, prototypes, screenshots, design links, feedback, recordings, meeting notes, and follow-up evidence remain distinct from `product.md`.

```text
.agent-loop/requirements/
  2026-05-26-login/
    README.md
    product.md
    sources/                    optional; create only when files must be copied
      requirement.md
      prototype.png
      feedback.md
    visuals/                    optional; create only after scoped confirmation
      login-workflow.html
```

Existing source files at Requirement Set root remain valid. Do not move them automatically and do not create empty `sources/` or `visuals/` directories.

## Requirement Set README

Every requirement set should include `README.md`:

```md
# Requirement Set: <topic>

Archived: YYYY-MM-DD
Topic: <topic>
Status: proposed | accepted | deferred | in-progress | partially-implemented | implemented | superseded | rejected | reference-only

Date Meaning:
- The date is the archive date only.
- It is not a deadline, feature duration, or implementation lifecycle.

Lifecycle:
- Intake Type: human-request | follow-up | deferred-from-feature | ops-discovery | bug-report | idea | reference
- Decision: proposed | accepted | deferred | rejected | converted-to-feature | partially-implemented | implemented | superseded
- Priority: unset | low | medium | high
- Owner Feature:
- Implemented By:
- Superseded By:
- Last Reviewed:
- Exit Condition:

Summary:
- One-line summary:

Bug Relationships:
- Related Bugs:
- Requirement Impact: none | violates-accepted-behavior | ambiguity-found | change-required
- Lifecycle Reconciliation: not-needed | proposed | human-confirmed

Delivery Phases:
- Use only when the requirement needs staged delivery.

| Phase | Goal | Scope | Out Of Scope | Acceptance Direction | Status | Feature Mapping | Source Notes |
|---|---|---|---|---|---|---|---|
| Phase 1: <name> |  |  |  |  | proposed | none | none |

Source Files:
- Product Definition: product.md
- Product Definition Follow-ups:
- Human Original Requirements:
- Prototype: prototype.png
- Feedback:
- Screenshots:
- Recordings:
- Links:
- Change Requests:
- Other:

Used By:
- .agent-loop/features/<feature>/spec.md

Status History:
- YYYY-MM-DD:
  - Status:
  - Reason:
  - Human Decision:

Notes:
- 
```

Use `templates/requirement-set-README.md`.

## External Paths

If the human provides files outside the repo, ask before copying or renaming.

If human confirms copy:

```text
copy into .agent-loop/requirements/YYYY-MM-DD-<topic>/
```

If human declines copy:

```md
Source Requirements:
- Requirement: Original: /absolute/path/to/requirement.md
```

Do not mutate the original external file.

## Changes And Versions

Do not overwrite earlier requirement materials when requirements change.

For small source-material follow-ups on the same topic, append a new source file. For a confirmed product-semantic follow-up, append a new Product Definition file and advance the README pointer:

```text
.agent-loop/requirements/2026-05-26-login/
  README.md
  product.md
  sources/prototype.png
  2026-05-29-change-request.md
  2026-05-30-product-follow-up-recovery.md
```

For a major new direction or separate feature, create a new requirement set:

```text
.agent-loop/requirements/2026-06-04-login-sso/
```

The Feature `spec.md` must reference the Effective Product Definition and all source evidence that materially shapes the Product Slice.

## Requirement Conflict Review

When follow-up material materially conflicts with the original requirement, do not silently append it as a small change and do not edit `requirement.md`.

Append to the same requirement set when:

- the original user goal remains the same
- the follow-up adds details, edge cases, acceptance clarification, prototype feedback, or small scope adjustment
- the original out-of-scope boundaries are not reversed
- continuing to use the same requirement set will not mislead future agents

Create a new requirement set when:

- the user goal changes
- core business rules change
- original out-of-scope becomes core scope
- original acceptance criteria become substantially invalid
- original prototype direction is replaced
- the new requirement becomes an independent feature or feature group
- continuing to use the old requirement set would mislead future agents

Before creating the new set or changing statuses, present a Requirement Conflict Review:

```md
## Requirement Conflict Review

| Area | Original Requirement | Follow-up Request | Conflict |
|---|---|---|---|
| User goal |  |  | low/medium/high |
| Business rule |  |  | low/medium/high |
| Acceptance |  |  | low/medium/high |
| Out of scope |  |  | low/medium/high |
| Existing feature impact |  |  | low/medium/high |

Recommended action:
- append to existing requirement set | create linked new requirement set | create a new requirement set and mark the old one superseded
```

Human confirmation is required before rebuilding requirement sets or marking a requirement `superseded`.

## Index Trigger

Do not force an index for small projects.

Recommend `.agent-loop/requirements/INDEX.md` when any are true:

- more than 10 requirement sets
- multiple features share source requirements and humans need a cross-feature inventory
- old requirement sets are frequently superseded
- source materials include many external paths
- humans ask for a requirements inventory

The index is an inventory, not the source of truth.

In v1.2.3+, the index may also include a backlog/deferred view. It still remains an inventory; original source material stays in requirement sets or external source paths.

## Backward Compatibility

Old requirement set README files remain valid when they contain only:

- `Archived`
- `Topic`
- `Status: active | superseded | reference-only`
- `Date Meaning`
- `Source Files`
- `Used By`
- `Notes`

Do not classify old requirement sets as stale only because they lack `Lifecycle`, `Summary`, or `Status History`.

Old status interpretation:

| Old Status | Compatible Meaning |
|---|---|
| `active` | valid/usable source material; do not automatically rewrite to `accepted` or `in-progress` |
| `superseded` | `superseded` |
| `reference-only` | `reference-only` |

Never bulk migrate requirements automatically. Read old requirement sets as valid, and write new lifecycle fields only when touching that requirement set for confirmed lifecycle, backlog, conflict, or status updates.

## Human Gate

Ask before:

- copying source files
- moving source files
- renaming source files
- creating a requirement set
- recording a reviewed `product.md` and its Effective Product Definition pointer
- advancing the pointer to `YYYY-MM-DD-product-follow-up-<slug>.md`
- creating or updating `requirements/INDEX.md`
- changing requirement lifecycle status
- marking a requirement `implemented`, `superseded`, or `rejected`
- rebuilding a requirement set because follow-up conflicts with original requirements
- changing Requirement or Delivery Phase lifecycle because Bug evidence invalidated recorded delivery truth

After archiving during an already-confirmed feature, update an existing `spec.md` `Source Requirements` with exact paths. Requirements Discussion and Requirement Archive do not create a feature workspace or `spec.md` merely to hold the link.
