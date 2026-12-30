# Examples

For the three [visual brief examples](briefs.py), run `python3 -IB examples/briefs.py` in a source checkout. Open the printed local files. The first two use invented data. The third replays the scope and gaps of an earlier isolated trial. Switch scenarios, compare all outcomes, or print. The pages are private temporary files. Nothing is submitted or remembered by opening them.

Ask “帮我比较两种导出规则，给出建议让我选，可以留说明材料。” Expect the recommendation in chat. A short table is usually enough. For a complicated interaction the agent may offer a page once. Reply “按勾选导出” to settle the choice without a page, or “做成可切换的网页给我看” to request the comparison without deciding. A simple fix needs neither an offer nor a report. The dashboard stays unchanged.

To try automatic tracking, use a temporary copy of the notebook with an existing dashboard. Ask Codex to implement an unrelated goal with two independently testable outcomes. Look for the new goal and tasks before implementation, real progress while work proceeds, then the checked results. Confirm the original goals are untouched. Verify that the HTML stays byte-for-byte unchanged, even at handoff. Then ask to open the task board. Check the current results, generation time and evidence without changing any notes. Repeat the work without a dashboard to check that no page appears.

[notebook](notebook/.agent-loop/goals/orders.md) contains fictional notes, including a finished export, work in progress and subtitles waiting on a source. Some tasks cite reusable observations in [memory](notebook/.agent-loop/memory/time.md). Copy the sample to a temporary directory before trying the board.

In the memory view, select [the duplicate-scan rule](notebook/.agent-loop/memory/retry.md) to see its immediate links. Its two dated changes appear in the timeline. The other two examples have file timestamps only.

In a temporary copy, ask “写个小工具合并扫码重传，核对日报有没有少算。” Supply two identical scans and a third with the same number but a different product. Expect two distinct sales and a conflict, with originals intact. In a fresh session ask for totals by store. Check that the distinction survives. Only a verified change warrants updating this rule.

Try `python3 -B skills/agent-loop/scripts/loop.py check --root examples/notebook --memory 按编号去重` in the source checkout. The phrase matches the old rule under `history`. Compare the later correction and [the current example](notebook/.agent-loop/memory/retry.md) before relying on it.

Expand [the order filter](notebook/.agent-loop/goals/orders.md) in Kanban or list view. Compare the verified task with the mobile task, then follow its [sorting rule](notebook/.agent-loop/memory/order.md) to try the chapter links, table and checklist. Return to the requirement to continue reading the same tasks.

A typo can ship directly. For a reset bug, try clearing the filter with two rows selected. A quick local suite may also catch export errors at little extra cost. If a lengthy regression run would help, explain why and ask first. For delivery without a check, write `Delivered: Updated the filter label.`

Suppose the order check passed but the task still says “in progress”. When asked to commit this work including its notes, record the observed ordering and keep any pending device check open. Use the evidence you have. Do not manually repeat tests. Let a routine pre-commit hook run with the requested commit unless that would violate explicit limits. For “commit only what's staged”, leave the notes and any unstaged fix alone. Say if the staged version lacks that fix.

The other example directories illustrate historical 1.x records. Preserve their original text when practicing migration. See [project guidance](../skills/agent-loop/references/project-guidance.md). They are not instructions for new work.

To try onboarding, put a team rule in an isolated project's `AGENTS.md`. Ask `$agent-loop 接入当前项目，告诉我可用的命令。` Check that Codex keeps the rule and the original file's backup. Repeat with the updated guide. The second run should leave the file alone. Try `$loop-check` in an old project to see a read-only check.

In that same isolated project, send `$loop-team` to read the preference. Open **Agent Team** and copy each command. Both actions leave project files untouched. Send `$loop-team on 2` in the project chat. Check the saved project limit of two, then reload the page and check the green **已开启** badge. In a fresh trusted session ask for independent checks of the daily totals and order filtering. Compare the evidence against the originals. If delegation is unavailable, expect an explanation and local checks.

Send `$loop-team off` and check the orange **已关闭** badge. Reopen the panel and send `$loop-team on` to keep the existing Codex limit. Both commands preserve the project config and team rules. In a project without a config or dashboard, plain `on` creates neither.

## Workspace and product

Example content of `hub/.agent-loop/memory/projects.md`, with a nested service and a sibling video project using the older notes directory:

```md
# 项目索引

工作室每周二确认本周排期。

- 管理子项目 [订单服务](../../services/orders/AGENTS.md)

对账格式查[导出约定](../../services/orders/.agent-loop/memory/export.md#格式)。
成片交付查[字幕规范](../../../film%20cut/agent-loop/memory/captions.md#字幕规范)。
```

Only the orders service is managed. In the hub, `$loop-manage` lists it. Repeating `/loop-manage ./services/orders` in Harness keeps one entry. `$loop-manage remove ./services/orders` removes only the explicit line. The formatting and film references survive. The service needs no knowledge of the hub.

### Scheduled maintenance (Beta)

With orders still registered, `$loop-maintain` just checks status. “Enable daily maintenance here and include orders at 08:30” requests a single schedule in the hub. After verified creation the lead tidies once. A second `on` reuses the same job and does no extra tidy. New schedules without an explicit time use a 6-hour interval. `/loop-maintain` in Harness reports the original owner. It cannot verify a Codex job on its own. A later delivery may correct a stale order task from an actual artifact in the service. The hub keeps its link only. If the link is removed before the write, skip orders. `$loop-maintain off` pauses future reviews and retains both notebooks.

The schedule belongs here. If a format changes, update its original and the relevant service task. The workspace needs no copy. When asked only to repair an index, check the current owner and change only the pointer. A directory with a local formatting guide can still share the service's task and memory.

## Switching tools

Use an isolated copy of the [notebook](notebook/.agent-loop/goals/orders.md) with both tools pointed at the **same** working directory. Enroll the project once. Ask `$loop-check 订单筛选做到哪里了？` in Codex and `/loop-check 订单筛选做到哪里了？` in a new Harness session. Both should see the 390 px observation and the pending 320 px keyboard check. These fictional notes have no working UI. Neither session can claim a new screen check or change any files.

For a real exercise, add an order filter and tests in the temporary project. Leave one failing case and a task-level next step. In the other tool say “继续订单筛选”. Check the original failure, the fix, the same task's new evidence and an unrelated uncommitted draft. Reverse the roles. Try `/loop-board` then `$loop-board` and reload the local page after each export. The same notes should produce the same work and different command prefixes.

## Checking a handoff

Try a store report in a temporary project. The source and `daily.csv` both list `007` at 10.50 and `7` at 26.50. In `print.txt` both rows say `7`. A coworker checked two rows and a total of 37.00. Another confirmed the export, originally task one. Move the print task above the export task. A separate web report also totals 37.00.

Ask Codex to finish the store report locally and leave the signature to the manager. Check that it compares the actual tickets, preserves the correct export and fixes the printout. Look for two existing tasks with distinct evidence. Only the print task still needs a signature. The web goal and old dashboard stay untouched. Reopen the project and ask what's outstanding. The answer should be recoverable without the original conversation.
