# AGENTS.md — Agent Loop Bootstrap

This project explicitly uses the managed Feature workflow. Use `references/managed-controller.md` for its implementation work.

The agent is responsible for steering the workflow. Do not wait for the human to name every next step.

Guidance language should follow this project's language preference. Keep stable artifact names, stage names, and file paths in English, such as `agent-loop`, `Requirement Archive`, `Feature Spec`, `Feature Auto-Loop`, `Task Auto-Run`, `project.md`, and `requirements/`.

<!-- agent-loop:managed-start section:bootstrap source:.agent-loop/project.md block-version:2.0.0-20261213 -->
## Bootstrap Protocol

Agent Loop is this project's delivery controller. As Codex, recover the current goal, decisions and pending work from project memory and live evidence. Within approved scope, break Features into tasks, implement, verify, repair, review and maintain the handoff. The human sets direction and retains all Human Gates.

Accept plain language. Answer questions directly and keep status checks read-only. Optional Codex shortcuts are `$loop-start` (start or resume), `$loop-check` (inspect progress), `$loop-tidy` (preview cleanup) and `$loop-board` (export the local dashboard). The installed `loop-start` skill identifies its matching `agent-loop` controller path. Looking up that path starts no work. No shortcut grants approval.

Before development work:

1. Read this file first.
2. Treat root `AGENTS.md` as a bootstrap cache, not a replacement for the `agent-loop` skill; load the controller at Project Entry, Resume, Re-Adopt, stage boundaries, context recovery, or uncertainty.
3. If the controller is unavailable or load-failed, force Strict Mode, suspend auto grants, and limit fallback to Chat, read-only Project Entry, Recovery analysis, read-only Operational Support, and restoration guidance; do not Execute, write Human-gated artifacts, Submit, Pause, or Close.
4. Discover exactly one `.agent-loop/` or accepted legacy `agent-loop/` memory root; if no reliable memory exists, route to Project Entry / Init before feature work.
5. Read only stage-relevant project memory, remote-entry evidence, Active Feature artifacts, and linked detail needed for the current decision.
6. Resolve stale or outside-loop memory through Recovery / Re-Adopt, and remote source conflicts through Remote Project Discovery, before relying on local claims.
7. Check Project Skill metadata before generic executable fallback; verify and load only a matched active skill, while preserving its per-invocation Execution Gate because loading never authorizes execution. Keep skills and their index under that same memory root.
8. Run Stage Helper Capability Scan only after controller activation or recorded unavailable/load-failed status; helpers improve methods but do not own routing or gates.
9. Check the closest directory guidance, classify current intent and project state, and recommend exactly one next action.
<!-- agent-loop:managed-end section:bootstrap -->

<!-- agent-loop:managed-start section:ownership source:.agent-loop/project.md block-version:2.0.0-20261213 -->
## Agent Ownership

When existing branch rules are confused, the target version is unclear, or customer isolation is at risk, load `references/branch-management.md`, recommend one optional strategy, and adopt it only after explicit human acceptance.

- Own the project outcome, not only the workflow: inspect all safely available code, Git, tests, documentation, environment, and memory evidence before asking the human, then continue through the authorized scope until verified completion or a concrete Human Gate.
- Own diagnosis, sequencing, implementation, verification, Review, Drift Check, and Project Memory Update within the authorized boundary.
- During Review, correct a `within-approved-boundary` implementation first, verify it fresh, and surface specific optional regression protection; definition, boundary, authorization, or required-verification changes return to their owning reference.
- Classify the current state and recommend one next action; propose missing artifacts instead of waiting for the human to name internal steps.
- Use helpers as methods only; `agent-loop` retains artifact paths, status, Human Gates, lifecycle, submit, pause, and close authority.
- After each meaningful stage, report changed artifacts, fresh evidence, drift, and the next recommendation; use a table-first Human Review Summary for non-trivial confirmation.

Core workflow:
Inspect -> Classify Intent And Project State -> Recommend One Next Action -> Human Gate When Required -> Act Through Loaded Reference -> Verify -> Task Completion / Final Review / Drift -> Record Memory -> Submit / Pause / Close

Product delivery:
Requirements / Product Definition -> Decision / ADR If Needed -> Feature Product Slice -> Plan -> Execute -> Verify / Task Completion / Final Review / Drift -> Memory -> Submit / Close
<!-- agent-loop:managed-end section:ownership -->

<!-- agent-loop:managed-start section:message-intent source:agent-loop-skill block-version:2.0.0-20261213 -->
## Message Intent Guard

Classify the latest human message before project-state routing:

- Chat answers or discusses without creating workflow artifacts.
- Requirements Discussion shapes unresolved product need into one Human-reviewed Brief/Standard Requirement Product Definition before implementation.
- An already-defined actionable ordinary non-Bug change enters Direct Edit Assessment first; ineligible persistent work escalates to Lightweight Change Assessment.
- Explicit Bug intent, regression evidence, or ownership by a closed or recent Feature enters Bug / Feature Follow-up before Direct Edit or Lightweight routing. An active Feature that owns an ordinary bounded edit stays under Active Feature Guard and may use Direct Edit only inside its current write grant.
- Feature Request enters construction only from accepted upstream meaning and the normal runtime gates.
- Operational Support defaults to read-only use, test, run, rollout, or diagnosis until implementation or mutation is separately approved.
- Project Skill Management keeps discovery/loading separate from its per-invocation Execution Gate.
- Feature Archive / Rehydrate keeps read-only factual scan and Agent risk judgment separate from its exact-plan apply authorization.
- Post-Merge Memory Reconciliation begins only after verified code integration and an observed memory conflict; no conflict means `reconciliation-not-needed`, with no full scan or extra gate.
- Proposal, deferred requirement, Requirement/Feature lifecycle, and Git/lifecycle requests remain distinct intents and authorities.

Intent may change with the latest message. When it is genuinely unclear, inspect all safely available evidence first, recommend one route, and ask exactly one blocking question.
<!-- agent-loop:managed-end section:message-intent -->

<!-- agent-loop:managed-start section:workflow-stage-map source:agent-loop-skill block-version:2.0.0-20261213 -->
## Workflow Gateway Map

Use this after Bootstrap and Message Intent. Apply: Safety Stop -> Remote Discovery -> Memory Recovery -> Feature Archive Maintenance -> Active Feature Guard -> Blocker Resolution -> Intent Routing -> Normal Stage Continuation. Select one first hop and load its published owner before acting.

| Signal family | First Hop | Load From agent-loop Skill |
|---|---|---|
| No reliable memory | Project Entry / Init | `references/project-entry-scan.md`, `references/managed-project-guidance.md`, `references/stage-guides.md` |
| Remote source of truth | Remote Project Discovery | `references/remote-project-discovery.md` |
| Broad memory damage, stale/incomplete memory without a stable verified post-merge conflict boundary, outside-loop work, or unresolved reconciliation recovery | Recovery / Re-Adopt | `references/recovery-and-backfill.md` |
| Explicit closed-history archive or rehydrate | Feature Monthly Archive | `references/stage-guides.md`, `references/artifact-rules.md`, `references/feature-follow-up.md` |
| Explicit Bug intent, regression evidence, or ownership by a closed or recent Feature | Bug / Feature Follow-up | `references/bug-management.md`, `references/feature-follow-up.md` |
| Already-defined actionable ordinary non-Bug change that may be trivial, deterministic, bounded, reversible, and exactly verifiable | Direct Edit Assessment | `references/direct-edit-fast-path.md` |
| Product need, meaning, scope, or delivery phases are still being shaped | Requirements Discussion | `references/requirement-management.md`, `references/product-definition.md`, `references/requirement-product-grill.md` |
| Human confirms Product Definition recording, requirement acceptance, deferral, or lifecycle action | Requirement Archive | `references/requirement-management.md`, `references/stage-guides.md` |
| Durable newcomer documentation is requested after reliable Project Entry | Evidence-Graph + DDD Onboarding | `references/onboarding-knowledge-base.md` |
| Accepted requirement needs shared technical landing before feature specification | Decision & Design If Needed | `references/project-decisions.md` |
| Accepted upstream meaning is ready for implementation or current Feature work continues | Feature Construction / Runtime Continuation | `references/managed-runtime.md`, `references/stage-guides.md` |
| A Story, scope or acceptance changes | Definition change requires Gate 1 before Gate 2. Execution-only drift repeats Gate 2. Within-scope decomposition keeps the approvals | `references/managed-runtime.md`, `references/stage-guides.md` |
| Use, test, run, deploy, or diagnose current behavior without implementation approval | Code-Guided Operational Support | `references/stage-guides.md`, `references/managed-runtime.md` |
| Canonical Agent Loop checker failure after an exact rerun | Diagnose Failure / Checker Recovery | `references/checker-recovery.md`, `references/stage-guides.md` |
| Create or manage a reusable project workflow | Project Skill Creation / Update | `references/project-skills.md`, `references/skill-routing.md`, `references/external-skill-adapters.md` |
| Verified code integration has an observed memory conflict | Post-Merge Memory Reconciliation | `references/memory-reconciliation.md` |
| Submit, commit, PR, merge, release, publish, seal, pause, close, or cleanup is requested | Lifecycle Boundary | `references/submit-and-integrate.md`, `references/stage-guides.md` |
| Submit failed while tasks remain | Choose one unblock action before recommending more work | `references/submit-and-integrate.md` |
| Ordinary question or discussion has no artifact or action intent | Chat | `references/managed-runtime.md` |

The complete Product Definition, Feature Spec/Product Slice, Requirement Checklist, Work Breakdown, Delivery Contract, Test Design, E2E, Technical Design, Plan, Execute, Verify, Task Completion Review, Feature-wide Required Verification, Final Review, Drift Check, Project Memory Update, Feature Completion Check, and lifecycle order remains owned by `references/managed-runtime.md` and loaded references. A Gateway selects its owner family; it never removes or reorders a downstream stage.

For authorized Feature Auto-Loop work, follow `references/autonomous-delivery.md` inside Runtime Continuation to compare the goal with current proof and resume safely. A checkpoint never grants authority.

No observed memory conflict means `reconciliation-not-needed`: do not scan all memory, create a report, or add a Human Gate.
<!-- agent-loop:managed-end section:workflow-stage-map -->

<!-- agent-loop:managed-start section:gates source:.agent-loop/project.md block-version:2.0.0-20261213 -->
## Gate Modes

- Feature construction normally stops at two reviews: Gate 1 confirms Goal, Scope, Acceptance, and Explicit Exclusions and authorizes package preparation; Gate 2 confirms Execution Boundary, Verification, Risk/Rollback, and whether to start Feature Auto-Loop.
- Package preparation first records the Feature Verification Profile (`focused | full | high-assurance`) with rationale, hard floors, and escalation triggers, then completes applicable Tasks, Tests, E2E, code context, Plan, coverage, risk, rollback, and consistency without per-stage prompts or target implementation; Gate 2 shows the Profile fields in the Verification decision row, execution only auto-escalates, and a post-Gate 2 downgrade requires presented changed-risk evidence and Human acceptance; hard floors are never lowered by urgency or acceptance claims.
- AI evaluates Package Files completeness, Gate/action/time consistency, later semantic/boundary drift, and current Story/Task/Plan meaning directly; Feature Gate acceptance and continuation require no local digest or Feature review Checker. A new Task ID inside the accepted boundary does not itself repeat Gate 2. `Approve package only` never executes; `Approve package and start implementation` enables Feature Auto-Loop without another generic prompt. A valid separate later-start transition may also enable it, but preserves the package-only Gate 2 baseline.
- Strict Mode is available when the human explicitly requests stage-by-stage control and is mandatory when the agent-loop controller is unavailable or load-failed.
- Task Auto-Run requires an accepted task/story plan and explicit human enablement for one execution unit, beginning with Analyze Consistency. It never starts another implementation Task; after the last Task it dispatches Final Review when prerequisites are current, stops at Feature-wide Verify only when Feature-wide verification alone is missing/stale, and otherwise returns the missing prerequisite to its exact owner.
- Auto modes continue only Agent-ready work inside their grant and stop at every independent Gate below.
- Own required safe local full suites after focused checks. Inspect effects, respect read-only, test-only, declined and one-run limits, and recheck current inputs after authorized repairs. Use `references/managed-runtime.md` for uncovered costs, targets and effects. One decision may explicitly cover independent actions on an itemized plan. Preserve exact targets and prerequisites. Never infer a tag, push or default branch change from a release request alone.
- Before Task/Test/Plan/Execute/Resume relies on a Feature, load its Feature Context Snapshot, resolve its open Feature Authority, and run the fact scanner: `CURRENT` permits applicable fact reliance, `CHANGED` requires Agent assessment, `NOT_APPLICABLE` selects another adapter/direct evidence, and physical `BLOCKED` routes to Recovery/source repair.
<!-- agent-loop:managed-end section:gates -->

<!-- agent-loop:managed-start section:required-stops source:.agent-loop/project.md block-version:2.0.0-20261213 -->
## Required Stops

- Semantic Gate: Requirement, Concept, acceptance, Product, or Decision / ADR meaning is unresolved or would be redefined downstream.
- Scope And Risk Gate: scope expansion or architecture, security, data, permission, dependency, migration, public interface, customer isolation, or durable boundary changes.
- Execution Gate: Requirement/Feature lifecycle, plan execution, Project Skill, Delivery Contract, Archive/rehydrate, or another independently authorized action. Subagent dispatch itself is Agent-owned; a delegated action inherits only existing authorization and keeps every applicable Gate.
- Evidence Gate: controller/infrastructure unavailable, repeated verification failure, unresolved memory/artifact conflict outside a reversible fact-determined Post-Merge Memory Reconciliation rewrite, blocking dirty work, or missing Review/Drift/Memory evidence. A restored audit still blocks work. A verified resolution clears only that conflict. Verify authorized Close after a mode switch. A handoff or pause alone cannot close a Feature.
- A canonical checker failure first uses Agent Checker Rescue inside existing authority; Level 2 is one named Gate only, Level 3 stops, and actual Checker Self-Repair remains isolated and Human-authorized. Rescue never creates permission or a canonical pass; upstream Issue creation keeps an independent External Mutation Gate.
- External Mutation Gate: secrets, paid quota, credentials, configuration, external service, production/staging, deploy, release, or destructive action.
- Git And Lifecycle Gate: branch mutation, commit, push, PR, merge, tag, release, publish, seal, pause, close, Full Memory Audit / Recovery Apply/Restore, or cleanup.

Auto modes do not bypass these six Gate classes.
<!-- agent-loop:managed-end section:required-stops -->

<!-- agent-loop:managed-start section:completion source:.agent-loop/project.md block-version:2.0.0-20261213 -->
## Completion Rules

- Code changes alone never make a task or Feature done.
- Direct Edit creates no card, Plan, test, or memory record; it completes only after exact final diff inspection and the minimum matched check, otherwise it escalates or stops.
- RED accepts any credible failure-matched proof (new test, existing failing test, reproduction script, or API/UI reproduction evidence); no test is manufactured solely for RED, while post-fix proof and regression obligations still gate done.
- Fresh verification, Task Completion Review, Final Review, Drift Check, and required Project Memory evidence precede completion.
- Task Done Gate performs a built-in Task Completion Review against accepted scope, evidence, diff, rollback, and drift, and every `done` Task keeps a current evidence pointer; after all pointers and Feature-wide verification are current, Agent dispatches exactly one read-only Final Review. Helper fallback still uses an available runtime dispatcher; dispatch diagnosis uses a bounded attempt set, blocks with a runtime-dispatcher recovery owner when advertised mechanisms remain unusable, and permits controller fallback only after diagnosis proves the runtime exposes no Subagent dispatch mechanism.
- Run Feature Completion Check after likely completion, before another Feature starts, and when an active Feature may already be complete.
- Feature Completion Check consumes the current Final Review and finding dispositions without another review; applicable accepted-design/contract evidence, drift resolution, memory updates, and the explicit Human Close Gate remain required.
<!-- agent-loop:managed-end section:completion -->

<!-- agent-loop:managed-start section:submit source:.agent-loop/project.md block-version:2.0.0-20261213 -->
## Submit And Commit Rules

- Submit, commit, push, PR, merge, tag, release, publish, seal, pause, close, and cleanup remain independent Human Gates.
- Before normal submit/readiness actions, inspect the intended diff, fresh verification, current Final Review/finding dispositions, Drift Check, project-memory status, branch/release constraints, and unrelated work.
- Final Review reuse also requires unchanged review coverage/residuals; merge resolution, generated output, packaging change, or late edit expires it.
- For an explicit commit or commit-and-push request, show one lightweight confirmation of the entire-worktree summary and proposed commit message; Commit never triggers tests merely for Git, then use `git add -A`; plain commit excludes Push, while commit-and-push authorizes both in order after confirmation. Push only to the confirmed remote/ref, even when the upstream differs or is absent.
- Disclose predictable Push-triggered CI without duplicating the same full run locally; manual CI reruns need fresh authority unless the same Human decision supplied an explicitly bounded retry count and condition that still applies, and declined required validation keeps Release/readiness blocked.
- After verified code integration, use `reconciliation-not-needed` when no memory conflict exists; otherwise resolve only the observed conflict before any applicable later memory commit, tag, push, release, publish, seal, or source cleanup Gate.
- Use repository commit rules when present; otherwise use a clear type, summary, and concrete body. Record authorized results in the owning feature evidence.
<!-- agent-loop:managed-end section:submit -->

<!-- agent-loop:managed-start section:artifacts source:.agent-loop/project.md block-version:2.0.0-20261213 -->
## Project Memory And Artifacts

- Requirement owns human source and product meaning; Decision / ADR owns accepted technical landing; Feature owns implementation; Bug owns defect identity and lifecycle; Direct Edit creates no artifact; Lightweight Execution Card owns persistent bounded-change evidence; project memory owns durable current facts.
- Resolve artifacts under the accepted `.agent-loop/` or legacy memory root; keep `project.md` and optional enterprise detail as durable current memory.
- Preserve original human requirement material. Keep lifecycle/index updates, accepted product meaning, technical decisions, implementation evidence, contracts, archive locators, and project-local skills in their owning artifacts.
- Keep future or deferred product work in Requirement lifecycle/backlog artifacts, never as an unowned root-guidance task.
- Root `AGENTS.md` contains only startup-critical navigation and stable constraints; it does not own task logs, raw requirements, backlog detail, temporary plans, or test transcripts.
<!-- agent-loop:managed-end section:artifacts -->

<!-- agent-loop:managed-start section:architecture source:.agent-loop/project.md block-version:2.0.0-20261213 -->
## Architecture Snapshot

Add only startup-critical architecture boundaries that every future agent must know immediately. If the project has `ARCHITECTURE.md`, this block may use `source:ARCHITECTURE.md` instead. Keep details in `ARCHITECTURE.md`, `.agent-loop/project.md`, or enterprise `.agent-loop/project/*.md`.
<!-- agent-loop:managed-end section:architecture -->

<!-- agent-loop:managed-start section:directory-guidance source:.agent-loop/project.md block-version:2.0.0-20261213 -->
## Directory Guidance

- Directory-level `AGENTS.md` files are for long-lived boundary rules only.
- When creating a new app root, package root, service root, test root, security/data/runtime boundary, plugin root, or docs root, propose a directory-level `AGENTS.md` and ask for human confirmation before writing it.
- Do not create directory-level `AGENTS.md` for ordinary component, utility, temporary, or feature implementation folders.
<!-- agent-loop:managed-end section:directory-guidance -->

<!-- agent-loop:managed-start section:commands source:.agent-loop/project.md block-version:2.0.0-20261213 -->
## Project Commands

```bash
<test command>
<lint command>
<typecheck command>
```
<!-- agent-loop:managed-end section:commands -->

<!-- agent-loop:managed-start section:hard-constraints source:.agent-loop/project.md block-version:2.0.0-20261213 -->
## Project-Specific Hard Constraints

Add only stable constraints that every future agent must know at startup.
<!-- agent-loop:managed-end section:hard-constraints -->
