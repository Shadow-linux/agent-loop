# Agent Loop Artifact Rules

## Source Of Truth

```text
agent-loop is the workflow source of truth.
Human original requirements remain source material, not mutable working docs.
Code reality wins when reconciling stale memory, but human confirms updates.
Code reality does not overwrite human original requirements.
```

Default root is `.agent-loop/`. If legacy `agent-loop/` exists, read it for the current run and ask before migration.

If the local directory is only a remote-project entry point, local `.agent-loop/remote.md` is the local entry source of truth. Full project memory should live next to the remote source of truth when remote writes are allowed. If remote writes are not allowed, use local-shadow mode and attach remote evidence to every code fact.

## Reality Layers

Use these layers when recovering or backfilling:

```text
code reality       = current implemented fact
human requirements       = original intent and source material
agent-loop docs    = working memory that may need repair
verification output = proof of current behavior
```

If code reality conflicts with agent docs, propose document backfill.
If code reality conflicts with human requirements, stop and ask for a human decision.

New human source material should be archived inside a requirement set directory. Do not create flat files directly under `requirements/`.

## File Ownership

| File | Owns | Does Not Own |
|---|---|---|
| `changes/YYYY-MM/YYYY-MM-DD-<topic>.md` Lightweight Execution Card | one bounded Change's background, scope, adaptive Plan, progress, verification, rollback, result, and Memory Review | project-memory fact ownership, shared backlog, Feature replacement, Bug lifecycle, Archive lifecycle, or Git authorization |
| `remote.md` | how to find, verify, and access a remote project from a local entry directory | feature logs or project capabilities |
| `project.md` | long-term project facts in simple mode; memory index/current state in enterprise mode; human-confirmed durable Branch Strategy and current Target Release Context pointer | task logs, backlog lists, deferred requirements, mutable development-branch lifecycle |
| `project/*.md` | enterprise long-term project memory details | feature execution logs |
| `decisions/*.md` | Human-gated project / cross-feature decision reasons, trade-offs, architecture design, consequences, and verification closure | ordinary execution logs, feature-local preferences, unresolved fuzzy requirement notes |
| `onboarding-db/*` | Evidence-Graph + DDD human-readable project understanding docs when created through `onboarding-knowledge-base.md`; old layouts are legacy evidence | current task status, feature execution logs, raw test output, human original requirements, project memory replacement |
| `requirements/<record-date>-<topic>/README.md` | Requirement lifecycle, source inventory, Effective Product Definition pointer, Delivery Phases, Feature Mapping, decisions, and history locators | copied product meaning, engineering plan, or Git authorization |
| `requirements/<record-date>-<topic>/product.md` | Agent-authored, human-reviewed Brief or Standard product definition derived from preserved evidence | original human bytes, Requirement lifecycle, technical design, Feature tasks/tests/plan, or implementation authorization |
| `requirements/<record-date>-<topic>/YYYY-MM-DD-product-follow-up-<slug>.md` | append-only reviewed replacement Product Definition for the same recognizable Requirement | in-place rewrite of prior Product Definition or original source material |
| `requirements/<record-date>-<topic>/sources/*` and legacy root sources | original human requirements, prototypes, feedback, screenshots, recordings, links, and references; byte-stable after copy | Agent-authored product meaning, lifecycle, edited specs, or task plans |
| `bugs/INDEX.md` | Bug inventory, backlog, locator, and current summary row for every Bug ID | full reproduction, logs, discussion, Feature tasks, or project memory |
| `bugs/YYYY-MM-DD-<bug-slug>/README.md` | stable Bug identity, Report Origin, observed/expected evidence, Status, Resolution, relationships, Resolution Path, verification, close, and reopen history | product meaning, Requirement lifecycle, Feature tasks/tests/plan, personnel assignment, or Git authorization |
| `bugs/YYYY-MM-DD-<bug-slug>/evidence/*` | optional bounded screenshots, redacted logs, failed tests, reproduction, and verification evidence | secrets, complete production payloads, implementation plans, or executable state database |
| legacy Feature `product.md` | historical feature-level product intent retained for Resume, Follow-up, Review, Close, and Recovery only | new Product Definition authoring, Requirement lifecycle, or silent migration |
| Feature `spec.md` | intended feature behavior, open Feature Authority evidence, authority-neutral derived Feature Context Snapshot, and conditional Requirement Product Source/Product Slice | Requirement/Bug product meaning, execution logs, authority creation, or a second PRD |
| optional Feature `context.md` | expanded derived execution context for a complex or long-running Feature, with exact applicable authority/source/digest parity to `spec.md` | independent product truth, Requirement/Bug lifecycle, approval, task/test/plan, code-fact, or execution authority |
| `tasks.md` | work breakdown, status, and links to task details | full test evidence |
| `tests.md` | test design, matrix, and links to test details | raw test output |
| `plan.md` | active execution plan pointer or compact plan, including Branch Context Evidence when applicable | historical execution record or Git action authorization |
| `notes.md` | decisions, follow-up intake, Current Branch Context, evidence, drift, submit, pause/close | original requirements or durable branch policy |
| `contracts.md` | optional confirmed delivery contract index, compact contracts, status, and verification links | temporary subagent assignments |
| `tasks/*` | detailed task instructions when complex mode is triggered | feature-wide ledger |
| `tests/*` | detailed test cases when complex mode is triggered | raw test output |
| `plans/*` | dated plan cycles when complex mode is triggered | current-state summary |
| `handoffs/*` | optional durable Subagent briefs/returns for cross-session recovery, complex handoff, or explicit audit value | one-session response-local coordination or authoritative task status |
| `contracts/*` | optional confirmed durable producer-consumer contract details when interface detail is needed | temporary task logs |
| `features/archive.md` | Feature Monthly Archive locator and move ledger: stable Feature ID, current path, archive state, close date, one-line delivery locator, source/decision locators, last move | feature lifecycle, product meaning, requirement meaning, decision content, verification evidence |
| `memory-merges/MM-<merged-code-short-sha>-<conflict-topic>/README.md` | optional durable record for several coupled conflicts, cross-session handoff, substantial rollback/recovery evidence, or an explicitly requested report | small conversation-resolvable conflict, unchanged/all-path inventory, code merge, project encyclopedia, or authorization for later Git actions |
| `memory-merges/MM-<collision-safe-short-sha>/README.md` | explicitly authorized Full Memory Audit / Recovery ledger, exact plan, transaction, post-check, and restore evidence | the normal no-conflict or targeted conflict path |

Direct Edit creates no artifact. Do not add a Direct Edit row to this ownership table, create `.agent-loop/direct-edits/`, reuse a Lightweight Execution Card, append a per-edit Feature notes row, or write project memory merely to preserve the action. Its response-local result, final attributed diff, and minimum matched check are sufficient only for the trivial edit; an edit requiring durable recovery or a stable future fact exits Direct Edit before broader work.

The persisted Lightweight Execution Card is created under the one accepted memory root after clearly-eligible routing and before the first target write. Its month is the creation partition and never changes. The Agent checks the exact path before creation and uses the first free `-2`, `-3`, or later suffix in both filename and H1; it never truncates or overwrites an existing Change.

Agent Checker Rescue evidence remains response-local unless it must cross a session, handoff, or later action-specific Gate; then keep only a compact block in the existing owning Feature, Bug, Change, Requirement, ADR, Onboarding, or guidance artifact. Rescue creates no default artifact directory, exception registry, lifecycle, status, authorization, or reusable bypass.

Do not add a Change README, INDEX, archive locator, per-change summary, move, rehydrate, restore transaction, scheduler, or shared counter. Planned multi-session work, pause/resume lifecycle, handoff, Subagent execution, long observation, complex evidence, or Feature-level tracking still requires Feature construction.

Lightweight Change status is exactly:

```text
in-progress | completed | stopped
```

Memory state uses two separate axes:

```text
Memory Review: pending | complete
Memory Result: pending | none | synced | human-review
```

Valid combinations are `in-progress + pending/pending`, `stopped + complete/none`, and `completed + pending/pending | complete/none | complete/synced | complete/human-review`. `pending: verification not complete` and `pending: classify at completion` are valid only for `in-progress`. A completed card requires Plan closure or explanation, fresh verification, diff/scope review, concrete rollback, Result / Residuals, actual Memory Evidence, and a candidate target or concrete undecided-target reason. `none` requires a concrete reason. Code-only completion is invalid.

## Status Values

Use these status words:

```text
draft
active
blocked
paused
closed
```

Task status:

```text
todo
in-progress
review
done
blocked
skipped
```

Task status meaning:

- `todo`: not started
- `in-progress`: implementation, tests, or verification are underway
- `review`: implementation and fresh verification may exist, but Task Done Gate is not complete
- `done`: Task Done Gate passed; do not use for code-only completion
- `blocked`: cannot proceed without a blocker being resolved
- `skipped`: explicitly removed from the current feature scope after human-approved reconciliation; deferred work must first move to the owning requirement/phase backlog and leave current scope

Task Done Gate:

```text
done = implementation complete
     + Task Completion Review passed accepted authority, scope, diff, risk, rollback, and drift
     + required tests or substitute verification run fresh
     + evidence recorded in notes.md
     + Standards Review recorded when triggered
     + drift decision recorded
     + tasks.md or task detail names the current evidence pointer
```

Every `done` Task keeps its Task Completion Review evidence pointer current. A bounded Review Repair refreshes the affected pointer after fresh proof without repeating formal Task Completion Review; stale currentness returns the Task to `review`.

After all in-scope Tasks are `done` or Human-approved `skipped`, their Task Completion Review pointers are current, and Feature-wide Required Verification is current, record one read-only Final Review plus every type-valid owning-Agent finding disposition in `notes.md`. A current Final Review is completion evidence, not close, Git, release, or external-action authorization.

Archive dual-read is date-bounded rather than inferred from optional old review sections. A Feature whose `notes.md` (or fallback `spec.md`) has both `Created` and matching Close Record / Archive Readiness `Closed At` before `2026-08-29`, contains no current `Final Review` / `Task Completion Reviews` heading, and records the v1.5.8 Archive Readiness key `Feature Close Review: complete` remains legacy-readable without migration. A Feature created or closed on/after that contract cutoff, or any artifact containing a current review heading, must use `Final Review: complete` plus concrete current Final Review evidence. The legacy alias is historical compatibility only, not a current-format bypass.

When a Feature reopens, use the [confirmed follow-up](feature-follow-up.md#reopening-a-closed-feature) to separate close rounds. Review and archive the current round only. Keep task evidence anchors unique across rounds. The top-level `Status` in `tasks.md` describes the document. Check each live task row for its own terminal state and verify any scope removal. Exclude history, code samples and comments from current evidence.

Task mode:

```text
Agent-ready
Human-gated
```

Gate modes:

```text
Normal Two-Gate Feature Construction
Strict Mode
Feature Auto-Loop
Task Auto-Run
```

Feature notes own the compact derived package state:

```text
Implementation Readiness: preparing | review-ready | accepted
```

Gate 1 sets `preparing`; package completeness and consistency set `review-ready`; only the two Gate 2 approval choices set `accepted`. `Revise package` returns to `preparing`; `Pause` records a separate workflow transition and does not claim accepted readiness. This field is not Feature lifecycle and authorizes no target implementation, Git, external mutation, submit, release, or close by itself. `notes.md` also persists unique top-level Gate 1 decision, Gate 2 decision/time, complete Package Files, initially reviewed Agent-ready task IDs, the `Gate 2 Accepted Stories` snapshot derived at review, Active Plan Scope, Plan Evidence (`plan.md | plans/<detail>.md | no-plan:<accepted-task>`), the current No-Plan Decision binding, the Gate 2 Auto-Loop decision value, separate Later Start decision/time/Human evidence, and exact Gate Drift Assessments when needed. The Gate 2 decision/Auto-Loop/time values are the original durable accepted-review baseline, not a live execution-mode pointer. Package-only acceptance requires a later explicit Human start instruction plus current Feature Context, direct Agent review of the recorded package files/current artifacts, boundary assessment, and no-new-stop checks before execution; the Agent then preserves the Gate 2 baseline, records the separate Later Start transition, and updates project `Gate Mode`. Pause clears project `Gate Mode` and records a transition without rewriting accepted baseline or later-start evidence; Resume requires a newly confirmed mode. History sections never override current fields. Existing `spec.md`, `tasks.md`, `tests.md`, `plan.md`, and `notes.md` remain the owners; do not create a separate readiness artifact or hierarchy.

Legacy Feature notes without the three Later Start fields remain readable. Absence means no recorded later-start transition and grants nothing; a truthful historical Gate 2 approve-and-start record remains valid. Add the fields only during an otherwise authorized Gate evidence refresh or a valid later-start transition, never through silent approval backfill.

Human decision provenance is not represented by a locally generated signature or digest. The Agent may record `accepted` plus the Gate 2 decision/Auto-Loop/review-time baseline, or a separate Later Start decision/time/Human-evidence transition, only from reliable Human conversation or preserved Human decision evidence. If provenance is unavailable after resume or context loss, ask one blocking confirmation.

`Gate 2 Package Files` inventories `spec.md`, `tasks.md`, `tests.md`, `plan.md` when present, optional `context.md` / `contracts.md`, and every current file under triggered `tasks/`, `tests/`, `plans/`, and `contracts/` directories. AI owns every coverage, Gate, action, time, semantic, and drift decision. Legacy hash fields may remain as inert history in older Features, but current agents do not require, refresh, or use them for authorization or continuation.

The optional `notes.md` `Gate Drift Assessments` table records `Feature ID | Gate | Classification | Changed Areas | Evidence | Reason | Assessed At`. Allowed diagnostic classifications are `within-approved-boundary | feature-definition-change | implementation-boundary-change | unresolved`; they are not lifecycle values. The table is an Agent-owned audit log. After a within-boundary decision, record the exact transition and continue only when current package, Plan, verification, risk, and rollback remain inside the accepted boundary.

`Gate 2 Agent-ready Tasks` preserves the initial reviewed decomposition. `Gate 2 Accepted Stories` preserves the Story IDs derived from those tasks at Gate 2 and must not be reconstructed from later mutable rows. AI verifies that a new Agent-ready Task exists, maps to that snapshot and the accepted Product Slice/Acceptance, uses `Derived From` only as trace, and is bound by the current Plan. A new Task ID alone does not repeat Gate 2; a new execution boundary does. Missing identity, Human-gated mode, new Story/Acceptance, story mismatch, or changed verification/interface/risk/rollback obligations is a hard stop or repeats the owning review. A No-Plan path additionally binds the same task ID in top-level notes and records `No-Plan Decision: accepted` in its row/detail; the Agent owns both the structural read and Plan-trigger judgment.

Task-row metadata ends at the next Task or Markdown heading. Duplicate current `Mode`, `Covers Stories`, `Derived From`, or `No-Plan Decision` values are malformed; a later history section cannot provide current authorization. Package paths must remain Feature-relative and resolve inside the Feature root. Duplicate initial Task IDs fail closed under Agent review.

Branch Strategy adoption status:

```text
accepted
declined
not-needed
```

An unconfirmed recommendation has no accepted status. The optional strategy uses `existing-project | human-guided-release | not-applicable` profile values; `not-applicable` is reserved for a human-confirmed `declined` outcome with a concrete reason. Release lifecycle distinguishes `open | released / sealed`; sealed is immutable. These values describe evidence and policy only, never Git action authorization.

Do not create a default `.agent-loop/branches/` directory. Durable policy and Target Release Context live in `project.md`; feature branch state lives in `notes.md`, `plan.md`, or Submit / Integrate evidence.

Bug Status and Resolution are independent:

```text
Bug Status: reported | triaging | confirmed | in-progress | verifying | deferred | closed
Bug Resolution: unresolved | fixed | duplicate | not-a-bug | cannot-reproduce | accepted-risk | superseded
Bug Resolution Path: investigate-first | flow-back | linked-feature | maintenance-fix | requirement | no-fix
```

`closed` cannot use `unresolved`; `deferred` is not closed; reopen is append-only and restores `unresolved`. `bugs/INDEX.md` owns the Bug backlog. Do not copy Open Bugs, Deferred Bugs, assignees, or reproduction logs into `project.md`.

An `in-progress` Bug requires `flow-back | linked-feature | maintenance-fix` plus one Human-confirmed Fix Feature Target. `investigate-first`, `requirement`, and `no-fix` must not use `Status: in-progress`.

## Feature Monthly Archive Layout

Feature ID is stable while its location may be flat or archived:

```text
features/<feature-id>/                 active, blocked, paused, recent closed, or rehydrated
features/YYYY-MM/<feature-id>/         Human-reviewed archived closed history
features/archive.md                    root locator and move ledger
```

Archive state is `archived | rehydrated`; archive state is not feature lifecycle. Lifecycle remains `draft | active | blocked | paused | closed`, and active / blocked / paused features stay flat.

Plan each relative Markdown link from the final owner location to the final target across the entire batch. Keep the URL query and fragment. Never edit original Requirement files, nested source README files, or historical reports and proposals through a relative link. Show those references as preserved evidence. A relative decision link in the archive index is read from the resulting Feature spec. Check that it resolves after both archive and rehydrate.

For literal project paths, update only standalone references under the selected memory root, with an optional `./` prefix. Preserve external authority URLs and ticket locators exactly, including bare, quoted, code and autolink forms. A project path embedded inside a different path or URL is not a local reference.

Keep the complete Markdown destination, including balanced parentheses, separate from the optional link title. Apply the same rules when indexing a decision. Read Primary Authority Reference as a single value and Supporting Authority References as a semicolon-separated list. Keep project-relative locators usable with either path separator and with or without spaces around field delimiters. A semicolon inside a primary URL stays in that URL.

The archive table must read back exactly as planned. Preserve spacing within single-line summaries and decision paths. Retain nine columns for older readers. Tables with literal pipes use numeric escapes, protect literal entity prefixes and carry an `archive-cells numeric-pipes-v1` comment after the rows. Decode these escapes once only for marked tables. Unmarked historical entity text stays literal. Index encoding never changes a source file.

Feature Monthly Archive moves the complete eligible real directory without content compression. The scan is read-only, never follows ordinary symlinks, records uncertain/unsupported reference facts as advisory plan evidence, and marks a Feature-entry symlink without producing a normal directory move. A verified internal memory-root alias preserves its logical `.agent-loop/...` or legacy paths and contributes target evidence to the plan hash. The Agent reviews path, reference, conflict, risk, and recovery coverage; scan/check findings do not authorize or reject the operation. Apply requires the expected plan SHA-256 Batch Human Gate and rechecks real container/source/target shape before transaction creation, then retains the journal, exact precomputed reference edits, post-check, and restore. Apply cannot write outside the reviewed plan or project. Original human requirement source files are never rewritten.

Scope boundaries are explicit: no per-feature archive summary, no historical/ directory, no Deep Archive, no deletion/packing/scheduled archive, and No `--force`. A closed archived feature must rehydrate before reopened execution.

Record the active gate mode in `project.md` Current Work or the active feature `notes.md` checkpoint. Product meaning, Product Slice, scope, or acceptance changes invalidate Gate 1 and return readiness to `preparing`; material package changes invalidate Gate 2 and return readiness to `preparing`. Human-selected Strict Mode remains explicit stage-by-stage control.

## Post-Merge Memory Reconciliation Layout

For normal conflict-driven reconciliation, prefer conversation review for a small conflict. Create a report only for several coupled conflicts, cross-session handoff, substantial rollback/recovery evidence, or an explicit Human request:

```text
.agent-loop/memory-merges/MM-<merged-code-short-sha>-<conflict-topic>/README.md
```

Use `templates/memory-merge-report.md`. It contains only the observed conflict, minimum direct evidence, affected owner/references, resolution, verification, rollback, and unresolved choice. No conflict means no directory or report.

For explicitly authorized Full Memory Audit / Recovery, use:

```text
<memory-root>/memory-merges/MM-<collision-safe-short-sha>/README.md
<memory-root>/memory-merges/MM-<collision-safe-short-sha>/.memory-reconciliation-txn/  temporary only
```

Use `templates/full-memory-audit-report.md`. One full Merged Code SHA owns exactly one durable Full Audit report. Start the ID with 12 lowercase SHA characters and extend it only to avoid a collision with a different full SHA. Do not create `memory-merges/` during Init Project or Project Entry, and do not create a global transaction directory.

The current report directory may contain `.memory-reconciliation-txn/` only while Apply, post-check, or Restore is active. A successful finalize or proven restore removes transaction payloads after exact verification. A failed or unproven restore retains its journal and blocks later Apply and Git actions.

Both report types are evidence, not copies of canonical owners. Original human source, accepted Requirement/ADR/Human Decision meaning, append-only history, Feature/Bug state, enterprise project facts, and derived indexes remain owned by their existing artifacts.

Slice type:

```text
vertical
horizontal-foundation
```

Delivery Contract status:

```text
draft
accepted
implemented
verified
superseded
```

## Naming

Feature directory:

```text
.agent-loop/features/YYYY-MM-DD-<feature-slug>/
```

Maintenance fix feature directory:

```text
.agent-loop/features/YYYY-MM-DD-fix-<problem-slug>/
```

Do not create a separate `.agent-loop/maintenance/` root in v1. Maintenance fixes are narrow feature workspaces with `Feature Type: maintenance-fix`.

Core feature files keep stable names:

```text
spec.md
tasks.md
tests.md
plan.md
notes.md
```

The Feature Context Snapshot is derived execution context inside `spec.md` by default. Do not create optional `context.md` for an ordinary Feature. It may be added only through the existing Complex Artifact Human Gate when keeping the complete Snapshot in `spec.md` would make the Feature no longer locally understandable; `spec.md` keeps the summary, exact link, source identity, digests, and freshness. Generate Product and Decision Markdown digests after canonicalizing `CRLF` and lone `CR` to `LF`; the checker accepts legacy raw LF/CRLF digests so OS checkout behavior does not create false drift. Neither file owns product meaning.

Do not create dated variants like `tasks-2026-05-26.md` in v1.

Optional complex directories are allowed only after trigger conditions and human confirmation:

```text
tasks/
tests/
plans/
contracts/
```

Requirement set directory:

```text
.agent-loop/requirements/YYYY-MM-DD-<topic>/
```

The date is the archive date only. It is not a deadline, feature duration, implementation start date, or implementation end date.

Bug directory:

```text
.agent-loop/bugs/YYYY-MM-DD-<bug-slug>/
```

Create `bugs/` only after explicit bug-record, manage, investigate, or fix intent. Do not create an empty Bug directory during Project Entry. Bug directories may contain `README.md` and optional `evidence/`; explicitly forbid `.agent-loop/bugs/<bug>/tasks.md`, `.agent-loop/bugs/<bug>/tests.md`, `.agent-loop/bugs/<bug>/plan.md`, and any Bug implementation subtree. Every code repair remains in a normal, follow-up, or maintenance-fix Feature workspace.

Onboarding-db directory:

```text
.agent-loop/onboarding-db/
```

New Evidence-Graph + DDD onboarding-db writes are allowed only through `references/onboarding-knowledge-base.md` after Project Entry Scan or reliable project memory and human confirmation of the Onboarding Spec.

Do not create, refresh, reorganize, or complete onboarding-db artifacts through the removed legacy flow. Existing legacy onboarding-db files may be read as evidence when present, but they are not trusted without code reality checks and do not replace `project.md` or root guidance. Migrate or replace legacy files only through an accepted Onboarding Spec, Onboarding Tasks, and Full Execution Gate.

## Plan Lifecycle

`plan.md` is active, not archival.

It is the plan for the current task/story, while `tasks.md` is the durable ledger for the whole feature.

Do not rename `plan.md` to dated files. The design source requires stable core filenames. Use dated metadata inside the file:

```text
Plan ID: YYYY-MM-DD-<task-or-story>-<slug>
Created:
Updated:
Active Since:
Supersedes:
```

Allowed:

- replace it for the next task/story after important results are recorded in `notes.md`
- keep prior plan text only when it remains useful and concise

Required:

- record completed execution evidence in `notes.md`
- record completed or superseded plan cycles in `notes.md` under `Plan History`
- keep `tasks.md` as the durable status list
- update `plan.md` when switching to the next active task/story

## Complex Feature Rules

For large projects or features with many tasks:

- keep one feature directory
- keep `tasks.md`, `tests.md`, and `plan.md` as stable entry/index files
- group tasks by stage and barrier
- keep `plan.md` as the active pointer or compact active plan
- move finished task evidence to `notes.md`
- when complex artifact mode is triggered, put details in `tasks/`, `tests/`, and `plans/`

If the feature becomes too broad, split it into a new feature only after human confirmation.

## Borrowed Planning Discipline

Use these ideas without copying external directory structures:

- OpenSpec: active change has stable artifacts; close/archive records dated completion and merges lasting behavior into the source of truth.
- Spec Kit: implementation plan has a date, technical context, structure decision, gates, then tasks; tasks are grouped by phase/story with checkpoints.
- Superpowers: dated plan identity, exact files, exact verification commands, TDD steps, risks/rollback, and execution handoff.

In agent-loop this becomes:

```text
stable plan.md
+ dated Plan ID inside plan.md
+ completed plan cycle copied/summarized into notes.md Plan History
+ long-term behavior backfilled into project memory only when it affects future work
```

## Drift Rules

```text
current feature behavior changed -> update spec.md
Feature Context authority fact, source, locator, or digest changed -> read the fact scanner's `CHANGED` reasons, perform Agent semantic impact assessment, refresh derived spec.md Snapshot and optional context.md only when authority remains valid and meaning is unchanged, keep both in exact applicable fact/source/digest parity, and rerun when the selected adapter supports `CURRENT`
accepted Requirement product meaning changed -> Human-gated append-only Product Definition follow-up, advance README pointer, then recheck ADR / open Feature compatibility
legacy feature product intent conflict found -> stop for Requirement Conflict / Recovery; do not rewrite legacy product.md silently
cross-feature product consensus changed -> update project.md Product Context or Domain Language in simple mode, or project/product-context.md and project/domain-language.md in enterprise mode
task set/order changed -> update tasks.md
test strategy changed -> update tests.md
active execution changed -> update plan.md
actual execution/evidence changed -> update notes.md
Bug identity, evidence, Status, Resolution, Resolution Path, close, or reopen changed -> update the Bug README and its single matching bugs/INDEX.md row; keep history append-only
Feature repair evidence changed -> update Feature notes/tests plus the related Bug verification links; Feature tests do not auto-close the Bug
Requirement delivery truth changed because of Bug evidence -> run Human-gated Requirement Reconciliation; never rewrite the Requirement source or auto-change lifecycle
durable branch strategy or Target Release Context changed -> update project.md after human confirmation
feature Current Branch Context or branch-action evidence changed -> update notes.md / plan.md / Submit / Integrate record
confirmed producer-consumer API/event/public-data/UI-state/SDK-library/runtime interface changed -> update contracts.md and matching contracts/* detail after human confirmation; list affected consumers; ask human confirmation before accepting a breaking change
long-term project fact changed -> update project.md in simple mode, or matching project/*.md in enterprise mode
submission/integration happened -> update notes.md Submit / Integrate
new long-lived boundary directory created -> update project.md Directory Map in simple mode, or project/boundaries.md in enterprise mode, and propose directory AGENTS.md
old-project scan finding has low confidence -> record in project.md Project Entry Uncertainties in simple mode, or relevant enterprise detail uncertainty section, not as settled fact
```

Never overwrite human original requirements. Add a new file to the requirement set, create a new requirement set, or reference the original path.
