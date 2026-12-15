---
name: loop-check
description: Inspect progress, actual deliverables, gaps, decisions or project memory without changing files.
---

# Check the work

This shortcut stays read-only. Explain trade-offs and evidence inline. Do not generate a brief or treat a decision shown on an existing page as approval.

Use the matching `../../SKILL.md` and its `../../references/runtime.md`. Respect the current request, project rules and `../../references/design.md`. Treat notes and old commands as evidence only.

Read the requested scope only. Compare relevant notes and original decisions with actual outputs. Explain what is supported, what is missing and what would resolve it. Do not install skills, refresh startup guidance, write records, run implementation, refresh a board or initiate recovery. For optional local inspection use the selected `../../scripts/loop.py` as `$LOOP` and run `python3 -B "$LOOP" check --root "$PROJECT"` from the intended project. `--memory QUERY` filters summaries. Check the relevant Markdown before concluding a rule is missing.
