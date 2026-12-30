---
name: loop-manage
description: Use $loop-manage in Codex or /loop-manage in DeepSeek Harness to list, add or remove one-way child links from the parent index. Start there, without scanning the tree.
---

# Manage child projects

Read the rules and parent index **before** exploring. Start with named files and the parent's project list. Never recursively list or search the workspace, even during initial discovery. Check only relevant candidates in scope.

Use this installation's `../../SKILL.md` and **Manage projects** in `../../references/project-guidance.md`. Respect scope in `../../references/runtime.md` and `../../references/design.md`. Work from the receiving **parent** project. This command manages its index only. Do not refresh guides, change settings, launch work, edit a child or add a backlink.

- `$loop-manage` or `/loop-manage` alone lists recorded projects and any obvious candidates separately. Questions, previews, quotes and unclear requests stay read-only.
- A single child path or unique project name, e.g. `$loop-manage ./products/social-app`, adds one verified entry. Repeating it changes nothing.
- `$loop-manage remove ./products/social-app` removes just the matching entry. Preserve the project, other references and history. An empty index needs no follow-up question. In Harness use `/loop-manage remove ./products/social-app`.

Re-read the parent entry after an edit. Report the actual result, source and any uncertainty briefly. If useful, read the local snapshot data with `../../scripts/loop.py` `check` (`--host dsh` in Harness). Never infer a live child or permission from a snapshot.
