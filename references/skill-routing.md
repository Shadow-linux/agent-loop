# Agent Loop Skill Routing

Use this file when a stage can be improved by another skill or plugin. The `agent-loop` controller stays responsible for state, gates, artifacts, and drift. Other skills are helpers.

Before every mandatory helper-backed stage, run Stage Helper Capability Scan and load `external-skill-adapters.md`. Before falling back in any helper-friendly stage, run the same scan.

## Routing Principle

```text
agent-loop decides the stage
preferred skill improves the stage
fallback guide completes the stage if no preferred skill exists
agent-loop records the result
```

Do not force the human to learn external command systems. Translate every external method into the local `agent-loop` artifacts.

External skill default paths are advisory only. If a preferred skill says to write under its own docs directory, write to the owning `agent-loop` artifact instead.

## Mandatory Helper Resolution Protocol

The mandatory helper-backed methods are Brainstorm / Clarify, Project Skill Creation / Update, Plan Gate / Plan, Execute Task / Story, Diagnose Failure, Verify, and the Feature-wide Final Review Subagent. Agent-owned substantive delegation resolves the Subagent coordination helper before dispatch. Task Completion Review is built into Task Done Gate and does not resolve a review helper by default.

Lightweight Change Lane does not enter mandatory Plan Gate / Plan or Execute Task / Story helper resolution.

Direct Edit does not invoke Plan or TDD helpers. It creates no Plan, No-Plan Decision, new test, helper-resolution record, or helper-native artifact; the controller performs the bounded edit and minimum matched check response-locally. If a Direct Edit hard trigger promotes the work, resolve the helpers required by the newly owning stage before that stage acts.

Review Repair Fast Path and Lightweight Change Lane do not invoke the TDD helper by default. The Final Review Subagent loads requesting-code-review, while the controller owns Task Completion Review and selects fresh failure-matched verification. Card persistence does not enter Plan Gate or make `writing-plans` mandatory. Do not add Lightweight Change Lane, Task Completion Review, or Review Repair Fast Path to the mandatory method table. Promotion to initial Feature execution or explicit Bug repair restores normal `writing-plans` and `test-driven-development` helper resolution before Feature execution.

Proof First applies inside the loaded TDD helper as well. When a helper treats RED as authoring a new test by default, agent-loop's RED evidence definition controls: an existing failing test's failing run, a reproduction script with its failure output, or API/UI reproduction evidence is a valid RED, and a new test is never manufactured solely to produce RED. Helper defaults never override the controller's artifact, gate, or evidence rules.

For each mandatory stage:

1. Identify the required helper from the table below.
2. Check the canonical name first, then the supported alias. Continue to the supported alias when the canonical candidate is absent or `load-failed`; one broken registration must not hide a usable helper.
3. If found, load the complete helper `SKILL.md` before any stage action. Do not rely on remembered content or description metadata.
4. Initial resolution must be recorded before the first stage action. Record candidate results, resolved helper, status, and load evidence in the current feature `notes.md` using `templates/notes.md`; append method, fallback, and artifact evidence before exit. For a read-only Final Reviewer, use the nested resolution rule below instead of requiring the reviewer to write `notes.md`.
5. Use the helper method while preserving agent-loop artifacts, gates, status, and lifecycle control.
6. Before stage exit, assert that the resolution record exists.

Fallback is allowed only when resolution status is `unavailable` or `load-failed`. Silently skipping resolution or using fallback after a successful load is a protocol violation.

If no confirmed feature workspace exists, do not create one merely to record helper resolution. Surface a response-local pending record before the first stage action, then backfill it into `notes.md` during the next human-approved artifact write. Label it pending until persisted; do not claim artifact-backed completion.

Final Review uses two ordered resolution owners. Before dispatch, the owning Agent persists the Subagent coordination resolution. As the first internal reviewer action, before any substantive review, the read-only reviewer resolves requesting-code-review and forms a response-local Reviewer Helper Resolution containing candidates, result, status, load/fallback evidence, and method source. The reviewer returns that exact record without writing files. Before validating findings or exiting Final Review, the owning Agent persists the returned Reviewer Helper Resolution in `notes.md`. Missing or contradictory reviewer resolution blocks use of the findings. This narrow nested rule does not defer persistence for any writable mandatory stage.

Resolution status follows this truth table:

- `loaded` requires a non-`none` resolved helper and complete load evidence before the first action; fallback must be `no`. Method-used evidence is required before stage exit, not before the first stage action.
- `unavailable` requires every candidate to be absent and the resolved helper to be `none`.
- `load-failed` requires every discoverable candidate to have a recorded load error, all candidates to have been attempted, and the resolved helper to be `none`.
- Any contradictory record blocks stage action or stage completion until corrected.

| Stage | Canonical name | Supported alias |
|---|---|---|
| Brainstorm / Clarify | `superpowers:brainstorming` | `brainstorming` |
| Project Skill Creation / Update | `superpowers:writing-skills` | `writing-skills` |
| Plan Gate / Plan If Needed | `superpowers:writing-plans` | `writing-plans` |
| Execute Task / Story | `superpowers:test-driven-development` | `test-driven-development` |
| Diagnose Failure | `superpowers:systematic-debugging` | `systematic-debugging` |
| Verify | `superpowers:verification-before-completion` | `verification-before-completion` |
| Final Review Subagent — reviewer method | `superpowers:requesting-code-review` | `requesting-code-review` |
| Agent-Owned Subagent Delegation — coordination | `superpowers:subagent-driven-development` | `subagent-driven-development` |

An equivalent helper under another runtime namespace may be used only when its capability is verified. Record its actual resolved name and the evidence used to classify it as equivalent.

Project Skill Creation / Update has an additional independent candidate: `skill-creator`. Resolve `superpowers:writing-skills` / `writing-skills` first for RED/GREEN/REFACTOR discipline, then check and load `skill-creator` for scaffolding and structural validation. When both load, use both. Do not stop scanning after the first success. Before Gate 1 creates the skill directory, keep the record response-local; after creation, persist it in `<memory-root>/skills/<skill-name>/validation.md`.

## Stage Helper Capability Scan

Run this scan at Project Entry and before every helper-friendly stage listed in the Preferred Skills table below, including Pause / Close and Agent-owned substantive Subagent execution.

How to scan:

1. Inspect the current runtime's available skills, plugins, or helper capabilities.
2. Match available helpers to the current `agent-loop` stage using the Preferred Skills table below.
3. For mandatory stages, resolve canonical and alias names from the Mandatory Helper Resolution Protocol.
4. Load `external-skill-adapters.md` and the complete resolved helper before stage actions.
5. Keep all outputs in agent-loop artifacts and record Stage Helper Resolution in `notes.md`.
6. If no matching helper is present after all candidates are checked, record `unavailable`; if all discoverable candidates fail to load, record `load-failed`; only then continue with fallback guidance.

Do not ask the human whether to use a helper just because it exists. Announce or otherwise expose helper use when the loaded helper requires it, but do not turn helper selection into a new human gate. Subagent dispatch is Agent-owned; continue to stop when the delegated action itself requires an ungranted Product/ADR/Contract/Task/Git/release/external Human Gate.

## Preferred Skills

| Stage | Preferred Skill Type | Fallback |
|---|---|---|
| Requirements Discussion | brainstorming / product discovery, PRD/product helpers, grill-with-docs style helpers; optional visual communication adapter on a Visual Trigger | Use `requirement-management.md`, `product-definition.md`, and `requirement-product-grill.md`; translate helper output into a response-local Requirement `product.md` draft and write it only through Product Human Review plus Requirement Record / Archive; recommend materially useful Archify before Markdown/Mermaid/ASCII fallback |
| Brainstorm / Clarify if Needed | brainstorming / product discovery | Ask 1-5 high-impact questions from `stage-guides.md` |
| Project Skill Creation / Update | `writing-skills` plus `skill-creator` when available | Use `project-skills.md` and `templates/project-skills/*`; keep all output under `<memory-root>/skills/<skill-name>/` |
| Legacy Product Brief compatibility | no new writer helper | Read an existing Feature `product.md` only for Resume, Follow-up, Review, Close, or Recovery |
| Feature Spec | spec writing; optional visual communication on a Visual Trigger | Use `templates/spec.md`; a visual may explain only the accepted Product Slice, feature responsibility, and feature-local implementation/acceptance path, while new product meaning returns to Requirements Discussion |
| Human Review Summary | approval summary / decision table | Use `human-review-summary.md` |
| Work Breakdown | issue/task splitter | Use `templates/tasks.md` |
| Test Design | test matrix / TDD design | Use `templates/tests.md` |
| E2E Discovery if Web | browser/E2E environment discovery | Use `e2e-discovery.md` |
| Technical Design / Code Context | codebase scan / technical planning | Use `implementation-planning.md` |
| Decision & Design If Needed | decision/architecture reasoning; optional visual communication on a Visual Trigger | Use `project-decisions.md`; keep ADR Markdown authoritative, recommend materially useful Archify before fallback, and use Markdown/Mermaid/ASCII after decline/unsupported/failure |
| Onboarding Knowledge Base | codebase evidence extraction; optional visual communication for reviewed core flows | Use `onboarding-knowledge-base.md`; keep evidence-linked embedded diagrams as the fallback |
| Plan Gate / Plan If Needed | Superpowers-style plan-writing | Use `implementation-planning.md` and `templates/plan.md`; record No-Plan Decision only for trivial tasks |
| Execute Task / Story | test-driven-development | Use RED/GREEN flow in `stage-guides.md` |
| Diagnose Failure | systematic debugging | Reproduce, isolate, hypothesize, verify |
| Verify | verification-before-completion | Run fresh proof and record output |
| Task Completion Review | controller built-in checklist | Review current Task authority, diff, proof, risk, rollback, and drift inside Task Done Gate |
| Final Review Subagent | subagent-driven-development + requesting-code-review | Coordinate one read-only whole-Feature review; reviewer reports findings and the owning Agent decides dispositions |
| Feature Completion Check | finishing / verification / close decision support | Use `feature-completion-check.md` |
| Submit / Integrate | finishing-a-development-branch | Use `submit-and-integrate.md` and require human confirmation |
| Pause / Close | finishing/handoff | Use close gate in `managed-runtime.md` |

## Superpowers Mapping

If Superpowers is available, these map cleanly:

- `using-superpowers`: reminder that relevant skills should be loaded before acting.
- `brainstorming`: Brainstorm / Clarify if Needed; Requirements Discussion produces the Requirement `product.md` draft. Feature Spec uses it only for real Feature-local scope, acceptance, or implementation-boundary uncertainty after loading the accepted Product Slice and applicable ADRs; a clear Feature skips it. Write accepted local clarification to `spec.md` / `notes.md` and never default to `docs/superpowers/specs/`.
- `writing-skills`: Project Skill Creation / Update; governs RED/GREEN/REFACTOR, pressure scenarios, trigger-focused descriptions, and loophole closure. When `skill-creator` is also available, use its scaffolding and validation tools without letting it replace writing-skills discipline.
- PRD/product skills such as `prd-writer` or mattpocock `to-prd`: methods inside Requirements Discussion; map helper Feature List output to Product Capability Scope and translate output into the Requirement `product.md` draft. Do not create native `feature_list.md`, `PRD.md`, prototype deployment, helper-owned trees, or Feature `product.md`.
- Requirement/Product Grill and mattpocock `grill-with-docs`: clarification inside Requirements Discussion and Feature-local Brainstorm / Clarify; translate accepted product meaning to the Requirement `product.md`, keep Requirement README to pointer/lifecycle/mapping summaries, write Feature-local output to `spec.md` or `notes.md`, and route Decision Candidates without creating native `CONTEXT.md` or `docs/adr/`.
- `archify`: optional visual communication after a Visual Trigger. Resolve a matching active project-local visual skill first, then installed Archify. If absent but materially useful, recommend exact installation/use before fallback. It is preferred inside the bounded Visual Scope only, is never added to the Mandatory Helper Resolution table, and falls back to Markdown/Mermaid/ASCII without blocking the stage when unjustified, declined, unsupported, or failed.
- `writing-plans`: Plan Gate / Plan If Needed; translate into construction-grade `plan.md` or `plans/*`, or record a justified No-Plan Decision for a trivial task, not `docs/superpowers/plans/`.
- `test-driven-development`: initial Feature Execute Task / Story and explicit Bug repair; Direct Edit does not invoke it, while Review Repair Fast Path and clearly eligible Lightweight Change use Repair-First Verification instead. Evidence still goes to `notes.md` and task status still follows Task Done Gate.
- `systematic-debugging`: Diagnose Failure; root cause and fix evidence go to `notes.md`.
- `verification-before-completion`: Verify and Close; completion still requires agent-loop evidence, review, drift, memory, and human gates.
- `requesting-code-review`: Final Review Subagent reviewer method; findings go to `notes.md` and cannot edit files, authorize actions, or directly mark Tasks/Feature `done`.
- `finishing-a-development-branch`: Submit / Integrate and Close decision support; agent-loop submit/close gates still apply.
- `subagent-driven-development`: coordination for Agent-owned independent work or the Final Review Subagent. Dispatch itself needs no Human approval, but every delegated write/action must already be authorized and remains bounded by the owning stage.

Browser, Chrome, and computer-use tools are execution tools, not assumptions. Use them for Web E2E only after `e2e-discovery.md` has established the app URL, start command, auth/test data, and appropriate automation route.

## Subagent Rule

Subagent dispatch is Agent-owned and is not a Human Gate. Use a Subagent only when:

- tasks, scans, or review lanes are independent or their overlap is explicitly coordinated
- each assignment has a bounded input/output, allowed-write set, forbidden actions, verification, expiry, and stop conditions
- a read-only assignment has no write authority
- implementation writes are already covered by the current Feature/Task/Review Repair or other accepted grant
- the Subagent cannot create or widen authorization or bypass Product/ADR/Contract/Task/Git/release/external Gates
- concurrent implementation paths are mechanically non-overlapping; a known same writable path is serialized or uses an already-authorized isolated worktree, while the owning Agent may reconcile only unexpected overlap after return
- the owning Agent can inspect the output/diff, validate findings, run required proof, and own status/memory claims
- durable `templates/subagent-brief.md` and `handoffs/*` are used only when useful; one reliable-session assignment may remain response-local
- Project Entry Scan Subagents return findings, evidence, confidence, uncertainties, and files read; they never write accepted project memory directly

Default remains one task in the current agent session.

## External Project References

Use external projects as ideas, not as copied workflows:

- OpenSpec: change proposal, drift, archive/close discipline.
- Spec Kit: technical context, source structure, contracts/data-model thinking as auxiliary planning structure.
- Superpowers: skill invocation discipline, construction-grade plans, TDD, debugging, verification.
- mattpocock skills: PRD/product brief, grill-with-docs, vertical slice issues, TDD, diagnose, two-axis review, handoff patterns.
- roadmap-skill: future multiplayer adapter only; no roadmap graph in v1.

## Fallback Rule

When no external skill is available or loading fails:

1. Record requested helper, candidates checked, and `unavailable` or `load-failed` in `notes.md`, or in the project skill `validation.md` after Gate 1 creates the proposed skill.
2. Name the fallback source.
3. Load the current stage in `stage-guides.md`.
4. Use the matching template.
5. Respect the current authorization context. In human-selected Strict Mode, ask the normal stage gate before acting. During Gate 1-authorized Implementation Package Preparation, continue across authorized artifact-writing and read-only quality methods without a new helper-specific gate, but do not modify target implementation. In an active execution auto mode, continue without a new helper-specific gate when the stage is already authorized and no stop condition applies.
6. Act.
7. Record output in the owning artifact.
8. Recommend the next stage.

Helper absence never expands authorization and never creates a new human gate by itself. The two Feature construction reviews, human-selected Strict Mode, independent hard gates, and auto-mode stop conditions still apply.
