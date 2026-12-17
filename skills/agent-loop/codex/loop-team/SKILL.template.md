---
name: loop-team
description: Check project collaboration with $loop-team. Use $loop-team on 2 for up to two concurrent subagents, $loop-team on to keep Codex limits, or $loop-team off to stop requesting collaboration.
---

# Project collaboration

Use the current project and this installation's `../../SKILL.md`, `../../references/runtime.md` and `../../references/design.md`. Follow **Project collaboration** in `../../references/project-guidance.md` with the trusted `../../scripts/loop.py`. The project receiving the command owns the setting.

- `$loop-team` or a status question is read-only. Report the saved preference, any known project limit and session limitations. Quotes, examples, unsupported arguments and one-task requests never change settings.
- `$loop-team on 2` requests collaboration with at most two concurrent subagents per session, excluding the lead. Follow the project limit instructions before enabling, even when already on. Preserve stricter limits. Never silently fall back to plain `on`.
- `$loop-team on` / `开启` uses the existing Codex limit. `$loop-team off` / `关闭` removes the standing request. Neither changes Codex configuration.

After verifying a requested setting, refresh an existing dashboard with `board --if-present` as described in `../../references/work.md` unless asked to skip it. Do not start project work.

Reply briefly. Distinguish a saved setting from actual delegation and report any refresh failure separately.
