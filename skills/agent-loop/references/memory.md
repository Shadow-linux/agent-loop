# Project memory

**Would this change a future decision, implementation or check?** During authorized delivery, look up, use and maintain that knowledge yourself. Follow [authority](design.md) and the project's [existing notes root](work.md). Respect opt-outs and file limits. Questions, read-only checks and previews never write.

Use one shared set of notes across sessions and tools. Keep the environment when it changes the outcome (for example, a browser or a Python version). A change of host never calls for copying or migrating notes.

During an authorized [maintenance pass](maintenance.md#scheduled-pass), including the immediate tidy, keep this same evidence standard. Use only the guarded editor on existing notes. Skip a change when the original is uncertain or in use.

## Project links

Keep each project's decisions, implementation details, exceptions, tasks and progress in that project. A parent owns its own coordination decisions. For another project's work, even when asked to tidy the index, keep only the project, why it matters and a relative Markdown link. Point directly to the owning memory or goal and section when known, or to its effective project guide for general orientation. No copied rule, status, second card or automatic backlink. Update an index only within scope. Preserve unrelated entries and historical decisions.

For example, from a workspace's `.agent-loop/memory/projects.md`:

```md
订单服务的接入见[项目入口](../../services/orders/AGENTS.md)。
对账格式查[原始约定](../../services/orders/.agent-loop/memory/export.md#格式)。
剪辑交付见[字幕规范](../../../film%20cut/agent-loop/memory/captions.md#字幕规范)。
```

Reuse the existing index. A new file or special schema is unnecessary. On recall, check the [actual owner](project-guidance.md#related-projects) and current source. If a local copy conflicts, report the discrepancy and correct only what is authorized. An index-only request never changes the source.

Preserve [explicit one-way child entries](project-guidance.md#manage-projects) during cleanup. Never promote a reference to management, mirror an entry in the child, or silently drop an unreachable project. A relationship belongs only in the parent's current index.

## Use what is relevant

Start from the decision at hand. When a mistake would matter or a symptom recurs, follow the task's links or search `memory/` using a real field, sample or operation. If the closest hit belongs to another context or fails to explain the case, try a more specific clue. Check the original Markdown, including tables and later corrections. Skip unrelated reading.

Compare the source, scope and exceptions with today's inputs. A recent hit can be obsolete and an old exception can still apply. Try a distinguishing example when useful. Return to the task with only what changes the decision or check. An empty search can miss a rule. A note cannot authorize action or prove today's result.

On the first substantive change in an unfamiliar area, look for the project convention and the closest working example. For UI, check shared typography, spacing, components and local exceptions. For services, check boundaries, callers, data units, compatibility and failure handling. Prefer a short pointer to the authoritative design tokens, schema or decision over a duplicate list that will drift. Check the impact on consumers before changing a shared convention.

## Learn from the work

Keep relevant project conventions proactively. Write reusable findings into `memory/<topic>.md` before switching tasks or handing off, even for a small fix. Prefer the existing topic. Use words likely to recur in the next task.

- Keep stable facts, confirmed preferences and consequential decisions. One costly or easily repeated mistake can qualify.
- Explain when to check again, where an assumption fails, and the test or example that distinguishes the cases. If evidence establishes only a limit, keep that limit without guessing a cause.
- Keep progress, temporary workarounds and useful debugging context in the [goal](work.md). For a helper's finding, verify it against the source and merge only the reusable lesson into the relevant topic. Skip duplicate reports, incidental slips, command logs, raw chats, secrets and temporary permissions. An existing ADR can be a source. No new ADR or fixed fields are needed.
- For [design research](runtime.md#design-research), save only the decision that changes future work, its source, applicable version or conditions and why it fits here. Skip research logs. Keep a one-off constraint in the goal. A stable rule can link back to it.
- For a [choice](briefs.md), preserve the user's actual decision and rationale. A report, preview, silence or one-off format choice establishes no preference or permission.

When a lesson forms, changes or stops applying, add one line under `## 变更记录` with the [event time and offset](work.md#record-event-times), what changed and a traceable source. Name or link the decision, sample, task or artifact. A new topic may also have a `创建：` line for the note itself. A read, reformat or move adds no decision. Preserve the original precision of older sources. Leave unknown times unknown.

## Tidy as you go

During delivery, fix stale or repetitive advice in place. When a rule changes, use its old names or paths to find affected notes and current goals. Keep new decisions discoverable in the terms people actually use. State the rule once with its exceptions. Keep the earlier conclusion, reason, source and known date for meaningful changes. Preserve originals and team edits. No separate `$loop-tidy` is needed.

When mixed topics obscure a decision, use headings or split out a linked topic. Preserve incoming paths and anchors, check relative links and keep evidence reachable. Leave unrelated notes alone. A long but useful note can stay as it is.

Where evidence conflicts, isolate the disputed part and do not rely on it. Check originals and outcomes. Ask only about a material choice the evidence cannot settle. [Independent review](runtime.md#optional-second-opinion) is optional. Verify edits against sources and affected work without refreshing the dashboard.

Example from `memory/retry.md`

```markdown
# 扫码重传
同一编号且内容一致才合并。只比编号会丢失冲突记录。
改动导入逻辑时，先用同号同内容、同号不同内容各试一次。

## 变更记录
- 2026-12-08 10:15 +08:00 形成：[日报核对](../goals/export.md)的重传样本显示同一笔扫码会重复上报，先按编号合并。
- 2026-12-10 15:30 +08:00 修正：[日报核对](../goals/export.md)新增同号不同商品的原件，改为同时比对内容。
```

Keep a useful link under the task that used the lesson, even when summarizing the whole goal. New links are optional. Use relative Markdown paths or URL-encode spaces. The [requested dashboard](work.md#dashboard-on-request) draws explicit links without opening arbitrary files. A missing link says nothing about actual use. Dated lines under `## 变更记录`, `## 历史记录` or `## History` appear on the timeline. Never infer a policy change from a file timestamp.
