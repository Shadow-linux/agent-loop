# Agent Loop

**Current version:** 2.0.0 (stable)

Agent Loop 2.0.0 gives Codex a goal-based delivery workflow, scoped project memory and an offline dashboard. The formal stable installation tag is `stable-v2.0.0`. The default installation channel is `main`.

Agent Loop helps Codex deliver work from a clear goal. The human decides what matters and keeps authority over consequential actions. Codex owns planning, implementation, checks, repairs, review and local handoff.

**Codex is the only supported Agent host for 2.0.** Codex reads project guidance, selects skills and drives the delivery loop. The optional `run --codex` worker also requires Codex CLI and explicit authorization. The Python 3.10+ record, migration, inspection and dashboard helpers work independently of a model. An exported HTML dashboard opens offline. Installing files for another client does not certify its instruction discovery, shortcuts or execution.

> Human-directed · Agent-owned · Evidence-verified

## Autonomous delivery

A tracked goal can be resumed after a restart. A pause leaves it open. Only explicit withdrawal preserves an unfinished goal as cancelled history and releases the slot for another goal. Changes to verification requirements, referenced rules or earlier file paths require a fresh check. Existing projects can [preview migration and restore a previous guide](references/project-guidance.md).

Agent Loop supports ordinary software, media and other local work. A single edit can finish inline. A longer request can use a local work record with independent outcomes, dependencies, checks, failures and handoff evidence. Codex decides how to split the work. You can ask a question or request a plan without starting implementation.

**Start with the outcome.** For example, ask Codex to implement an order filter, preserve order for an empty query and verify the result. Or ask for a four-second video cut, preserve the source and check playback. No project adoption, Git repository, mandatory Feature, separate task command or repeated approval of routine choices is needed for an ordinary local request. The existing managed process retains authority over work it already owns.

The current Codex session performs the work using available tools. The optional local helper records evidence and rechecks declared files. It neither runs a background model nor independently certifies what a worker says. A new session reconciles earlier results before continuing. A local handoff never authorizes a commit, release, upload or lifecycle change.

Try a real, isolated code exercise with Python 3.10+. Choose a new output directory outside this checkout. Add `--media` to run an actual FFmpeg edit using synthetic input, local ffprobe and libx264. The deterministic driver tests the protocol without a model service or personal data.

```sh
python3 -B examples/local_delivery.py --out "/tmp/loop-example"
python3 -B examples/local_delivery.py --media --out "/tmp/loop-media-example"
```

Each exercise prints the path of an offline dashboard. See [the usage guide](Usage.md#自主交付), [work records](references/work.md), [memory rules](references/memory.md) and [routing](references/runtime.md).

### Autonomous Delivery for Codex

Preview an existing project's historical index with `python3 -B scripts/loop.py migrate --root "/path/to/project"`. Review startup changes separately with `--part guidance`. Both are read-only until an exact plan is approved and explicitly applied. Historical imports never authorize execution. Use `check --history` after migration, and retain the original documents. See [migration and recovery](references/project-guidance.md).

In an adopted project, the first managed block in [the root instructions](templates/root-AGENTS.md) tells Codex who owns delivery and how to resume from project memory. The human chooses goals and makes consequential decisions. Codex checks live evidence, plans tasks, implements, verifies, repairs and prepares the handoff within the approved scope. Ask in plain language. A status question stays read-only.

When adopting or upgrading a project, ask Agent Loop to review the effective instructions and propose the `bootstrap` changes. Review the diff before writing. Start a fresh session to pick up the approved guidance. Installing shortcuts alone leaves project files untouched. [Codex project instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md) are assembled at startup, while [skill instructions](https://learn.chatgpt.com/docs/build-skills) load on demand.

### Codex project dashboard

The optional Codex Skills share this checkout's controller and a built-in, offline dashboard. Use `$loop-start` to begin or continue authorized work, `$loop-check` for delivery gaps, `$loop-tidy` for a cleanup preview and `$loop-board` to inspect the project. Tasks belong to a local delivery or a managed Feature. The same check shortcut finds both.

Requirements and tasks open as read-only Kanban boards. Each has a list view with the same search and filters. Select a Feature on a card to trace its stories, acceptance criteria, tasks and decisions. Open an ADR to see the memory graph and return to the same detail. The appearance menu offers light, dark and system settings.

From the skill directory, choose a new filename to try the project-wide demo. The second command optionally installs the four shortcuts in your personal [Codex Skills directory](https://learn.chatgpt.com/docs/build-skills). Keep this copy of the controller available. The main install alone exposes `$agent-loop`. Shortcut sources and the project skill example are templates until installed.

```sh
python3 -B examples/autonomous_delivery.py --board project-dashboard.html
python3 -B scripts/install_codex_skills.py
```

For a project with existing records, `python3 -B scripts/loop.py board --root "/path/to/project" --view memory` also works without installing the shortcuts. The dashboard reads current and historical records from a single `.agent-loop/` or legacy `agent-loop/` directory. It shows requirements, tasks, evidence, explicit memory links and cleanup suggestions. The snapshot stays under the worktree's private Git directory, or under the existing memory root's `.local/` in a plain folder. Protect it as project data. The [fixed template](templates/dashboard/index.html) bundles the interface, motion and data with no server or build step. [Usage and compatibility](Usage.md#codex-快捷入口和项目看板) cover refresh behavior and data limitations.

## Existing managed projects

The following diagrams and detailed product, Feature and lifecycle processes describe the managed profile. Select it for an existing managed owner, a project policy requiring it or an explicit request. The primary [runtime](references/runtime.md) selects the owner first. For everyday work, follow [Autonomous delivery](#autonomous-delivery).

The [Feature host](references/autonomous-delivery.md) continues an approved Feature, checks acceptance coverage, repairs failed checks and returns review and handoff decisions to the current session. Try `python3 -B examples/autonomous_delivery.py --html delivery-demo.html` in this checkout with Git and a new output filename, or view [a recorded run](docs/reports/autonomous-delivery-demo.html).

## Autonomous Workflow

![Agent Loop autonomous workflow](docs/assets/agent-loop-autonomous-workflow.svg)

The human sets the goal and confirms consequential decisions. Between those gates, the Agent independently understands the project, shapes the product, selects the smallest safe delivery route, plans and implements, verifies the result, repairs drift, updates durable memory, and recommends the next action.

Open the [interactive autonomous workflow](docs/assets/agent-loop-autonomous-workflow.html) to follow the Agent-owned path and Human Gates, or inspect its [Archify workflow source](docs/assets/agent-loop-autonomous-workflow.workflow.json).

## Capability Map

![Agent Loop capability map](docs/assets/agent-loop-capability-map.svg)

The diagram is an overview, not the runtime source of truth. Open the [interactive capability map](docs/assets/agent-loop-capability-map.html) to inspect relationships and guided views, or review its [Archify workflow source](docs/assets/agent-loop-capability-map.workflow.json). Managed behavior is defined by `references/managed-design.md` and `references/managed-runtime.md`.

The primary loop is:

```text
Human Goal
→ Agent Loop Controller
→ Product Definition
→ Design Readiness / Decision & Design If Needed
→ Right-sized Delivery
→ Task Completion Review and Fresh Verification
→ One Read-only Final Review
→ Project Memory and Verified Close
```

## What Agent Loop Can Do

### Understand and operate a project

| Capability | What the Agent owns | Durable result |
|---|---|---|
| Message Intent Guard | Distinguish chat, requirements, operational support, Feature work, Bug follow-up, project-skill work, and archive maintenance before writing artifacts | Correct first route without workflow pollution |
| Project Entry | Initialize, resume, re-adopt, or recover a local or remote project | One accepted memory root and a safe next action |
| Project Entry Scan | Inspect repository structure, commands, boundaries, active work, guidance, and uncertainties | Reliable `.agent-loop/project.md` or enterprise memory; Project Entry Scan if needed |
| Remote Project Discovery | Resolve local pointers, remote paths, containers, and execution boundaries | Explicit environment and entry evidence |
| Operational Support | Explain, run, test, deploy, diagnose, or prepare a runbook from current code and configuration | Read-only analysis first; mutation only through the right gate |
| Evidence-Graph + DDD Onboarding | Build a newcomer-oriented, evidence-backed map of domains, flows, code, and operations | `.agent-loop/onboarding-db/` |
| Root Guidance | Check effective Codex instructions, overrides and the selected profile | Human-reviewed startup guidance, optional client pointers only on request |

Existing legacy onboarding-db files remain readable evidence; migration requires the current Onboarding gates.

### Shape Requirements Before Features

Agent Loop uses **Adaptive Product Definition** and an internal Requirement/Product Grill to turn a human need into an accepted product definition.

| Capability | What the Agent owns | Durable result |
|---|---|---|
| Adaptive Product Definition | Choose `brief` or `standard` depth from scope and uncertainty instead of forcing a large PRD | Requirement-owned `product.md` |
| Concept Foundation | Stabilize concept identity, vocabulary, ownership, lifecycle, and boundaries before detailed design | Confirmed concept definitions |
| Requirement Product Model | Derive applicable roles, permissions, commands, events, flows, states, product data/facts, invariants, exceptions, and recovery | Stable IDs and reviewable product views |
| Product Consensus | Research evidence, recommend answers, ask one blocking question at a time, and rewrite the design after accepted feedback | Human-reviewed product baseline |
| Requirement Lifecycle / Backlog | Track proposed, accepted, deferred, in-progress, partially implemented, implemented, superseded, rejected, and reference-only needs without polluting project memory | Requirement README and optional `requirements/INDEX.md` |
| Delivery Phases | Split a large platform or complete requirement into accepted delivery phases without losing the whole-product model | Requirement lifecycle and Feature mapping |
| Optional Visual Communication | Use a project visual skill or Archify to clarify flows, state, boundaries, sequence, and alternatives | Visual aid for convergence; Markdown remains authority |
| Design Readiness | Decide whether accepted product meaning needs shared technical design before Feature construction | `design-not-needed` evidence or ADR candidate |
| Decision & Design / ADR | Land shared business, state, data, architecture, recovery, compatibility, and non-functional decisions into implementation slices | Human-accepted `.agent-loop/decisions/*.md` when required |

During requirements discussion, the agent records Design Readiness evidence and Decision Candidates without creating ADR files. A requirement-driven ADR resolves an Effective Requirement Snapshot and gives every in-scope model ID a Requirement Model Technical Landing Trace before Feature Spec.

New Feature work creates no Feature `product.md`. Requirement-driven work selects a bounded Product Slice from the effective Requirement Product Definition; Bug-, Human-, existing-Feature-, and custom-authority work records its actual source without inventing a Requirement.

Feature work now starts from an open **Feature Authority** plus a local **Feature Context Snapshot** in `spec.md`. Feature, Bug, and Human are known adapter families rather than a closed enum; Requirement Product Definition remains a compatible sub-adapter, and an unknown but inspectable source returns `CHANGED` for Agent judgment. Snapshot Authority Facts deterministically mirror the resolver, so a changed Authority Summary or stale fact cannot remain `CURRENT`; equivalent safe paths to the same Requirement README remain one authority. Specialized Product/Concept Checkers return `NOT_APPLICABLE` before applying the wrong domain. Only unreadable/escaping local authority or another physical contradiction returns `BLOCKED`. These are objective facts, never execution permission or a second product truth.

When a canonical Checker still fails after an exact rerun, the Agent first uses three-level **Agent Checker Rescue**: Level 1 may continue only inside existing authorization with complete independent evidence and unchanged semantics; Level 2 asks for one `accepted-for-this-gate` substitute when a small residual risk remains; Level 3 stops on path, plan-hash, transaction/rollback, real-verification, semantic, or authorization uncertainty. Rescue never turns the canonical result into PASS or replaces an existing Human Gate. Checker Self-Repair is used only when corrected executable evaluation is actually required.

Onboarding and Lightweight Change scanners follow the same fact boundary. Onboarding first distinguishes no recognizable scope (`NOT_APPLICABLE`), safely enumerable missing/stale per-flow evidence (`CHANGED`), and unreadable/unsafe/ambiguous authority (`BLOCKED`); fixed wording and self-declared `covered` / `PASS` never prove newcomer readiness. The Change scanner preserves every readable pending/human-review record and trigger while reporting bounded malformed cards individually. Requirement-model ADR validation likewise returns `NOT_APPLICABLE` for a generic non-requirement ADR, but a declared Snapshot/trace with defects remains applicable and visible. Agent and existing Human Gates own the meaning and next action.

### Deliver with the smallest safe workflow

| Route | Use it for | Control and evidence |
|---|---|---|
| Chat | Questions, explanation, status, or discussion with no requested workflow action | No Requirement or Feature created by default |
| Operational Support | Code-guided testing, diagnosis, rollout planning, or environment help | Read-only first; production/external actions remain gated |
| Direct Edit Fast Path | Truly trivial, deterministic, bounded, reversible ordinary non-Bug work with one exact final check | No card, Plan, new test, per-edit memory, or persistent workflow artifact |
| Lightweight Change Lane | Bounded ordinary non-Bug work that needs persistence, recovery, broader checking, or more than a direct edit | Persistent monthly Change card, adaptive Plan, Repair-First Verification, diff review, rollback, Memory Review |
| Feature | Behavior, API, state, data, permission, security, architecture, migration, broad impact, or uncertain consumers | Product Slice, spec, tasks, tests, Plan, initial TDD, verification, review, drift, memory |
| Bug Follow-up | Explicit Bug identity, evidence, deduplication, expected behavior, ownership, repair, and close | `bugs/YYYY-MM-DD-<bug-slug>/` plus a Feature-owned TDD repair |

Initial Feature implementation and explicit Bug repair keep TDD. A truly eligible Direct Edit uses one final diff inspection plus the minimum matched check without manufacturing a test or persistent record. A Review correction already inside the accepted boundary, or a clearly eligible Lightweight Change, repairs first, verifies the changed behavior with fresh evidence, reruns affected existing checks, and then recommends specific regression coverage. Fresh Required Verification and every Existing Test Obligation remain mandatory; only an Additional Regression Test is advisory.

For repeated tuning of the same property inside one accepted Feature boundary, intermediate values need no per-iteration card, Plan, test, or formal check. After the Human chooses the final value, the Agent verifies that final diff once. Public contracts, business/runtime multipliers, external endpoints, data/state/permission/security/migration changes, new test obligations, uncertain consumers, or cross-session recovery needs leave Direct Edit immediately.

An explicit commit or commit-and-push request may use the **Full-Worktree Git Fast Path**. The Agent presents the entire staged/unstaged/untracked/deleted worktree, warnings, exact commit message, and separate Commit/Push rows once; after Human confirmation it uses `git add -A` and does not silently drop files. Tests are not run merely for this Git action unless the Human makes them a condition. Predictable Push-triggered CI is disclosed and not duplicated locally; a manual CI rerun needs fresh authority. An unverified commit is reported as packaging only and never proves completion, close, or release readiness.

Codex starts with focused checks and runs required safe local full suites within the authorized goal. It diagnoses failures, repairs when allowed and rechecks the latest inputs. Read-only, test-only, declined and single-attempt limits still apply. Missing required evidence blocks release. Outside that boundary, Codex requests the missing authority for specific effects, costs and targets. For instance, manual CI retries need fresh approval unless covered by an explicitly bounded retry count and condition. One instruction can approve independent actions in a listed release plan. Testing alone never approves a Git or publishing action.

Feature delivery includes:

- open Feature Authority, with Product Requirement Source and bounded Product Slice only when that sub-adapter applies
- authority/freshness-checked Feature Context Snapshot for Task, Test, Plan, Resume, Execute, Handoff, Verify, Review, Drift, and Close
- story/task breakdown, test design, Web E2E discovery, and construction-grade planning
- TDD with real RED/GREEN evidence for initial Feature execution and explicit Bug repair
- optional Delivery Contracts for durable producer-consumer boundaries
- optional project-local Skills for repeatable, verified project operations
- mandatory helper resolution for Project Skill Creation / Update, Brainstorm, Plan Gate, execution, diagnosis, verification, and review
- Feature Auto-Loop and Task Auto-Run for uninterrupted Agent-ready work
- Agent-owned subagent dispatch inside existing authorization, plus complex artifact modes when scale requires them

Feature construction uses **two meaningful Human reviews** instead of interrupting the human after every internal quality stage. Feature Definition Review confirms Goal, Scope, Acceptance, and Explicit Exclusions. The Agent then writes and self-reviews tasks, tests, E2E evidence, code context, Plan, verification, risk, and rollback without changing target code. Implementation Readiness Review confirms the Execution Boundary, Verification, Risk/Rollback, and whether to start. The Agent directly owns Human intent, complete Package Files, Gate/action/time consistency, and all Task/Plan/product semantics; Feature Gate acceptance and continuation do not depend on a local digest or Feature review Checker. New Agent-ready Task IDs inside the same accepted Story/Product Slice/Acceptance do not require another Human Gate—even when every initial Task ID is replaced—but new execution boundaries do. Subagent dispatch is Agent-owned inside existing authorization; every delegated Product, ADR, Contract, Human-gated Task, Git, external, submit, close, and release action retains its own Gate.

For a later start after package-only acceptance, the Agent re-reads the recorded package files and current Feature artifacts, compares them with the accepted boundary, checks the Human instruction and stop conditions, preserves the original Gate 2 baseline, and records a separate start transition plus current execution mode. If Human decision evidence is unavailable after context loss, the Agent asks once.

### Verify, review, and close

Agent Loop does not treat “code written” as done. Completion requires proportional, fresh evidence:

```text
Execute
→ Verify
→ Built-in Task Completion Review
→ Feature-wide Verification
→ One Read-only Final Review
→ Drift Check
→ Project Memory Update
→ Feature Completion Check
→ Human-reviewed Submit / Pause / Close
```

Each Task gets a fast built-in completion review and keeps a current evidence pointer. After every in-scope Task is done or skipped, those pointers and Feature-wide verification are current, the Agent automatically dispatches exactly one read-only Final Review Subagent. The read-only reviewer returns its helper-resolution evidence without writing project files. A missing coordination helper still uses an available runtime dispatcher; only a runtime with no Subagent dispatch mechanism uses a fresh isolated controller-fallback review. Repeated dispatcher failures use a bounded attempt set and become an explicit recovery blocker rather than an endless loop. The owning Agent validates findings, repairs within existing authority, records type-valid dispositions and fresh proof, and requests a fresh reviewer only when the reviewed boundary materially changes. Feature Completion Check reuses that current evidence; Human Close remains independent. Structural validators help, but never replace semantic Human Review where a real Human Gate applies.

### Maintain project truth over time

| Capability | Purpose |
|---|---|
| Project Memory | Preserve stable facts, current work, recovery points, commands, constraints, and accepted decisions |
| Human-Guided Branch Management | Recommend an optional branch strategy when project conventions are unclear; preserve existing clear rules. See [Usage](Usage.md#我想让-agent-推荐分支管理方式). |
| Human-Guided Bug Management | Maintain Bug identity, report provenance, lifecycle, Resolution Path, reopen history, and independent close |
| Feature Follow-up / Flow-back | Locate responsible recent or archived Features; default ownership scan is 90 days and extends on evidence |
| Feature Monthly Archive / Rehydrate | Scan reference, Feature-entry symlink, and memory-root alias facts without a hard Checker Gate; the Agent reviews coverage, the human authorizes one exact plan, and the executor preflights then moves eligible real closed Feature directories with journal/rollback confinement |
| Post-Merge Memory Reconciliation | After code merge and verification, do nothing when no memory conflict is observed; otherwise repair only the conflicting current meaning from the latest verified facts |
| Drift and Recovery | Detect stale or contradictory claims and backfill from current code, environment, accepted product meaning, and human authority |

Small, fact-determined memory conflicts are resolved and verified by the Agent without creating a report. The human sees only the few alternatives that remain genuinely ambiguous. A concise Memory Merge Report is reserved for coupled conflicts, cross-session work, substantial rollback evidence, or an explicit request. Four-snapshot, all-path Scan → Plan → Apply → Restore tooling is available only through an explicitly authorized **Full Memory Audit / Recovery**.

## Agent Autonomy and Human Control

The Agent owns:

- inspecting available evidence before asking
- identifying the current stage and smallest safe route
- planning at the depth the risk needs
- implementation, tests, verification, review, drift repair, and documentation backfill
- keeping work resumable and recommending the next action
- continuing authorized work until verified completion or a real Human Gate

The human owns:

- goals, scope, source requirements, and accepted product meaning
- unresolved product or technical choices with material consequences
- changes to human-authored source material
- production, paid, secret-bearing, destructive, or external-service actions
- branch mutation, commit, push, PR, merge, tag, release, publish, and seal

Tag, Push, Release, Publish, and Seal remain independent Human Gate decisions. Agent may present them together in one Batch Human Review, but approval and execution remain exact-action, row-specific, ordered, and conditional on each row's disclosed preconditions.
- acceptance of ADRs, Delivery Contracts, Feature close, Bug close, and other explicit lifecycle gates

Approving one gate never approves another.

## Quick Start

Install the skill, then give Codex a concrete outcome. Existing governed projects can continue to use the managed workflow.

### 1. Install

#### Public GitHub

Install the main skill for Codex with the [skills CLI](https://github.com/vercel-labs/skills). The optional second command enables the four shortcuts from the same installed copy. For a custom location, use that copy's actual path. Run the installer again after upgrading or moving it.

```bash
npx -y skills add Shadow-linux/agent-loop --global --skill agent-loop --agent codex --yes
python3 -B "$HOME/.agents/skills/agent-loop/scripts/install_codex_skills.py"
```

Use a fresh Codex session. In the CLI, type `$` or open `/skills` and check that each selected entry appears once. Check for an older copy in `~/.codex/skills` if names are duplicated. Back up local edits before changing a previous installation.

<details>
<summary>Historical multi-client installation example (distribution only)</summary>

Kimi Code CLI, Claude Code and OpenCode were listed as install destinations. Their 2.0 execution and startup behavior is unverified. The following command also writes to those clients. Use the Codex-only command above for normal installation.

```bash
npx -y skills add Shadow-linux/agent-loop \
  --global \
  --skill agent-loop \
  --agent codex \
  --agent kimi-code-cli \
  --agent claude-code \
  --agent opencode \
  --yes
```

</details>

The unqualified GitHub source follows `main`, which Agent Loop maintains as the latest formal stable release channel. Alpha branches are available only through an explicitly selected source revision and never replace the default channel.

For an interactive Agent selection:

```bash
npx skills add Shadow-linux/agent-loop -g
```

Update Agent Loop and check the global installation:

```bash
npx skills update agent-loop -g
npx skills list -g
```

The public GitHub route requires Node.js 18 or later.

#### Compatible Git clone

Use this route when `npx` is unavailable or the environment must install from a Git mirror. Choose exactly one source:

```bash
# Public GitHub
git clone \
  --branch stable-v2.0.0 \
  --depth 1 \
  https://github.com/Shadow-linux/agent-loop.git \
  ~/.local/share/agent-loop-source

# Private Git mirror
git clone \
  --branch stable-v2.0.0 \
  --depth 1 \
  <git-mirror-url> \
  ~/.local/share/agent-loop-source
```

These mirror commands can remove destination-only files. Check the destination and save custom changes first. On macOS or Linux, synchronize the checked-out skill into the shared Agent Skills directory.

```bash
mkdir -p ~/.agents/skills/agent-loop
rsync -ac --delete \
  --exclude='.git' \
  --exclude='.DS_Store' \
  --exclude='__pycache__/' \
  ~/.local/share/agent-loop-source/ \
  ~/.agents/skills/agent-loop/
```

On Windows PowerShell, use the equivalent mirrored copy:

```powershell
$Source = "$HOME\.local\share\agent-loop-source"
$Target = "$HOME\.agents\skills\agent-loop"
New-Item -ItemType Directory -Force $Target | Out-Null
robocopy $Source $Target /MIR /XD .git __pycache__ /XF .DS_Store
if ($LASTEXITCODE -ge 8) { exit $LASTEXITCODE }
```

For a later clone-based upgrade, fetch tags, check out the new stable tag explicitly, and repeat the platform-specific synchronization:

```bash
git -C ~/.local/share/agent-loop-source fetch --tags origin
git -C ~/.local/share/agent-loop-source checkout --detach stable-v2.0.0
```

Use one verified copy of Agent Loop. After a manual installation, you can opt into the four shortcuts by running `scripts/install_codex_skills.py` from that copy with Python 3.10+. On Windows use `python -B` in place of `python3 -B` if needed.

#### After an update

Verify the installed version in `SKILL.md`, then refresh the managed guidance of every active Agent Loop project:

> [!IMPORTANT]
> 在使用 Agent Loop 的项目中，请对 Agent 说：`Agent Loop 版本已更新，请更新项目的 AGENTS.md。`

Do not copy Agent Loop into a target project's `.agent-loop/`; that directory stores project memory and work artifacts, not the Skill package.

### 2. Let Agent Loop take over a project

Tell the Agent:

```text
Use Agent Loop to take over this project.
See where things stand, then keep the agreed work moving until you need a decision from me.
```

The Agent will inspect project state before proposing `.agent-loop/` memory or root guidance. It will not create a Feature merely because the task has several steps.

### 3. Start from a need, not from a stage name

```text
I have a product idea, but it is still rough. Help me clarify it before we build anything.
Let me know first if a full product-design pass will take a lot of discussion or tokens.
```

After the product definition is accepted, ask:

```text
The product definition is approved. Work out what technical design is still needed,
then start with the smallest sensible implementation slice.
```

### 4. Resume safely

```text
Continue the last Agent Loop task.
Check the current state first, then resume from the safest point.
```

See [Usage.md](Usage.md) for copy-ready prompts covering requirements, ADR, lightweight changes, Features, Bugs, project-local Skills, branch strategy, archive/rehydrate, post-merge memory reconciliation, submission, and close.

## Artifact Layout

Local delivery stores one file per goal in `work/`, source-backed notes in `knowledge/` and handoff notes inside the corresponding goal. An existing `agent-loop/` root remains valid. The full tree below applies to managed work.

```text
.agent-loop/
  project.md                    # stable project memory
  project/                      # optional enterprise memory
  onboarding-db/                # project understanding knowledge base
  requirements/
    YYYY-MM-DD-<topic>/
      README.md                 # lifecycle and effective source pointer
      product.md                # accepted Brief/Standard product definition
      sources/                  # preserved human originals
      visuals/                  # optional derived visual sources/renders
  decisions/
    0001-<decision>.md          # optional, Human-gated ADR
  changes/
    YYYY-MM/
      YYYY-MM-DD-<topic>.md     # persistent lightweight execution card
  bugs/
    INDEX.md
    YYYY-MM-DD-<bug>/
      README.md
      evidence/
  features/
    archive.md
    YYYY-MM-DD-<feature>/
      spec.md
      tasks.md
      tests.md
      plan.md
      notes.md
      contracts.md              # optional
    YYYY-MM/
      YYYY-MM-DD-<feature>/     # archived directory kept intact
  skills/
    INDEX.md
    <skill-name>/
      SKILL.md
      validation.md
  memory-merges/
    MM-<merged-code-sha>-<topic>/
      README.md                 # only for complex or durable conflict review
```

New projects use `.agent-loop/`. A visible legacy `agent-loop/` root remains readable and requires Human-confirmed migration. Dual roots fail closed.

Ordinary post-merge handling does not create `memory-merges/`: no observed conflict means no scan or report, and a small conflict stays in the conversation unless durable coordination or recovery evidence is needed.

Use the single accepted memory root for project-local skills. By default, project-local capability discovery starts at `.agent-loop/skills/`. The runtime/global Skill inventory does not replace `.agent-loop/skills/INDEX.md`. In a legacy project, create and discover skills under `agent-loop/skills/`. Keep its INDEX and validation evidence there. Never create a second root.

## External Helpers and Visuals

Agent Loop remains the controller when it uses Superpowers-style helpers, project-local Skills, Archify, or other adapters. Helpers can improve a stage method; they cannot change Agent Loop artifact ownership, stage order, status, or Human Gates.

For complex product or technical communication, Agent Loop prefers an active project-local visual skill, then installed [Archify](https://github.com/tt-a1i/archify). When Archify is absent but would materially improve review, the Agent recommends its exact installation/use before offering Mermaid/ASCII/text; fallback remains valid after decline, unsupported environments, or failure. Installing any external skill requires separate, exact Human authorization.

The visual rule is:

> Render to converge; text to record.

Working visuals help humans correct the Agent's understanding. Accepted meaning must be rewritten into the owning Markdown. A durable visual additionally binds typed source and render with digests and validation evidence.

In Feature Spec, a visual may explain only the accepted Product Slice, feature responsibility, and feature-local implementation or acceptance path. Accepted feature-local clarification returns to `spec.md`; new product meaning returns to Requirements Discussion and is never written directly to Requirement `product.md` from Feature Spec.

## Published Sources

| Source | Responsibility |
|---|---|
| `SKILL.md` | concise controller entrypoint |
| `references/design.md` | core model and constraints |
| `references/runtime.md` | executable routing, stage order, gates, and state transitions |
| `references/` | stage and capability rules |
| `templates/` | target-project artifact templates |
| `Usage.md` | human trigger phrases and operation guide |
| `CHANGELOG.md` | version history |
| `examples/` | downstream project examples and validation fixtures |

`references/design.md` owns the core model and constraints; `references/runtime.md` owns executable routing, stage order, gates, and state transitions.

Within the managed profile, `references/managed-design.md` owns the core model and constraints; `references/managed-runtime.md` owns executable routing, stage order, gates, and state transitions.

## License

MIT
