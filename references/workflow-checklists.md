# Agent Loop Workflow Checklists

These checklists apply after selection of the [managed controller](managed-controller.md). The [primary runtime](runtime.md) directs ordinary goals to [local delivery](work.md), with no required stage helper scans.

Use the relevant checklist before entering a stage.

Before fallback stage guidance:

- [ ] Run Stage Helper Capability Scan against the current runtime's available skills/plugins/helpers.
- [ ] If a matching helper exists for the current stage, load `skill-routing.md` and `external-skill-adapters.md`.
- [ ] Prefer the matching helper as the method quality bar, while keeping agent-loop artifact paths, gates, task status, project memory, submit, and close control.
- [ ] If no matching helper exists or it cannot be loaded, continue with the fallback stage guide.

Before human approval for non-trivial stage output:

- [ ] Load `human-review-summary.md`.
- [ ] Present a table-first approval view.
- [ ] Include artifacts, evidence, risk/blockers, human decision, and next stage.
- [ ] Keep full source-of-truth content in artifact files.

Before using an external skill or plugin inside a stage:

- [ ] Load `skill-routing.md` and `external-skill-adapters.md`.
- [ ] Confirm the external skill is improving the current agent-loop stage, not replacing the stage controller.
- [ ] Treat external default artifact paths as advisory only.
- [ ] Write results to the owning agent-loop artifact.
- [ ] Do not create external default directories such as `docs/superpowers/*` unless the human explicitly requests native external output and then confirms after the agent explains the agent-loop path override.
- [ ] Do not let the external skill mark tasks `done`, close a feature, submit code, update project memory, accept Delivery Contracts, approve breaking changes, or skip human gates.

## Optional Visual Communication

- [ ] Confirm a real Visual Trigger; installed capability alone is not a reason to generate.
- [ ] Resolve a matching active project-local visual skill before installed Archify.
- [ ] If Archify is unavailable and would materially improve review, recommend its exact installation/use before offering Markdown/table/Mermaid/ASCII; use fallback directly only when unjustified, declined, unsupported, unavailable after recommendation, or failed.
- [ ] Before installation, disclose exact source/revision/command/target/network-file-global effects/doctor/fallback and obtain a separate Installation Authorization.
- [ ] Before generation, obtain one Visual Scope Grant naming stage, question, semantic source/IDs, type, working output, and iteration boundary.
- [ ] Use `render to converge, text to record`; rewrite accepted feedback into the owning semantic artifact.
- [ ] For a durable visual, obtain separate confirmation and validate the `source-render-v1` typed source plus derived render and both digests.
- [ ] Keep installation, generation, durable recording, semantic acceptance, Feature, project-skill execution, Git, and release gates independent.

## Requirement/Product Grill Method

- [ ] Load `requirement-product-grill.md` when Requirements Discussion or its Brainstorm / Clarify work has ambiguous terminology, business rules, flows, boundaries, exception paths, historical Feature behavior, or decision signals.
- [ ] Before asking a grill question, inspect project memory, human sources, current Effective Product Definition, code/docs/tests, and targeted prior Feature artifacts when relevant.
- [ ] Ask one blocking question at a time and include the agent's recommended answer.
- [ ] If prior feature artifacts conflict with the current statement, state the conflict and ask whether to reuse, override, or treat it as new scope.
- [ ] Do not turn a grill design signal into an accepted ADR; record Design Readiness evidence and route required shared design to Decision & Design.
- [ ] Do not create external `CONTEXT.md`, `CONTEXT-MAP.md`, or `docs/adr/` paths.
- [ ] Keep ownership explicit: Requirements Discussion drafts Requirement `product.md`; README owns pointer/lifecycle/phase/mapping; Feature Spec owns Product Slice/implementation behavior; legacy Feature Product Brief is read-only.
- [ ] Keep Requirement README limited to source pointer, lifecycle, Delivery Phase, Feature Mapping, and decision-link summaries rather than duplicating Product Definition.
- [ ] If Requirement/Product Grill was used, verify Standard `product.md` carries the applicable terminology, flows, exceptions, fact ownership, historical conflicts, acceptance direction, and Decision Candidates.

## Concept Foundation Gate

- [ ] Classify `Concept Foundation Status` before detailed requirement-level Business Flow, Product State Model, or Requirement Product Model work.
- [ ] Trigger `candidate` for overloaded terms, identity/lifecycle/state changes, multi-actor/tenant/system flows, cross-feature work, hard-to-reverse fact semantics, or conflicts with Domain Language/code/tests/history.
- [ ] Use `concept-foundation-not-needed` only with a concrete reason showing no product-semantic, identity, lifecycle, ownership, state, relationship, cross-role, cross-feature, or data-meaning change.
- [ ] Follow the Human Grill Contract in order: inspect evidence; extract and display candidate concepts; present one recommended definition with Concept ID, evidence, boundary, and accept/reject impact; ask exactly one downstream-blocking question.
- [ ] Keep status `candidate` or `reopened` while any unresolved meaning can change downstream flow, state, product data, terminal behavior, or invariants.
- [ ] Do not draft Business Flow, Product State Model, or Requirement Product Model as assumptions plus open questions while the gate is blocked.
- [ ] Set `accepted` only after the human confirms every blocking concept definition.
- [ ] Before Product Review confirmation, load `human-review-summary.md` and present cumulative Product Definition Approval; keep the one-question-per-turn Grill as the method for resolving blockers.
- [ ] After internal acceptance, derive only applicable Concept Relationships, Role / Permission Matrix, Commands / Events, Primary Business Flow, Product State Model, Requirement Product Model, invariants, exceptions, and recovery from stable Concept IDs.
- [ ] Record Concept-To-Product Traceability and reject any derived row whose Concept ID is undefined or unaccepted.
- [ ] After record/archive, preserve human sources and prior Product Definitions; route `reopened` through Requirement Conflict Review, `YYYY-MM-DD-product-follow-up-<slug>.md` or a linked replacement set, and README `Effective Product Definition` update after Human Review.
- [ ] Keep Concept Foundation inside Requirements Discussion / Requirement Product Grill; do not add a canonical stage, `.agent-loop/concepts/`, YAML/JSON schema, ADR, Design Skill, or E2E Skill output.

## Design Readiness Check

- [ ] Run before an accepted Requirement enters Feature construction, and repeat when Product Definition, Technical Design, or Drift reveals new shared design needs.
- [ ] Check for multiple features, end-to-end business closure, shared domain/state/source-of-truth rules, consistency/concurrency/recovery needs, measurable non-functional goals, and cross-system or durable boundaries.
- [ ] Do not bypass Decision & Design merely because no technology choice is disputed.
- [ ] Record `design-not-needed`, `candidate`, `required`, or `completed` plus signals, shared design needs, recommended next stage, decision records, and coverage status in the requirement README.
- [ ] Route `required` to Decision & Design If Needed before Feature Spec construction.

## Decision Scan / Placement

- [ ] Load `project-decisions.md` when a requirement/product/spec/technical design/drift signal may affect multiple features or long-term project direction.
- [ ] Confirm whether the candidate belongs in product.md, spec.md Design Decisions, tests.md, notes.md, or `.agent-loop/decisions/*.md`.
- [ ] Do not create or accept a decision file without explicit human confirmation.
- [ ] Do not mark a decision file `accepted` unless the human explicitly accepted that decision.
- [ ] Do not create ADR files from ordinary chat or early fuzzy requirements discussion.
- [ ] Before Feature Spec for complex accepted requirements, verify whether shared business-flow or architecture direction is needed.
- [ ] Treat Decision Scan / Placement as a method inside Decision & Design, not the whole design stage.
- [ ] When shared design is required and no accepted decision already covers it, keep Feature Spec blocked until a Human-gated Decision & Design record is accepted.
- [ ] Before Feature Spec, verify every required design slice has at least one planned owning feature and no required slice is unassigned.
- [ ] If a project-level decision is required but unresolved, stop before Feature Spec or Plan Gate.
- [ ] Verify requirement README, product.md, and spec.md decision references stay aligned.
- [ ] Remember that `.agent-loop/decisions/` is available in simple and enterprise memory modes and does not trigger enterprise mode by itself.

## ADR Requirement Model Technical Landing

- [ ] Determine specialized Checker applicability from the ADR itself before resolving Requirement/Product inputs; a generic non-requirement ADR is `NOT_APPLICABLE`, while any declared Snapshot/trace ownership makes structural defects applicable and visible.
- [ ] Resolve README `Effective Product Definition` or legacy `Effective Concept Foundation` and record the dual-reader Effective Requirement Snapshot before technical landing.
- [ ] Require new Product Review `confirmed` and any triggered internal Concept Foundation accepted; return pending / `candidate` / `reopened` to Requirements Discussion.
- [ ] Declare only source-backed accepted Concept IDs, in-scope Requirement Model IDs, and Product Rule anchors without copying or redefining product meaning; use `none` for an ID kind only when the effective source declares none.
- [ ] Inventory every stable source model ID (`REL-*`, `PERM-*`, `CMD-*`, `EVT-*`, `FLOW-*`, `STATE-*`, `PM-*`, `EX-*`) and accepted Product Rule anchor, then give every out-of-scope reference an accepted-decision, feature-local, proposed-decision, or reasoned not-applicable owner.
- [ ] Give every in-scope accepted Requirement Model ID and Product Rule reference exactly one Requirement Model Technical Landing Trace disposition.
- [ ] Apply the Coverage Hard Gate: every `landed` row has Technical Landing, Preserved Invariant, Design Slice, and Verification; non-landed dispositions name an owner or concrete reason.
- [ ] Treat `Applicable Decisions` as awareness only, never as a substitute for Requirement Model coverage or Design Slice ownership.
- [ ] Keep `Upstream Compatibility: review-required` separate from ADR lifecycle status and block dependent Feature Spec, Plan, and implementation.
- [ ] When an accepted decision no longer holds, create a Human-gated superseding ADR instead of rewriting accepted decision meaning.
- [ ] Assess operational landing triggers; expand Migration / Backfill, Compatibility, Rollout / Cutover, or Rollback / Reversibility only when triggered, otherwise record a concrete `not-triggered` reason.
- [ ] Keep the ADR `proposed` for structural preflight; after it passes, present the Human Review Summary and wait for explicit acceptance before recording Human Review Evidence and rerunning accepted-mode validation.
- [ ] For Brief or a legacy reasoned `concept-foundation-not-needed` source with no applicable stable IDs, use trace-not-applicable and do not invent Concept or Requirement Model rows.
- [ ] Load `human-review-summary.md` and present the Decision & Design Human Review Summary before creating, accepting, superseding, or materially updating the record.
- [ ] If `Optional Visual Evidence` exists, validate its concrete Review Question, accepted semantic references, typed source/render pair, digests, generator, validation evidence, and `current` status; never treat it as ADR acceptance.

## Human-Guided Branch Management

- [ ] Run Branch Strategy Check during Project Entry, Project Entry Scan, Re-Adopt, versioned delivery planning, Drift Check, and Submit / Integrate.
- [ ] Inspect human-confirmed policy, native repo guidance/config, current Git reality/history, and feature/plan/submit evidence in that order.
- [ ] Preserve a simple project or clear existing strategy; do not force migration to the optional profile.
- [ ] When rules are confused, Target Release Context is unclear, or customer isolation is risky, load `branch-management.md` and present one recommendation.
- [ ] Record `accepted | declined | not-needed` only from an explicit human decision; an unconfirmed recommendation is not accepted.
- [ ] Keep durable strategy and current Target Release Context pointer in `project.md`; keep mutable Current Branch Context in feature notes, plan, or Submit / Integrate evidence.
- [ ] Block same-version work against a `released / sealed` target; repair uses a new patch version and new capability uses a human-confirmed new version.
- [ ] Do not flow a customer release branch wholesale into `main` or a standard release line.
- [ ] Do not treat recommendation, adoption, plan acceptance, or auto mode as permission to create, switch, merge, delete, push, tag, release, publish, or seal.
- [ ] Require a Branch Action Gate before creating or switching one exact development branch.
- [ ] Require merge evidence plus separate human confirmation before deleting a temporary development branch; retain release aggregation branches.
- [ ] Do not create a default `.agent-loop/branches/` directory.

## Message Intent

- [ ] Classify the latest human message intent before project state classification.
- [ ] If message intent is `chat`, answer or discuss only; do not create a requirement set or feature workspace.
- [ ] Reclassify chat when the conversation turns into requirements discussion, feature implementation, operational support, follow-up, or deferred requirement intake.
- [ ] Reclassify as `project-skill-management` when the human asks to make a repeatable project workflow into a skill or manage an existing project skill.
- [ ] Reclassify chat as `proposal-doc` when the human asks for a proposal/design note without implementation.
- [ ] Keep intent as `chat` when the human explicitly wants discussion without documentation.
- [ ] If message intent is `requirements-discussion`, route to Requirements Discussion before Feature Spec.
- [ ] During Requirements Discussion, use Brainstorm / Clarify plus Product Definition Depth Scan and produce a Human-reviewed Brief/Standard Requirement `product.md` before Record / Archive.
- [ ] Write the reviewed Product Definition under `.agent-loop/requirements/<record-date>-<topic>/` only after exact source/output disclosure and human confirmation.
- [ ] Preserve human original bytes and do not move Product Definition into Feature docs; new Feature `spec.md` consumes Product Slice and no new Feature `product.md` is created.
- [ ] If unclear whether this is chat or requirements discussion, ask whether to keep discussing or shape the topic into a requirements document.
- [ ] If unclear whether this is requirements discussion or feature implementation, ask whether to form a requirements document first or start feature construction.

## Workflow Gateway Routing

- [ ] After Message Intent and project-state classification, select exactly one next stage.
- [ ] Workflow Gateway Map routes the current signal to exactly one first hop and the exact published reference set.
- [ ] Confirm every Gateway reference exists in the installed package and load the owning reference before action.
- [ ] Use `references/managed-runtime.md` for routing precedence and complete leaf-stage order; a Gateway never removes or reorders downstream stages.
- [ ] Reclassify and select a new stage only when the latest human intent or project evidence changes.

## Direct Edit Fast Path

- [ ] Confirm explicit Bug management does not apply and active Feature ownership is either absent or supplies the current accepted write grant.
- [ ] Run the minimum read-only branch/full-HEAD/dirty-diff/target/reference scope check.
- [ ] Require every eligibility condition: exact decided result/paths, bounded consumers, no semantic or hard boundary, inverse-diff rollback, one inexpensive credible proof, current-session completion, and exact diff attribution.
- [ ] Before writing, disclose exact target, intended correction, minimum check, and rollback in one concise response-local statement.
- [ ] Create no Feature, Change card, Plan, No-Plan Decision, new test/RED, notes row, scanner entry, Memory Review, project-memory record, or helper artifact.
- [ ] Apply only the bounded edit; inspect its exact final diff; run the cheapest artifact-matched parser/syntax/reference/residual check.
- [ ] For same-scope Feature tuning, perform no per-iteration test or record; after the Human selects the final value, run one final diff plus minimum matched check and preserve owning Feature verification.
- [ ] Reject business/runtime multipliers and every product/interface/data/state/permission/security/dependency/migration/architecture/external effect from Direct Edit.
- [ ] If a new test is the only reliable proof, durable recovery is needed, scope expands, or attribution/proof fails, make no completion claim and route to Lightweight, Feature/Bug, or Human Choice before broader writes.
- [ ] Confirm Direct Edit grants no Git, Release, production/external, Task Done, Feature Close, or readiness authority.

## Lightweight Change Lane

- [ ] Run Direct Edit Assessment before creating a persistent card; enter Lightweight only when durable execution/recovery control is needed and no Feature/Bug trigger applies.
- [ ] Confirm Project Entry classification and perform only the minimum root-guidance, Git/dirty-state, scope, nearby-reference, safety, branch/sealed, and verification-entry checks needed for the route.
- [ ] Check explicit Bug Management and active Feature ownership before lightweight eligibility.
- [ ] Require every eligibility condition; treat any Feature hard trigger as decisive.
- [ ] If uncertain, stop with few real options, evidence, one Agent recommendation, and zero writes before the human answer.
- [ ] After clearly-eligible routing and before the first target write, create one parser-valid card at `<memory-root>/changes/YYYY-MM/YYYY-MM-DD-<topic>.md` with all metadata, required sections, and initial Memory fields.
- [ ] Reuse the one accepted root, fail closed on dual roots, treat changes-only as not initialized, and allocate the first unused same-day topic suffix without overwrite.
- [ ] Keep a Plan in every card and adapt depth to risk; never use No-Plan Decision.
- [ ] When a reliable memory root exists, run Project Skill Discovery Guard and preserve the matched Project Skill Execution Gate.
- [ ] Record why the change is clearly eligible for Repair-First Verification; apply only the disclosed bounded change, then run fresh failure-matched targeted verification and affected existing checks.
- [ ] Stop before broader edits on scope expansion and recommend exactly one Bug Management, Requirements Discussion, or Feature Construction route.
- [ ] Before completion, close/explain Plan items, replace initial Memory markers, run fresh targeted verification, and review diff, disclosed scope, durable-memory impact, sensitive evidence, and rollback.
- [ ] After completion, run `scripts/scan-lightweight-changes.py`; keep `human-review` visible and start Agent semantic consolidation for three pending or oldest age greater than seven days.
- [ ] Read `validation_result` and deterministic `record_findings` separately from `triggered | not-triggered`; preserve valid pending/human-review inventory when one bounded card is malformed, while unsafe root/layout authority remains hard.
- [ ] Allow accidental resume only after branch/full-HEAD/dirty-diff/Scope/Plan/eligibility/verification/rollback revalidation; route planned cross-session/handoff/Subagent/long-observation work to Feature.
- [ ] Before high-evidence memory sync, require an existing reliable owner and disclose exact target path, fact, evidence, impact, and rollback; restore only this Agent's memory edit on failure.
- [ ] Confirm branch, submit, production, external, paid, configuration-write, destructive, Feature/Bug lifecycle, and Git gates remain separate.
- [ ] Report completed/cancelled Plan steps, result, residuals, verification, rollback, and any route promotion.
- [ ] Do not create Change README/INDEX/archive/move/rehydrate/restore lifecycle, shared counter, recursive consolidation Change, another lightweight backlog, or a Feature substitute.

## Project Skill Discovery Guard

- [ ] Run only after the Agent Loop controller and reliable memory root are established.
- [ ] Before a new actionable intent uses a generic helper, Operational Support method, or built-in fallback, inspect `<memory-root>/skills/INDEX.md` metadata when present.
- [ ] Match only `active` bootstrap/on-demand rows by current intent, stage, task context, Triggers, and Scope.
- [ ] Verify only the matched exact INDEX row, path, instruction-bearing/executable files, and manifest before reliance.
- [ ] Load only the matched Skill body; do not scan all Project Skill bodies when no row matches.
- [ ] Treat runtime/global Skill inventory as a separate source that cannot prove no Project Skill exists.
- [ ] Permit generic fallback only for `index-absent | no-active-match`.
- [ ] Treat missing target, invalid row/manifest, unsafe path/symlink, or conflicting owner as `project-skill-drift` and fail closed.
- [ ] Emit the existing Execution Gate summary before following the matched workflow or causing side effects.
- [ ] Keep ordinary chat response-only and do not create a discovery cache, Feature, Requirement, or log artifact.

## Project Entry

- [ ] Inspect whether `.agent-loop/` exists.
- [ ] If `.agent-loop/` is missing, inspect whether legacy `agent-loop/` exists.
- [ ] If `.agent-loop/` or legacy `agent-loop/` is present, read `project.md`.
- [ ] If `<memory-root>/skills/INDEX.md` exists, read its metadata, verify referenced active paths and SHA-256 manifests, and exclude missing/mismatched/proposed/disabled/deprecated entries from normal routing.
- [ ] For each applicable actionable intent after entry, use Project Skill Discovery Guard before a generic helper, Operational Support method, built-in fallback, command, tool call, temporary resource, or environment action.
- [ ] If legacy `agent-loop/` is present, use it for the current run and ask before migration or renaming.
- [ ] If `project.md` says `Memory Mode: enterprise`, read only the needed linked project-memory detail files.
- [ ] Locate active or paused feature.
- [ ] If an Active Feature exists, consider Feature Completion Check before starting new feature work.
- [ ] Check whether memory appears stale compared with obvious repo reality.
- [ ] If the human says re-adopt, re-sync, 重新接管, resume after outside-loop work, or says recent work bypassed `agent-loop`, route to Reconcile Project Context / Re-Adopt Agent Loop Project before new feature work.
- [ ] Check whether local directory is empty/ambiguous or appears to be a remote entry point.
- [ ] If human says remote project, SSH, devcontainer, container, tunnel, or remote workspace, route to Remote Project Discovery.
- [ ] Operational Support Guard: if the human asks to test, run, deploy, switch account/config/model/provider, check quota/rate limits, diagnose production, arrange rollout, or solve an operational problem using existing code, route to Code-Guided Operational Support.
- [ ] Classify operational support before Feature Spec, Plan Gate, or Execute.
- [ ] Default to read-only code/process analysis and checklist/runbook output.
- [ ] Confirm before code/config/deploy/destructive operations, paid-quota external calls, credential rotation, or feature/fix escalation.
- [ ] Check effective Codex root guidance, any override and relevant directory instructions.
- [ ] Treat root `AGENTS.md` as stale if it lacks Bootstrap Protocol, project-outcome Agent Ownership, Message Intent Guard, Workflow Gateway Map, Gate Modes, all six Required Stop classes with Auto Mode non-bypass, Completion Rules, Submit And Commit Rules, Artifact Authority, root/directory guidance boundaries, or exact published-reference first hops.
- [ ] If `scripts/check-root-agents-blocks.py` is available, run it with Python 3.10+ as a read-only drift check against the current root AGENTS template and target root `AGENTS.md`; use the report as Human Review Summary evidence.
- [ ] Read `STRUCTURAL_CURRENT | STRUCTURAL_CHANGED | STRUCTURAL_INVALID` explicitly. A zero exit for `STRUCTURAL_CHANGED` still requires Agent impact review; compare project-owned block meaning to its declared source instead of treating the checker as semantic proof.
- [ ] Compare each managed block `section` and `block-version` against the current root AGENTS template.
- [ ] Treat missing block-version, older block-version, or missing managed sections as stale even when other sections look current.
- [ ] Do not write bare `block-version:<agent-loop-version>` values; copy the full template block revision such as `block-version:2.0.0-20261213`.
- [ ] Treat date-only, malformed, or different block-version values as stale; exact full template block-version match is required.
- [ ] Do not require a separate Managed Block Rule prose section in target root `AGENTS.md`; managed block maintenance rules live in `references/managed-project-guidance.md` and refresh tooling.
- [ ] When refreshing a managed block, copy the current template marker metadata for the same `section`; adjust only `source` if the target project uses a different active memory root or artifact source.
- [ ] `CLAUDE.md` is optional. Codex needs no pointer or deferral.
- [ ] If root guidance will be created, refreshed, or repaired, run AGENTS Cleanup / Migration Review for conflicting workflow rules and long-term project memory outside managed blocks.
- [ ] Root guidance refresh may update only human-approved managed blocks. Preserve content outside managed blocks unless each cleanup, replacement, or migration item is listed in Human Review Summary and separately approved.
- [ ] Never treat "refresh AGENTS.md quickly" or similar wording as blanket approval to replace the whole file with `templates/managed-root-AGENTS.md`.
- [ ] Determine guidance language from existing docs or human preference; default to English only if unclear.
- [ ] For old or large projects, record directory guidance status in `project.md`.
- [ ] Summarize state and recommend one next action.
- [ ] Ask human confirmation before proceeding.

## Project Skill Creation / Update

- [ ] Confirm reliable Project Entry/memory exists; otherwise route to Project Entry or recovery first.
- [ ] Classify entry mode: explicit request resolves helpers before Candidate/Gate 1; accepted proactive Candidate resolves helpers after the already-satisfied Gate 1 and before authoring.
- [ ] Load `project-skills.md`, `skill-routing.md`, and `external-skill-adapters.md`.
- [ ] Resolve `superpowers:writing-skills` / `writing-skills` before authoring actions.
- [ ] Independently resolve `skill-creator`; use both helpers when available.
- [ ] Inspect successful workflow evidence, repeatability, failures, rollback, secrets, environment, and external effects.
- [ ] Present Project Skill Candidate, exact `<memory-root>/skills/<skill-name>/` tree, load policy, risks, validation plan, and any bounded independent authoring-pressure subagent lanes, per-agent briefs, boundaries, stop conditions, main-agent review, and authorization lifecycle.
- [ ] Pass Gate 1 before creating `<memory-root>/skills/`, INDEX, a skill directory, or materially updating an active skill.
- [ ] Record `proposed` during authoring.
- [ ] Run and record RED scenarios without the skill.
- [ ] Write minimum GREEN content and required resources.
- [ ] Re-run scenarios with the skill, capture rationalizations, REFACTOR, and re-test.
- [ ] Validate frontmatter, trigger description, scripts/resources, secrets, symlinks, and path boundaries.
- [ ] Finalize the active INDEX row, then record and verify its exact-row SHA-256 plus current file manifest before activation.
- [ ] Mark `active` automatically only when every required check passes; otherwise keep `proposed`.
- [ ] Do not load proposed, disabled, or deprecated skills into normal routing.
- [ ] Override helper output paths to `<memory-root>/skills/<skill-name>/`; do not default to global or external helper directories.
- [ ] Before one invocation executes an active skill, present scope, actions, effects, risks, rollback, and verification through the Execution Gate.
- [ ] Accept a human message naming the skill and concrete scope as the current one invocation grant only after emitting the execution summary and confirming planned actions/effects stay entirely inside the disclosed scope.
- [ ] End the invocation after outcome report, abort/pause, context loss, manifest change, or material plan/scope change; retry only inside pre-confirmed retry bounds.
- [ ] Combine other applicable operational/risk gates into one confirmation only when every gate fact is explicit in the summary.
- [ ] Do not reuse a prior grant across invocation, task, session, environment, expanded scope, or another skill.
- [ ] Do not treat active/bootstrap, previous success, Feature Auto-Loop, or Task Auto-Run as execution authorization.
- [ ] Report helper resolution, files, lifecycle, RED/GREEN/REFACTOR evidence, project-memory/guidance impact, and one next stage.

## Remote Project Discovery

- [ ] Load `remote-project-discovery.md`.
- [ ] Check existing local `.agent-loop/remote.md` and thin `project.md`.
- [ ] Inspect local connection docs or remote hints.
- [ ] Confirm Remote Host, Remote Path, and Access Method.
- [ ] Confirm whether the agent may read remote files.
- [ ] Confirm whether the agent may write remote files.
- [ ] Confirm whether the agent may run install/build/test/dev-server commands.
- [ ] Decide where durable `agent-loop` docs live: remote, local-shadow, or undecided.
- [ ] Record command locations for install, build, unit tests, API tests, E2E tests, and dev server.
- [ ] Record browser URL, port forwards, tunnel, and auth when applicable.
- [ ] Record sync model and stale risk.
- [ ] Write local `.agent-loop/remote.md` only after confirmation.
- [ ] Write thin local `project.md` with `Status: remote-entry` only after confirmation.
- [ ] Create remote `.agent-loop/`, `AGENTS.md`, or `CLAUDE.md` only after explicit confirmation.
- [ ] If local-shadow mode is used, label every code fact and command evidence with remote location.

## Project Entry Scan For Existing Projects

- [ ] Load `project-entry-scan.md`.
- [ ] Load `project-architecture-init.md`.
- [ ] Explain that Project Entry Scan is safe-entry memory only, not newcomer documentation.
- [ ] Do not offer Quick / Deep / Targeted onboarding modes.
- [ ] Update or propose project memory, root guidance status, commands, boundaries, capabilities, and uncertainties only.
- [ ] If the human wants durable onboarding docs, newcomer handoff docs, or a focused understanding artifact, recommend Evidence-Graph + DDD Onboarding after Project Entry Scan or reliable project memory.
- [ ] Read startup docs first.
- [ ] Inspect shallow repo shape.
- [ ] Decide whether large-project triggers apply.
- [ ] If large and subagents are available, dispatch bounded read-only scan lanes when they materially improve evidence quality or speed.
- [ ] Treat dispatch as Agent-owned; require no extra Human Gate, and keep every delegated read/write/action inside the Project Entry authorization already in force.
- [ ] If subagents are unavailable or declined, continue single-agent scan.
- [ ] Detect runtime/tooling manifests.
- [ ] Classify project shape: frontend | backend | fullstack | worker | cli/library.
- [ ] Identify language adapter and framework adapter.
- [ ] Identify DDD intensity: light | standard | enterprise.
- [ ] For existing projects, map actual directories to DDD-inspired roles without proposing moves.
- [ ] Detect test/build/lint/typecheck commands from scripts or CI.
- [ ] Build capability map from routes/pages/actions/schema/tests/docs.
- [ ] Build boundary map from durable directories.
- [ ] Inventory root and directory-level guidance files.
- [ ] Check whether root `AGENTS.md` exists, is stale, or must be created.
- [ ] If root `AGENTS.md` exists, verify it contains Bootstrap Protocol, project-outcome Agent Ownership, Message Intent Guard, Workflow Gateway Map, Gate Modes, all six Required Stop classes with Auto Mode non-bypass, Completion Rules, Submit And Commit Rules, and Artifact Authority.
- [ ] If `scripts/check-root-agents-blocks.py` is available, run it with Python 3.10+ as a read-only drift check against the current root AGENTS template and target root `AGENTS.md`; use the report as Human Review Summary evidence.
- [ ] Read `STRUCTURAL_CURRENT | STRUCTURAL_CHANGED | STRUCTURAL_INVALID` explicitly. A zero exit for `STRUCTURAL_CHANGED` still requires Agent impact review; compare project-owned block meaning to its declared source instead of treating the checker as semantic proof.
- [ ] Compare each managed block `section` and `block-version` against the current root AGENTS template.
- [ ] Treat missing block-version, older block-version, or missing managed sections as stale even when other sections look current.
- [ ] Do not write bare `block-version:<agent-loop-version>` values; copy the full template block revision such as `block-version:2.0.0-20261213`.
- [ ] Treat date-only, malformed, or different block-version values as stale; exact full template block-version match is required.
- [ ] Do not require a separate Managed Block Rule prose section in target root `AGENTS.md`; managed block maintenance rules live in `references/managed-project-guidance.md` and refresh tooling.
- [ ] When refreshing a managed block, copy the current template marker metadata for the same `section`; adjust only `source` if the target project uses a different active memory root or artifact source.
- [ ] Preserve existing client files. Only consider a pointer when required by the project or requested explicitly.
- [ ] Run AGENTS Cleanup / Migration Review when existing root guidance has conflicting workflow rules, duplicated agent-loop rules, or long-term project memory that belongs in `.agent-loop/project.md` or enterprise `.agent-loop/project/*.md`.
- [ ] Root guidance refresh may update only human-approved managed blocks. Preserve content outside managed blocks unless each cleanup, replacement, or migration item is listed in Human Review Summary and separately approved.
- [ ] Never treat "refresh AGENTS.md quickly" or similar wording as blanket approval to replace the whole file with `templates/managed-root-AGENTS.md`.
- [ ] Record guidance language and evidence in `project.md`.
- [ ] Record Codex guidance status in `project.md`. Mark optional clients `not-applicable` by default.
- [ ] Attach evidence and confidence to commands, capabilities, and boundaries.
- [ ] Do not create onboarding-db detail docs, module docs, flow docs, onboarding diagrams, onboarding-spec, or onboarding-tasks during Project Entry Scan.
- [ ] Decide whether Project Memory Mode should be `simple` or `enterprise`.
- [ ] Recommend enterprise when any hard trigger applies, including about 200k+ LOC, 5+ durable boundaries, 2+ test systems, 3+ execution environments, `project.md` above about 600 lines, repeated re-scans, or 5+ directory-level guidance files.
- [ ] List Project Entry uncertainties and follow-up scans.
- [ ] Summarize proposed `project.md` before writing.
- [ ] When Project Entry Scan discovers stable project facts missing from project memory, propose or perform project memory backfill after human confirmation.
- [ ] Use Batch Human Review before writing multiple project memory facts, root guidance, or directory guidance.
- [ ] Ask human confirmation before writing `.agent-loop/`, root guidance, or directory guidance.
- [ ] Require Codex guidance to be present, created or explicitly deferred for managed Project Entry Scan. An absent optional client file never blocks completion.

## Evidence-Graph + DDD Onboarding Knowledge Base

- [ ] Load `onboarding-knowledge-base.md`.
- [ ] Confirm Project Entry Scan is complete or reliable project memory exists.
- [ ] If memory is missing, stale, or too thin, route to Project Entry Scan or recovery before writing onboarding-db.
- [ ] Do not run Quick / Deep / Targeted onboarding modes.
- [ ] Do not generate directory-first module/flow/runtime docs from the removed legacy flow.
- [ ] Treat old onboarding-db files as legacy evidence unless an Onboarding Spec migration is accepted.
- [ ] State that Markdown is source of truth and website generation is out of scope.
- [ ] Build `08-review/evidence-graph.md` before formal onboarding docs.
- [ ] Build Core Flow Inventory from entries, state writes, async handlers, recovery paths, tests/contracts/logs/config, and verified business outcomes.
- [ ] Determine Onboarding Checker applicability before coverage; no recognizable scope is `NOT_APPLICABLE`, safely enumerable missing/stale facts are `CHANGED`, and only unreadable/unsafe/ambiguous physical authority is `BLOCKED`.
- [ ] Treat fixed wording and recorded `covered` / `PASS` as facts only; the Agent owns semantic completeness and newcomer-readiness judgment.
- [ ] Give every `critical` / `important` flow a stable Flow ID, business success/failure terminals, variants, owners, side effects, recovery responsibility, evidence chain, and planned/deferred decision.
- [ ] Do not treat `accepted` / `pending` / `processing` as a business terminal when callback, consumer, job, or reconciler owns the final state.
- [ ] Draft `onboarding-spec.md`: target readers, scope, module plan, flow plan, DDD mapping, jobs/async, infra/deploy, file strategy, diagram type plan, ASCII 文本图 / wireframe rules, quality gates, and batches.
- [ ] Add Flow Slice Coverage for every planned critical/important flow; map each critical Slice ID to evidence, Diagram IDs, and a narrative section.
- [ ] Ask human confirmation for the Onboarding Spec only.
- [ ] Write `onboarding-tasks.md` after Spec acceptance; Spec acceptance does not authorize formal docs.
- [ ] After writing Onboarding Tasks, ask separate human acceptance of the Full Execution Gate.
- [ ] Only after Full Execution Gate acceptance may Agent create and complete all planned onboarding-db docs in one continuous execution pass.
- [ ] batch is not a human gate; batch is an Agent organization/review unit unless the plan changes, evidence is insufficient, permissions/environment block progress, or the human explicitly asks to pause.
- [ ] Do not create empty directories, thin README files, planned/later placeholders, or files that only say TBD/待补充.
- [ ] If a topic cannot be written meaningfully, track it in `coverage-matrix.md` / `onboarding-tasks.md` instead of creating a thin file.
- [ ] Module docs default to single long files: `02-modules/<module-name>.md`.
- [ ] Flow docs default to single long files: `03-flows/<flow-name>.md`.
- [ ] Critical/important flows require Core Flow Overview / Boundary, Timeline / Sequence as the primary per-flow narrative, and ASCII State Machine / Decision views.
- [ ] Complexity-triggered diagrams cover recovery timing, data lineage, transaction/concurrency, async topology, decisions, ERD, runtime topology, or troubleshooting only when the corresponding signal exists.
- [ ] Module and other content docs select diagrams that explain real semantics; stateless glossary, static config lists, and pure indexes do not invent state diagrams.
- [ ] module docs use architecture/boundary, state, and timeline/sequence diagrams when real boundary/state/timing/data-movement semantics exist, plus core-principle explanation and diagrammed examples when internal behavior is not obvious.
- [ ] critical/important flow docs require architecture/boundary + state + timeline/sequence diagrams by default; supporting flow docs stay lightweight unless they own core state, side effects, or recovery.
- [ ] Mermaid flowchart / sequenceDiagram can be the main expression for normal flow and timing; ASCII remains preferred for state-machine / decision diagrams and complex principle/example diagrams.
- [ ] ASCII 泳道图 is optional supporting detail for ownership lanes; do not use it to replace the required Timeline / 时序图 in module/flow docs.
- [ ] Use Timeline Diagram when recovery/timing matters; avoid stacked box diagram as the main explanation.
- [ ] Plain flowcharts are only supporting detail.
- [ ] Reject outline-only onboarding: critical/important module/flow docs must include use cases, domain/data objects, information transfer, state transitions, failure modes, verification/troubleshooting, and code evidence where applicable; supporting topics include only applicable semantics and evidence.
- [ ] 全部正式文档默认使用中文；推断内容要标明“推断”、证据、置信度和待验证点。
- [ ] Use coverage matrix to track topic readiness and score, not file count.
- [ ] Run Completeness Hard Gate before quality scoring; any missing/blocked critical slice prevents `newcomer-ready` and cannot be averaged away.
- [ ] Below 4/5 score cannot be marked `newcomer-ready`.
- [ ] Do not copy human examples as required topics, topic counts, domain names, or project structure.
- [ ] Keep narrative Chinese; preserve code symbols, paths, commands, APIs, env vars, config keys, errors, and third-party names.
- [ ] Record batch review with changed files, evidence read, coverage changes, gaps, and next batch.
- [ ] Recommend exactly one next action: next onboarding batch, focused update, Project Memory Update, Code-Guided Operational Support, Requirements Discussion / Product Definition, Decision & Design If Needed, Feature Spec, Pause, or Close Onboarding Work.

## Requirement Archive

- [ ] Load `requirement-management.md`.
- [ ] Identify requirement and prototype source materials.
- [ ] Ask before copying, moving, or renaming human files.
- [ ] Explain that requirement archive dates mean archive date only.
- [ ] Use `.agent-loop/requirements/YYYY-MM-DD-<topic>/` requirement set directory for new archives.
- [ ] Group all same-topic intake materials in the requirement set: requirements, prototypes, screenshots, feedback, recordings, links, and notes.
- [ ] Create or update requirement-set `README.md`.
- [ ] Record exactly one `Effective Product Definition` pointer for new work; preserve legacy `Effective Concept Foundation` without adding both.
- [ ] Write Agent-authored `product.md` only after Product Human Review; keep Product Review separate from Requirement lifecycle.
- [ ] Run Phase Scan: recommend `Delivery Phases` when the requirement is too large for one feature, has MVP/later scope, crosses multiple boundaries, or uses staged-delivery language.
- [ ] If Delivery Phases are used, write or update the README phase table only after human confirmation.
- [ ] Old requirement set README files remain valid; do not force migration only because lifecycle fields are missing.
- [ ] Do not edit `requirement.md`, external PRDs, prototypes, or other human originals; do not edit confirmed `product.md` in place for semantic changes.
- [ ] Future / Deferred Requirement Intake: when the human says "先记一下", "后面做", "之后补", "下一轮做", "暂时不做", "以后加", "backlog", "defer this", "follow-up later", or "not in this feature", recommend a requirement set instead of project memory.
- [ ] Do not write future TODO, backlog, deferred requirements, or unimplemented planned capability details into `project.md`.
- [ ] Large follow-up conflicts get a Requirement Conflict Review before appending, rebuilding, or superseding requirements.
- [ ] Normalize names only after confirmation.
- [ ] When archiving during an already-confirmed feature, record exact source paths in the existing `spec.md`; do not create a feature or `spec.md` from Requirement Archive only to hold the link.
- [ ] Do not overwrite old requirement materials.
- [ ] Recommend `requirements/INDEX.md` only if index triggers apply.

## Adaptive Product Definition

- [ ] Load `product-definition.md` inside Requirements Discussion.
- [ ] Inspect preserved sources and project evidence before choosing `brief | standard`.
- [ ] Require every Brief eligibility condition; any Standard trigger or uncertainty selects Standard.
- [ ] For Standard, scan every Product View and record `included | not-applicable` with concrete evidence/reason; do not create placeholder IDs.
- [ ] Keep Human Grill evidence-first and ask exactly one blocking question at a time with the Agent recommendation.
- [ ] Run Product Completeness Scan and present cumulative Product Definition Approval.
- [ ] Keep Product Review, Requirement lifecycle, Feature start, ADR acceptance, code execution, and Git actions as separate decisions.
- [ ] Preserve human originals byte-for-byte; use an append-only Product Definition follow-up for confirmed semantic changes.
- [ ] Use PRD helpers only as methods; translate their output into Requirement `product.md` and forbid native PRD/Feature List/prototype deployment outputs.
- [ ] Generate derived visuals only after scoped Human confirmation and record source IDs/digest/freshness; capability absence uses a non-blocking fallback.
- [ ] New Feature work does not create Feature `product.md`; load `product-brief.md` only for legacy reader compatibility.

## Brainstorm / Clarify

- [ ] Resolve and load `superpowers:brainstorming` or `brainstorming` before clarification actions; record Stage Helper Resolution, or record `unavailable` / `load-failed` before fallback.
- [ ] If Superpowers `brainstorming` or another product-discovery helper is available, use it through `external-skill-adapters.md` while writing accepted output to the current stage artifact.
- [ ] Use Requirement/Product Grill for domain terminology, business flow, prior feature conflict, or decision-signal clarification.
- [ ] Use only when goal is unstable, scope unclear, or meaningful approaches differ.
- [ ] Check project docs, code, tests, source requirements, Product Context, and Domain Language before asking.
- [ ] Ask 1-5 high-impact questions.
- [ ] Prefer one question at a time unless a short batch is clearer.
- [ ] Questions must affect scope, UX, data, architecture, testing, or acceptance.
- [ ] Write accepted Requirements Discussion output to the Requirement `product.md` draft, keep only source, lifecycle, phase, mapping, and decision-link summaries in Requirement `README.md`, and write Feature-local clarification to `spec.md` or `notes.md`; do not create a new Feature `product.md`.

## Feature Monthly Archive

- [ ] Classify only an explicit archive/rehydrate request as `feature-archive-maintenance` and require reliable project memory.
- [ ] Check `features/archive.md`, flat/month uniqueness, active/paused memory, and incomplete `.archive-txn` before planning.
- [ ] Run scan read-only with explicit operation, selected months or Feature IDs, and `--as-of`.
- [ ] Confirm every eligible archive candidate is `closed` with concrete `Archive Readiness`, complete close/tasks/verification/review/drift/memory evidence, and `Open Follow-up: none`.
- [ ] Keep active / blocked / paused features flat and show blocked candidates without suppressing eligible candidates in the same month.
- [ ] Show exact moves, archive-index rows, reference edits, immutable requirement sources, historical evidence, symlink/unsupported reference findings, and unchanged content; findings are evidence rather than Checker authorization.
- [ ] Treat a Feature-entry symlink as `feature-entry-symlink` evidence and exclude it from ordinary move planning. For a verified internal memory-root alias, show `memory-root-alias`, retain logical root paths, and bind target evidence into the plan hash.
- [ ] Inspect canonical targets and likely reference coverage; record conflict, residual risk, and recovery conditions, then recommend the Batch Gate or ask one blocking question.
- [ ] Stop for the expected plan SHA-256 Batch Human Gate before apply; auto modes do not authorize archive or rehydrate.
- [ ] Reject malformed/stale hashes, physical path collisions/escapes, and any manual-move or `--force` request. Do not reject merely because a reference is ambiguous or a scan path is a symlink.
- [ ] Before transaction creation, recheck that the Feature container and every move source/target path have real non-symlink move shape; then create the journal/backups and use exact precomputed edits only.
- [ ] Run post-check after archive/rehydrate; on failure restore exact bytes and every confined journal move whose source/target state shows the rename occurred, including the pre-record crash window.
- [ ] Route incomplete restore to Recovery with the exact transaction ID and keep the journal fail-closed.
- [ ] Rehydrate before reopened execution and keep lifecycle `closed` until Feature Follow-up separately confirms flow-back.
- [ ] Confirm scope remains directory-only: no per-feature archive summary, no `historical/`, no Deep Archive, deletion, packing, or scheduled archive.

## Feature Follow-up And Flow-back

- [ ] Load `feature-follow-up.md`.
- [ ] For explicit bug-record/manage/investigate/fix intent, load `bug-management.md`; keep Bug Management internal to Feature Follow-up and do not add a canonical stage/message intent.
- [ ] Treat generic adjustment wording as assessment input only; require explicit Bug/defect evidence, changed accepted behavior, or clear Feature ownership before entering Feature Follow-up.
- [ ] Ordinary Chat/read-only error explanation does not create a Bug artifact; missing reliable memory preserves intake and routes through Project Entry first.
- [ ] Scan complete Bug Index metadata for duplicate/reopen identity before creating an explicit Bug or scanning Feature ownership; Bug identity has no time cutoff, but non-Bug Follow-up does not create or update a Bug Record.
- [ ] Inspect Active/Paused pointers and Feature metadata/summaries in the default 90-day window, then deep-read evidence-ranked candidates and run `outside-default-window` extended scan when evidence points beyond 90 days.
- [ ] Calculate Feature age from `Last Updated / Closed`, not archive month, directory mtime, or archive operation time.
- [ ] Inspect code/test/API/data/UI paths mentioned by the report.
- [ ] If an explicit Bug report/title is generic, keep the Bug `triaging` and recommend `investigate-first`; do not merge/reopen the nearest record or Feature by recency/title alone.
- [ ] Present a Candidate Match Matrix with match evidence and match strength.
- [ ] When multiple candidates have medium/high match because evidence is incomplete, recommend `investigate-first`; ask the human only when evidence is sufficient and the remaining choice is product/ownership.
- [ ] Keep a matched closed Bug unchanged while preparing the named Bug Reopen Review. Present trigger evidence, proposed return Status, preserved Close/Status history, and the exact Bug Reopen Gate before any lifecycle write.
- [ ] Only after explicit Bug Reopen Gate acceptance append the Reopen Record, restore `Resolution: unresolved`, apply the accepted return Status, and proceed to a new Resolution Path recommendation and its separate Gate.
- [ ] Classify the report as same-feature-bug, same-feature-adjustment, regression-from-feature, new-feature, maintenance-fix, or unclear.
- [ ] Resolve Expected Behavior evidence. Ambiguity/conflict routes to Requirements Discussion / Requirement Reconciliation / Decision & Design instead of a guessed repair.
- [ ] Validate Status/Resolution independently; stop on `closed+unresolved`, `deferred=closed`, duplicate cycles, expired-only evidence, or `in-progress` without one valid Resolution Path/Target.
- [ ] An `in-progress` Bug requires `flow-back | linked-feature | maintenance-fix` plus one Human-confirmed Fix Feature Target. Reject `investigate-first | requirement | no-fix` with `Status: in-progress`.
- [ ] Recommend exactly one `investigate-first | flow-back | linked-feature | maintenance-fix | requirement | no-fix` path and request the Resolution Path Gate.
- [ ] For "字段改一下" / "规则微调" / "小改动" wording, check whether acceptance, API/event/data shape, state flow, algorithm, or visible UX changes before choosing same-feature-adjustment vs linked new feature.
- [ ] If a closed Feature is the likely owner, recommend `flow-back`; Feature reopen remains a separate Human Gate.
- [ ] Resolve/read an archived owner through `features/archive.md` without rehydrate during discovery/Human Review; after confirmed flow-back, require verified Human-gated rehydrate before lifecycle change or execution.
- [ ] If the human declines reopen/flow-back, preserve the old feature close state and require the new linked feature or maintenance-fix to record `Related Feature`, declined reason, inherited acceptance/tests/evidence, and affected paths.
- [ ] If no Feature owns the report and this is a narrow internal fix, recommend a new `Feature Type: maintenance-fix` Feature workspace; do not perform a naked code edit.
- [ ] If the report is durable source material, ask before archiving it under `.agent-loop/requirements/`.
- [ ] Keep Bug-to-Requirement links optional `0..N`; do not rewrite source or auto-change lifecycle.
- [ ] Ask separately before Feature create/reopen, Requirement create/reconciliation, Bug close/reopen, Delivery Contract action, archive apply, or any Git action; one approval cannot be reused.
- [ ] Write Bug identity/evidence/lifecycle to Bug README + Index; write all repair spec/tasks/tests/plan/code to Feature artifacts.
- [ ] Record Follow-up Intake in `notes.md`.
- [ ] Route to exactly one next stage: Requirements Discussion/Archive/Reconciliation, Feature Spec update, Work Breakdown, Test Design, Targeted Feature Scan, Plan Gate, Diagnose Failure, Verify, or Recovery.

## Feature Context Load / Resume

- [ ] Start from Feature `spec.md`; do not reconstruct Resume, controller re-entry, or context-compaction recovery from `tasks.md`, `plan.md`, or conversation memory alone.
- [ ] Resolve the descriptive Feature Authority, effective primary reference, supporting references, and adapter applicability before interpreting Requirement-, Bug-, Human-, or custom-specific fields.
- [ ] Run `python3 <skill-root>/scripts/check-feature-context.py --project-root <target-project-root> <feature-spec-path>`; on Windows use the equivalent `py -3` command. Read the prefix because `CURRENT` and `CHANGED` both exit `0`.
- [ ] Exit `0` / `CURRENT` permits the local Snapshot fast path and stage-relevant ledger loading.
- [ ] Exit `0` / `CHANGED` exposes factual drift; record Agent impact assessment, repair derived evidence when fact-determined, rerun to `CURRENT`, and return semantic impact to the existing owning Gate.
- [ ] Exit `0` / `NOT_APPLICABLE` from a specialized Checker selects another adapter/direct evidence; it is neither PASS nor authorization.
- [ ] Exit `1` / `BLOCKED` is limited to physical/authority-resolution contradictions and routes to Recovery or source repair.
- [ ] Auto Mode cannot rely on unresolved `CHANGED` or physical `BLOCKED`; exit `0` alone is insufficient.
- [ ] Recheck after Requirement/ADR change, long-running uncertainty, archive rehydrate, and before Plan/Execute/Verify/Review/Drift/Close reliance.

## Feature Construction Two-Gate Review

- [ ] Treat an explicit implementation request for one disclosed Requirement/phase/slice as draft Feature construction authorization, not Feature definition acceptance.
- [ ] Gate 1 `Feature Definition Review` presents one compact decision table for Goal, Scope, Acceptance, and Explicit Exclusions; keep the checked Feature Spec, Product Slice, applicable decisions, and checklist result available as authority.
- [ ] Gate 1 choices are accept definition and prepare package, revise definition, or pause.
- [ ] After Gate 1 acceptance, record `Implementation Readiness: preparing` and `Gate 1 Decision: accepted`; do not modify target implementation.
- [ ] Prepare Work Breakdown, Delivery Contract assessment/exact candidate, Tests, E2E, technical code context, Plan, coverage, verification, risk, rollback, and consistency without separate stage prompts.
- [ ] Stop package preparation only for a genuine human decision, incoherent package, or preserved hard gate; resolve fact-determined findings autonomously.
- [ ] Set `Implementation Readiness: review-ready` only after package completeness, placeholder, trace, real-code-context, verification, risk, rollback, and consistency checks pass.
- [ ] Before Gate 2, have AI verify complete Package Files coverage and record the inventory, initial Agent-ready task IDs, `Gate 2 Accepted Stories`, initial Active Plan Scope, matching Plan/No-Plan evidence, the recorded Feature Verification Profile fields with hard-floor check, and `Implementation Readiness: review-ready`; leave review time pending until the reliable Human decision.
- [ ] Gate 2 `Implementation Readiness Review` presents one compact decision table for Execution Boundary, Verification, Risk/Rollback, and execution choice; keep the complete package available and separately name every conditional action.
- [ ] When Verification proposes a full run, display its exact command set, repository/target, branch/full HEAD or bound current-input rule, relevant environment, expected cost/effects, supported claim, and expiry; a Profile label alone grants nothing.
- [ ] Run required safe local suites and rechecks within approved execution. Accept matching Gate 2 decisions for covered external effects without asking twice.
- [ ] Gate 2 choices are `Approve package and start implementation`, `Approve package only; do not implement yet`, `Revise package`, or `Pause`.
- [ ] `Approve package only` sets readiness accepted but never authorizes execution.
- [ ] `Approve package and start implementation` sets readiness accepted and enables Feature Auto-Loop without another generic enablement question.
- [ ] Only the two approval choices set `Implementation Readiness: accepted`. `Revise package` returns readiness to `preparing`; `Pause` does not mark readiness accepted.
- [ ] Record the exact Gate 2 decision, matching Auto-Loop state, and timestamp from reliable Human evidence; independently verify them as Agent-owned semantics.
- [ ] Classify drift as `within-approved-boundary | feature-definition-change | implementation-boundary-change | unresolved`; bind the assessment to the exact Feature, Gate, changed areas, direct evidence, reason, and timezone-aware time, then route the latter three to Gate 1, Gate 2, or one blocking Human question.
- [ ] A change to meaning, scope or acceptance goes to Gate 1 before Gate 2. For an unchanged definition, review an expanded execution package at Gate 2. In-scope task decomposition alone does not repeat either review.
- [ ] After package-only acceptance, treat a later explicit start instruction as execution authorization only after confirming Feature Context is `CURRENT`, re-reading the recorded Package Files and current Feature artifacts, assessing the accepted boundary, confirming the Human instruction remains reliable, and finding no new stop condition or Human-gated item; then preserve the original Gate 2 baseline, atomically record Later Start decision/time/Human evidence, and update current project `Gate Mode` before implementation.
- [ ] During multi-task Feature Auto-Loop, have AI validate every rotated `plan.md` and Agent-ready Task/story against the accepted boundary; require Plan Gate, Analyze Consistency, and current drift evidence when artifact meaning changes.
- [ ] Treat Gate 2 Task IDs as initial decomposition, not an immutable whitelist. Keep `Gate 2 Accepted Stories` as the durable reviewed snapshot rather than rebuilding it from current Task rows. A new Agent-ready Task needs snapshot Story mapping, accepted Product Slice/Acceptance, optional valid `Derived From` trace, current within-boundary assessment, and valid Plan binding; replacement of every initial Task ID may continue inside that boundary, while a new execution boundary repeats Gate 2.
- [ ] Have AI reject incomplete Package Files, unsafe or unresolved package paths, and evidence that escapes the Feature root.
- [ ] Reject duplicate or history-sourced Task Mode/mapping/No-Plan metadata and duplicate initial Task IDs.
- [ ] Treat Human decision provenance and Task/Plan semantics as Agent-owned checks. Do not invent approval from Markdown; after context loss, ask one blocking confirmation only when reliable Human evidence is unavailable.
- [ ] Confirm Feature Gate acceptance and continuation require no local digest or Feature review Checker.
- [ ] Treat Subagent dispatch as Agent-owned with no separate Gate; preserve separate Gates for delegated actions outside existing authority, Delivery Contract breaking changes, Human-gated tasks, branch/Git, external, production, credentials, submit, commit, push, PR, merge, tag, release, publish, seal, pause, and close.

## Feature Spec

- [ ] If `project.md` declares a Decisions index, read decision links already named by the Effective Product Definition, legacy Product Brief when present, or active Feature Spec, then inspect other likely relevant accepted decisions by domain/boundary overlap.
- [ ] Propose missing Applicable Decision references for human confirmation; do not create a duplicate ADR because a link is missing.
- [ ] Confirm Design Readiness is `design-not-needed` or `completed`; run Decision & Design before Feature Spec when shared design is required.
- [ ] Write `Feature Authority` with a descriptive type, one primary reference, optional supporting references, Authority Summary, and Agent assessment; do not treat Feature/Bug/Human as a closed enum.
- [ ] Use Requirement Product Definition as the compatibility sub-adapter only when product authority applies; preserve Product Requirement Source-only legacy specs without migration.
- [ ] For Requirement Product Definition, resolve new `Effective Product Definition` or legacy `Effective Concept Foundation`; require confirmed/accepted source and block pending, ambiguous, stale, `candidate`, or `reopened` input.
- [ ] Add Product Requirement Source and Product Slice only for the Requirement Product Definition sub-adapter; cite Concept/Model IDs and Product Rule anchors without a Feature Product Brief intermediary.
- [ ] Create the default authority-neutral Feature Context Snapshot in `spec.md`; copy the resolver-emitted deterministic semicolon-separated Authority Facts including Authority Summary, use project-root-relative paths and normalized SHA-256 evidence for declared local sources, and keep external/ticket/Human locators as evidence strings.
- [ ] For Bug Authority, record objective Bug ID, Expected Behavior locator, Resolution Path/Fix Feature locator, archive locator, and freshness without merging Bug confirmation, Resolution Path, Feature create/reopen, Gate 1, or Gate 2.
- [ ] Include product outcome, actors/core journey, applicable rules/invariants, states/exceptions/recovery, and Feature boundary/acceptance context without creating independent product truth.
- [ ] When the scanner returns `CHANGED`, record Agent impact assessment, repair derived evidence when fact-determined, and rerun to `CURRENT` before Requirement Checklist acceptance; physical `BLOCKED` routes to Recovery/source repair.
- [ ] Reject feature-local redefinition of accepted concept name, identity, owner, lifecycle, relationship, invariant, state, terminal meaning, or product fact.
- [ ] Feature Spec visuals may explain only the accepted Product Slice and its feature-local implementation or acceptance path; rewrite feature-local clarification into `spec.md`, and return any new product meaning to Requirements Discussion.
- [ ] Do not enter Feature Spec while required shared design is unresolved or any required design slice is unassigned.
- [ ] For each applicable requirement-driven ADR, require a current Effective Requirement Snapshot, complete Requirement Model Technical Landing Trace, and `Upstream Compatibility: current`.
- [ ] Run Stage Helper Capability Scan before fallback spec writing.
- [ ] Use an applicable spec-writing helper through `external-skill-adapters.md`; use brainstorming/product discovery only when a named Feature-local scope, acceptance, or implementation-boundary uncertainty remains after loading Product Slice and ADR evidence.
- [ ] Do not load brainstorming merely because Feature Spec is active. A clear Feature proceeds directly; product or accepted-ADR meaning changes return to the owning Human Review.
- [ ] Create or update feature workspace.
- [ ] Set `Feature Type: normal | maintenance-fix | follow-up`.
- [ ] If the source requirement uses `Delivery Phases`, record the specific phase or single-phase slice in `Source Requirements`.
- [ ] If the feature scope is broader than one accepted phase or one slice inside a single phase, stop and recommend phase/scope split.
- [ ] For maintenance-fix, record why it is not flow-back, why it is not a new product feature, regression/safety risk, and long-term project memory impact.
- [ ] Write problem, goal, scope, stories, acceptance criteria.
- [ ] Record added, modified, and removed behavior.
- [ ] Record `Applicable Decisions`, assigned Design Slice IDs in `Implements Decisions`, and feature-local `Design Decisions` without restating the full project decision.
- [ ] Record out of scope and open questions.
- [ ] Route the completed draft to Requirement Checklist; do not accept the spec or enable Feature Auto-Loop before that recorded gate passes.

## Requirement Checklist

- [ ] Confirm the Feature Context Snapshot is complete, declared local authority references resolve inside project boundaries, and every Checker outcome has the applicable Agent assessment/route.
- [ ] Confirm the Feature Spec references an accepted requirement set and its exact Delivery Phase or phase slice only when Requirement Product Definition applies.
- [ ] Confirm Design Readiness is `design-not-needed` or `completed`.
- [ ] Confirm no major ambiguity remains.
- [ ] Confirm stories are independently testable.
- [ ] Confirm acceptance criteria are measurable.
- [ ] Confirm added, modified, and removed behavior is explicit.
- [ ] Confirm edge cases and out-of-scope boundaries are recorded.
- [ ] Record the result in `tests.md` or `notes.md` before Work Breakdown.
- [ ] If the checklist changes requirement intent or Feature Spec scope, stop for human confirmation and rerun Design Readiness when shared design changed.
- [ ] Present Gate 1 Feature Definition Review and ask the human to accept definition/package preparation, revise, or pause.
- [ ] Gate 1 acceptance authorizes writing and self-reviewing the complete implementation-package artifacts, not Feature Auto-Loop or target implementation.

## Targeted Feature Scan

- [ ] Use only after Project Entry Scan or stale-memory recovery.
- [ ] Identify feature keywords and likely boundaries.
- [ ] Read related routes/controllers/pages/actions.
- [ ] Read related domain/core modules.
- [ ] Read related schema/model/migration files.
- [ ] Read related tests and E2E specs.
- [ ] Read related directory guidance.
- [ ] Record feature-specific findings in feature docs.
- [ ] Propose `project.md` updates only for lasting project facts.
- [ ] Ask human confirmation before writing lasting project memory.

## Work Breakdown

- [ ] Confirm the spec is accepted and a passed Requirement Checklist record exists.
- [ ] Load `spec.md` and require a current Feature Context Snapshot before creating or revising Tasks.
- [ ] Map each Task to Product Slice responsibility/acceptance, an accepted ADR Design Slice, or an explicit technical prerequisite for a named later vertical Product Slice.
- [ ] Run Stage Helper Capability Scan before fallback Work Breakdown.
- [ ] Default to vertical slices / tracer bullets.
- [ ] Each normal task forms a narrow verifiable loop through necessary layers.
- [ ] Use horizontal foundation tasks only when a product slice is not yet possible.
- [ ] For each horizontal task, explain why and which future vertical slices prove it.
- [ ] Prefer small, verifiable tasks.
- [ ] Mark each task `Agent-ready` or `Human-gated`.
- [ ] Use only linear, parallel, and barrier structure.
- [ ] Record dependencies and verification hints.
- [ ] If a task creates a long-lived boundary directory, mark whether directory-level `AGENTS.md` should be proposed.
- [ ] Load `complex-artifacts.md` when stories > 3 or the work appears cross-boundary / hard to scan.
- [ ] If stories > 3, pause for a Complex Artifact assessment.
- [ ] Do not recommend Complex Artifact Mode from story count, task count, test count, or ordinary file count alone.
- [ ] Recommend Complex Artifact Mode only when the feature spans multiple collaborating modules, services, workflows, ownership lanes, or release/operation concerns.
- [ ] Treat ordinary cross-module work as a soft signal unless the feature is no longer locally understandable or executable inside one cohesive area.
- [ ] Create only the `tasks/`, `tests/`, or `plans/` detail directories that are actually needed; do not create the full complex layout by default.
- [ ] Detect likely durable producer-consumer boundaries: API, service, event, async workflow, public data, UI state/behavior, SDK/library, or runtime.
- [ ] Recommend Delivery Contract If Needed before downstream implementation relies on assumptions.
- [ ] Do not use roadmap graph in v1.
- [ ] During Implementation Package Preparation, self-review task granularity/order and continue without a separate approval prompt.

## Delivery Contract If Needed

- [ ] Load `delivery-contracts.md`.
- [ ] Confirm that work crosses a durable producer-consumer boundary.
- [ ] Confirm this is not a simple internal change with no downstream consumer.
- [ ] Identify producer and named consumers.
- [ ] During package preparation, draft exact candidate content response-locally or in Gate 2 material; do not create/update contract files before a separately named exact decision.
- [ ] Create or update `contracts.md`.
- [ ] Create `contracts/<ID>-<slug>.md` detail when schema, examples, errors, history, or multiple consumers need more space.
- [ ] Record interface shape, inputs, outputs, errors, side effects, permissions, compatibility, producer verification, and consumer notes.
- [ ] Keep one reliable-session Subagent assignments response-local; use `handoffs/` only for cross-session recovery, complex handoff, or explicit audit value, never as Delivery Contracts.
- [ ] Gate 2 may separately authorize exact contract creation and acceptance only when path, full content, consumers, compatibility, verification, and consequences are visible.
- [ ] Outside that exact Gate 2 decision, ask before writing contract files or changing status to `accepted`.
- [ ] Ask human confirmation and list affected consumers before a breaking contract change.

## Test Design

- [ ] Load and require a current Feature Context Snapshot before designing Tests.
- [ ] Cover every applicable acceptance criterion, actor/permission boundary, state transition/terminal, Product Rule/invariant, exception/recovery path, and accepted ADR verification obligation.
- [ ] Run Stage Helper Capability Scan before fallback Test Design.
- [ ] Separate requirement checklist from real test execution.
- [ ] Define functional test cases.
- [ ] Define module/core tests.
- [ ] Define API tests when applicable.
- [ ] Define Web E2E/browser cases when applicable.
- [ ] If Web E2E/browser behavior exists, load `e2e-discovery.md` before defining executable E2E cases.
- [ ] Treat API/integration verification as applicable when HTTP/API behavior, service behavior, events, background jobs, auth, persistence, or integration boundaries change.
- [ ] Treat E2E/browser/manual verification as applicable when user-visible Web behavior changes.
- [ ] If substituting for applicable API/E2E verification, record missing capability, risk, substitute proof, and human approval.
- [ ] Discover real E2E sources: scripts, configs, docs, seed/fixture files, env docs, CI, existing E2E directories.
- [ ] Record stable project-level E2E capability in `project.md` with evidence and confidence.
- [ ] Record feature-specific E2E cases in `tests.md` or linked `tests/e2e/*` details.
- [ ] Classify each E2E path as `existing-framework`, `browser`, `chrome`, `computer-use`, `manual`, or `blocked`.
- [ ] Stop or mark Human-gated when URL, app start, auth/session, seed data, external service, or browser tool cannot be safely determined.
- [ ] Define regression tests for bugs or changed behavior.
- [ ] Record test commands and manual verification needs.
- [ ] During Implementation Package Preparation, self-review Test Design coverage and continue without a separate approval prompt.

## E2E Discovery if Web

- [ ] Run Stage Helper Capability Scan before fallback E2E Discovery if Web.
- [ ] Load `e2e-discovery.md`.
- [ ] Discover real scripts, configs, docs, seed/fixture files, env docs, CI, existing E2E directories, browser URLs, auth/session requirements, and safe execution constraints.
- [ ] Classify the E2E path as `existing-framework`, `browser`, `chrome`, `computer-use`, `manual`, or `blocked`.
- [ ] Record durable E2E capability in `project.md` and feature-specific cases in `tests.md` or `tests/e2e/*`.
- [ ] Run Branch Strategy Check; preserve clear existing rules or recommend the optional profile only when trigger evidence exists.

## Technical Design / Code Context

- [ ] Load the current Feature Context Snapshot and applicable accepted ADRs before interpreting code choices.
- [ ] Keep accepted product meaning, accepted ADR landing, and current code facts explicitly separate.
- [ ] Run Stage Helper Capability Scan before fallback Technical Design / Code Context.
- [ ] Load `implementation-planning.md`.
- [ ] Inspect exact files likely to change.
- [ ] Inspect nearby tests and fixtures.
- [ ] Identify existing functions, classes, endpoints, components, schemas, hooks, or commands.
- [ ] Identify call chain, data flow, authorization, validation, errors, side effects, and existing callers.
- [ ] Record existing signatures, parameters, return shapes, and local patterns.
- [ ] Define new/changed interfaces before implementation.
- [ ] Read relevant accepted or verified Delivery Contracts before changing producer or consumer code.
- [ ] If a durable interface is new or changed, route to Delivery Contract If Needed.
- [ ] Stop or mark `Human-gated` if signatures, parameters, return shapes, or file paths cannot be discovered or safely defined.
- [ ] Update task detail or plan with the discovered context.
- [ ] When adopted branch policy applies, resolve Current Branch Context from Target Release Context and Git evidence; stop on missing version/customer/source/target facts.

## Plan Gate / Plan If Needed

Before Execute Task / Story:

- [ ] Confirm this is a Feature task/story; Direct Edit creates neither a Plan nor No-Plan Decision and never enters this checklist.
- [ ] Do not execute immediately after task creation.
- [ ] Decide whether this task/story requires construction-grade `plan.md`.
- [ ] Scale Plan breadth by the recorded Feature Verification Profile tier (`focused | full | high-assurance`); the construction-grade core is mandatory at every tier.
- [ ] A `high-assurance` Feature allows No-Plan only for documentation-only tasks.

Create `plan.md` when:

- [ ] task/story touches multiple files or modules
- [ ] task/story changes behavior, tests, interfaces, data, API, async, security, deployment, or cross-module behavior
- [ ] TDD steps need explicit design
- [ ] subagent execution is planned
- [ ] human asks to review a plan first
- [ ] function signatures, parameters, data contracts, or call chains need to be fixed before coding

No-Plan Decision is allowed only when:

- [ ] task is trivial, low-risk, single-file or documentation-only
- [ ] acceptance is clear
- [ ] exact file(s) and exact verification command are known
- [ ] no plan trigger above applies
- [ ] top-level `notes.md` records `No-Plan Decision: <task ID>` and the selected task row/detail records `No-Plan Decision: accepted`
- [ ] Human-selected Strict Mode asks before execution; normal package preparation defers execution authorization to Gate 2; active Feature Auto-Loop records why the Agent-ready task can proceed.

Checklist:

- [ ] Require Feature Context Snapshot `Freshness: current` before Plan acceptance or No-Plan Decision execution.
- [ ] Name the mapped Product Slice and Task, preserve product/ADR invariants, separate code facts, and verify mapped acceptance.
- [ ] Load `implementation-planning.md`.
- [ ] Resolve and load `superpowers:writing-plans` or `writing-plans` before planning actions; record Stage Helper Resolution, or record `unavailable` / `load-failed` before fallback.
- [ ] If Superpowers `writing-plans` or another plan-writing helper is available, use it through `external-skill-adapters.md` while writing to agent-loop `plan.md` / `plans/*`.
- [ ] Plan scope is `task` or `story`.
- [ ] Technical context and real source structure are recorded.
- [ ] Files and commands are exact.
- [ ] Existing APIs and local patterns are recorded.
- [ ] New or changed interfaces include signatures, parameters, return values, errors, and side effects.
- [ ] Data/API contracts are defined when applicable.
- [ ] RED/GREEN verification is defined with actual test code when possible.
- [ ] Expected RED/GREEN command output is recorded.
- [ ] Steps are bite-sized and executable.
- [ ] Placeholder scan is clean: no TBD/TODO/fill-in/add proper/write tests/similar language.
- [ ] Type/signature consistency is checked.
- [ ] Risks or rollback notes are recorded.
- [ ] When an adopted Branch Strategy or versioned/customer delivery applies, `Branch Context Evidence` cites the complete Current Branch Context in `notes.md` and repeats only strategy status/profile, Target Release Context, Target Branch, sealed/customer-isolation results, and `Git actions authorized by this plan: none`.
- [ ] When that branch context applies, the plan does not target a sealed release, cross customer isolation, or assume an unauthorized Git action.
- [ ] For a confirmed simple `not-needed` path, record branch-specific Plan and Submit checks as `not-applicable`; do not require Target Release Context or Target Branch and do not block ordinary non-versioned work.
- [ ] During Implementation Package Preparation, self-review the Plan and continue to Analyze Consistency without a separate Plan approval prompt.
- [ ] Gate 2 accepts the Plan only as part of the complete traced package; execution still depends on the Gate 2 choice.
- [ ] For a multi-task package, record the initial Agent-ready task decomposition, durable `Gate 2 Accepted Stories`, and initial Active Plan Scope; later Plan rotation or Task replacement is allowed inside the accepted Story/Product Slice/Acceptance boundary with fresh Plan/consistency checks and an exact current assessment when artifact meaning changes.
- [ ] Require a task Plan ID to be an existing Agent-ready task mapped to `Gate 2 Accepted Stories`; require a story Plan to list non-empty `Included Tasks` and verify every included Task exists, remains Agent-ready, and maps to that accepted Story in `tasks.md`.
- [ ] After package-only acceptance, offer Task Auto-Run only when the human later wants one bounded task/story executed.
- [ ] Do not offer Task Auto-Run without an accepted plan.
- [ ] If the human seems slowed by confirmations, explain Task Auto-Run as a safe task/story-level option.
- [ ] Before Task Auto-Run, list assumptions, risk points, verification commands, and stop conditions.

## Analyze Consistency

- [ ] Run before Gate 2 and again before Execute Task / Story when execution does not start immediately; in Strict Mode run after Plan approval, and always run before subagent dispatch.
- [ ] Rerun Feature Context facts; assess/repair `CHANGED`, stop on physical `BLOCKED`, and require `CURRENT` before downstream reliance.
- [ ] Trace Product Slice through Tasks, Tests, and Plan, including roles, states, rules, exceptions, recovery, acceptance, and ADR obligations.
- [ ] Compare accepted `spec.md` and, when present, the legacy Feature `product.md` against `tasks.md`, `tests.md`, and the active `plan.md`; resolve the current Requirement `product.md` through Product Requirement Source.
- [ ] Confirm each planned implementation step maps to an accepted task/story and acceptance criterion.
- [ ] Confirm each changed behavior has a test or explicit substitute verification path.
- [ ] Trace every accepted Decision & Design slice assigned to this feature through `spec.md`, tasks, tests, and the active plan.
- [ ] Confirm every applicable ADR remains compatible with the current effective requirement source and every assigned Design Slice originates from a covered Requirement Model trace row.
- [ ] Stop when an assigned design slice has no implementation or verification path, even if each local story is independently testable.
- [ ] Confirm no plan step changes human original requirements, product scope, acceptance criteria, public interfaces, Delivery Contracts, or project memory without a human gate.
- [ ] Confirm file paths, commands, function signatures, parameters, return shapes, data contracts, and side effects match code reality.
- [ ] Record findings in `notes.md` under `Analyze Consistency`.
- [ ] If gaps exist, stop and recommend exactly one next action: update spec, update tasks/tests, revise plan, ask clarification, or investigate first.
- [ ] When package consistency passes, persist the review baseline, set `Implementation Readiness: review-ready`, and present Gate 2 instead of executing.

## Agent-Owned Subagent Delegation

- [ ] Treat dispatch as an internal method of the current stage, not a Human Gate or execution authorization.
- [ ] Resolve the Subagent coordination helper before substantive delegated execution when available; helper loading creates no permission.
- [ ] Bind the assignment to current stage scope, existing authorization/write grant, and one disclosed task boundary.
- [ ] State inputs, outputs, allowed writes, forbidden actions, verification, expiry, and stop conditions.
- [ ] Use no allowed writes for read-only analysis or review.
- [ ] Confirm an implementation assignment is already covered by Gate 2, Task Auto-Run, Review Repair, or another current write grant.
- [ ] Preserve Product/Requirement/ADR/Contract/Bug and branch/worktree/Git/release/external/destructive/credential/paid Human Gates.
- [ ] Permit concurrent implementation only for mechanically non-overlapping write sets; a known same writable path must be serialized or use an already-authorized isolated worktree with a distinct physical write boundary.
- [ ] Use `templates/subagent-brief.md` only when a durable handoff is useful; a response-local brief is otherwise sufficient.
- [ ] Inspect returned evidence and actual diff; reconcile unexpected overlap and contradictions before integration. Reconciliation is not permission for known same-file concurrency.
- [ ] Main Agent owns verification, status, memory, routing, and Human-facing claims.
- [ ] Stop integration when inputs are stale, writes overlap unexpectedly, or the assignment exceeds existing authority.

## Execute Task / Story

- [ ] For checkpointed Feature Auto-Loop, follow `autonomous-delivery.md`. Compare all accepted outcomes with live tasks, current proof and dependencies. Check the live grant, remaining budget and pending ticket before dispatch. Reconcile uncertain effects before resuming.

- [ ] Reject execution when Feature Context is physically `BLOCKED` or when `CHANGED` lacks completed Agent assessment/derived repair and a rerun to `CURRENT`.
- [ ] Confirm execution scope: task by default, story only by explicit choice.
- [ ] Confirm Plan Gate passed: accepted `plan.md` / `plans/*`, or recorded No-Plan Decision for a trivial task.
- [ ] If Task Auto-Run is enabled, confirm an accepted plan exists; No-Plan Decision is insufficient.
- [ ] If Feature Auto-Loop is enabled, execute only Agent-ready tasks.
- [ ] If Task Auto-Run is enabled, execute only the selected task/story and never start another implementation Task. After Task Done Gate, automatically dispatch Final Review when it is the last in-scope Task and every prerequisite is current. Use Feature-wide Verify as the single next action only when Feature-wide Required Verification alone is missing/stale; route every other missing prerequisite to its owning Task, authority recovery/Human Gate, workspace owner, rollback owner, stage, or Human Gate. Do not ask permission for Final Review dispatch.
- [ ] Stop at Human-gated tasks or any stop condition.
- [ ] Resolve and load `superpowers:test-driven-development` or `test-driven-development` before every Execute Task / Story invocation; record Stage Helper Resolution, or record `unavailable` / `load-failed` before fallback.
- [ ] Use TDD for initial Feature behavior execution, explicit Bug behavior execution, Human-requested TDD, or an accepted Plan that requires RED/GREEN; for non-behavior work record TDD as `not-applicable` with a reason after helper resolution.
- [ ] Keep Review Repair in Task Completion Review or Final Review finding assessment; do not re-enter Execute Task / Story merely to manufacture RED for an implementation that already exists.
- [ ] If Superpowers `test-driven-development` or another TDD helper is available, use it through `external-skill-adapters.md` while keeping evidence and task status under agent-loop.
- [ ] Verify RED before implementation.
- [ ] Write minimal GREEN implementation.
- [ ] Verify GREEN with fresh command output.
- [ ] Refactor only while green.
- [ ] Record TDD cycle and evidence in `notes.md`.
- [ ] Move task to `review` after implementation and fresh verification.
- [ ] Keep task `in-progress` or `blocked` if applicable verification is missing and no human-approved substitute verification exists.
- [ ] Do not mark task `done` until Task Done Gate passes.

## Diagnose Failure

- [ ] Resolve and load `superpowers:systematic-debugging` or `systematic-debugging` before proposing a fix; record Stage Helper Resolution, or record `unavailable` / `load-failed` before fallback.
- [ ] If Superpowers `systematic-debugging` or another debugging helper is available, use it through `external-skill-adapters.md` while recording root cause and fix evidence in agent-loop `notes.md`.
- [ ] Reproduce consistently or gather more evidence.
- [ ] Read error output fully.
- [ ] Check recent changes.
- [ ] Form a specific hypothesis.
- [ ] Test one variable at a time.
- [ ] Write a failing regression test when possible.
- [ ] Keep any failed Required Verification or Existing Test Obligation as diagnosis evidence; never downgrade it into a Regression Test Advisory.
- [ ] Fix root cause, not symptom.
- [ ] Record diagnosis in `notes.md`.
- [ ] For a canonical Agent Loop checker failure, rerun the exact command unchanged and preserve command, target, exit status, output, checker path/version/commit, and SHA-256.
- [ ] Classify `artifact-invalid | environment-invalid | checker-defect-candidate | unresolved` before proposing an artifact, environment, or checker write.
- [ ] Prove a checker candidate with one published-authority-backed positive fixture and negative controls; do not invent checker meaning.
- [ ] Present a Temporary Checker Repair Review with exact patch, isolation target, permitted command/Gate, expiry, rollback, and residual before the first checker/support write.
- [ ] Use an isolated temporary copy by default; installed/global in-place mutation requires a second exact Human authorization with preimage/backup/restore evidence.
- [ ] Verify unmodified-copy RED, minimal-patch GREEN, negative-control rejection, and the exact target run.
- [ ] Prepare any upstream Issue Draft read-only and sanitized; create it only after a separate Issue Reporting Human Gate that shows exact repository/title/body/redactions/labels/method/external effect.
- [ ] If authenticated GitHub capability is absent, return the exact draft and blocker; do not install tools, expose credentials, or silently skip reporting.
- [ ] Never add a general bypass, silently rewrite the installed Skill, or alter a valid artifact to satisfy a known-wrong checker.

## Verify

- [ ] Recheck Feature Context facts before relying on Snapshot acceptance references; stop completion claims on unresolved `CHANGED` or physical `BLOCKED`, and rerun repaired evidence to `CURRENT`.
- [ ] Resolve and load `superpowers:verification-before-completion` or `verification-before-completion` before any completion claim; record Stage Helper Resolution, or record `unavailable` / `load-failed` before fallback.
- [ ] If Superpowers `verification-before-completion` or another verification helper is available, use it through `external-skill-adapters.md` while recording evidence in agent-loop `notes.md`.
- [ ] Identify what command or action proves the claim.
- [ ] Start with focused checks, inspect effects, run necessary safe local full suites and use Full Test Run Confirmation only for uncovered effects. A Profile label alone grants nothing.
- [ ] Run it fresh.
- [ ] Read full output and exit status.
- [ ] Record evidence in `notes.md`.
- [ ] After a Repair-First write, run fresh targeted verification and affected existing checks; pre-write proof is stale for the repaired behavior.
- [ ] Do not downgrade an Existing Test Obligation into a Regression Test Advisory.
- [ ] When Bugs are related, execute the Bug Verification Matrix against original reproduction/substitute and regression/safety paths; update the Bug README and Index row.
- [ ] Feature evidence may move `in-progress -> verifying`; do not set `closed` without the Bug Close Gate.
- [ ] Failed Bug-specific verification returns to `in-progress` or `triaging` with append-only evidence.
- [ ] When temporary checker recovery is used, record `Canonical validation: failed`, `Temporary checker recovery: passed | failed`, and `Human substitute decision: accepted-for-this-gate | declined`.
- [ ] Accept temporary substitute evidence only for the named Gate after explicit Human decision; expire it on Gate, target, command, checker/support/input/authority digest, or negative-control change.
- [ ] Keep residual canonical failure visible at every later action-specific Gate that relies on the result.
- [ ] Require formal Agent Loop source repair and canonical focused/full validation before claiming the checker or Agent Loop itself fixed.
- [ ] Reassess effects after a change and revalidate affected evidence on the latest inputs within the goal. Respect read-only, test-only, declined or one-run limits.
- [ ] Do not claim completion without evidence.

### Full Test Run Confirmation (internal method)

- [ ] Use this response-local decision only outside the authorized local boundary. Continue covered work. It never replaces another Gate.
- [ ] Explain why focused evidence is insufficient or why the full run is recommended.
- [ ] Present the exact command/bounded command set, repository/target, branch/full HEAD, relevant input/environment, expected duration/resource/external effects, supported Gate/claim, and expiry.
- [ ] Record the Agent recommendation and wait unless the current Human instruction or Gate 2 already visibly accepts the same exact run.
- [ ] Bind one external run to its facts. Changes or another execution require fresh authority unless the decision explicitly covers the changes or gives a matching bounded retry count and condition.
- [ ] Create no persistent authorization artifact, cache, stage, status, Mode, lifecycle, or generic force/skip parameter.
- [ ] On decline, preserve focused evidence truthfully; block only the claim/action whose required evidence is missing.

## Task Done Gate

- [ ] For checkpointed delivery, the current notes heading binds this task to the fresh verification evidence. Recheck affected earlier tasks after changes. Every in-scope outcome needs current proof before Feature-wide verification, independent Final Review, memory and human handoff.

- [ ] Implementation scope complete.
- [ ] Perform Task Completion Review against accepted authority and the accepted Task/Story and Feature implementation boundary.
- [ ] Review implementation against accepted Decision & Design records and the design slices assigned to this feature.
- [ ] Inspect the exact diff and attribute unrelated dirty work without absorbing it.
- [ ] Required Verification and every Existing Test Obligation or substitute verification ran fresh.
- [ ] Do not downgrade an Existing Test Obligation into a Regression Test Advisory.
- [ ] If current proof is insufficient without a new test, keep the task/change non-terminal and ask at the existing Human Review.
- [ ] Evidence recorded in `notes.md`.
- [ ] Task Completion Review uses current evidence and does not require a review helper by default.
- [ ] Risk and rollback remain inside the accepted boundary.
- [ ] Standards Review recorded when triggered.
- [ ] Drift decision recorded, including `no drift` when applicable.
- [ ] `tasks.md` or task detail names the evidence location.
- [ ] The Task Completion Review evidence pointer is current for the final Task/diff/verification inputs.
- [ ] Only now mark task `done`; otherwise keep `review`, `in-progress`, or `blocked`.

### Final Review after all Tasks

- [ ] Enter only when all in-scope Tasks are `done` or Human-approved `skipped`.
- [ ] Require every `done` Task to name a current Task Completion Review evidence pointer; any missing/stale pointer returns to the owning Task.
- [ ] Require current Feature-wide Required Verification, authority, final diff boundary, dirty-work attribution, and current rollback evidence.
- [ ] Block on any incomplete Task, stale verification, unresolved authority, ambiguous dirty work, or missing/stale rollback evidence.
- [ ] Dispatch exactly one read-only Final Review Subagent and provide authority, scope, artifacts, diff, verification, rollback evidence, residuals, questions, and prohibited actions.
- [ ] Persist coordination-helper resolution before dispatch; require the read-only reviewer to form and return a response-local Reviewer Helper Resolution before substantive review, then persist it before findings are used.
- [ ] Review the complete Feature against current Product/Requirement authority, accepted Decision & Design records, assigned design slices, and applicable Delivery Contracts.
- [ ] Perform Standards Review for large projects, broad diffs, directory or durable boundary changes, security/data changes, architecture changes, or human request as a Final Review depth requirement, not another stage or Gate.
- [ ] Require the reviewer to report findings only and never edit, change status, accept a Gate, or perform Git/external actions.
- [ ] Owning Agent validates each finding and records every finding disposition.
- [ ] Apply the fail-closed disposition matrix: blocking defect/verification gap cannot be accepted as residual; semantic/boundary conflict is routed to its owner; only non-blocking improvement may be accepted/deferred with owner, rationale, evidence, and any required Human decision; unsupported findings are rejected with evidence.
- [ ] Classify the finding as `within-approved-boundary` before a Review Repair write. For an implementation behavior correction inside existing authorization, repair the implementation first and require no new per-finding Human confirmation, then run fresh targeted verification and affected existing checks.
- [ ] Stop at the owning Gate for product meaning, Feature definition, accepted implementation boundary, public interface, ADR, Contract, security, data, permission, dependency, migration, architecture, authorization, rollback, or reliable verification change.
- [ ] Preserve every Existing Test Obligation and record an Additional Regression Test Advisory when future protection is useful.
- [ ] Record a post-repair assessment; ordinary bounded repair does not automatically dispatch another reviewer.
- [ ] Ordinary bounded repair does not reopen a completed Task or repeat formal Task Completion Review, but refreshes the affected Task Completion Review evidence pointer/currentness after fresh proof; otherwise return it to `review`.
- [ ] Dispatch a fresh Final Review Subagent when boundary, cross-task integration, consumers, risk, rollback, or verification coverage materially changes.
- [ ] A missing/load-failed coordination helper uses helper fallback but still dispatches when the runtime dispatcher exists; use `Final Reviewer: controller-fallback` only when the active runtime genuinely has no Subagent dispatch mechanism. A failed runtime dispatch enters Diagnose Failure under the unchanged brief; permit at most one diagnostic retry for the failed dispatcher and one attempt per other distinct exposed dispatcher. If every bounded attempt fails while mechanisms remain advertised, record Final Review blocked with runtime-dispatcher owner/recovery evidence, forbid controller-fallback, and do not loop.
- [ ] Continue to Drift Check only with a current review and complete finding dispositions.

## Drift Check

- [ ] Recheck Feature Context source freshness before the drift decision and report code/product disagreement as drift.
- [ ] Compare implementation against `spec.md`.
- [ ] During Drift Check, compare assigned Design Slice IDs with implementation and verification evidence.
- [ ] Compare each applicable ADR Effective Requirement Snapshot and Requirement Model Technical Landing Trace with the current effective source; route `review-required` to Decision & Design before close.
- [ ] Route any divergence from an accepted Decision & Design record back to Decision & Design before close; do not accept local-story success as a substitute.
- [ ] If accepted decision meaning or technical conclusions no longer hold, propose a superseding ADR after Human Review; never rewrite accepted meaning in place.
- [ ] Compare completed work against `tasks.md` and `tests.md`.
- [ ] Compare producer-consumer interfaces against `contracts.md` and linked `contracts/*` details when present.
- [ ] List affected consumers and ask human confirmation before accepting a breaking contract change.
- [ ] If behavior changed, update feature docs.
- [ ] If long-term project facts changed, load `project-memory-mode.md` and route updates to `project.md` or enterprise `project/*.md`.
- [ ] Do not rewrite original human requirements.
- [ ] If the feature references a Delivery Phase, propose phase status / Feature Mapping updates for human confirmation.
- [ ] Compare related Bug Expected Behavior, Resolution Path, Fix Feature, Status/Resolution, and close evidence; route semantic conflicts to Requirements Discussion / Reconciliation / Decision & Design.
- [ ] Record drift decisions in `notes.md`.
- [ ] Do not route directly to Close from Drift Check.
- [ ] Next stage is Project Memory Update / Requirement Reconciliation when long-term project facts, requirement lifecycle, Delivery Phase status, or Feature Mapping changed; otherwise Feature Completion Check.
- [ ] Present drift decisions with Human Review Summary table.
- [ ] When an adopted Branch Strategy or versioned/customer delivery applies, compare accepted Branch Strategy and Target Release Context with Current Branch Context and Git reality; stop on sealed target, isolation violation, or unapproved cleanup/action. For a confirmed simple `not-needed` path, record this branch-specific drift check as `not-applicable`.

## Project Memory Update

- [ ] Load `project-memory-mode.md`.
- [ ] Confirm current Project Memory Mode: simple | enterprise.
- [ ] If hard or soft enterprise triggers apply, recommend a mode switch before adding lots of detail to `project.md`.
- [ ] Confirm the change affects future work, not only current task history.
- [ ] Do not write future TODO, backlog, deferred requirements, or unimplemented planned capability details into `project.md`.
- [ ] Do not write Bug backlog, triage/evidence, Status/Resolution rows, or assignment-like data into project memory; use `bugs/INDEX.md` and Bug README files.
- [ ] Update Current Work and Next Suggested Action.
- [ ] In simple mode, update the matching `project.md` section.
- [ ] In enterprise mode, keep `project.md` as index/current state and update the matching `project/*.md` detail file.
- [ ] Update Capabilities if a durable capability changed.
- [ ] Update Directory Map, Boundaries, or Directory Guidance if boundaries changed.
- [ ] Update Architecture Profile if project shape, language/framework adapter, DDD intensity, or durable dependency direction changed.
- [ ] Update Test Commands or Testing if commands or test systems changed.
- [ ] Update Domain Language, Product Context, Known Constraints, or Long-Term Decisions if future agents need them.
- [ ] Resolve or add Project Entry Uncertainties when confidence changes.
- [ ] Run Requirement Reconciliation when the feature references or creates requirement sets.
- [ ] A Bug link alone does not change Requirement lifecycle; reconcile only when current evidence invalidates delivery truth and the human confirms the transition.
- [ ] Apply Delivery Phase Status Roll-up; do not mark a multi-phase requirement `implemented` from one completed feature while unimplemented phases remain.
- [ ] Do not edit `requirement.md` or other source files for lifecycle/status updates.
- [ ] Update requirement set README / optional requirements INDEX for lifecycle status, Delivery Phase status, and Feature Mapping only after human confirmation.
- [ ] Ask before changing root or directory-level `AGENTS.md`.
- [ ] Present proposed memory updates with Human Review Summary table.
- [ ] Record durable Branch Strategy / Target Release Context only after human confirmation; do not copy mutable feature branch lifecycle into long-term policy.

## Submit / Integrate

The following checklist is normal-submit only; skip it entirely for Full-Worktree Git Fast Path.

- [ ] Load `submit-and-integrate.md`.
- [ ] Run Stage Helper Capability Scan before fallback submit/integrate preparation.
- [ ] If Superpowers `finishing-a-development-branch` or another finishing/branch helper is available, use it through `external-skill-adapters.md`.
- [ ] Use external finishing skills only for completion options and branch hygiene.
- [ ] Inspect diff and untracked files.
- [ ] Separate product code from `agent-loop` artifact changes.
- [ ] Identify unrelated dirty work.
- [ ] Review feature artifacts (`product.md` when present, `spec.md`, `tasks.md`, `tests.md`, `plan.md`, `notes.md`) against the submitted code.
- [ ] Review linked requirement records for lifecycle, Delivery Phase status, Feature Mapping, and approved deferrals when the feature references requirement sets.
- [ ] Confirm project memory and root/directory guidance impact is completed, explicitly not needed, or human-approved to defer.
- [ ] Confirm fresh verification evidence exists.
- [ ] Confirm drift check result and known drift.
- [ ] Confirm required review has passed or record why submit must stop.
- [ ] When the Feature resolves Bugs, show Bug IDs, current Status, Bug-specific evidence, unresolved Bug Close Decisions, Target Release Context, and isolation.
- [ ] Do not reuse submit/commit/push approval as Bug close, or Bug close as submit authorization.
- [ ] After code integration yields a stable verified Merged Code SHA, run the Post-Merge Memory Reconciliation check by looking for an observed semantic memory conflict rather than mere file differences.
- [ ] With no conflict, use `reconciliation-not-needed`; do not scan all memory, create a report, add a Human Gate, or block the next independent action.
- [ ] With a conflict, inspect only its owner, direct references/indexes, and minimum evidence; preserve accepted product/ADR meaning and protected history.
- [ ] Let the Agent rewrite and target-verify fact-determined current meaning; ask the human only when multiple meanings remain legitimate.
- [ ] Treat an unresolved observed conflict or failed targeted restore as blocking; a speculative conflict or missing full audit is not blocking.
- [ ] Use four-snapshot accounting, exact Plan Hash, and transactional Apply/Restore only after explicit Full Memory Audit / Recovery authorization.
- [ ] Treat resolution only as permission to offer the next independent Memory Commit / Tag / Push / Release / Publish / Seal / Cleanup Human Gate; never inherit code-merge or submit authorization.
- [ ] When an adopted Branch Strategy or versioned/customer delivery applies, verify Source Branch, Branch Class, Target Release Context, Target Branch, sealed state, customer isolation, and requested action.
- [ ] Require merge evidence and a separate cleanup decision before deleting a temporary development branch; never treat a retained release aggregation branch as temporary cleanup.
- [ ] Treat each create/switch/merge/delete/push/tag/release/publish/seal action as separately Human-gated even when the strategy and plan are accepted; create/switch uses the Branch Action Gate.
- [ ] When using one Batch Human Review, keep each requested Git/release action as an independent decision row with exact scope and preconditions. Do not infer Tag, Push, Release, Publish, or Seal authorization from another row.
- [ ] Commit never implies tests. Use the smallest applicable check for “commit after tests pass” unless broader verification is required or requested; an optional full-run decline does not revoke an independent Commit grant but limits claims.
- [ ] Disclose predictable automatic full CI in the Push row; exact Push approval covers it without a duplicate local full run. A manual CI rerun needs specific authority including any bounded retries.
- [ ] If Release-required full validation is declined, keep Release and release-readiness blocked.
- [ ] Present submit/integrate decision with Human Review Summary table.
- [ ] Match each action to its explicit decision, target, input and prerequisites. Do not ask again for a covered action. Ask only for the missing or changed decision.
- [ ] Only perform the exact commit, push, PR, merge, tag, release, publish, seal, or cleanup action after its explicit Human Gate decision.
- [ ] Record submit/integrate result in `notes.md`.
- [ ] Apply the ordered exit decision: prepare-only not performed -> Pause; explicitly skipped -> Feature Completion Check if done or next task/story; performed and done -> Feature Completion Check; performed with work remaining -> next task/story; failed/blocked -> one unblock stage.

## Full-Worktree Git Fast Path

- [ ] Confirm the Human explicitly requested `commit` or `commit and push`; a readiness question stays on normal Submit.
- [ ] Inspect repository, branch, HEAD, unresolved Git operation/conflict state, and the entire staged/unstaged/untracked/deleted worktree.
- [ ] Present one lightweight Commit Confirmation with the complete worktree file/change summary, proposed commit message, verification truth, exact remote/ref, and predictable automatic full-CI effect when Push was requested.
- [ ] Do not run tests or perform code/quality Review, Feature Review, verification Review, Drift Review, or Completion Review merely for this Git action; ask no second confirmation.
- [ ] Do not exclude, restore, clean, stash, split, or discard content.
- [ ] State `not run for this Git action; no completion or release-readiness claim` unless the Human supplied an exact verification precondition.
- [ ] After confirmation, run `git add -A`, confirm the index represents the entire worktree, and commit immediately with the confirmed message.
- [ ] Plain `commit` authorizes Commit only. For `commit and push`, use the confirmed remote/ref after Commit succeeds even when the tracking branch differs or is absent. If the destination is unconfirmed, finish the authorized Commit and ask only for the Push destination.
- [ ] Do not duplicate an approved automatic Push CI run locally; a later manual CI rerun requires a matching bounded retry or fresh authority.
- [ ] Preserve the worktree/index and report facts after any conflict, ambiguity, policy stop, index mismatch, commit failure, or push failure.
- [ ] Do not use Git packaging permission as evidence for fixed, verified, done, completed, closed, or release-ready claims.

## Feature Completion Check

- [ ] Load `feature-completion-check.md`.
- [ ] Run Stage Helper Capability Scan before fallback completion analysis.
- [ ] If verification, review, finishing, or close-decision helpers are available, use them through `external-skill-adapters.md` while keeping close under agent-loop control.
- [ ] Run after likely completion, before starting a new feature with an Active Feature, or on resume with an Active Feature.
- [ ] Confirm accepted spec exists.
- [ ] Confirm all remaining in-scope tasks are `done`; skipped/deferred work must already be removed through human-approved scope reconciliation.
- [ ] Confirm every `done` Task still points to current Task Completion Review evidence; stale/missing pointers return to the owning Task.
- [ ] Confirm required tests or substitute verification are recorded.
- [ ] Confirm fresh verification evidence exists.
- [ ] Confirm all Existing Test Obligations are complete.
- [ ] Confirm every Review Repair has fresh targeted verification and evidence.
- [ ] Confirm Additional Regression Test recommendations and residual risk are visible; an unaccepted advisory alone does not block Feature close.
- [ ] Batch specific Regression Test Advisory items in the next existing review/completion summary.
- [ ] Confirm the current Final Review covers current accepted authority, implementation diff, Feature-wide Required Verification, risk/rollback boundary, and consumer surface.
- [ ] Confirm every Final Review finding has a disposition and every bounded Review Repair has fresh targeted proof; require a fresh reviewer after any material input change.
- [ ] Do not accept a blocking defect or unresolved verification gap as residual; require type-valid dispositions with owner/evidence and any applicable Human decision.
- [ ] Feature close is blocked until all assigned design slices have implementation and verification evidence, or a human-approved decision reassigns, defers, removes, or supersedes the slice.
- [ ] Confirm feature-level Spec Review covers `product.md` when present, `spec.md`, `tasks.md`, `tests.md`, acceptance criteria, and out-of-scope boundaries.
- [ ] Confirm feature-level Standards Review completed when large project, broad diff, directory or durable boundary change, security/data change, architecture change, or human request applies.
- [ ] Confirm Drift Check completed.
- [ ] Confirm Delivery Contracts are implemented and verified when downstream consumers rely on them.
- [ ] Confirm accepted Delivery Contracts match producer code/tests and have no unapproved breaking changes.
- [ ] Confirm long-term facts are reflected in `project.md`.
- [ ] Confirm submit/integration status is recorded if requested.
- [ ] Confirm every related Bug expected to be fixed is `verifying` with fresh evidence; passing Feature tests do not auto-close it.
- [ ] Present `Bug Close Decision: confirm | revise | keep-verifying` separately from `Feature Close Decision: confirm | continue | pause | revise-scope`.
- [ ] Record the check in `notes.md`.
- [ ] If blockers prevent completion, record Result: blocked and recommend exactly one unblock stage.
- [ ] Recommend Close, Continue, Pause before new feature, or Scope Update.
- [ ] Present completion status with Human Review Summary table.
- [ ] Ask explicit human confirmation before close.

## Pause / Close

- [ ] Run Stage Helper Capability Scan before fallback pause/close preparation.
- [ ] If verification, finishing, or handoff helpers are available, use them through `external-skill-adapters.md` only for evidence discipline, close options, or handoff structure.

Pause:

- [ ] Record current state.
- [ ] Record next suggested action.
- [ ] Record blockers and files touched.
- [ ] Move the feature from `Active Feature` to `Paused Features`, record its resume point, and set `Active Feature: none`.
- [ ] Set feature lifecycle status to `paused`.
- [ ] Clear feature-scoped Feature Auto-Loop or Task Auto-Run authorization through current project `Gate Mode` and the pause transition; preserve the durable Gate 2 baseline and any separate Later Start evidence.

Close:

- [ ] Feature Context is freshly `CURRENT`; unresolved `CHANGED` or physical `BLOCKED` stops Close.
- [ ] Fresh verification evidence exists.
- [ ] Every Existing Test Obligation is complete; missing required current proof is not an advisory.
- [ ] Additional Regression Test advice and residual risk are visible when present, without making an unaccepted advisory a new Close gate.
- [ ] Drift check completed.
- [ ] Current Final Review and all finding dispositions are complete; Pause / Close does not perform another review.
- [ ] Submit/integration status recorded if requested.
- [ ] `project.md` updated for long-term changes.
- [ ] Requirement Reconciliation completed when the feature references or creates requirement sets.
- [ ] `notes.md` has close record.
- [ ] Human explicitly confirms close.
- [ ] Treat Final Review as evidence only; preserve the Human Close Gate as the sole close authorization.
- [ ] After confirmation, set feature lifecycle status to `closed`, remove it from Active/Paused pointers, set `Active Feature: none`, and clear feature-scoped auto-mode authorization.
