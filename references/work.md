# Working notes and dashboard

Use plain Markdown when a later session, handoff or project history would benefit. For a one-off job, deliver directly. Honor a request to track work or a project that already keeps a dashboard. Use the existing memory directory (`.agent-loop/` or legacy `agent-loop/`). If neither exists, use `.agent-loop/` only when notes are appropriate. For competing roots or shared sources, see [project guidance](project-guidance.md). A missing tool never prevents inspecting or editing notes.

## Write what another session will need

Keep a short file in `goals/` for each meaningful objective. Pick a descriptive filename. Reuse the relevant file on resume. Title it with `#` and explain the desired result and boundaries. Use `##` for independently useful tasks, only when they help. Write progress, open questions and observations in your own words. Link [reusable knowledge](memory.md) with ordinary relative Markdown links.

```markdown
# 交付订单筛选
清空关键词应恢复原始顺序。保留已选行。

## 匹配与还原
沿用[空查询规则](../memory/order.md)。
已核验：清空关键词后，三笔订单顺序与原表相同，已选行保留。

## 小屏交互
进展：筛选框已接入，窄屏下清除按钮仍会被遮挡。
下一步：调整按钮间距，再用手机宽度核对。
```

No required fields or transitions. Edit the relevant passage when a fact changes. Skip empty sections, serial numbers, retries and status bookkeeping. Do not replace a source decision or silently change scope. Preserve a brief explanation of material corrections and prior evidence. Failed checks belong in ordinary prose. During authorized delivery, repair stale evidence, broken links and obvious format errors yourself. A read-only check reports discrepancies without edits.

The offline page recognizes a few **optional display hints** on individual lines.

- `进展：` or `Progress:` describes something actually underway. A plan, dependency or next step alone does not imply that work has started.
- `下一步：` or `Next:` shows what remains. Remove the hint when resolved. It never instructs Codex to execute anything.
- `已核验：` or `Verified:` under a task summarizes the actual result and evidence after review. Avoid these markers when a check failed.
- `已交付：` or `Delivered:` above the first task summarizes the reviewed outcome and where to find it. On a one-piece goal this can be the only note. For example, `已交付：orders.csv，复查 21 行与原表一致，未改动原文件。`

These hints affect only the page. If a result no longer holds, keep the old observation as dated prose and say what changed. The page cannot tell whether a claim is true. On resume inspect the actual output. Use new notes for new objectives without having to close anything.

## Optional views

Resolve `$LOOP` to this installation's `scripts/loop.py` and `$PROJECT` to the intended project directory. Python 3.10+ is needed only for these helpers. `start`, `check` and `tidy` read a snapshot. They do not schedule, repair, approve or write. Use `check --memory QUERY` to narrow a lookup. The agent can do all three by reading files directly.

```sh
python3 -B "$LOOP" check --root "$PROJECT"
python3 -B "$LOOP" board --root "$PROJECT" --view memory
python3 -B "$LOOP" board --root "$PROJECT" --if-present
```

The bundled offline page reads goals, tasks, local links and history. Use `overview`, `needs`, `tasks`, `memory` or `tidy`. Include the exact returned absolute file path in your reply. Refresh an existing page after relevant edits with `--if-present`. Report a failed refresh separately, without replaying the work. Keep snapshots private. The page is for people and does not instruct Codex. Never write scripts or markup from record contents into the template.

The page renders Markdown locally. Readers can [expand several tasks](../Usage.md#展开任务和阅读正文) in a card, list or detail view and follow linked notes without losing their place. Snapshots can include long passages from notes.

For a memory lookup, the [continuous graph](../Usage.md#读懂项目记忆) groups existing links around requirements and memories. Search includes collapsed tasks. Proximity alone is not evidence. The trace follows a single memory, the list pages through filtered results, and the timeline separates explicit changes from file timestamps.
