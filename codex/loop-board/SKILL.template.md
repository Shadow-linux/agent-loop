---
name: loop-board
description: Generate or refresh an offline, read-only Agent Loop dashboard for the current project.
---

# Show the project dashboard

Set `$LOOP` to the absolute path of `../../scripts/loop.py` and `$PROJECT` to the target project root. Run this helper directly.

```sh
python3 -B "$LOOP" board --root "$PROJECT"
```

For a requested view, append `--view` with one of `overview`, `tasks`, `needs`, `memory` or `tidy`. Write only the local, read-only HTML snapshot. Never start work, apply proposals, serve the page or publish it.

On success, verify the file exists and return a clickable Markdown link using the exact absolute `board` path from the JSON. Use the returned `url` to preserve a requested view or escape special path characters. On failure, explain the blocker without inventing a link.

Only if the user asks to resolve conflicting records or act on the snapshot, follow `../../SKILL.md` and its required references from this checkout.
