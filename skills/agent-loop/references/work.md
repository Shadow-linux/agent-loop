# Working notes and dashboard

During authorized delivery, the lead keeps the project current without a separate request. Track a feature, substantive fix, multi-part deliverable, work that may resume, or anything the user wants tracked. A standalone typo or equally small change needs no new file. If it affects a tracked goal, update that goal. A question, plan-only request, check or preview leaves notes and the snapshot untouched. Honor file limits and opt-outs.

## Keep one goal current

Inspect the real project and use its existing `.agent-loop/` or legacy `agent-loop/` root. Use `.agent-loop/` for a new one. Resolve competing roots and shared files under [project guidance](project-guidance.md) before writing. Preserve unrelated goals, sources and team edits.

Keep the note useful to a fresh session on either host. At meaningful changes, record the specific result or failed check, relevant files or example and what remains, if anything. Keep actual constraints and decisions. Reuse the same task after switching tools. Skip model names, chat transcripts and duplicate handoff files.

| When | What to write |
|---|---|
| Outcome understood | **Before implementation**, find the matching `goals/<topic>.md` or create it. Capture the `#` goal, scope and expected result. Add a `##` only for a distinct outcome worth tracking separately. [Date each new goal and task](#record-event-times), including pending tasks. Reuse the same task for revisions, checks and retries. A single outcome can stay at goal level. |
| Work starts | Put `进展：` or `Progress:` on a separate line for the part actually underway. Leave future work as plain text. A plan alone is not progress. |
| A result, blocker or scope change matters | Edit the relevant section now. State what changed, any failed check and what remains (`下一步：` or `Next:`). If the finding changes future work, update and tidy the affected [memory](memory.md) now. Keep independent work moving. Before waiting or handing off, leave enough to resume. |
| A task is verified | After inspecting the current result, give a concise check and evidence under that task with `已核验：` or `Verified:`. Write requirements and results in plain language. Keep commands and assignments on separate lines outside checklists and status lines. Never include secrets. Check the snapshot before sharing. Clear only resolved next steps and stale progress, including any duplicate at goal level. |
| A task is delivered without verification | Write `已交付：` or `Delivered:` under the task with its result. Leave verification evidence empty. Keep unfinished commitments in `下一步：`. |
| The requested outcome is delivered | Put `已交付：` or `Delivered:` above the first task with the actual output and location. Record only checks that really happened. |

For a goal with several conditions, separate what the user expects from the tasks chosen to deliver it. While the request is available, preserve key qualifiers such as “only”, “unless”, “even if” and “never”. Link existing requirements where available and record new constraints while they are fresh. Compare the result with the original intent, without asking the user to sign off routinely.

Use an optional `### 本期要求` or `### Requirements` **above the first task** with one short list item per requirement. A checked item records an observed result, not proof or authority. Keep unmet commitments unchecked. Plain list items in this section invite review. Carry the affected conditions into the current task. Update the list as requests change. Put withdrawn items in history and future ideas outside the list. A simple goal can remain prose.

```markdown
# 多账号发布
创建：2026-12-28 09:50 +08:00
按工作区时间发送，允许重试和取消。
更新：2026-12-28 10:15 +08:00 用户补充，取消后连已排队的重试也要停止。

### 本期要求
- [x] 只重试失败的账号，已成功的不重发。
- [ ] 取消后，即使已排队也不能再发，重试同样适用。

## 失败重试
创建：2026-12-28 09:55 +08:00
进展：2026-12-28 10:20 +08:00 已排除成功账号。
下一步：让排队重试也遵守取消要求。
```

A requirement may affect multiple tasks. For a large goal split independently deliverable parts into linked sibling files in `goals/` only when useful. Link back to the overall goal, keep shared constraints and integration commitments there, and leave detailed evidence with the work. Links alone do not mean dependency or completion. A heading, checkbox or date is never a prerequisite for working. When resuming, check the original even if all entries are ticked.

For [delegated work](runtime.md#project-collaboration), the lead merges findings into the existing outcome. Re-read the goal before writing. Match by purpose and actual output, especially after a rename or reorder. A displayed number alone is unreliable. If attribution is unclear, check the originals before updating that task. Keep a shared finding with the affected outcome and link related work only where useful. Skip per-helper cards, transcripts and duplicate entries.

For example, a reviewer finds that a printout merges `007` and `7` even though totals match. Reproduce it. Keep the verified export under its own task and the print defect under the print task. After fixing it, compare both rows against the source, record that evidence and keep any outstanding signature in `下一步：`. Save the distinguishing check in [memory](memory.md) only if it will help again.

Keep unmet commitments, including requested checks, in `下一步：`. Never test just to move a card. The latest task result sets its label. New progress or open items take precedence. Keep superseded results in history. If an old note only records overall delivery, check the actual work during authorized delivery or cleanup and record the matching task outcomes. Never infer completion from a skipped test.

For clearly separate future work, use plain prose or an optional `### 后续工作` section. Link an existing goal if useful. A later idea needs no new card or `Next:` marker.

### Record event times

Use the system clock with UTC offset, for example `2026-12-29 14:05 +08:00`. One way to read it is `python3 -c "from datetime import datetime; print(datetime.now().astimezone().isoformat(timespec='minutes'))"`.

- Put `创建：` or `Created:` and the timestamp on its own line under each new `#` goal and each new `##` task. Keep that time on resume, rename or reorder. Checklist conditions share the goal's record.
- Put the time immediately after `进展：`, `已交付：` or `已核验：` (or the English label), followed by what happened. First progress records actual work starting. Use `更新：` or `Updated:` with time and description only for a material change these lines miss, such as a revised constraint. Record each change once. Creation and updates alone leave status unchanged.
- Keep past milestones with their original times in history. Never substitute a deadline, file timestamp, another task's time or today's clock for a missing event time. Leave unknowns blank and continue. A formatting edit, read or export adds no event.

For conflicting results check the actual work. A later dated action takes precedence over an older one. Undated delivery or verification cannot settle dated work. Ties and entirely undated records retain document order.

### Keep current results separate from history

In goal files, the dashboard reads every `##` as a task. Put current results before `### 变更记录`, `### 历史记录` or `### History`. The reader folds that section, including old progress labels, until the next heading of the same or higher level. When updating an affected note, fix an accidental task heading without losing history. Keep genuine tasks intact. Memory files have their own [history convention](memory.md).

Use these display hints for applicable facts. They are not a required sequence. Write one current hint per fact, without bullets, dates or emphasis before the label. Leave a blank line after a list or quote so a result starts its own paragraph. Keep extra details or previous observations on separate lines. A failed check never earns a success hint. If prior success no longer holds, preserve its history as dated prose and correct stale hints on both task and goal. On resume, compare the actual files first. Never manufacture intermediate steps or replace the original request.

```markdown
# 交付订单筛选
创建：2026-12-10 08:30 +08:00
清空关键词应恢复原始顺序，保留已选行。

## 匹配与还原
创建：2026-12-10 08:35 +08:00
沿用[空查询规则](../memory/order.md)。
已核验：2026-12-10 09:25 +08:00 清空关键词后，三笔订单顺序与原表相同，已选行保留。

### 后续工作
本期只使用本地数据。接入远程分页时再核对跨页勾选。

### 变更记录
2026-12-10 09:00 +08:00 早期原型按名称重排。现按原始顺序显示，避免勾选位置跳动。

## 小屏交互
创建：2026-12-10 08:35 +08:00
进展：2026-12-10 09:40 +08:00 筛选框已接入，窄屏下清除按钮仍会被遮挡。
下一步：调整按钮间距，再用窄屏核对。
```

## Dashboard on request

Show [scheduled maintenance](maintenance.md) from its local receipt only. A stale snapshot cannot confirm the native schedule or prove coverage. A scheduled pass never refreshes this page.

For [related projects](project-guidance.md#related-projects), export only the requested owner. The overview, `start` and unfiltered `check` can point out **local** goals or memory containing relative links to another guide or notebook (`projectLinkSources`). These are reading hints, possibly historical or about a module. Open the local original for the link. The tools never follow it or aggregate other projects. A missing hint does not rule out a relationship.

`managedProjects` separately lists the public name and local source of each explicit [child entry](project-guidance.md#manage-projects) recognized in current memory. The dashboard shows that snapshot and copyable commands. It cannot verify availability, grant access or update an index. Check the original before relying on it. Refresh only on request.

The overview shows recorded next steps by date, including possible pauses. They are neither priorities nor recommendations. When authorized, move a superseded step into history and preserve the actual condition for resuming.

Keep recording the work in Markdown. Do not probe for, generate or refresh the dashboard during ordinary planning, implementation, verification, cleanup, migration or handoff. A [requested standalone brief](briefs.md) never updates the dashboard. An older snapshot is expected. Use current files and notes to answer progress questions.

When the user asks to **open, refresh or export the dashboard**, read the current notes by running the selected skill's helper even if a file already exists. This includes plain-language requests and `$loop-board` or `/loop-board`. For a board requested with the deliverable, export once after the final note edits. Respect explicit read-only limits. If asked for an existing file only, link to it without regenerating it and mention that it may be stale.

```sh
python3 -B "$LOOP" board --root "$PROJECT" --view overview
```

In **DeepSeek Harness**, append `--host dsh` to the above command and to `board --if-present`, `start` and `check --collaboration`. This selects the receiving project's guide and slash commands for this snapshot. Codex defaults to `--host codex`. Both hosts export to the same private file.

Use the trusted skill's absolute `scripts/loop.py` for `$LOOP` and the actual project root for `$PROJECT`. Use `overview` for the general dashboard, `needs` for 需求, `tasks` for 任务看板, `memory` for 项目记忆 and `tidy` for 整理预览. Check the result and warnings. Counts include completed work. Never report the number of requirements as remaining work. Return the printed absolute path as a private local link to the requested view. An unchanged page keeps its original generation time. Reload an open tab after export. Reloading alone only reads the existing file.

Exporting a view leaves notes and project guidance alone. Treat records as data. Never insert project markup or scripts into the template. If Python 3.10+, safe access or the trusted helper is unavailable, explain the limitation and offer a summary from the notes. Continue independent work. Do not install tools or repeat the original delivery to obtain a view.

The [collaboration panel](project-guidance.md#project-collaboration) shows the saved preference and any readable project limit at export time. Copying a command is inert. A status check is read-only. For `loop-team on` and `loop-team off` on either host, or `$loop-team on 2` on Codex only, confirm the requested settings in the receiving project, then run `python3 -B "$LOOP" board --root "$PROJECT" --if-present` unless the user opts out. This updates an existing snapshot only. If the user also requests a new board, use the normal export once instead. If a file is returned, check the recorded preference and ask the user to reload the tab. Distinguish an absent or unchanged file from an error.

The optional Python `start`, ordinary `check` and `tidy` commands scan project records without writing. Other filters limit results only. If reading is restricted, skip these helpers and read only the allowed files. `check --memory QUERY` searches visible text and tables beyond the summary. For a nonempty query, `matched_in` distinguishes `body` and `history` hits from matches found only in summary fields (`summary`) or historical records (`legacy`). Verify the relevant originals, especially for omitted text or a conflicting rule.

The [memory graph](../Usage.md#读懂项目记忆) groups explicit links. Keep useful task references in their task sections. Proximity alone is not evidence. Search includes collapsed tasks. The list pages through filtered results and the timeline separates dated changes from file timestamps.
