# Agent Loop Design Reference

This reference applies only inside an explicitly managed workflow selected by the primary Agent Loop runtime. Its rules do not apply to ordinary local delivery.

Use this reference when the main skill needs definitions, entry scenarios, or flow rules.

## Published Source Of Truth

This file is the published core model and constraint source. `managed-runtime.md` is the published executable routing, stage-order, gate, and state-transition source. Both ship inside the skill package and must change together when core behavior changes.

Workspace-level drafts and historical design documents may explain rationale, but they are not distributed dependencies and cannot override the published package. Other references implement stages without changing this model or `managed-runtime.md` routing.

The core constraints are:

- single-person + CLI agent first
- human controls goals, source requirements, and stage gates
- A new Effective Product Definition cannot bypass Product Human Review confirmation. That confirmation remains separate from Requirement lifecycle, ADR, Feature start, implementation, and Git authorization.
- agent controls workflow mechanics, artifacts, implementation, verification, and backfill
- Each accepted Feature outcome needs fresh proof. Tasks are an adaptable decomposition of that outcome. Inside an existing Feature Auto-Loop grant, `autonomous-delivery.md` projects the approved work into resumable assignments and a human-readable snapshot. The host owns decisions and actual work. Only scheduling state is local to the worktree. No new stage, approval, durable memory authority or default Delivery Contract is introduced.
- `.agent-loop/` is the default logical workflow memory root; legacy `agent-loop/` may be read and migrated only after confirmation. One verified internal alias may preserve either logical name. If both `.agent-loop/` and legacy `agent-loop/` exist, fail closed and route to Recovery. Broken/cyclic/external/file aliases also fail closed.
- local remote-entry directories use thin local `.agent-loop/remote.md` and `project.md`; full memory should live with the remote source of truth when possible
- root `AGENTS.md` guides Codex. Retain existing client instructions. No additional client file is required.
- root `AGENTS.md` is a compact startup contract and first-hop Gateway projection; `managed-runtime.md` owns the complete executable Stage Order and owning references hold detailed algorithms
- `project.md` is project-level long-term memory
- Project Memory Mode is `simple` by default; in `enterprise`, `project.md` becomes an index and long-term details move to optional `.agent-loop/project/*.md`
- `project.md` owns cross-feature Product Context and Domain Language
- Human-Guided Branch Management is an optional internal Branch Strategy Check, not a canonical stage and not a mandatory Git Flow migration
- a durable Branch Strategy is recorded in `project.md` only after explicit human acceptance; `declined` uses `Profile: not-applicable` plus a concrete reason, not-needed keeps the lightweight existing-project profile, and an unconfirmed recommendation is never `accepted`
- a Branch Action Gate confirms creation or switching of one exact development branch; strategy adoption, plan acceptance, and auto modes never satisfy it
- Tag, Push, Release, Publish, and Seal remain independent action gates. One Batch Human Review may display several rows, but every row keeps its own exact scope, preconditions, decision, and result.
- `project.md` owns the accepted long-term strategy and current Target Release Context pointer; mutable per-feature branch state belongs in feature notes, plan, or Submit / Integrate evidence
- standard and customer release aggregation branches are retained; formally released versions are sealed; customer customization cannot flow wholesale into the standard product line
- branch-specific Target Release Context and Target Branch stops apply only to an adopted strategy or versioned/customer delivery; a confirmed simple `not-needed` path continues without those fields
- Post-Merge Memory Reconciliation is an internal Submit / Integrate method after verified code integration, not a canonical stage or message intent; it never performs code merge or authorizes a later Git action
- normal reconciliation is conflict-driven: no observed conflict means `reconciliation-not-needed`, no scan/report/reconciliation gate, and no later-gate blocker
- for an observed conflict, the Agent reads only its semantic owner, direct references/indexes, and minimum direct evidence; it rewrites fact-determined current meaning and asks the human only when multiple meanings remain legitimate
- accepted Requirement/Product/ADR/Human Decision meaning remains authoritative for its question while merged code/tests/config prove implementation reality; neither Source nor Target wins globally
- the four-snapshot Target Canonical Memory Spine, Path Accounting Ledger, Desired Target Memory Snapshot, exact Plan Hash, and transactional Apply/Restore tooling belong only to explicitly authorized Full Memory Audit / Recovery
- optional `<memory-root>/skills/` owns Human-gated project-local reusable capabilities; `INDEX.md` owns lifecycle and discovery metadata
- open Feature authority uses Feature Authority, Bug Authority, and Human Authority as adapter families rather than a closed enum; Requirement Product Definition remains a compatible Feature Authority sub-adapter, and unknown inspectable authority stays advisory for Agent judgment
- specialized Checkers determine applicability before domain validation and expose `CURRENT | CHANGED | NOT_APPLICABLE | BLOCKED` facts; the Agent owns semantics, impact, repair, and workflow routing
- Agent Checker Rescue is a bounded response-local Diagnose Failure / Verify method before Checker Self-Repair: Level 1 continues only inside complete evidence, intact safety, unchanged semantics, and existing authorization; Level 2 asks one `accepted-for-this-gate` substitute for a small residual; Level 3 preserves physical, executor, semantic, verification, and authorization stops
- Checker Self-Repair is a bounded internal Diagnose Failure / Verify method only when reliable evaluation requires corrected executable Checker logic: classify artifact, environment, checker, or unresolved cause first; use an isolated Human-authorized RED/GREEN patch only for one named Gate; retain canonical failure and require formal source repair
- Project Skill Discovery Guard checks active INDEX metadata before negative Project Skill claims or generic executable fallback, loads only a matched body, and fails closed on drift without adding a stage, status, cache, or execution grant
- stable Web E2E capability belongs in `project.md`; feature-specific E2E cases belong in feature `tests.md` or `tests/e2e/*`
- `requirements/` stores human source material packages and requirement lifecycle/backlog records as requirement set directories: requirements, prototypes, feedback, screenshots, recordings, links, follow-up notes, status, and optional `requirements/INDEX.md`
- Human-Guided Bug Management is an internal method of `Feature Follow-up / Flow-back`, not a canonical stage or message intent
- Direct Edit Fast Path is a zero-artifact internal method before persistent Lightweight Change for genuinely trivial deterministic ordinary non-Bug edits; it requires a final exact diff and one minimum artifact-matched check, adds no test or per-edit memory, and exits on any semantic, persistence, coordination, or proof trigger
- Lightweight Change Lane is the persistent internal route after Direct Edit is ineligible and before Feature construction for bounded ordinary non-Bug changes; it is not a canonical stage, message intent, Feature Type, Bug Resolution Path, lifecycle, status, or Auto Mode
- Lightweight Execution Card is one persistent per-change execution source under `<memory-root>/changes/YYYY-MM/YYYY-MM-DD-<topic>.md`, with required background, adaptive Plan, progress, targeted verification, rollback, gate, result, and Memory Review fields; it creates no shared backlog or Archive lifecycle
- Repair-First Verification is the default internal method for a `within-approved-boundary` Review correction and a `clearly eligible` Lightweight Change; it changes implementation order without creating authorization, a stage, status, mode, Gate, Checker result, or artifact family
- Task Completion Review is the mandatory lightweight internal assessment inside Task Done Gate; it uses current authority, diff, verification, risk, rollback, and drift evidence, and every `done` Task retains a current evidence pointer without creating a standalone Review stage or requiring a review helper by default
- after all in-scope Tasks, their Task Completion Review pointers, and Feature-wide verification are current, one read-only Final Review Subagent reviews the whole Feature; the owner first persists coordination-helper resolution, the reviewer forms and returns response-local review-helper resolution before substantive review without writing files, and the owner persists that evidence before using findings; failed dispatch uses one bounded attempt set, ends with an explicit runtime-dispatcher recovery blocker while any mechanism remains exposed, and permits controller fallback only when no mechanism is exposed; the owning Agent validates, repairs, verifies, routes, and owns every status or completion claim
- Agent-owned Subagent delegation is an internal method, not a Human Gate: dispatch may proceed directly, while every delegated action inherits only existing stage scope, write authorization, and the disclosed assignment boundary; concurrent implementation requires mechanically non-overlapping write sets, while a known same writable path is serialized or uses an already-authorized isolated worktree
- Feature Close Review is retired as an active requirement; Feature Completion Check consumes current Final Review/finding evidence and Human Close remains mandatory
- Full-Worktree Git Fast Path is an internal Submit / Integrate method for an explicit `commit` or `commit and push` request: after one lightweight confirmation of the entire current worktree and proposed commit message, package it with `git add -A`, with no code/quality Review or tests merely for Git and no conversion of Git permission into completion evidence
- Required Verification proves the current result, Existing Test Obligation preserves accepted tests and Human commitments, and Additional Regression Test is future protection advised only after current proof exists
- Adaptive Depth lets the Agent vary Plan and test detail by real risk while fresh verification, affected existing checks, diff review, rollback, scope control, memory impact, and Human Gates stay fixed
- Feature Verification Profile is an internal Feature-lane verification strategy recorded during package preparation after Gate 1: `focused | full | high-assurance` with recorded rationale, hard floors for safety-relevant categories, and time-bounded escalation rules; it is not a Mode, stage, status, lifecycle, Gate, or new authorization, and it never governs Direct Edit, Lightweight Change, or Review Repair
- own required safe local full suites for authorized work, recheck new inputs after repairs and request a decision only for uncovered effects or limits
- Proof First widens only the RED evidence definition without renaming TDD: a credible, reviewable failure-matched proof may come from a new test, an existing failing test, a reproduction script, or API/UI reproduction evidence; GREEN still requires fresh failure-matched proof after the change, and Existing Test Obligations are unchanged
- `bugs/INDEX.md` owns Bug inventory/backlog/locator state, while each Bug README owns stable identity, facts, evidence, lifecycle, Resolution Path, verification, close, and reopen history
- Bug Report, Bug Record, Report Origin, Expected Behavior Evidence, Status, Resolution, and Reopen are distinct; Bug Status and Resolution form independent axes
- Requirement owns product meaning, Bug Record owns defect coordination, and Feature owns every code repair; Bug-to-Requirement links are optional `0..N` and never auto-change Requirement lifecycle
- Bug identity scans all Bug Index metadata without a cutoff; Feature ownership defaults to a 90-day metadata scan, evidence-ranked deep reads, and evidence-driven extension beyond 90 days
- Bug intake order is complete Bug Index metadata scan -> 90-day Feature metadata scan -> evidence-ranked deep read / evidence-driven extended scan -> create/update a new or non-closed Bug Record, or prepare a closed-Bug reopen candidate without changing lifecycle
- A matched closed Bug remains `closed` until the Bug Reopen Gate is explicitly accepted. Only after that acceptance may the Agent append the Reopen Record, restore `Resolution: unresolved`, and continue to a new Resolution Path recommendation and its separate Gate.
- archive changes Feature location, not identity or ownership; discovery and Human Review read archived evidence without rehydrate, while confirmed flow-back rehydrates before reopened execution
- Report Origin introduces no Owner, Assignee, personnel permission, staffing, workload, or automatic Priority system
- Adaptive Product Definition belongs inside Requirements Discussion and has only `brief | standard` depth; it is not a lifecycle or new canonical stage
- Product Definition Depth Scan, Product Completeness Scan, Concept Foundation, Requirement Product Model, and derived visuals are internal Requirements Discussion methods; when triggered they stabilize product meaning before Design Readiness
- Optional Visual Communication is a bounded internal method across Requirements Discussion, Feature Spec, Decision & Design, Onboarding Knowledge Base, and review/close communication; it is used only on a Visual Trigger and never becomes a canonical stage or semantic authority
- a Visual Scope Grant bounds stage, question, source/IDs, type, working output, and iteration; installation, generation, durable recording, semantic acceptance, Feature, and Git actions remain independent gates
- visual authority is accepted semantic text -> typed source definition -> derived render; durable `source-render-v1` records both files and validates both digests; after project-local visual-skill discovery, installed Archify is preferred and materially useful missing Archify is recommended before Markdown/Mermaid/ASCII fallback, while declined/unsupported/failed use never blocks the owning stage
- Concept Foundation is an internal Requirements Discussion / Requirement Product Grill method, not a canonical stage.
- the effective human-reviewed Requirement `product.md` owns new product semantics; README indexes `Effective Product Definition`, ADR consumes it for technical landing, and Feature Spec consumes it through Product Slice
- original human materials remain byte-stable sources; confirmed Product Definition changes are append-only, while legacy `requirement.md`, `Effective Concept Foundation`, and Feature `product.md` remain readable without bulk migration
- requirement-driven ADRs freeze an Effective Requirement Snapshot, inventory every source Requirement Model ID, and trace every in-scope accepted ID to a disposition, technical landing, Design Slice, and verification without taking ownership of product semantics
- upstream requirement changes invalidate dependency availability until compatibility review; `review-required` is not a decision lifecycle status, and incompatible accepted decisions are superseded rather than rewritten
- the canonical `<record-date>` in a Requirement Set name is the date that the set was recorded/archived, not a deadline or Feature lifecycle date; existing legacy `<archive-date>` names remain readable without rename
- future/deferred work belongs in requirement sets and optional `requirements/INDEX.md`, not in `project.md`
- new `product.md` is Requirement-level Brief/Standard product definition; Feature-level `product.md` is legacy reader-only compatibility
- each feature has stable `spec.md`, `tasks.md`, `tests.md`, `plan.md`, `notes.md`; `contracts.md` is added only after human confirmation when producer-consumer boundaries need explicit handoff
- Feature Monthly Archive is explicit closed-history maintenance: Feature ID is stable, eligible real whole directories move to `features/YYYY-MM/<feature-id>/`, and root `features/archive.md` is only the locator/ledger; symlink/reference findings are evidence, not Checker authorization, a symlinked Feature entry is not planned as a normal move, and Apply rechecks physical move shape before transaction creation
- archive state is not feature lifecycle; active / blocked / paused features stay flat, and archived closed features rehydrate before reopened execution
- feature type may be `normal`, `maintenance-fix`, or `follow-up`; all use the same feature workspace model
- maintenance fixes are narrow feature workspaces under `.agent-loop/features/YYYY-MM-DD-fix-<slug>/`, not naked code edits and not a separate `.agent-loop/maintenance/` tree
- stories live in `spec.md`; optional `tasks/USn/` or `tests/USn/` folders are detail grouping, not separate story workspaces
- tasks live together in `tasks.md` by default; complex artifact mode may add linked detail files under `tasks/`
- `plan.md` is for the active task/story, not the whole feature by default
- submit/integrate is explicit and never commits, opens PRs, merges, or publishes without human confirmation
- Delivery Contracts live in `contracts.md` and optional `contracts/*`; file creation/update, contract acceptance, and breaking changes require human confirmation
- non-trivial human confirmations use table-first Human Review Summary; complete artifacts remain source of truth
- project-local skills require Gate 1 before creation/material update and an Execution Gate for every invocation; validated proposed skills activate automatically
- first version does not include multiplayer, roadmap graph, roadmap adapter, tdd-guard, complex ADR, global install, or automatic directory-level AGENTS.md without human confirmation

## Core Model

```text
Human Goal
→ [internal] Branch Strategy Check when branch rules, target version, or customer isolation affect safe delivery
→ Operational Support when the goal is to use/run/test/deploy current project behavior without confirmed implementation
→ [internal] Direct Edit Assessment for genuinely trivial deterministic ordinary non-Bug edits
  → zero artifact/new test, final exact diff + minimum matched check
  → otherwise Lightweight Change persistent card or Feature/Bug route
→ Project Skill Creation / Update when a repeatable project workflow should become a durable local capability
→ Feature Workspace
→ Task / Test / Plan
→ [internal] Assess verification effects and obtain missing authority under Full Test Run Confirmation only outside the covered local scope
→ Execute / Verify
  → [internal] Agent Checker Rescue Level 1 / 2 / 3 classification
  → [internal] Checker Self-Repair only when corrected executable Checker evaluation is necessary
→ [internal] Task Completion Review inside Task Done Gate
  → [internal] Review Repair Fast Path for a within-approved-boundary correction
  → fresh targeted proof, affected existing checks, and specific Regression Test Advisory
→ [internal] Feature-wide Required Verification and one read-only Final Review Subagent
  → owning-Agent finding assessment, repair, freshness decision, and routing
→ Drift Check
→ Feature Follow-up / Flow-back with internal Bug Management when explicit defect management appears
→ Feature Monthly Archive when the human explicitly asks to compact closed-history discovery
→ Project Memory Update
→ Submit / Integrate if requested
  → [internal] Full-Worktree Git Fast Path for an explicit commit or commit-and-push request
  → [internal] Post-Merge Memory Reconciliation after verified code integration and before later Git gates only when an observed memory conflict exists
→ Resume / Pause / Close
```

## Direct Edit Fast Path Invariant

**Direct Edit Fast Path** is an internal execution method, not a stage, message intent, status, lifecycle, Mode, artifact family, or authorization. Explicit Bug intent wins; active Feature ownership keeps an eligible edit inside the current Feature write grant. Ordinary non-Bug work enters Direct Edit Assessment before persistent Lightweight Change.

Eligibility is all-of: exact decided result and targets, bounded consumers, no new product/technical/data/state/permission/security/interface/dependency/migration/architecture meaning, no external effect, immediate inverse-diff rollback, one inexpensive credible proof, current-session completion, exact dirty-diff attribution, and sufficient current evidence. Any missing condition routes to Lightweight Change, Feature/Bug, or zero-write Human Choice.

The method discloses target/correction/check/rollback, applies only the bounded edit, inspects its final exact diff, and runs the cheapest artifact-matched check. It creates no Feature, card, Plan, No-Plan Decision, new test, RED, notes row, scanner entry, Memory Review, project-memory write, or regression advisory solely for that edit. Same-scope Feature presentation tuning receives no intermediate formal check; after the Human chooses the final value, run one final diff/check and keep the owning Feature's existing verification due. Display-only multipliers may qualify; business/runtime multipliers do not.

## Full Test Run Confirmation Invariant

Start with targeted and affected evidence. Inspect broad checks and run necessary safe local suites for the authorized goal. Respect test-only, read-only, one-run and other limits. Interruption or changes to relevant inputs, HEAD, commands, target or environment require fresh evidence. Repeat the necessary local coverage after an authorized repair. Outside that scope ask only for missing authority, bound to commands, inputs, target, costs, effects, expiry and claim.

An explicit current Human instruction or Gate 2 decision row that visibly accepts the same exact full run is already confirmation and must not be prompted twice. A Feature Verification Profile label alone is not permission. Commit never implies tests; declining an optional full run limits claims without revoking a separate Commit grant. Push approval covers disclosed automatic full CI without a duplicate local full run, while manual CI rerun requires specific authority including any bounded retries. Declining Release-required full validation blocks Release/readiness rather than waiving evidence.

## Full-Worktree Git Fast Path Invariant

**Full-Worktree Git Fast Path** is an internal Submit / Integrate method, not a canonical stage, message intent, lifecycle, status, artifact family, or blanket Git authorization. When the Human explicitly asks for `commit` or `commit and push`, the Agent presents exactly one lightweight Commit Confirmation containing the entire-worktree summary and proposed commit message. It is not a code/quality/Feature/verification/Drift/Completion Review, and no second confirmation is added.

The Commit scope includes staged, unstaged, untracked, and deleted Git-visible content. The Agent does not exclude, restore, clean, stash, split, or discard files on its own. It runs `git add -A`, checks that the index represents the entire worktree, and commits with a supplied or repository-compliant generated message.

The path does not automatically run tests, Verify, code/quality Review, Drift Check, Feature Completion Check, or Project Memory Update merely because Git was requested. Existing evidence may be reported with its real age, and the default truth is `not run for this Git action; no completion or release-readiness claim`. Git packaging permission is not completion evidence: Task Done, Feature Close, release readiness, and claims such as fixed, verified, or complete retain every existing evidence obligation. A Human condition such as “commit after tests pass” becomes an exact precondition satisfied by the smallest applicable test set unless broader verification is required or requested. Push review discloses predictable automatic full CI; its exact approval covers that CI without a duplicate local full run.

Plain `commit` authorizes Commit only. An approved `commit and push` runs in order and uses the confirmed remote/ref even if the tracking branch differs or is absent. Commit failure stops Push. When the destination is unclear, complete the authorized local Commit first and ask only for the missing Push destination. An ambiguous repository, unresolved Git conflict, applicable sealed/customer-isolation violation, index mismatch, or failed Git command stops without reset, clean, restore, stash, or silent scope repair.

## Post-Merge Memory Reconciliation Invariant

A restored Full Audit (`已恢复`) preserves the unresolved conflict. A verified targeted resolution (`已解决`) clears only its conflict. Outstanding blockers take priority across both delivery paths. Local scheduling interruptions keep their task identities through recovery. An independent formal completion in Strict Mode can supersede reported scheduling stops only for the same verified work.

After code integration, first ask whether a concrete memory contradiction was observed. Different files, Source-only artifacts, unchanged memory, or possible unknown drift do not create a conflict. With no observed conflict, record `reconciliation-not-needed` only when the submit evidence needs it and continue to the next independent gate.

For an observed conflict, treat Target memory as the current understanding, then reconcile it with Source facts already integrated, latest verified implementation/environment facts, accepted product/technical authority, and protected history. Read only the conflict owner, directly affected references/indexes, and minimum evidence. The Agent resolves deterministic conflicts; only unresolved semantic alternatives reach Human Review.

Full four-snapshot accounting, exact Plan Hash, and transactional Apply/Restore remain available only as explicitly authorized Full Memory Audit / Recovery. Memory commit, push, release, and Source cleanup remain independent Human Gates. See `memory-reconciliation.md`.

Abstract model:

```text
Behavior Intent
→ Spec
→ Action
→ Evidence
→ Memory
```

## Open Feature Authority Invariant

Every Feature resolves one effective primary authority description before adapter-specific path checks and may list supporting authorities. Feature Authority, Bug Authority, and Human Authority are known open adapter families, not the complete set of legal strings. Authority Type remains descriptive metadata and must not become a Python/template allowlist. Requirement Product Definition is the compatible Feature Authority sub-adapter; when this sub-adapter is explicit, its primary authority reference and Product Requirement Source Requirement Set must identify the same README, while applicable ADRs and contracts remain supporting evidence. Product Requirement Source stores the Effective Product Definition basename required by the Product Definition contract; Feature Context resolves that basename through the Requirement README's already confined effective source, including a nested Requirement-local path such as `design-package/product.md`. A wrong basename or any explicit path still follows normal changed/boundary checks. An older `spec.md` containing only `## Product Requirement Source` remains readable without migration.

Feature Authority may use Requirement/Product/ADR/Contract/existing-Feature evidence that actually defines the bounded work. Bug Authority reads Bug identity, accepted Expected Behavior evidence, Human-confirmed Resolution Path/Fix Feature locator, and archive locator facts without changing Bug or Archive lifecycle. Human Authority preserves current Human instruction/decision provenance as evidence but never converts it into Feature execution, Git, external, release, or another action authorization. Unknown local or external authority is reported verbatim as `CHANGED` when safely inspectable; unfamiliar wording alone is not `BLOCKED`.

External URLs, tickets, and Human conversation locators are evidence locators rather than local paths. A declared project-relative local locator must remain confined to the physical project/memory boundary and readable without following an escaping symlink. Multiple supporting meanings are Agent/Human review facts; mechanically contradictory effective primary pointers remain hard ambiguity.

Specialized Checker applicability precedes its domain validation. Requirement Product and Concept checks return `NOT_APPLICABLE / 0` for a non-Requirement Feature rather than fabricating missing Product fields. Checkers report facts; the Agent determines semantic sufficiency, impact, repair, and route. Neither an outcome nor a Human Authority label supplies workflow authorization.

The same front door applies to requirement-model ADR validation and Onboarding coverage. A generic non-requirement ADR or unrecognizable onboarding directory is `NOT_APPLICABLE`; once an ADR declares an Effective Requirement Snapshot or an onboarding root declares current-format scope, structural/reference/freshness gaps remain visible and cannot fall back to not-applicable. Onboarding and Lightweight scanners accumulate safe item-level `CHANGED` facts without hiding other readable inventory, while path/root/source-authority ambiguity remains `BLOCKED`.

## Feature Context Snapshot Invariant

Feature Context Snapshot is an authority-neutral derived execution cache inside Feature `spec.md` by default. Its common layer records the resolved descriptive authority, detected open adapter, primary/supporting locators, objective facts, applicable source digest, verification time, and freshness. `Authority Facts` is a deterministic semicolon-separated mirror of the resolver output, including `Authority Summary`; it cannot remain `CURRENT` after the summary or any resolved fact changes. Requirement/Product/ADR lifecycle, digest, model, and Product Slice fields exist only when the Requirement Product Definition sub-adapter applies; Bug identity, Expected Behavior, Resolution Path/Fix Feature, and flat/archive locator fields exist only for Bug Authority; Human/custom evidence stays advisory. Optional Feature `context.md` only expands the same derived context for a complex Feature after the existing Complex Artifact Human Gate. The Snapshot never replaces its Requirement, Bug, Human, contract, ADR, or other accepted source authority.

Freshness is exactly:

```text
current | changed | blocked
```

Freshness records facts, not workflow authorization. `CURRENT`, `CHANGED`, and specialized `NOT_APPLICABLE` use checker exit `0`; the Agent must read the prefix, assess the applicable authority and changed facts, repair derived context when needed, and obtain current evidence before downstream reliance. `BLOCKED / 1` is limited to physical, uniqueness, containment, existence, readability, or exact-executor contradictions that prevent safe evaluation. Freshness is not Feature lifecycle, Requirement lifecycle, Product Review, ADR status, execution permission, or a new Human Gate. Applicable local locators are project-root-relative so archive and rehydrate cannot invalidate them.

The authority and execution chain is:

```text
resolved Feature Authority
-> applicable Requirement Product Definition / Bug / Human / custom evidence
-> applicable accepted ADRs or contracts
-> Feature Context Snapshot
-> Product Slice when Requirement Product Definition applies
-> Tasks / Tests / Plan
-> Execute / Verify / Task Completion Review / Final Review
```

Before Task, Test, Plan, Resume, Execute, Subagent Handoff, Verify, Task Completion Review, Final Review, Drift Check, or Close relies on Feature context, the read-only scanner resolves the authority shape and applicable facts. `CURRENT / 0` permits factual reliance inside existing authorization. `CHANGED / 0` requires Agent impact assessment and the applicable repair/route. `NOT_APPLICABLE / 0` sends a specialized Checker to another adapter or direct evidence. `BLOCKED / 1` is reserved for physical authority-resolution or exact-executor contradictions. Auto Mode cannot treat a prefix or exit `0` alone as authorization.

## Feature Construction Two-Gate Invariant

Normal Feature construction has two meaningful Human Reviews, not one approval after every internal quality stage:

```text
explicit implementation request
-> checked Feature Spec + Product Slice
-> Gate 1: Feature Definition Review
-> Implementation Package Preparation
-> Gate 2: Implementation Readiness Review
-> Agent-ready execution
```

Gate 1 freezes what will be built and authorizes package preparation only. Package preparation retains Work Breakdown, conditional Delivery Contract assessment, Test Design, E2E Discovery, Technical Design / Code Context, Plan Gate, and Analyze Consistency as mandatory Agent quality methods, but does not modify target implementation and does not interrupt the human after each method. Gate 2 reviews the complete trace from acceptance through tasks, tests, code context, Plan, risk, verification, and rollback.

For changes to Feature meaning, scope or acceptance, repeat Gate 1 before Gate 2. If the definition still applies but execution exceeds the agreed package, repeat Gate 2 only. Splitting a Task within both approvals needs the normal Plan and consistency checks.

`Approve package only` records readiness without execution. `Approve package and start implementation` also enables Feature Auto-Loop for the disclosed execution boundary; no third generic enablement prompt exists. Only those two approval choices set readiness `accepted`; `Revise package` returns to preparation and `Pause` records a separate workflow transition without claiming acceptance. The Agent owns complete package inventory, Gate/action consistency, Human provenance, semantic completeness, accepted Story/Product Slice boundaries, Task/Plan/No-Plan bindings, and boundary drift. Later artifact changes are reviewed directly against Goal/Scope/Acceptance and the accepted execution boundary; a recorded within-boundary transition may continue, while feature-definition, implementation-boundary, and unresolved changes route to the owning review or one blocking Human question. Initial Gate 2 Task IDs remain reviewed decomposition rather than an immutable whitelist, and `Gate 2 Accepted Stories` remains Agent-reviewed semantic memory. A new Agent-ready Task inside the accepted Story/Product Slice/Acceptance and unchanged execution boundary does not by itself repeat Gate 2, even when all initial Task IDs were replaced. Separately owned Delivery Contract, Human-gated Task, Git, external, submit, close, and release actions retain their exact Human Gates. Subagent dispatch itself is Agent-owned; the delegated action retains the exact Gate it would require if performed by the owning Agent.

Human Gate provenance remains an Agent-owned conversation judgment. The Agent writes the durable Gate decision pair and timestamp only after reliable Human evidence and independently verifies package completeness, current artifacts, Plan/No-Plan evidence, readiness, and action consistency. The Gate 2 pair remains the immutable original review baseline rather than the live execution-mode pointer. After package-only acceptance, later start records a separate decision/time/Human-evidence transition and updates current project `Gate Mode` without rewriting the Gate 2 baseline. Pause clears the current mode in project state and records the transition without rewriting accepted Gate or later-start evidence, while Resume requires a newly confirmed applicable mode. No local Feature Gate script or digest is required for Gate acceptance, later start, task rotation, or continuation. On context loss or uncertain provenance, the Agent asks one blocking confirmation.

After Gate 2 accepts the execution boundary and supplies a current Feature write grant, Review may correct a `within-approved-boundary` implementation mismatch through Repair-First Verification without reopening Gate 1/2 merely to manufacture RED. This does not authorize a write outside the current grant. Product/Feature-definition drift returns to Gate 1; implementation-boundary drift returns to Gate 2; public interface, ADR, Contract, security, data, permission, dependency, migration, architecture, external action, or unresolved verification returns to its existing owner.

## Definitions

**Project**: current codebase or repository. Long-term memory lives in `.agent-loop/project.md` by default.

**Remote Entry**: local entry directory for a remote project. It stores `.agent-loop/remote.md` and a thin `project.md` so future agents can reconnect to the remote source of truth.

**Local Shadow Mode**: fallback when remote project memory cannot be written remotely. Agent-loop artifacts stay local, but every code fact must cite remote evidence.

**Requirement**: human-provided need, goal, document, or natural-language request.

**Direct Edit Fast Path**: zero-artifact internal method for an already-decided genuinely trivial deterministic ordinary non-Bug edit. It adds no Plan, test, per-edit note, scanner row, or project memory, but always inspects the final exact diff and runs one minimum artifact-matched check. Any semantic, persistence, coordination, unknown-impact, authorization, or proof trigger exits the method.

**Lightweight Change Lane**: persistent bounded non-Bug execution route after Direct Edit is found ineligible because control/recovery evidence is needed. Explicit Bug Management and active Feature ownership take precedence; hard triggers use Feature, and uncertain impact returns to Human Choice before writes.

**Lightweight Execution Card**: persistent per-change background, goal, scope, rationale, risk, Plan, progress, verification, rollback, Human Gate, result, and Memory Review control under the active memory root's `changes/YYYY-MM/YYYY-MM-DD-<topic>.md`. The card file is the execution source of truth; it is not a Feature `plan.md`, shared backlog, long-term project-memory owner, or authorization for later actions.

**Repair-First Verification**: the default implementation order for a bounded Review correction and a clearly eligible Lightweight Change: write within existing authorization, run fresh targeted proof and affected existing checks, review scope/risk/rollback, record evidence, then recommend specific future regression protection.

**Review Repair Fast Path**: an internal Review method for correcting implementation to match accepted authority and acceptance without reopening Gate 1/2. It exits when definition, boundary, risk, verification, or authorization changes.

**Regression Test Advisory**: a concrete post-repair recommendation describing scenario, layer/location, prevented regression, residual risk, and priority. It is not a test-debt lifecycle or completion Gate.

**Required Verification**: fresh failure-matched evidence needed to prove the current result. Without it, no `fixed`, `done`, `completed`, or `closed` claim is valid.

**Existing Test Obligation**: a test or verification requirement already accepted in `tests.md`, Gate 2, acceptance, ADR, Delivery Contract, Bug Verification Matrix, or current Human instruction. It cannot be downgraded into advice.

**Additional Regression Test**: future automated protection proposed after Required Verification and Existing Test Obligations prove the current result. An unaccepted recommendation does not by itself block Task Done, Lightweight completion, or Feature Close.

**Adaptive Depth**: Agent-owned risk-based selection of card detail, Plan steps, targeted verification, and future regression protection. It never reduces safety, scope, fresh proof, affected existing checks, rollback, evidence, memory, or action-specific gate invariants.

**Feature Verification Profile**: the recorded, auditable application of Adaptive Depth inside the Feature lane: a three-tier verification strategy (`focused | full | high-assurance`), decided during package preparation after Gate 1 and consumed by Work Breakdown, Test Design, Plan, and Review intensity. It scales Plan depth, test depth, regression scope, and review strength by recorded risk, carries hard floors so safety-relevant categories can never be rated below `high-assurance`, is presented at Gate 2, auto-escalates during execution with recorded evidence, and requires a Human decision for any post-Gate 2 downgrade. Before Gate 2 acceptance the Agent may recompute it from new evidence. It is not a Mode, stage, status, lifecycle, authorization, or reusable full-run grant, and it does not govern Direct Edit, Lightweight Change, or Review Repair.

**Full Test Run Confirmation** covers a broad execution outside existing authority. Bind the response-local decision to the exact command, repository, branch, HEAD or final-input rule, environment, target, cost, effects, claim and expiry. This creates no durable authorization artifact and never replaces another Gate.

**Proof First**: the RED evidence definition for TDD paths. RED accepts any credible, reviewable failure-matched proof: a new test, an existing failing test, a reproduction script, or API/UI reproduction evidence; a new test is never manufactured solely to produce RED. RED proof must be re-executed against the current code state before implementation — a historical failure log alone is intake evidence, not RED. New Feature work prefers Behavior Proof First and explicit Bug repair prefers Reproduction First. GREEN still requires fresh failure-matched proof after the change, Required Verification and Existing Test Obligations remain mandatory, and only protection beyond those obligations becomes an Additional Regression Test advisory.

**Change Memory Consolidation**: internal Agent semantic review triggered by `completed + pending >= 3`, the oldest pending age being greater than seven full calendar days, known memory drift, or pre-release review. The cross-platform scanner validates and inventories only; it never chooses meaning or writes memory. A post-merge conflict reads one relevant Change directly when needed and does not trigger global Change consolidation.

**Bug Report**: one source event describing a suspected defect. It is intake evidence and does not automatically create a distinct stable identity.

**Bug Record**: stable deduplicated entity for an expected-versus-observed mismatch. It owns provenance, observations, evidence, Status, Resolution, Resolution Path, relationships, verification, close, and reopen history. It does not own product meaning or implementation.

**Report Origin**: optional provenance using `person | customer | group | qa | monitoring | automated-test | agent | external-ticket | other | unknown`. It never becomes Owner, Assignee, permission, Priority, branch, or responsibility evidence.

**Bug Evidence**: bounded reproduction, impact, environment, investigation, failure, and verification evidence that excludes secrets and unnecessary production payloads.

**Expected Behavior Evidence**: accepted Requirement, Decision / ADR, Delivery Contract, Feature Spec/test, stable product rule, prior verified behavior, or explicit human clarification used to judge the Bug claim.

**Resolution Path**: one current Bug workflow relationship: `investigate-first | flow-back | linked-feature | maintenance-fix | requirement | no-fix`. It is Human-gated before creating/reopening a Feature or changing a Requirement.

**Bug Status**: `reported | triaging | confirmed | in-progress | verifying | deferred | closed` processing state. An `in-progress` Bug requires `flow-back | linked-feature | maintenance-fix` plus one Human-confirmed Fix Feature Target. `investigate-first`, `requirement`, and `no-fix` are not Feature repair execution states.

**Bug Resolution**: independent conclusion `unresolved | fixed | duplicate | not-a-bug | cannot-reproduce | accepted-risk | superseded`.

**Reopen Record**: append-only event that preserves the prior Close Record, records recurrence/new evidence and human decision, returns the Bug to `triaging` or `confirmed`, and resets Resolution to `unresolved`.

**Bug Ownership Lookback**: unbounded Bug Index metadata identity scan followed by a default 90-day Feature metadata scan, evidence-ranked deep reads, and evidence-driven extended scan.

Bug relationships are:

```text
Bug Report 1..N -> 1 Bug Record
Bug Record 0..N -> Requirement
Bug Record 0..N -> Related Feature / Decision / Contract
Bug Record 1 -> current Resolution Path
Bug Record 0..1 -> Fix Feature while repair is active
Feature 0..N -> Bug Record
Bug Record 0..1 -> Duplicate Of canonical Bug Record
```

One coherent Feature may resolve several Bugs. Each Bug retains independent identity, verification, Resolution, close, and reopen evidence. There is no Bug Owner/Assignee model, and Bug artifacts never own tasks, tests, plans, or code execution.

**Adaptive Product Definition**: the Requirements Discussion method that chooses `brief | standard`, drafts one Requirement `product.md` from preserved evidence, runs Product Completeness/Human Grill as needed, and stops at Product Human Review plus Requirement Record / Archive. Profile is depth only.

**Concept Foundation**: a triggered internal Standard Product Definition method inside Requirements Discussion / Requirement Product Grill that derives requirement-local stable Concept IDs, definitions, identity, lifecycle boundaries, relationships, owners, state-bearing classification, invariants, and product fact-source questions from scenarios and evidence. It is not a stage or top-level artifact.

**Requirement Product Model**: the applicable product-layer views owned inside a Standard effective Product Definition. It traces accepted concepts into relationships, roles/permissions, commands/events, business flow, product state, product facts, invariants, and exception/recovery behavior without choosing tables, stores, protocols, or technical representations. Product View Applicability prevents empty placeholder models.

**Optional Visual Communication Adapter**: a presentation-layer helper used only when a Visual Trigger makes human confirmation materially clearer. Resolve a matching active project-local visual skill before installed Archify; when Archify is absent but materially useful, recommend its exact installation/use before offering Mermaid/table/ASCII fallback. Feature Spec views may explain an accepted Product Slice, feature responsibility, and its feature-local implementation/acceptance path, but any new product meaning returns to Requirements Discussion. The adapter may render working or durable views but cannot own product, decision, onboarding, lifecycle, or Git meaning.

**Visual Scope Grant**: the bounded Human authorization for one stage, review question, authoritative source/IDs, diagram type, working-output class, and same-question iteration. New semantic scope, source, type, durable destination, stage, or external effect requires a new grant.

**Durable Visual Artifact**: a `source-render-v1` pair whose typed source definition and derived render both exist, match the accepted semantic source, carry recorded SHA-256 digests and generator evidence, pass source/render validation, and remain current. A render alone is not an artifact of record.

**Effective Requirement Snapshot**: the read-only ADR header that resolves Requirement README `Effective Product Definition` or the legacy `Effective Concept Foundation`, records Profile/review or legacy status, accepted Concept/Model IDs, Product Rule references, compatibility judgment, and last check. It does not copy or redefine product meaning.

**Requirement Model Scope Inventory**: the source-wide ADR section that accounts for every stable Requirement Model ID (`REL-*`, `PERM-*`, `CMD-*`, `EVT-*`, `FLOW-*`, `STATE-*`, `PM-*`, and `EX-*`) before declaring the coherent ADR scope. It prevents silent omissions and records external, proposed, feature-local, or reasoned not-applicable ownership without becoming a separate artifact.

**Requirement Model Technical Landing Trace**: the table inside an existing Decision & Design record that gives every in-scope accepted Requirement Model ID one disposition and, when landed by this ADR, connects it to a concrete technical landing, preserved invariant, Design Slice, and verification path. It is not a separate artifact or executable schema.

**Branch Strategy**: a human-confirmed durable policy describing the project profile, main branch, release and development naming patterns, sealed-release rule, customer isolation, and cleanup policy. Accepted profiles are `existing-project | human-guided-release`; a declined recommendation records `Profile: not-applicable` plus its reason. It is optional guidance and does not itself authorize a Git mutation.

**Branch Strategy Check**: an internal method used at Project Entry, planning, drift, and submit boundaries. It preserves a clear existing strategy, recommends the optional Human-Guided profile only when rules are confused, target release is unclear, or customer boundaries are risky, and stops before adoption until the human decides. Branch-specific target-context stops do not apply to a human-confirmed simple `not-needed` path.

**Branch Action Gate**: the action-specific Human Gate for creating or switching one exact development branch. Strategy adoption, target selection, plan acceptance, and auto modes do not authorize it.

**Release Action Gates**: the independent Tag, Push, Release, Publish, and Seal Human Gates. A Batch Human Review may present several exact actions at once, but approval is row-specific and ordered; one action's approval, success, or failure never supplies another action's authorization.

**Current Branch Context**: the volatile feature-level evidence for branch class, work type, target kind/version/customer/topic, source/target, lifecycle, and last human decision. It does not replace Requirement, Feature, Task, ADR, verification, or lifecycle authority.

**Release Aggregation Branch**: a retained `release/vX.Y.Z` standard line or `customer/<customer>/vX.Y.Z` customer line that receives reviewed work for one target version. Retention is policy; creation, merge, push, and release remain separately Human-gated actions.

**Development Branch**: temporary feature, bugfix, or hotfix work named `feature|bugfix|hotfix/vX.Y.Z/<topic>` for standard delivery or `feature|bugfix|hotfix/<customer>-vX.Y.Z/<topic>` for customer delivery. It may be deleted only after merge evidence and human confirmation.

**Target Release Context**: the current standard or customer release pointer needed to plan a feature safely. It names the target kind/version/customer and expected release branch without authorizing that branch to be created or changed.

**Sealed Release**: a formally released version that is immutable. A repair moves to a new patch version and a new capability moves to a human-confirmed new version.

**Prototype**: human-provided design artifact, screenshot, wireframe, or interaction reference.

**Feature**: one behavior-changing work area under `.agent-loop/features/<feature-id>/`.

**Feature Authority**: the open authority adapter contract in Feature `spec.md`. One descriptive primary authority plus optional supporting references defines the evidence to inspect; `Authority Type` is not a closed enum. Requirement Product Definition is its compatible Product-oriented sub-adapter.

**Bug Authority**: an open Feature authority adapter that reads one Bug README, accepted Expected Behavior evidence, Human-confirmed Resolution Path/Fix Feature locator, and flat/archived Feature location facts without changing Bug or Archive lifecycle.

**Human Authority**: an open Feature authority adapter whose definition evidence is a reliable current Human instruction or preserved decision locator. It can define goal/boundary/acceptance direction but never creates execution or action authorization.

**Feature Context Snapshot**: an authority-neutral, compact derived execution cache in Feature `spec.md`. Its common fields record the resolved authority adapter, locators, objective facts, applicable source digest, verification time, freshness, and accepted Feature boundary; adapter-specific fields add Requirement/Product/ADR/Product Slice facts or Bug/Human/custom evidence only when applicable. Markdown digests canonicalize `CRLF` and lone `CR` to `LF`, while legacy raw LF/CRLF digests remain reader-compatible. It cannot redefine accepted source meaning or create workflow authorization.

**Feature Monthly Archive**: An explicit, Human-gated maintenance capability that moves an eligible closed real feature directory intact to `.agent-loop/features/YYYY-MM/<feature-id>/`, updates `features/archive.md` and approved references, post-checks, and restores on failure. The scan is read-only; it records Feature-entry symlinks as facts instead of normal moves. A verified internal memory-root alias keeps its logical root name and hash-bound target evidence. Apply requires the exact expected plan SHA-256 Batch Human Gate, rechecks real move paths before transaction creation, and retains the journal. It creates no per-feature archive summary, no `historical/`, no Deep Archive, and no `--force`.

**Feature Locator**: The root `features/archive.md` mapping from stable Feature ID to current flat or month path. It locates history but does not own product, requirement, decision, lifecycle, test, or delivery facts.

**Archive State**: `archived | rehydrated`. Archive state is not feature lifecycle; lifecycle remains `draft | active | blocked | paused | closed`.

**Rehydrate**: The separately Human-reviewed move from a month path back to the flat feature path. Rehydrate before reopened execution; Feature Follow-up decides any later `closed -> active` lifecycle transition.

**Stories**: user-perspective slices inside a feature. They live in `spec.md`. Use labels such as `US1`, `US2` in `tasks.md`; complex artifact mode may group detail files under `tasks/USn/` or `tests/USn/` without making stories separate workspaces.

**Task**: default executable engineering unit. Keep tasks small, verifiable, and tied to a story when possible.

**Step**: command-level or TDD-level action inside a task.

**Plan**: detailed construction plan for the active execution unit. Default scope is one task; story scope requires explicit human choice.

Important:

```text
Feature may have many stories and many tasks.
tasks.md is the feature-level task ledger.
plan.md is the active execution-unit plan.
plan.md keeps a stable filename; plan cycles are dated inside the file and archived into notes.md.
If plan.md exists, it must be construction-grade: exact paths, code context, interface contracts, parameters, test code, commands, expected outputs, and self-review.
```

**Evidence**: fresh proof such as test output, build output, lint/typecheck output, API results, E2E/browser verification, screenshots, logs, or review findings.

**Agent Checker Rescue**: response-local classification after an exact canonical failure and rerun. Level 1 may continue without another prompt only with complete independent proof, intact safety, unchanged semantics, and existing authorization. Level 2 exposes one residual for one exact `accepted-for-this-gate` Human substitute. Level 3 preserves physical/path, plan-hash, transaction/rollback, real verification, semantic conflict, and missing-authorization stops. It never changes canonical output to `PASS`, creates authorization, or adds a stage/status/artifact tree.

**Checker Self-Repair**: internal Diagnose Failure / Verify recovery used only when reliable evaluation requires a corrected executable Checker. The Agent preserves the original failure, proves the mismatch against published authority with a minimal fixture, requests exact authorization before writing an isolated temporary copy, verifies RED/GREEN and negative controls, and may use the result only as Human-approved substitute evidence for one named Gate. It may prepare a sanitized upstream Issue Draft, but public GitHub creation requires a separate Issue Reporting Human Gate and grants no repair/Git/install/release authority. It creates no new lifecycle or mandatory artifact and never turns the canonical result into `pass`.

**E2E Discovery**: the stage that discovers real Web E2E capability from project reality before writing or executing browser automation. It records durable environment facts in `project.md` and feature-specific cases in `tests.md` or `tests/e2e/*`.

**Drift**: mismatch between implementation, code reality, human decision, and existing `agent-loop` documents.

**Project Skill**: a reusable project-specific capability under `<memory-root>/skills/<skill-name>/`. The index uses `proposed | active | disabled | deprecated` lifecycle and `bootstrap | on-demand` load policy. Active trust is bound to a validated content manifest. Loading is read-only preparation; every actual invocation requires the Execution Gate, with a named-skill/concrete-scope request accepted only when the disclosed plan stays fully inside that scope.

## Project Skill Discovery Guard

Project Skill Discovery Guard is an internal read-only controller invariant, not a canonical stage or message intent. After reliable memory/intent routing and before a stage-specific helper or generic executable fallback, the Agent inspects INDEX metadata, matches only active `bootstrap | on-demand` candidates, verifies the matched exact INDEX row/path/manifest, and loads only the matched body.

The response-local outcomes are `matched-active | index-absent | no-active-match | project-skill-drift`; they are not Project Skill lifecycle values and are not persisted in a cache or new artifact. `matched-active` continues to the existing per-invocation Execution Gate. Ordinary chat remains response-only and does not require all Project Skill bodies to load.

runtime/global Skill inventory does not prove that no Project Skill exists. Only `index-absent` or `no-active-match` permits generic fallback. `project-skill-drift` fails closed and cannot be bypassed through an equivalent generic operation.

Context may reuse unchanged INDEX metadata within one uncompacted reliable stage, but context compaction, controller re-entry, long-session uncertainty, stage-boundary uncertainty, INDEX change, or manifest change requires rediscovery. Project-local matches remain below Agent Loop controller/Human Gates and above runtime/global helpers and built-in fallback.

## Entry Scenarios

### New Project

Condition:

```text
No .agent-loop/
Little or no existing code
```

Action:

```text
Propose Init Project.
Create agent-loop skeleton after confirmation.
Draft project.md.
Create approved Codex root guidance. Leave optional client pointers alone unless requested.
Archive any provided requirement/prototype.
Create first feature workspace when human confirms.
```

### Remote Project Entry

Condition:

```text
Local directory is empty or ambiguous
Human says project is remote / SSH / devcontainer / container / tunnel
Real code/runtime/test source of truth is outside local path
```

Action:

```text
Load remote-project-discovery.md.
Do not create a normal local project memory.
Confirm remote host, path, access, permissions, command locations, browser URL, and sync model.
Write local remote.md and thin project.md after confirmation.
Prefer full remote agent-loop memory next to remote code when remote writes are allowed.
Use local-shadow mode only when remote writes are unavailable.
Then run Project Entry Scan against the remote source of truth.
```

### Project Entry Scan For Existing Projects

Condition:

```text
Existing code
No .agent-loop/
```

Action:

```text
Scan README, AGENTS/CLAUDE docs, package/test scripts, repo layout.
Draft project.md with project summary, directory map, test commands, known constraints.
Create or update Codex root guidance after confirmation. Missing optional pointers do not block entry.
Ask human to confirm before starting feature work.
```

### Resume Existing Agent Loop

Condition:

```text
.agent-loop/ exists
project.md appears current enough
```

Action:

```text
Read project.md.
Find active/paused feature.
Read feature docs.
Summarize current state, blockers, and next suggested action.
Ask human to confirm next stage.
```

### Re-Adopt Agent Loop Project

Condition:

```text
.agent-loop/ exists
Recent development happened outside agent-loop
Human asks to re-adopt / re-sync / resume after outside-loop work
```

Action:

```text
Load recovery-and-backfill.md and managed-project-guidance.md.
Treat code reality as current fact base for agent-maintained docs.
Compare code/tests/scripts/root guidance with agent-loop memory.
Propose backfill before new feature work.
Ask human confirmation before updating docs.
```

### Reconcile Project Context / Stale Memory

Condition:

```text
.agent-loop/ exists
project.md or feature docs appear stale compared with code reality
Long-term memory indexes point to missing/stale artifacts
```

Action:

```text
Scan code reality.
Compare with project.md and feature docs.
List differences.
Ask human which updates to accept.
Update project.md or feature docs after confirmation.
Then continue feature work.
```

### Evidence-Graph + DDD Onboarding Docs

Condition:

```text
.agent-loop/onboarding-db/ exists
Human asks to be guided through the project or understand where to start
```

Action:

```text
If onboarding-db was produced through an accepted Evidence-Graph + DDD Onboarding Spec, answer from those docs after checking obvious code reality.
If onboarding-db is an old layout, treat it as legacy evidence only; migration or replacement requires an accepted Evidence-Graph + DDD Onboarding Spec, Onboarding Tasks, and Full Execution Gate.
Answer from existing docs/code as chat or operational support when the human only asks a question.
Recommend Project Entry Scan if project memory is missing, thin, or stale.
Do not create or refresh onboarding-db through the removed legacy flow.
```

If onboarding-db is missing but project memory or root guidance claims it should exist, route to stale-memory recovery and ask before correcting `project.md` or root guidance. Do not recreate onboarding-db through the removed legacy flow.

#### Core Flow Completeness Invariant

Evidence-Graph + DDD Onboarding must preserve this trace for every `critical` / `important` core flow:

```text
Core Flow Inventory
-> accepted Core Flow selection
-> Flow Slice Coverage
-> Diagram + narrative + code-evidence trace
-> Completeness Hard Gate
-> Quality Score
```

A core flow is not closed merely because a synchronous call returned. It must trace to its business success, failure, cancellation, unknown, or manual-handling terminals and include any callback, consumer, retry, compensation, reconciliation, or job that owns a required transition, side effect, or recovery responsibility. Reclassifying those required slices as separate future topics does not remove them from the core flow.

A missing critical slice cannot be averaged away by diagram presence, readability, or other topic scores. `supporting` flows remain lightweight unless they own core state, an externally visible side effect, or recovery. Stateless overview, glossary, configuration, and index topics use only diagrams that explain real semantics; they do not invent state machines to satisfy a file-wide quota.

The invariant does not add a Human Gate. Onboarding has exactly two onboarding Human Gates: Onboarding Spec Acceptance, followed later by Onboarding Tasks Full Execution Gate. Completeness is an Agent quality gate inside the accepted scope.

### Feature Follow-up And Flow-back

Project Entry and memory bootstrap have priority over Feature Follow-up.

Condition:

```text
Explicit Bug management intent, defect/regression/QA/post-close evidence, changed accepted behavior, or clear Feature ownership indicates follow-up
Generic adjustment wording alone does not enter Feature Follow-up; route an actionable ordinary non-Bug change through Direct Edit Assessment first, then Lightweight Change when persistence/control is needed.
.agent-loop/ or legacy agent-loop/ memory exists
```

Action:

```text
Load bug-management.md for explicit Bug management and feature-follow-up.md for ownership routing.
Scan all Bug Index metadata for duplicate/reopen identity before Feature candidates; without explicit Bug management intent, do not create or update a Bug Record.
Inspect Active / Paused / Closed Feature metadata in the default 90-day window, then deep-read evidence-ranked candidates and extend beyond 90 days when evidence points there.
Resolve archived candidates through `features/archive.md`; discovery and Human Review are read-only and do not require rehydrate.
For explicit Bug management, create/update a new or non-closed Bug Record. A matched closed Bug stays closed while the Agent prepares the named reopen evidence; the Bug Reopen Gate must be accepted before the Reopen Record, `Resolution: unresolved`, and return Status are written. Then verify Expected Behavior and recommend exactly one Resolution Path.
Wait for the new Resolution Path Gate after any accepted Bug reopen; every Feature create/reopen action keeps its separate gate. Rehydrate a confirmed archived owner only before reopened execution.
```

### Feature Monthly Archive

Condition:

```text
Human explicitly requests archive or rehydrate
Project memory and feature close evidence are reliable
```

Action:

```text
Run read-only scan, report deterministic reference findings, and do not follow symlinks.
Agent judges reference coverage and recommends continue or one blocking question.
Show one deterministic Batch Review only when the Agent can explain residual risk.
Wait for confirmation of the exact plan SHA-256.
Apply only eligible moves through the transaction journal.
Update the root locator and approved references, then post-check.
Restore on failure; route a stranded journal to Recovery.
```

### Active Feature Continuation

Condition:

```text
.agent-loop/ exists
Active Feature exists
Next stage is clear
```

Action:

```text
Read active feature docs.
Classify current stage.
Recommend exactly one next action.
```

### Blocked

Condition:

```text
Blocker or missing decision prevents next stage
```

Action:

```text
Choose exactly one unblock stage.
Ask one focused human question, or route to Diagnose Failure / Targeted Feature Scan.
Do not continue execution until the blocker is resolved.
```

### Project Skill Creation / Update

Condition:

```text
Human asks to turn a repeatable project workflow into a skill, or to update, disable, or deprecate one
Project Entry / project memory is reliable
```

Action:

```text
Load references/project-skills.md.
Present Project Skill Candidate and Gate 1 before files are created or materially updated.
Resolve writing-skills and skill-creator independently; use both when available.
Write only under <memory-root>/skills/<skill-name>/.
Keep proposed until RED/GREEN/REFACTOR and validation pass, then activate automatically.
Require the Execution Gate for every invocation.
```

## Main Flow

Within Requirements Discussion, Adaptive Product Definition uses this internal semantic order before the canonical stage flow continues:

```text
Source / Scenario Evidence
→ Product Definition Depth Scan (`brief | standard`)
→ Brief draft, or Standard Product Completeness Scan
→ triggered Concept Candidate Inventory / one-blocker Human Grill
→ applicable Requirement Product Model views
→ optional Visual Trigger / Visual Scope Grant / working render iteration
→ accepted feedback rewritten into the authoritative `product.md`
→ optional separately confirmed durable `source-render-v1` visual
→ cumulative Product Human Review
→ Requirement Record / Archive with Effective Product Definition
```

Brief remains lightweight without fabricated model tables. For Standard, internal `candidate` and `reopened` are blocking; only accepted meanings continue into applicable product modeling. Product Review and Requirement lifecycle are independent and authorize no Feature/Git action.

For an actionable ordinary non-Bug local change before Feature construction, use this internal route:

```text
Explicit Bug Management / active Feature ownership first
→ Direct Edit Assessment
  → every condition true: zero artifact/new test; bounded edit; final exact diff + minimum matched check
  → persistence/control needed: Lightweight Change Assessment
    → clearly eligible: persistent monthly card before target writes, bounded edit first, fresh targeted verification, affected existing checks, diff/rollback/memory review, then specific regression advice
    → Feature trigger: normal Feature construction
    → uncertain: Human Choice with one Agent recommendation and zero writes
  → Feature trigger: normal Feature construction
  → uncertain: Human Choice with one Agent recommendation and zero writes
```

Direct Edit eligibility is all-of and its hard triggers are any-of. It removes persistence and test construction, not the final proof: disclose the exact target/correction/check/rollback, apply the bounded edit, inspect the exact attributed diff, and run one minimum artifact-matched check. A new-test-only proof, durable recovery need, scope expansion, unknown consumer, or semantic/risk boundary exits Direct Edit.

Lightweight eligibility is also all-of; Feature hard triggers are any-of. The lane reduces ceremony and document depth, not accuracy, scope control, verification strength, rollback, fact review, or Human Gates. Affected existing checks remain required when available. Clearly eligible card work applies the disclosed bounded change first, runs failure-matched fresh proof, reviews scope/risk/rollback/memory impact, and records a specific Regression Test Advisory or not-needed reason. Scope expansion stops before broader edits and returns to Human Review. Promotion to initial Feature execution or explicit Bug repair restores normal TDD.

The card is created under the one accepted logical memory root at `changes/YYYY-MM/YYYY-MM-DD-<topic>.md` before the first target write. A verified internal root alias keeps that logical path; broken/cyclic/external/file aliases and dual roots fail closed. A changes-only root does not prove initialization; a unique legacy root is reused. The creation month is stable and not Archive. Same-day collisions use the first unused numeric topic suffix without overwrite. There is no Change README, INDEX, archive, move, rehydrate, restore transaction, scheduler, shared counter, new canonical stage, or helper-native document tree.

Accidental interruption may resume one `in-progress` card only after full branch, HEAD, dirty-work, Scope/Plan/progress, eligibility, verification, and rollback revalidation. Planned multi-session work, pause/resume, handoff, Subagent execution, long observation, and complex evidence remain Feature hard triggers.

The read-only standard-library scanner computes `pending_count >= 3` and `as_of_date - oldest_completed_at > 7 days`; exactly seven days does not trigger. It reports completed human-review candidates separately. Agent-owned semantic consolidation may sync only stable high-evidence facts to an existing reliable owning memory location after exact scope disclosure and post-check. A changes-only root cannot grow `project.md` or enterprise memory automatically. Uncertain facts remain visible for human review.

Code integration precedes Target memory rewriting. When an observed conflict directly involves a Change-derived fact, Post-Merge Memory Reconciliation reads only that card and the minimum owner/direct evidence needed to recheck its Source `synced` claim. It does not scan every monthly Change; no Change is a Target overwrite instruction or Git authorization.

Within Decision & Design, a requirement-driven ADR uses this internal order without adding a canonical stage or default mapping artifact:

```text
Effective Requirement Source
→ Effective Requirement Snapshot
→ Requirement Model Scope Inventory
→ Requirement Model Technical Landing Trace
→ proposed structural preflight
→ Decision & Design Human Review
→ accepted-mode validation and assigned Design Slices
```

The trace consumes accepted product semantics. Product ambiguity returns to Requirements Discussion; technical incompatibility with an accepted ADR creates a superseding decision after Human Review.

A clear Feature with resolved Feature Authority, an accepted Feature boundary, applicable Product Slice/accepted ADRs, explicit scope, and measurable acceptance skips Brainstorm / Clarify. The method is conditional on remaining Feature-local scope, acceptance, or implementation-boundary uncertainty; helper availability is not a trigger. It may improve the definition method inside that boundary, but cannot redefine source-authority, Requirement product, Bug Expected Behavior, or accepted ADR meaning.

```text
Project Entry
→ Remote Project Discovery if Needed
→ Re-Adopt Agent Loop Project if Needed
→ Feature Monthly Archive If Explicitly Requested
→ Code-Guided Operational Support if Needed
→ [internal] Direct Edit Assessment for genuinely trivial deterministic ordinary non-Bug edits
→ [internal] Lightweight Change Assessment for eligible ordinary non-Bug changes
→ Project Skill Creation / Update if Needed
→ Requirement Archive [Requirement Record / Archive]
→ Design Readiness / Decision & Design If Needed
→ Brainstorm / Clarify if Needed for Feature-local implementation uncertainty
→ Feature Follow-up And Flow-back if Needed
→ Targeted Feature Scan if Needed
→ Feature Spec with Product Slice
→ Requirement Checklist
→ Work Breakdown
→ Delivery Contract if Needed
→ Test Design
→ E2E Discovery if Web
→ Technical Design / Code Context
→ Plan Gate / Plan if Needed
→ Analyze Consistency
→ Execute Task / Story
→ Verify
→ [internal] Task Completion Review inside Task Done Gate
→ [internal] Feature-wide Required Verification and automatic Final Review Subagent after all Tasks
→ Drift Check
→ Project Memory Update
→ Feature Completion Check
→ Submit / Integrate
→ Pause / Close
```

Task Completion Review, Final Review Subagent, Agent-owned delegation, finding assessment, and Review Repair are internal methods of the existing execution/completion flow. The design does not add a canonical stage, does not add a lifecycle status, does not add an Auto Mode, does not add a checker, and does not add a default artifact directory.

## First-Version Exclusions

Do not build or invoke these as first-version requirements:

```text
multiplayer workflow
roadmap graph
roadmap adapter
tdd-guard
complex ADR system
automatic or unscoped global skill installation
automatic directory-level AGENTS.md generation without human confirmation
automatic commit, PR, merge, release, publish, or seal action without human confirmation
test-debt lifecycle, Review Repair artifact tree, or automatic completion without Required Verification
```

Roadmap Skill remains a future multiplayer visualization reference only.

## Reference Influences

- OpenSpec: current fact vs current change, added/modified/removed behavior, close/archive backfill.
- Spec Kit: specify, clarify, checklist, plan, tasks, analyze as fallback middle structure.
- Superpowers: brainstorming, writing plans, TDD, debugging, review, verification discipline.
- mattpocock skills: lightweight setup, grilling docs, PRD, issues, TDD, diagnose, handoff, review patterns.
