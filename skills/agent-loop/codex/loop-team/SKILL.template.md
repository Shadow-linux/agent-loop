---
name: loop-team
description: Check project collaboration with $loop-team in Codex or /loop-team in DeepSeek Harness. Use on or off to set it. Only Codex supports on 2.
---

# Project collaboration

Confirm the intended project from the request and effective guidance. Keep the setting local to that root, even if another project's index links here. Ask if the target is ambiguous.

Use the current project and this installation's `../../SKILL.md`, `../../references/runtime.md` and `../../references/design.md`. Follow **Project collaboration** in `../../references/project-guidance.md` with the trusted `../../scripts/loop.py`. The project receiving the command owns the setting.

- `$loop-team`, `/loop-team` or a status question is read-only. Report the saved preference, any known project limit and session limitations. Quotes, examples, unsupported arguments and one-task requests never change settings.
- Only in Codex, `$loop-team on 2` requests collaboration with at most two concurrent subagents per session, excluding the lead. Follow the project limit instructions before enabling, even when already on. Preserve stricter limits. Never silently fall back to plain `on`.
- `$loop-team on` or `/loop-team on` (开启) keeps the current host limit. `$loop-team off` or `/loop-team off` (关闭) removes the standing request. Neither changes native limits.
- In DeepSeek Harness use `--host dsh` for checks and board refreshes. Reject any numeric request including `/loop-team on 2` without edits or a refresh. Explain that the host manages the limit. Never substitute an uncapped request or change another host's settings.

After verifying a requested setting, refresh an existing dashboard with `board --if-present` as described in `../../references/work.md` unless asked to skip it. Do not start project work.

Reply briefly. Distinguish a saved setting from actual delegation and report any refresh failure separately.
