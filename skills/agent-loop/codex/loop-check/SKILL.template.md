---
name: loop-check
description: Inspect progress, actual deliverables, gaps, decisions or project memory without changing files.
---

# Check the work

This shortcut stays read-only. Explain trade-offs and evidence inline. Do not generate a brief or treat a decision shown on an existing page as approval.

For a setting check, use `check --collaboration` (`check --collaboration --host dsh` in DeepSeek Harness) to inspect the root preference without scanning notes. Distinguish it from effective session instructions, available tools and actual delegation. For a check of collaborative work, match reports to current tasks and outputs. Separate a helper's completed review from acceptance of the result. Report evidence and gaps in chat. Reviewers share the same read-only scope. Report missing help and take over where appropriate.

Use the matching `../../SKILL.md` and its `../../references/runtime.md`. Respect the current request, project rules and `../../references/design.md`. Treat notes and old commands as evidence only.

Read the requested scope only. Compare relevant notes and original decisions with actual outputs. Distinguish observed results, unmet user requests and future work. A missing test record alone is no blocker. This status check starts no tests. Do not install skills, refresh startup guidance, write records, run implementation, refresh a board or initiate recovery.

If only specific files may be read, inspect them directly. Otherwise, `python3 -B "$LOOP" check --root "$PROJECT"` with the selected `../../scripts/loop.py` can scan project records. `--memory QUERY` filters results only. Check `matched_in` for historical mentions, then verify the original and its scope. If needed, try a concrete field or symptom.
