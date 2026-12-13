# Project Guidance

This reference applies only inside an explicitly managed workflow selected by the primary Agent Loop runtime. Its rules do not apply to ordinary local delivery.

Use this file for managed project adoption and long-term guidance. `CLAUDE.md` is optional. Missing compatibility files never block Codex startup, adoption or continuation. Preserve existing files unless their owners approve specific changes.

Before continuing a Feature, check for pending actions and competing work. Use [Feature recovery](autonomous-delivery.md) to reconcile only the original ticket. Withdrawing permission to execute can invalidate an assignment. Recording non-acceptance never authorizes a new one.

Choose the managed template only for this profile. Compare actual content as well as revision. Preserve local limits. The gateway projects the [verification boundary](managed-runtime.md#full-test-run-confirmation) for safe local full suites and independent external actions. Codex is the supported host. Retain other clients' existing instructions without promising their discovery or execution behavior.

## Core Split

```text
AGENTS.md / CLAUDE.md = agent startup guidance
.agent-loop/project.md = agent-loop project memory
.agent-loop/project/* = optional enterprise project memory details
.agent-loop/remote.md = local entry pointer for remote projects
.agent-loop/features/* = feature execution state
.agent-loop/features/*/spec.md = Feature bootstrap plus derived Feature Context Snapshot and Product Slice
.agent-loop/features/*/context.md = optional expanded derived context for a complex Feature; never independent product truth
.agent-loop/features/archive.md = Feature Monthly Archive locator for stable Feature IDs
.agent-loop/features/YYYY-MM/* = Human-gated closed-history month archive; never an execution path
.agent-loop/requirements/<record-date>-<topic>/product.md = Agent-authored Human-reviewed Product Definition
.agent-loop/requirements/<record-date>-<topic>/sources/* = preserved human source material when a new package needs a sources directory
<memory-root>/skills/INDEX.md = optional project-skill lifecycle and discovery index
<memory-root>/skills/<skill-name>/* = optional human-confirmed project-local capability
.agent-loop/memory-merges/MM-<short-sha>-<topic>/README.md = optional complex/cross-session conflict record
.agent-loop/memory-merges/MM-<short-sha>/README.md = explicitly authorized Full Memory Audit / Recovery; never a default empty directory
```

Default logical memory root is `.agent-loop/` because it is workflow metadata, not product code. Reuse legacy `agent-loop/` only when it is the single accepted root, and ask before migration. One verified internal alias may preserve either logical name. If both `.agent-loop/` and legacy `agent-loop/` exist, fail closed and route to Recovery. Broken/cyclic/external/file aliases also fail closed. Resolve `<memory-root>/skills/` against the same logical root for creation, validation and lookup.

Do not use `AGENTS.md` as a task log. Do not use `project.md` as the startup instruction file for every agent.

Root guidance may navigate a user Agent to the Feature Monthly Archive procedure, but it must not teach manual directory movement. Active/blocked/paused work remains at the first level. Archive and rehydrate use the canonical Python scan/check/apply/restore commands, an exact plan SHA-256 Human Gate, transaction recovery, and post-check; execution resumes only after rehydrate restores the flat feature path.

Keep recovery and Push decisions explicit. A restored audit (`已恢复`) still blocks work. A verified targeted resolution (`已解决`) does not clear another blocker. After a Strict Mode handoff, verify authorized Close of the same Feature before taking new work. Push only to the confirmed remote/ref even with a different or missing upstream. A handoff or pause alone never establishes Close.

Root guidance may also route an observed post-code-integration memory conflict, but the targeted fact-resolution rules and optional Full Memory Audit / Recovery stay in `memory-reconciliation.md`. Root guidance must say no observed conflict is `reconciliation-not-needed`, with no whole-memory scan or extra gate. Refresh the root submit managed block when this concise route is absent or its full template block revision is stale; do not copy the detailed procedure into the target root file.

The Workflow Gateway Map contains one exact first-hop row for an already-defined actionable ordinary non-Bug change, pointing first to `Direct Edit Assessment` and `references/direct-edit-fast-path.md`; that owner escalates ineligible work to `references/lightweight-change-lane.md`, Feature, Bug, Requirements Discussion, or Human Choice. Product meaning that is still being shaped remains in Requirements Discussion. Direct Edit eligibility, hard exits, exact final check, zero-artifact boundary, Lightweight card fields, Adaptive Plan/Repair-First Verification, scope expansion, completion, and gate details belong in those references, not root `AGENTS.md`.

Root Agent Ownership projects only one concise Repair-First reminder: during Review, correct an authorized `within-approved-boundary` implementation first, verify it fresh, and surface specific optional regression protection. Detailed Review Repair ordering, current-proof versus advisory rules, Lightweight eligibility, evidence, and exit conditions remain owned by `references/managed-runtime.md`, `references/stage-guides.md`, and `references/lightweight-change-lane.md`.

The Checker Recovery Gateway contains one concise row for a remaining canonical Agent Loop checker that still contradicts published authority after an exact rerun. Reproducible contradictions route to `Diagnose Failure / Checker Recovery` and `references/checker-recovery.md`; root guidance must not copy the detailed classification, fixture, RED/GREEN, isolation, substitute-evidence, expiry, or formal-repair algorithm. The Evidence Gate must keep suspected checker repair Human-authorized and forbid silent bypass or canonical-pass claims. Feature Definition Review and Implementation Readiness Review do not use this gateway as a precondition.

## Root Agent Bootstrap Gate

The Feature Construction / Runtime Continuation gateway keeps its existing first hop. Its conditional reminder points authorized Feature Auto-Loop work to `references/autonomous-delivery.md`. Only `workflow-stage-map` has a new content revision for this reminder. Compare other sections to their own markers. Retain project-owned text and request the existing guidance confirmation for any refresh. Keep tickets, budgets, execution logs and console snapshots out of managed blocks.

Root `AGENTS.md` is the bootstrap node that teaches future agents how to enter `agent-loop`. It is not optional project decoration.

For Codex, keep the role and capabilities at the beginning of the `bootstrap` block so a new session can discover them without a shortcut. Explain them in the project's language. Retain the names `Agent Loop`, `agent-loop`, `Codex` and the four optional skill names. Explain that Codex recovers current work and owns authorized delivery, the human retains decisions, and status questions stay read-only. Keep current progress in project records. Do not recite this introduction on every turn.

During the normal guidance review, check which file Codex can see. A root `AGENTS.override.md` takes precedence over `AGENTS.md`. Check more specific instructions on the path to the working directory and the configured project instruction budget (default 32 KiB). Preserve overrides and local rules. If the introduction is hidden, propose a minimal, reviewed change to the effective instructions. Confirm it in a new session. The [Codex shortcuts](autonomous-delivery.md#codex-shortcuts) report root visibility hints only. Installing them does not change a project's instructions. Compare the `managed` profile when it is explicitly selected. A template hint from the root check never changes workflow ownership.

Bootstrap Protocol must say root AGENTS.md is a bootstrap cache, not a replacement for the agent-loop skill. During Project Entry, Resume, Re-Adopt, stage boundaries, after context compaction, after a long-running session, or whenever workflow state is uncertain, if the runtime exposes the agent-loop skill, load/use it before making agent-loop workflow decisions. Stage Helper Capability Scan happens only after the agent-loop controller is active or unavailable/load-failed because helper scan resolves stage methods, not the controller itself. If the skill is unavailable or load-failed, root fallback must force Strict Mode, suspend auto grants, allow only Chat/read-only entry/recovery/operational analysis, forbid Execute/Human-gated writes/Submit/Pause/Close, and report how to restore the skill.

Every time `agent-loop` is used inside a target project, check root guidance before feature work:

```text
1. Read root AGENTS.md if present.
2. Read root CLAUDE.md if present.
3. Only when a pointer is requested or required by the project, check whether CLAUDE.md points to AGENTS.md.
4. Apply the Bootstrap Protocol skill-loading step when the runtime exposes the agent-loop skill.
5. Check whether AGENTS.md contains the required bootstrap sections.
6. If AGENTS.md uses agent-loop managed blocks, compare each managed block `section` and `block-version` with the current root AGENTS template.
7. If `scripts/check-root-agents-blocks.py` is available in the local `agent-loop` skill package, run it with Python 3.10+ against the current `templates/managed-root-AGENTS.md` and target root `AGENTS.md`; use its report as the managed-block drift evidence. Use `python3` on macOS or `py -3` / `python` on Windows. If Python 3.10+ is unavailable, fail closed and report the capability gap instead of using an obsolete checker implementation.
8. If `<memory-root>/skills/INDEX.md` exists, read its metadata, verify each referenced `active` path and exact INDEX row plus instruction-bearing/executable files against the SHA-256 manifest, and exclude missing, mismatched, `proposed`, `disabled`, and `deprecated` skills from normal routing.
9. Before claiming no relevant project skill or entering a generic execution fallback, check `<memory-root>/skills/INDEX.md`; if an active skill matches, load it read-only and keep the per-invocation Execution Gate.
10. Record or update guidance status in project.md.
11. If missing or stale, propose a repair through Human Review Summary.
```

`AGENTS.md` is stale when any of these are missing or contradicted:

- project uses `agent-loop`
- Codex bootstrap introduction covering the delivery role, plain-language use, human decisions and optional `$loop-start`, `$loop-check`, `$loop-tidy` and `$loop-board` capabilities
- Bootstrap Protocol is missing skill-loading/fallback rules: root guidance must say root `AGENTS.md` is a bootstrap cache rather than a replacement for the `agent-loop` skill, must load/use the available skill before agent-loop workflow decisions, and must say Stage Helper Capability Scan happens only after the controller is active or unavailable/load-failed
- Message Intent Guard: distinguish Chat, Requirements Discussion, already-defined ordinary non-Bug change, explicit Bug/follow-up, Feature Request, Operational Support, Project Skill, Archive/Rehydrate, Memory Reconciliation, proposal/deferred, and lifecycle requests before project-state routing
- Workflow Gateway Map: route each startup signal family to exactly one first hop and exact published reference set; root guidance is navigation only, while `references/managed-runtime.md` owns the complete leaf-stage order
- Direct Edit / Lightweight Gateway: route only already-defined actionable non-Bug work first to `references/direct-edit-fast-path.md`; ineligible persistent bounded work escalates to `references/lightweight-change-lane.md`, while unresolved product meaning remains in Requirements Discussion
- Bootstrap Protocol: inspect `.agent-loop/`, classify the stage, and recommend exactly one next action
- Bootstrap Protocol lacks the concise Project Skill discovery-before-fallback reminder; detailed result names, drift handling, manifest procedure, and precedence remain in `references/managed-runtime.md` and `references/project-skills.md`, not root guidance
- Agent Ownership: agents own the project outcome as well as the loop, inspect safely available evidence before asking, and continue through authorized scope until verified completion or a concrete Human Gate
- Stage Helper Capability Scan: agents actively check available skills/plugins/helpers before fallback stage guidance
- Gate Modes: normal Feature construction has Gate 1 Feature Definition Review for Goal/Scope/Acceptance/Exclusions and Gate 2 Implementation Readiness Review for Execution Boundary/Verification/Risk/Rollback/start choice; AI evaluates Package Files completeness, Gate/action/time consistency, all semantic drift and Task/Plan binding without a local Feature Gate Checker; Feature Auto-Loop starts from Gate 2 approve-and-start or a valid separate later-start transition that preserves a package-only Gate 2 baseline, and Task Auto-Run remains one accepted task/story
- Feature Context startup invariant: before Task/Test/Plan/Execute/Resume relies on a Feature, load `spec.md` and run the Requirement/ADR fact scanner; `CURRENT` permits reliance, `CHANGED` requires Agent impact assessment/refresh, and only physical authority contradictions return `BLOCKED`
- Required Stops: all six visible classes — Semantic, Scope And Risk, Execution, Evidence, External Mutation, and Git And Lifecycle — plus explicit Auto Mode non-bypass
- Checker Recovery Gateway: exact rerun routes a canonical Agent Loop checker failure to `references/checker-recovery.md`; isolated repair is Human-authorized and cannot be presented as canonical pass
- Completion Rules: code changes alone are not done; every Task passes its built-in Task Completion Review, the complete Feature gets one current read-only Final Review with finding dispositions, and fresh verification, Drift Check, project-memory evidence, Feature Completion Check, and the Human Close Gate remain visible
- Submit And Commit Rules: normal submit keeps intended-file review; an explicit commit or commit-and-push request enters Full-Worktree Git Fast Path, which shows one lightweight confirmation of the entire-worktree summary and Agent-proposed commit message, runs no tests or quality Review merely for Git, never infers Push from plain commit, discloses predictable Push-triggered CI without duplicating it locally, and rechecks the latest inputs for required local release evidence
- Artifact Authority: Requirement, Decision / ADR, Feature, Bug, Lightweight Execution Card, and project memory retain distinct ownership
- Submit And Commit Rules lack the concise post-code-integration reminder to reconcile changed Agent Loop memory before push/release/Source cleanup
- root/directory guidance boundaries and requirement archive rules
- managed block markers are missing for `agent-loop` maintained sections, unless the file is intentionally fully human-owned and the human has deferred managed block adoption
- a managed block from the current root AGENTS template is missing, has no `block-version`, or has an older `block-version` than the current template
- a managed block has a date-only, malformed, or different `block-version`; exact full template block-version match is required

For a project that requires a compatibility pointer, `CLAUDE.md` is stale when it duplicates rules or fails to reference `AGENTS.md`. Otherwise leave it alone.

Project Entry Scan, re-adoption, or project initialization is not complete until:

```text
AGENTS.md status = present | created | human-deferred
Optional client status = not-applicable by default. No explicit deferral needed.
```

If the human defers guidance repair, record the defer decision and reason in `project.md`. Do not silently treat missing root guidance as healthy.

## Root Guidance Default

Recommend creating or updating `AGENTS.md` for Codex. Check any effective override first. Only write after human confirmation.
Only write after human confirmation.

For any project that is initialized, Project Entry scanned, re-adopted, or otherwise managed by `agent-loop`, root guidance must be checked every time the agent enters the project:

```text
AGENTS.md status: present | created | stale | missing | human-deferred
CLAUDE.md status (optional): not-applicable | points-to-AGENTS | created-pointer | stale | missing | human-deferred
```

Project Entry Scan requires current Codex guidance or explicit deferral. Record the decision in `project.md`. Never request deferral for missing optional files.

Guidance language should follow the project language when it is clear from existing docs or human preference.

If the project language is unclear, default to English.

If the project uses Chinese or the human explicitly asks for Chinese guidance, write root and directory guidance in Chinese, while keeping stable artifact names, stage names, and file paths in English, such as `agent-loop`, `Requirement Archive`, `Feature Spec`, `Task Auto-Run`, `project.md`, and `requirements/`.

For a local directory that is only a remote-project entry point, create local root guidance only if it helps future agents re-enter the remote workflow. Full project guidance should live in the remote project when remote writes are allowed.

Maintain `AGENTS.md` as the primary file. For a requested compatibility pointer use a short `CLAUDE.md` reference to `AGENTS.md` without duplicating rules.

Never overwrite an existing ordinary `CLAUDE.md` or `AGENTS.md` without reading it, summarizing the proposed migration, and getting human confirmation.

## Managed Blocks

Use managed blocks to mark content maintained by `agent-loop` inside root `AGENTS.md`:

```md
<!-- agent-loop:managed-start section:<name> source:<path-or-artifact> block-version:<agent-loop-version>-<YYYYMMDD>[.<same-day-revision>] -->
...
<!-- agent-loop:managed-end section:<name> -->
```

Recommended section names:

```text
bootstrap
message-intent
workflow-stage-map
ownership
gates
required-stops
completion
artifacts
submit
directory-guidance
architecture
commands
hard-constraints
```

Rules:

- `agent-loop` may propose updates inside managed blocks when the source artifact changes.
- Managed blocks must include `section`; they should include `source` when the content comes from a stable artifact such as `.agent-loop/project.md`, `.agent-loop/project/*.md`, or `ARCHITECTURE.md`.
- Every managed block should include a full content revision so future agents can refresh specific blocks even when the skill version did not change. Use `block-version:<agent-loop-version>-<YYYYMMDD>[.<same-day-revision>]`; do not shorten it to the skill version alone. The numeric suffix is optional for the first revision that day and required when managed content changes again on the same day.
- Content outside managed blocks is human/project-owned. Do not rewrite it automatically.
- Managed block maintenance rules belong here and in refresh tooling; do not require the target root `AGENTS.md` to include a separate Managed Block Rule prose section.
- If an existing `AGENTS.md` has no managed blocks, propose adding the minimal needed managed blocks instead of replacing the whole file.
- If a block-version is missing or older than the current template, treat that block as stale.
- Treat bare skill-version-only block revisions such as `block-version:2.0.0` as stale because they cannot distinguish same-version template revisions.
- If a managed block exists in the current template but is missing from root AGENTS.md, treat it as a missing managed block and propose adding it.
- If a managed block source is missing, stale, or contradictory, classify the block as stale and propose either source correction or block refresh through Human Review Summary.
- If marker pairs are broken, duplicated, nested, or ambiguous, stop and ask before editing.
- Do not put task status, feature progress, raw requirements, plans, or test output inside managed blocks.
- Avoid duplicating managed blocks in optional client pointers.

Managed block detection checklist:

1. Count every `agent-loop:managed-start` and `agent-loop:managed-end`; counts must match.
2. Parse `section:<name>` from every start marker and end marker; each start section must have exactly one matching end section.
3. Reject duplicate active sections in the same `AGENTS.md` unless the human explicitly asks to merge or repair them.
4. Reject nested managed blocks.
5. Reject orphan end markers and start markers without an end marker.
6. Check that each start marker has `section`; check `source` when the block claims to mirror a stable artifact.
7. Parse `block-version` from each managed block when present and compare it with the matching section in the current root AGENTS template.
8. Check whether each `source` path exists or is intentionally external/deferred before relying on it.
9. Classify malformed, duplicate, nested, orphan, or escaping-source structure as `STRUCTURAL_INVALID / 1`. Classify missing/stale revision, missing source, unexpected section, or Agent Loop-owned body drift as `STRUCTURAL_CHANGED / 0`; the Agent reviews its impact before proposing a Human-gated refresh.

If `scripts/check-root-agents-blocks.py` is available, run it with Python 3.10+ as the first read-only managed-block drift check. It returns `STRUCTURAL_CURRENT / 0`, `STRUCTURAL_CHANGED / 0`, or `STRUCTURAL_INVALID / 1`. The script checks marker structure, section/revision/source facts, and normalized bodies only for `source:agent-loop-skill` blocks; project-owned block meaning remains an Agent comparison against its source. Its output is evidence for the Human Review Summary, never approval to write or a claim that all project-owned prose is current. Missing or unsupported Python is a capability blocker for checker-backed evidence, not permission to fall back to old rules.

Managed block update flow:

1. Read the existing `AGENTS.md`.
2. Identify managed blocks and their sources.
3. Compare source facts, required sections, and per-block `block-version` with the current root AGENTS template.
4. Present a table with block, source, current summary, proposed change, and risk.
5. Ask human confirmation.
6. Update only approved managed blocks; preserve all other content byte-for-byte where practical.
7. Record guidance status and source evidence in `project.md`.

## Root AGENTS Refresh Protocol

Use this protocol when root `AGENTS.md` exists and the project already uses `agent-loop`.

1. Read the existing root `AGENTS.md` before proposing updates.
2. If available, run `python3 scripts/check-root-agents-blocks.py --template <agent-loop-skill>/templates/managed-root-AGENTS.md --target <project>/AGENTS.md` on macOS, or the equivalent `py -3 scripts\check-root-agents-blocks.py ...` command on Windows, and use the report as read-only drift evidence.
3. Validate managed block markers with the managed block detection checklist.
4. Compare each managed block `section` and `block-version` against the current root AGENTS template.
5. Treat missing, older, bare skill-version-only, date-only, malformed, or different `block-version` values as stale; exact full template block-version match is required.
6. If a managed block exists in the current template but is missing from root AGENTS.md, treat it as a missing managed block and propose adding it.
7. Do not require a separate Managed Block Rule or Agent Loop Guidance Version prose section in target root `AGENTS.md`; managed block maintenance rules live in this reference and refresh tooling.
8. Copy the exact start marker metadata for each refreshed section from the current root AGENTS template unless the section source must point at a target-project artifact. If the target project uses legacy `agent-loop/` instead of `.agent-loop/`, adjust only the `source`; keep the template `block-version` unchanged.
9. Run AGENTS Cleanup / Migration Review for content outside managed blocks before writing.
10. Present a Human Review Summary with block, current block-version, template block-version, checker status, proposed change, risk, and human decision.
11. Preserve all content outside managed blocks unless each cleanup, replacement, or migration item is listed in Human Review Summary and separately approved. Do not treat "refresh AGENTS.md quickly" or similar wording as blanket approval to replace the whole file with `templates/managed-root-AGENTS.md`.
12. Update only approved managed blocks and record the guidance status in `project.md`.

## AGENTS Cleanup / Migration Review

Run this review when creating or updating root `AGENTS.md`, during Project Entry Scan, during Re-Adopt, during root guidance version refresh, or when root guidance is stale.

Inspect existing root `AGENTS.md` and `CLAUDE.md`. Classify content outside managed blocks before writing:

| Classification | Meaning | Default action |
|---|---|---|
| agent-loop startup guidance | bootstrap, ownership, gates, stops, submit, artifact routing | move into or refresh managed blocks |
| conflicting workflow rule | rules that contradict current agent-loop gates, artifact paths, task status, review, submit, or memory rules | list the conflict and ask whether to remove, replace, or keep as a project override |
| long-term project memory | tech stack, commands, architecture boundaries, domain terms, test strategy, environments, durable capabilities, constraints, current work | propose migration to `.agent-loop/project.md` or enterprise `.agent-loop/project/*.md` |
| human/project-owned notes | team conventions, local background, policy that does not conflict with agent-loop | preserve outside managed blocks |
| temporary/task material | task logs, feature progress, raw requirements, temporary plans, test output | propose moving to feature `notes.md`, feature docs, `.agent-loop/requirements/`, or project docs |

Present an AGENTS cleanup / migration Human Review Summary before changing files:

| Content / Location | Classification | Conflict or Memory Target | Proposed Action | Risk | Human Decision |
|---|---|---|---|---|---|

Rules:

- Do not delete, move, or rewrite human-owned content automatically.
- If a conflicting rule is intentional, keep it only after human confirmation and record the override in project memory when it affects future agents.
- If long-term project memory is migrated, preserve the source location as evidence and update `project.md` or enterprise project-memory detail files only after human confirmation.
- Root `AGENTS.md` should keep only startup-critical summaries. Rich long-term memory belongs in `.agent-loop/project.md`, enterprise `.agent-loop/project/*.md`, or project docs.
- Only include a `CLAUDE.md` conversion in cleanup review when requested or required by the project.

## Root `AGENTS.md` Should Contain

Keep it short and long-lived:

- project uses `agent-loop`
- a brief introduction in `bootstrap` to Codex's delivery role, plain-language requests, Human Gates and the four optional Codex shortcuts
- Bootstrap Protocol skill loading: root `AGENTS.md` is bootstrap guidance, not a replacement for the `agent-loop` skill; if the runtime exposes the skill, load/use it before making workflow decisions, especially during Project Entry, Resume, Re-Adopt, stage boundaries, after context compaction, or when workflow state is uncertain; Stage Helper Capability Scan happens only after the controller is active or unavailable/load-failed; unavailable/load-failed fallback forces Strict Mode and permits only Chat/read-only entry/recovery/operational analysis while Execute, Human-gated writes, Submit, Pause, and Close remain blocked
- Message Intent Guard: before project-state routing, distinguish Chat, Requirements Discussion, already-defined ordinary non-Bug change, explicit Bug/follow-up, Feature Request, Operational Support, Project Skill, Archive/Rehydrate, Memory Reconciliation, proposal/deferred, and lifecycle requests; keep eligibility, internal methods, lifecycle algorithms, and artifact-writing rules in the exact Gateway owners
- Workflow Gateway Map: after intent and project-state classification, route the 17 startup signal families to exactly one first hop and its exact published reference set; load the matching owner before acting, while `references/managed-runtime.md` retains the complete leaf-stage order
- Root Agent Bootstrap: read `AGENTS.md`, inspect `.agent-loop/`, classify the current stage, and recommend exactly one next action
- guidance language follows project language; keep stable artifact/stage names in English
- before development, discover exactly one `.agent-loop/` or accepted legacy `agent-loop/` root; if reliable memory is missing, route to Project Entry / Init
- read only stage-relevant project memory, remote-entry evidence, Active Feature artifacts, and linked detail
- if `<memory-root>/skills/INDEX.md` exists, read INDEX metadata, verify each referenced `active` path and exact INDEX row plus instruction-bearing/executable files against the SHA-256 manifest, and load only matching `bootstrap` or `on-demand` project skills; discovery and loading do not authorize execution
- before claiming no relevant project skill or entering a generic execution fallback, check `<memory-root>/skills/INDEX.md`; if an active skill matches, load it read-only and keep the per-invocation Execution Gate
- if `project.md` says `Status: remote-entry`, read `.agent-loop/remote.md` and verify the remote project before acting
- if the project used `agent-loop` before but recent development bypassed it, route to Re-Adopt Agent Loop Project before new feature work
- Operational Support, Bug / Feature Follow-up, Requirements, Decision, Feature Construction, Project Skill, Archive, Memory Reconciliation, Lifecycle, and Chat enter through their exact Gateway rows; their eligibility, lifecycle, and algorithms remain in the linked published owners
- when working in a subdirectory, check for the nearest directory-level `AGENTS.md`
- when creating a new long-lived boundary directory, propose a directory-level `AGENTS.md` before or alongside the directory creation
- keep human source/product meaning, accepted technical landing, implementation, defect identity/lifecycle, bounded Change evidence, and durable current facts in their distinct owning artifacts
- when existing branch rules are confused, target version is unclear, or customer boundaries are risky, load `references/branch-management.md`, recommend the optional profile, and adopt it only after explicit human acceptance; recommendation/adoption never authorizes a Git action
- Agent Ownership: agents own the project outcome as well as the loop, inspect safely available evidence before asking, classify the current stage, recommend exactly one next action, propose missing artifacts, and continue through authorized scope until verified completion or a concrete Human Gate
- Stage Helper Capability Scan: before every helper-friendly stage listed in `skill-routing.md`, inspect the current runtime for available helper skills/plugins such as Superpowers; use matching helpers as methods while keeping agent-loop control
- Feature construction normally stops at two reviews: Gate 1 confirms Goal, Scope, Acceptance, and Explicit Exclusions and authorizes package preparation; Gate 2 confirms Execution Boundary, Verification, Risk/Rollback, and start choice. AI directly evaluates Package Files completeness, Gate/action/time consistency, later boundary drift, and current Story/Task/Plan meaning; no local Feature Gate Checker or digest is required. A new Task ID inside the accepted boundary does not itself repeat Gate 2. Ask before each stage only in human-selected Strict Mode.
- Distinguish definition drift (Gate 1 before Gate 2), execution-only drift (Gate 2), and within-scope decomposition (check current plan and evidence). After a failed submit recommend one unblock action even when more work remains.
- use table-first Human Review Summary for non-trivial confirmations
- Autonomous Execution After Approval: Gate 1 preparation continues across internal quality stages without target implementation; Gate 2 approve-and-start enables Feature Auto-Loop; Task Auto-Run continues one accepted execution unit; none bypass the six Gate classes
- before Task/Test/Plan/Execute/Resume relies on a Feature, load its Feature Context Snapshot and run the Requirement/ADR fact scanner; `CHANGED` is advisory evidence requiring Agent assessment and refresh to `CURRENT`, while physical `BLOCKED` stops Auto Mode for Recovery/source repair
- completion and submit projection: built-in Task Completion Review, one current Final Review with finding dispositions, fresh verification, Drift Check, Project Memory evidence, Feature Completion Check, Human Close Gate, intended-file-only submit scope, and independent lifecycle/Git confirmations
- stable project commands and hard constraints, only if every agent should know them immediately
- managed block markers for `agent-loop` maintained sections, so future updates do not overwrite human-owned content
- stale detection: if future agents cannot learn Bootstrap, project-outcome Agent Ownership, Message Intent Guard, Workflow Gateway Map, Gate Modes/six stop classes, Completion, Submit, and Artifact Authority from root guidance, if any Gateway reference does not resolve in the installed package, or if managed block revisions differ from the current template, propose a Human-reviewed root update

## Root `AGENTS.md` Should Not Contain

- current task status
- feature execution logs
- temporary plans
- test output transcripts
- meeting notes
- raw requirements or prototype content
- long duplicated documentation

Those belong in `.agent-loop/` or project docs.

## `project.md` Should Contain

Use `.agent-loop/project.md` for richer memory:

- project summary
- guidance language
- project memory mode: simple | enterprise
- architecture profile: project shape, language adapter, framework adapter, and DDD intensity
- product context
- tech stack
- domain language / glossary
- current capabilities
- evidence and confidence for capabilities, commands, and boundaries
- Current Work
- Active Feature / Paused Features
- Next Suggested Action
- directory map
- directory guidance inventory
- test commands
- Project Entry uncertainties
- known constraints
- long-term decisions
- human-confirmed Branch Strategy with Adoption Status, Profile, patterns, sealed-release rule, customer isolation, deletion policy, confirmation, and evidence
- current Target Release Context pointer; mutable Current Branch Context remains in feature notes/plan/submit evidence

In simple mode, `project.md` may contain the long-term project memory body.

In enterprise mode, keep `project.md` short: current work, next suggested action, memory index, and open uncertainties. Put detailed long-term knowledge under `.agent-loop/project/*.md`. Use `project-memory-mode.md` for triggers and routing.

Architecture defaults are DDD-inspired, but code layouts are advisory and stack-adapted. New projects may use a confirmed scaffold. Existing projects should record current structure and framework conventions instead of being reshaped without explicit human approval.

If a rule is both project-critical and needed on every agent startup, summarize it in `AGENTS.md` and keep details in `project.md`.

## Directory-Level Guidance

Suggest directory-level `AGENTS.md` only for long-lived boundaries with their own rules.

Good candidates:

- app roots: `apps/web/`, `backend/`, `frontend/`
- packages with independent APIs or tests: `packages/core/`, `packages/db/`
- test strategy roots: `tests/e2e/`, `tests/api/`
- security/data/runtime boundaries
- plugin or extension roots
- docs roots with their own fact-source rules

Poor candidates:

- single component folders
- ordinary utilities
- feature implementation folders
- temporary migration folders
- directories whose rules duplicate the parent

Ask:

```text
Does this directory have a distinct tech stack?
Does it have distinct verification commands?
Does it define a security/data/architecture boundary?
Does it have dependency direction rules?
Do agents often need special warnings here?
Would this rule still matter next month?
```

If mostly yes, propose a directory `AGENTS.md`. If no, keep the rule in `project.md`, `tasks.md`, or `notes.md`.

## New Directory Creation Rule

When a task creates a new durable directory, classify it before writing guidance:

```text
boundary directory = consider AGENTS.md
ordinary implementation directory = no AGENTS.md
temporary directory = no AGENTS.md
```

Boundary directories include new app roots, package roots, service roots, test roots, plugin roots, security/data/runtime boundaries, and docs roots with their own source-of-truth rules.

If it is a boundary directory:

1. Add or update the directory entry in `.agent-loop/project.md`.
2. Propose a directory-level `AGENTS.md` using `templates/directory-AGENTS.md`.
3. Ask human confirmation before writing it.
4. If declined, record `Guidance: not needed` or `Guidance: deferred` in `project.md`.

Do not create a `CLAUDE.md` in every directory by default. Prefer directory `AGENTS.md`; create a `CLAUDE.md` pointer only if the project explicitly needs Claude-specific discovery there.

## Sync Triggers

During Drift Check, Submit, or Close, ask whether to update `AGENTS.md` only when long-term startup guidance changed:

- package manager or major commands changed
- test/lint/typecheck commands changed
- architecture or dependency direction changed
- directory responsibility changed
- security, auth, data, tenant, or approval boundary changed
- project starts using or stops using a required skill/workflow
- project-skill discovery, loading, lifecycle, or execution-gate startup guidance changed

Do not sync `AGENTS.md` for normal feature progress.

## Template Use

Use:

```text
templates/managed-root-AGENTS.md
templates/root-CLAUDE.md
templates/directory-AGENTS.md
```

Then adapt to the actual project. Keep each `AGENTS.md` concise and avoid repeating parent content.
