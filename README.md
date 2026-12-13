# Agent Loop for Codex

**Current version:** 2.0.0

Tell Codex what to deliver. It checks the actual project, chooses the steps, implements the change, verifies the result and fixes what failed. It hands back the work, the evidence and any real limits. A short task can finish without any setup or record.

> “Fix the order filter. Clearing the search should restore the original order and preserve selected rows. Verify it on a narrow screen.”

A later session can pick up [plain Markdown notes](references/work.md). Codex corrects stale notes by checking the deliverables. Multiple goals can coexist. A missing subtitle file should not keep an independent report from being finished. No state machine, JSON reports, required Feature package or extra task command.

[中文使用手册](Usage.md) · [Memory](references/memory.md) · [Existing projects](references/project-guidance.md) · [Changes](CHANGELOG.md)

## Install for Codex

Use the version branch to select 2.0 explicitly. The default installation channel follows `main` and can lag a version branch until the formal release. Back up any local edits. Keep one discoverable installation of `agent-loop`. Check both `~/.agents/skills` and `~/.codex/skills` for a duplicate or a symbolic link before upgrading. Never delete the source of a link.

```sh
npx -y skills@1.10.0 add https://github.com/Shadow-linux/agent-loop/tree/v2.0.0 --global --skill agent-loop --agent codex --yes
```

The main skill is enough. For four optional shortcuts, use the actual installed path. Installing shortcuts does not edit your project's instructions.

```sh
python3 -B "$HOME/.agents/skills/agent-loop/scripts/install_codex_skills.py"
```

Open a fresh Codex session. Use `$agent-loop` or ask in plain language. For persistent project guidance, ask Codex to preview and integrate the [short bootstrap](templates/root-AGENTS.md) into the effective project instructions while preserving local rules. Check for overrides. A skill installation alone does not add startup guidance. Installing or moving the skill requires refreshing shortcuts that refer to its location.

| Shortcut | What Codex does |
|---|---|
| `$loop-start` | Deliver a goal or resume from the work that exists |
| `$loop-check` | Inspect current results and gaps, without editing |
| `$loop-tidy` | Preview cleanup or, if requested, reconcile records with evidence |
| `$loop-board` | Export a private HTML snapshot with goals, tasks and linked memory |

Codex is the only supported host. The active session does the work. No background model, worker service or mandatory sub-agent. Substantial, conflicting or high-risk evidence can benefit from an authorized independent reviewer. The owner checks its work. The user retains [consequential decisions](references/design.md).

## Notes and dashboard

Use the existing `.agent-loop/` or `agent-loop/` directory. Write a goal in `goals/` only if it should outlive the conversation. Use `memory/` for reusable knowledge with an explicit source. See [a small example](examples/notebook/.agent-loop/goals/orders.md). Match the level of verification to the outcome and project obligations. No Python is required to plan, deliver, reconcile or read notes.

The optional shortcuts installer and dashboard helper use Python 3.10+ with the standard library. The dashboard opens offline. Requirements and tasks default to Kanban with a list toggle. The memory graph follows explicit links. Progress labels only describe notes. A page cannot validate an artifact or authorize an action.

```sh
python3 -B scripts/loop.py board --root "/path/to/project" --view memory
```

Return the printed absolute file link. Normal Git checkouts store the page in `.git/agent-loop/dashboard.html`. Other folders use `.local/dashboard.html` under the memory directory. Keep these snapshots private and out of commits. Read [how to try a sample](Usage.md#看板).

## Upgrading from 1.x or a preview

Keep the originals. Recognized older requirements, tasks, Features and ADRs are available as historical references. Ask Codex to organize unfinished outcomes and supported decisions as Markdown. The old workflow no longer runs. An earlier preview’s JSON is available to the Agent as original material. It does not become an instruction queue. Existing commitments and explicit project rules still matter.

The previous controller, worker, archive writers and their implementation-specific test suites remain available in Git history. See [migration and rollback](Usage.md#旧项目迁移) before upgrading projects that rely on them. [1.5.9 source](https://github.com/Shadow-linux/agent-loop/tree/stable-v1.5.9) remains available for historical procedures.
