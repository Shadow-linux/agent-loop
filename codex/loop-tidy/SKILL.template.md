---
name: loop-tidy
description: Preview template updates, history cleanup and memory reconciliation for an Agent Loop project.
---

# Preview project maintenance

Distinguish ordinary work logs from reusable facts. Identify outdated proofs, conflicting versions and unused candidates. Consult `../../references/memory.md` for update rules only when relevant.

For an explicit migration preview, follow `../../references/project-guidance.md`. Preview the historical index and startup guidance separately. Never apply a migration from a tidy request.

Set `$LOOP` to the absolute path of `../../scripts/loop.py` and `$PROJECT` to the target project root. Run this helper directly.

```sh
python3 -B "$LOOP" tidy --root "$PROJECT"
```

Keep this preview read-only. Explain which templates, history or memory records may need attention, why, and what could change. Include `guidance` issues when reviewing startup instructions. Preserve local rules and surface overrides separately. Never apply, archive, delete or rewrite anything through this shortcut.

For conflicting records or a later request to apply changes, follow `../../SKILL.md` and its required references from this checkout. Preserve all applicable Human Gates.
