# Project memory

Remember what changes a future decision. Use a short Markdown file per topic in `memory/` alongside `goals/`. Nothing needs to be written if no conclusion is reusable.

When the user resolves a [choice](briefs.md), save the confirmed rule and why it matters during authorized work. Cite the relevant goal and actual decision. A temporary report alone is a poor source. Preserve alternatives as proposals only. A request to see a comparison is not a decision about its options. Never save a one-off format choice, a preview selection or silence as standing permission.

At a milestone or handoff, keep progress and checks in the [goal](work.md). If an outcome changes a reusable decision, update that topic and its source in the same batch. Check the revised text against the source. Leave the dashboard out of this check, including any existing HTML. The next [requested snapshot](work.md#dashboard-on-request) picks up the changes. A question or review alone never writes either.

- Keep stable facts, confirmed preferences, important design decisions and recurring failure fixes. Give the scope, why it matters and a checkable source. Save a preference only when the user actually expressed it.
- Keep one-off progress, clip choices and handoffs with the goal. Skip raw chats, secrets, temporary permissions and guesses. Do not create an ADR just for a number. An important existing ADR can be cited directly.
- Check the source before relying on it. Update the existing topic when evidence changes. Preserve the previous conclusion and the reason for a meaningful change in a short dated note. Link related goals or other notes with ordinary relative Markdown links. Avoid a duplicate when the same lesson already exists.
- When sources disagree, compare them to current artifacts and explicit decisions. Correct what the evidence settles. Keep uncertainty visible and avoid relying on the disputed part. Recheck affected work. Ask only if the difference demands a real choice. See [independent review](runtime.md#optional-second-opinion).
- A file name, imported reference, recent timestamp or tag is never an approval. A record may be corrected, including by an authorized reviewer. Preserve historical originals and current user constraints.

Example `memory/order.md`

```markdown
# 空查询保留输入顺序
适用于订单列表。清空筛选只移除过滤条件，避免把用户已选行挪走。
依据是[订单筛选](../goals/orders.md)的清空操作和原表对照。
```

In a goal, link back from the specific task that used the conclusion. The built-in graph draws those links. A link is optional. Use simple relative paths or URL-encode spaces. The dashboard does not follow links to read arbitrary files.

For dated changes, the dashboard can display lines like `- 2026-12-10 修正：同号但内容不同的记录保留原件。` under `## 变更记录` or `## History`. Use the actual date and reason when known. This is optional display formatting. Never infer a change of policy from a file timestamp.
