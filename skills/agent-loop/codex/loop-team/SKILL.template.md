---
name: loop-team
description: Check or set project subagent collaboration in Codex. Use $loop-team for status, $loop-team on to enable or $loop-team off to disable.
---

# Project collaboration

Use the current project and this installation's `../../SKILL.md`, `../../references/runtime.md` and `../../references/design.md`. Follow **Project collaboration** in `../../references/project-guidance.md` with the trusted `../../scripts/loop.py`. The project receiving the command owns the setting.

- `$loop-team` or a status question is read-only. Read the effective root guide or use `check --collaboration`. Report the saved preference and any known session limitation. Examples, quotes, unclear arguments and one-task delegation requests never change the preference.
- An explicit `$loop-team on` / `开启` or `$loop-team off` / `关闭` sets that preference. Preserve team rules and verify the result. After a confirmed setting request, refresh an existing dashboard with `board --if-present` as described in `../../references/work.md`. Respect a request to skip refresh. Start no project work.

Reply briefly. Distinguish a saved setting from actual delegation and report any refresh failure separately.
