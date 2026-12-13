---
name: loop-check
description: Diagnose Agent Loop project progress, blockers and the next decision when the user asks for a status check.
---

# Check project status

Set `$LOOP` to the absolute path of `../../scripts/loop.py` and `$PROJECT` to the target project root. Run this helper directly.

```sh
python3 -B "$LOOP" check --root "$PROJECT"
```

For a specific task, append `--task T001` using its displayed ID. Narrow by `--work ID` or `--feature DIRECTORY` as appropriate. Use `matches` for the lookup. Distinguish each owner when multiple records match. Never attribute current outcomes to a historical task. Use `--memory QUERY` for a relevant topic. Check sources and freshness before drawing conclusions. `legacyKnowledge` contains leads from original or imported records, not standing grants. Use `--history` for the imported snapshot.

Keep the check read-only. Summarize verified progress, gaps, warnings and the next action or decision. Flag relevant `guidance` issues with the affected file. When asked about startup, report outstanding `reviewSections` separately from the introduction. Detection alone cannot prove a session loaded the controller. Do not resume work, run tests, repair files or refresh a dashboard as part of this check.

If evidence conflicts or a follow-up requires a workflow decision, consult `../../SKILL.md` and its required references from this checkout.
