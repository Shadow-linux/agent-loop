# Agent Loop for Codex and DeepSeek Harness

**Current version:** 2.1.3

Tell your agent what to deliver. It works from the actual project, chooses the steps and fixes problems within scope. It can hand back the result directly. A small standalone fix needs no task log.

> “Fix the order filter. Clearing the search should restore the original order and preserve selected rows.”

The agent [decides whether to test](skills/agent-loop/references/runtime.md#optional-verification) and prefers focused checks. It may run a quick, useful full suite locally. If a full run could noticeably delay delivery, it asks first unless you already requested it.

A [commit request](skills/agent-loop/references/runtime.md#requested-commits) adds no manual tests. Routine hooks and automatic CI can run with authorized Git operations, including full checks. Explicit limits still apply. The agent reports gaps, respects staged-only requests and keeps push separate.

Before substantial work, the agent writes or resumes the [goal and its tasks](skills/agent-loop/references/work.md) in plain Markdown. It records real progress, blockers, deliveries and any verification evidence. A task can be delivered without a test result. The offline dashboard is generated on request. Multiple goals can coexist. A missing subtitle file need not delay another requested deliverable. No state machine, JSON reports, required Feature package or extra task command.

The agent checks [project memory](skills/agent-loop/references/memory.md) when past experience could change a decision. It looks for exceptions in the current inputs and rechecks the scope after switching tasks. If a bug returns, it reconsiders the assumption behind the previous fix. It records when a lesson was learned or revised, the source and when to revisit it. No separate cleanup command is needed.

[中文使用手册](skills/agent-loop/Usage.md) · [Visual briefs](skills/agent-loop/references/briefs.md) · [Memory](skills/agent-loop/references/memory.md) · [Existing projects](skills/agent-loop/references/project-guidance.md) · [Changes](CHANGELOG.md)

## Continue in the same project

Open **the same working directory** in either tool. Finish or pause the previous turn first. Say “继续” or name the goal if several are open. The agent reads the project's instructions, current task, relevant memory and actual changes, including uncommitted work. It resumes outstanding work without automatically retesting it. Keep one set of Markdown notes. There is no chat transfer, host field, background sync or new permission to publish. A different clone needs the actual files and notes.

Codex uses `$agent-loop`. DeepSeek Harness uses `/agent-loop`. Both can work from a shared `.agents/skills/agent-loop/` with a single `AGENTS.md`. A Codex `AGENTS.override.md` can make the active rules differ. Check local instructions in each tool when results diverge.

### Install or update from either tool

> Install or update Agent Loop and its shortcuts from https://github.com/Shadow-linux/agent-loop/tree/v2.1.3. First follow that version's installation guidance to check desktop apps, command-line tools and existing copies. Preserve my customizations and tell me which commands are ready.

Before running a package command, read the requested source's [installation guidance](skills/agent-loop/references/project-guidance.md#choose-the-installation), even on first use or when upgrading an older copy. Check both desktop apps and command-line tools. Honor explicit scope and reuse compatible installations. For a fresh install prefer one shared copy when both tools are present. If a move or a conflict needs a decision, preserve the originals. The agent selects `--host codex`, `--host dsh` or `--host both` for the shortcut preview. Running the helper without a flag still defaults to Codex.

### Shared setup for both tools

Use the latest contents of [`v2.1.3`](https://github.com/Shadow-linux/agent-loop/tree/v2.1.3) or `main`. Older installations may still have Codex-only shortcuts. Check that the main `SKILL.md` mentions DeepSeek Harness and that the shortcut helper supports `--host`.

For both hosts, place the selected `skills/agent-loop/` directory in the shared skills root, normally `~/.agents/skills/` or the project's `.agents/skills/`. Keep one discoverable copy. Review any private installation in `~/.codex/skills`, `~/.dsh/skills` or custom roots first. Back up local edits outside skill discovery before a requested move. The helper below only handles shortcuts. Run it from the target project, using the actual path to the shared main skill.

```sh
python3 -B "$HOME/.agents/skills/agent-loop/scripts/install_codex_skills.py" --host both --check
```

For project-only shortcuts, add `--dest "$PWD/.agents/skills"` at the project root. For Harness alone, use `--host dsh` (defaults to `$DSH_HOME/skills` or `~/.dsh/skills`). Remove `--check` only to install or refresh the shortcuts. Reopen both tools and confirm each entry appears once. Try `$loop-check` in Codex and `/loop-check` in Harness from the same project.

## Install for Codex

**In the target project, ask Codex to install or upgrade Agent Loop and set it up here.** The [Chinese guide](skills/agent-loop/Usage.md#安装和项目引导) includes a copyable request and recovery steps. The commands below target the [version branch](https://github.com/Shadow-linux/agent-loop/tree/v2.1.3). The default channel follows `main`.

The installer discovers [the main skill](skills/agent-loop/SKILL.md) by name. For manual installation from this checkout, copy only `skills/agent-loop/` into the selected skills directory as `agent-loop/`. The installed `SKILL.md` should sit directly inside it. Tests, examples and development docs stay in the repository.

> Install or upgrade Agent Loop for Codex from https://github.com/Shadow-linux/agent-loop/tree/v2.1.3. Check for duplicate installations and preserve my customizations. Include the shortcuts. Set up this project, keep team rules and show the available commands. Leave historical data in place.

For a **fresh install** with no existing copy or link, install just the main skill and show the optional shortcuts. The example stops on an existing path or link. The optional read-only check uses Python 3.10+. Adjust the path if your installation differs.

```sh
(
  for base in "$HOME/.agents/skills" "$HOME/.codex/skills" "${CODEX_HOME:-$HOME/.codex}/skills"; do
    if [ -e "$base/agent-loop" ] || [ -L "$base/agent-loop" ]; then
      printf 'Agent Loop already exists at %s. Check this copy before upgrading.\n' "$base/agent-loop" >&2
      exit 1
    fi
  done
  npx -y skills@1.10.0 add https://github.com/Shadow-linux/agent-loop/tree/v2.1.3 --global --skill agent-loop --agent codex --yes &&
  python3 -B "$HOME/.agents/skills/agent-loop/scripts/install_codex_skills.py" --host codex --check
)
```

**Upgrading an existing installation?** First check `~/.agents/skills`, `~/.codex/skills`, custom `$CODEX_HOME/skills` and project skills. Keep a private backup of the original before replacing it. Do not install a second discoverable copy, overwrite unreviewed edits or delete a link target. A manually copied 1.x skill may be invisible to `skills update`. If you installed from a version branch, `skills update` follows that branch. To change releases, tell Codex which branch you want and ask it to replace the selected skill in place. Check the active `SKILL.md` and refresh your optional shortcuts.

Open a fresh Codex session **in the target project**. Try `$agent-loop Set up this project and show my commands` or give it a delivery goal. Codex automatically creates or refreshes the [project guide](skills/agent-loop/references/project-guidance.md#startup) when needed. It keeps local rules, backs up an existing file before changing it and reports the result. Check-only requests stay read-only. Installing the package alone does not edit projects.

### Optional shortcuts

The main skill handles these actions in plain language. If another skill uses an alias directory and its `SKILL.md` is a symlink or uses a multiline flow mapping, alias or unusual escape, check its name in the host first. The helper can miss those aliases. Ask `$agent-loop Install the optional shortcuts` or run the helper without `--check` from the selected installation.

```sh
python3 -B "$HOME/.agents/skills/agent-loop/scripts/install_codex_skills.py" --host codex
```

Run the helper from the target project. It checks conventional skill headers in common personal locations and the project's `.agents/skills` and `.codex/skills` directories from the current folder up to the Git root. It resolves linked skill roots. Inside each root it checks direct linked entries without walking linked subtrees. It preserves custom or conflicting entries and reports the paths. Reopen Codex and type `$` to verify discovery. After upgrading, ask the agent to check shortcuts in the same installation. For an existing subset, confirm the selected helper lists `--refresh-existing` in `--help` before using it. If missing, upgrade the main skill first. To preview, run the helper with `--host codex --refresh-existing --check` (or the selected host and destination). Remove just `--check` to refresh those managed entries. Missing entries stay absent. Updating the main skill alone leaves the shortcuts untouched.

| Codex | DeepSeek Harness | Action |
|---|---|---|
| `$loop-start` | `/loop-start` | Start or resume delivery, tracking progress as work changes |
| `$loop-check` | `/loop-check` | Inspect current results and gaps, without editing |
| `$loop-tidy` | `/loop-tidy` | Preview cleanup or, if requested, reconcile records with evidence |
| `$loop-board` | `/loop-board` | Export a private HTML snapshot with goals, tasks and linked memory |
| `$loop-team` | `/loop-team` | Check collaboration. Use `on` to keep host limits or `off` to remove the preference. Only Codex supports `on 2` |
| `$loop-maintain` | `/loop-maintain` | Beta · [Schedule background review of project tasks and memory](skills/agent-loop/Usage.md#后台定时维护). Bare checks status, `on` requests an initial tidy and periodic reviews, `off` pauses it. |
| `$loop-manage` | `/loop-manage` | [List, link or unlink child projects](#related-projects) in the parent index |

Start, Check and Tidy also guide ordinary work. The lead finds the current objective, checks actual progress when needed and updates useful records before switching tasks. The active session does the work. There is no always-on worker or mandatory sub-agent. Substantial, conflicting or high-risk evidence can benefit from an authorized independent reviewer. The owner checks its work. The user retains [consequential decisions](skills/agent-loop/references/design.md).

`loop-maintain` is off by default. First use schedules reviews every 6 hours. Choose `on 4h`, `on 6h`, `on 12h` or a daily local time like `on 08:30`. A verified start or resume includes one immediate tidy. Repeating `on` reuses the saved schedule without another tidy. The desktop host must support the cadence and be running. Reviews consume model usage. Sessions in the same checkout share one reservation. A different clone is independent. The dashboard shows a local snapshot. Install the new shortcut explicitly after upgrading.

## When to use a visual comparison

The agent explains results and trade-offs in chat. Ordinary delivery needs no extra page or question. If an important choice is hard to see in a short explanation or table, the agent can offer a [private HTML comparison](skills/agent-loop/references/briefs.md) once with its recommendation. It creates the page only if you ask for it or accept that offer. To request one directly, say “Show me an offline page comparing which orders each team would export.”

Reply in the conversation to decide. If you choose an option directly, the agent skips the extra page. Viewing the comparison never authorizes a choice, implementation or publication. Independent work continues. Read-only checks stay in chat. A brief leaves the dashboard alone. See the [examples](examples/README.md).

## Notes and dashboard

Write requirements and observed results in plain language. Keep commands and parameter assignments on separate lines outside checklists. When the latest check is hidden, the dashboard points to the original note and keeps older evidence in history. A separate delivery still counts. A hidden result does not require a new test.

Use the existing `.agent-loop/` or `agent-loop/` directory. Each substantial objective has a short note in `goals/`. Ordinary delivery requests in an enrolled project work without a special command. A question, plan-only request or check does not change notes. Use `memory/` for reusable knowledge with an explicit source. See [a small example](examples/notebook/.agent-loop/goals/orders.md). Missing test notes alone create no new work. No Python is required to plan, deliver, reconcile or read notes.

For multi-part work, the agent keeps the user's requirements above the tasks in the [goal](skills/agent-loop/references/work.md#keep-one-goal-current). A short `### Requirements` checklist preserves exceptions and later changes across interruptions. The dashboard shows coverage separately from task counts. A checked entry records a result. The lead checks it against the actual work and follows relevant linked goals before claiming completion.

Each new goal and task gets its own [creation time](skills/agent-loop/references/work.md#record-event-times), even while pending. Progress, delivery and verification carry the actual time and UTC offset. A change in scope can have its own update. Editing another task leaves these times alone. Missing historical times stay unknown and never block work.

The agent follows existing conventions and looks up original sources when a design decision warrants research. It can suggest closing finished work while retaining history. Closing, archiving and deleting each need specific approval.

The optional shortcut installer, visual brief renderer and dashboard helper use Python 3.10+ with the standard library. The dashboard opens offline. Requirements and tasks default to Kanban with a list toggle. The memory graph follows explicit links. Progress labels only describe notes. A page cannot validate an artifact or authorize an action.

Keep revisions and checks on the same task. Leave unmet commitments in its next step. Mention separately planned work in prose or link its existing goal. Expand a card or list row to see outstanding work and evidence first, with history folded. Select a title for a wider reading view. The Markdown reader preserves headings, lists, quotes and tables. Longer notes have chapter navigation. Links and images appear as captions. Keep the snapshot private.

```sh
python3 -B "$HOME/.agents/skills/agent-loop/scripts/loop.py" board --root "/path/to/project" --view memory
```

Use `$loop-board` or `/loop-board` for a fresh snapshot. When running the helper manually for Harness, append `--host dsh`. The snapshot offers commands for the tool that exported it. During ordinary delivery, cleanup or migration, the agent maintains Markdown and leaves the dashboard alone. A progress question stays read-only. If the requested deliverable includes the dashboard, the agent exports once after the final notes are ready.

The page shows when it was generated. An unchanged private snapshot keeps its original time. After requesting a fresh export, reload any open tab. Reloading a saved file alone does not read the notes. Normal Git checkouts store the page in `.git/agent-loop/dashboard.html`. Other folders use `.local/dashboard.html` under the memory directory. Keep these snapshots private and out of commits. Read [how to try a sample](skills/agent-loop/Usage.md#看板).

The [memory views](skills/agent-loop/Usage.md#读懂项目记忆) separate the number of memories from the size of the graph. Pan or zoom one continuous map, select a node to see its direct links, or trace a single memory to its sources and tasks. Search includes unlinked historical tasks even when collapsed. The memory list supports filtering and paging. Dated changes appear separately from file timestamps. After upgrading, use `$loop-board` to regenerate an old snapshot immediately.

### Project collaboration

Choose **Loop Team** in the command list or send `$loop-team` in Codex or `/loop-team` in Harness to check the project's saved preference. A shared guide carries `on` or `off` between tools. Harness offers `/loop-team on` and `/loop-team off`, keeps its own native limits and declines numeric requests without changes. The **Agent Team** panel on a Codex dashboard offers two ways to enable collaboration.

- `$loop-team on 2` asks Codex to set a [project limit](https://learn.chatgpt.com/docs/agent-configuration/subagents) in `.codex/config.toml` of at most two open subagent threads per session. The lead is excluded. Keep a lower limit if present. Project settings apply in trusted projects and may require a fresh session.
- `$loop-team on` keeps the current Codex limit, including a previously configured limit of two.

When enabled, the panel offers `$loop-team off`. This removes the standing request and keeps the limit. Copy a command and send it in the original project chat. Only the receiving project is affected. Copying alone does nothing. After Codex saves the settings and refreshes an existing snapshot, reload the page. With only the main skill, ask `$agent-loop enable subagent collaboration for this project and refresh the dashboard`.

With collaboration on, the lead looks for independent investigation, development or review that would benefit from delegation. The lead owns the goal, integration and delivery. Simple or tightly coupled work can stay local. If help is unavailable, the lead explains the limitation and takes over. Off is the default and adds no delegation requirement. Host capabilities, permissions and the current request still apply. See [操作说明](skills/agent-loop/Usage.md#loop-team).

Helpers return findings, evidence and gaps to the lead. During tracked delivery the lead checks the combined output and updates the matching goal or task. A reviewer can finish while the product still needs work. The next requested dashboard shows what the lead recorded. No extra task per helper, message log or background sync is needed. See the [handoff example](examples/README.md#checking-a-handoff).

## Related projects

From the parent, send `$loop-manage` to list recorded children and likely candidates. Send `$loop-manage ./services/orders` to register one independent project below this root. Use `$loop-manage remove ./services/orders` to remove just its management line. Substitute `/loop-manage` in Harness. Repeat requests leave an existing match or an already removed entry alone. An unambiguous project name also works.

Only the parent index changes. There is no reciprocal registration, task dispatch or synchronization. An ordinary link in either direction stays a reference. The offline dashboard lists visible entries and helps compose commands for the parent chat. Request a fresh board after changes. If upgrading from an installation with five shortcuts, explicitly install the shortcuts from a build containing `loop-manage`. `--refresh-existing` skips missing entries.

Start from the outcome you want, even in a workspace with several repositories. The agent checks which project owns it before choosing a guide, notes, preferences or dashboard. Local folders can also be modules sharing a single project.

Keep a product's rules, tasks and evidence with the product. A workspace index can [point to the original](examples/README.md#workspace-and-product) using ordinary relative Markdown links. Open a relevant source within scope when needed. The offline board identifies local notes with possible links. It never loads other projects or grants access. If an adjacent issue puts the outcome at risk, the agent can suggest one useful next step without starting it.

## Upgrading from 1.x or a preview

Keep the originals. Recognized older requirements, tasks, Features and ADRs are available as historical references. Ask Codex to organize unfinished outcomes and supported decisions as Markdown. The old workflow no longer runs. An earlier preview’s JSON is available to the Agent as original material. It does not become an instruction queue. Existing commitments and explicit project rules still matter.

The previous controller, worker, archive writers and their implementation-specific test suites remain available in Git history. See [migration and rollback](skills/agent-loop/Usage.md#旧项目迁移) before upgrading projects that rely on them. [1.5.9 source](https://github.com/Shadow-linux/agent-loop/tree/stable-v1.5.9) remains available for historical procedures.
