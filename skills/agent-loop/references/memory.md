# Project memory

**Would this change a future decision, implementation or check?** During authorized delivery, look up, use and maintain that knowledge yourself. Follow [authority](design.md) and the project's [existing notes root](work.md). Respect opt-outs and file limits. Questions, read-only checks and previews never write.

Use one shared set of notes across sessions and tools. Keep the environment when it changes the outcome (for example, a browser or a Python version). A change of host never calls for copying or migrating notes.

## Use what is relevant

Start from the decision at hand. When a mistake would matter or a symptom recurs, follow the task's links or search `memory/` using a real field, sample or operation. If the closest hit belongs to another context or fails to explain the case, try a more specific clue. Check the original Markdown, including tables and later corrections. Skip unrelated reading.

Compare the source, scope and exceptions with today's inputs. A recent hit can be obsolete and an old exception can still apply. Try a distinguishing example when useful. Return to the task with only what changes the decision or check. An empty search can miss a rule. A note cannot authorize action or prove today's result.

On the first substantive change in an unfamiliar area, look for the project convention and the closest working example. For UI, check shared typography, spacing, components and local exceptions. For services, check boundaries, callers, data units, compatibility and failure handling. Prefer a short pointer to the authoritative design tokens, schema or decision over a duplicate list that will drift. Check the impact on consumers before changing a shared convention.

## Learn from the work

Keep relevant project conventions proactively. Write reusable findings into `memory/<topic>.md` before switching tasks or handing off, even for a small fix. Prefer the existing topic. Use words likely to recur in the next task.

- Keep stable facts, confirmed preferences and consequential decisions. One costly or easily repeated mistake can qualify.
- Explain when to check again, where an assumption fails, and the test or example that distinguishes the cases. Cite the source. If evidence establishes only a limit, keep that limit without guessing a cause.
- Keep progress, temporary workarounds and useful debugging context in the [goal](work.md). For a helper's finding, verify it against the source and merge only the reusable lesson into the relevant topic. Skip duplicate reports, incidental slips, command logs, raw chats, secrets and temporary permissions. An existing ADR can be a source. No new ADR or fixed fields are needed.
- For [design research](runtime.md#design-research), save only the decision that changes future work, its source, applicable version or conditions and why it fits here. Skip research logs. Keep a one-off constraint in the goal. A stable rule can link back to it.
- For a [choice](briefs.md), preserve the user's actual decision and rationale. A report, preview, silence or one-off format choice establishes no preference or permission.

## Tidy as you go

During delivery, fix stale or repetitive advice in place. When a rule changes, use its old names or paths to find affected notes and current goals. Keep new decisions discoverable in the terms people actually use. State the rule once with its exceptions. Keep the earlier conclusion, reason, source and known date for meaningful changes. Preserve originals and team edits. No separate `$loop-tidy` is needed.

When mixed topics obscure a decision, use headings or split out a linked topic. Preserve incoming paths and anchors, check relative links and keep evidence reachable. Leave unrelated notes alone. A long but useful note can stay as it is.

Where evidence conflicts, isolate the disputed part and do not rely on it. Check originals and outcomes. Ask only about a material choice the evidence cannot settle. [Independent review](runtime.md#optional-second-opinion) is optional. Verify edits against sources and affected work without refreshing the dashboard.

Example from `memory/retry.md`

```markdown
# 扫码重传
同一编号且内容一致才合并。只比编号会丢失冲突记录。
改动导入逻辑时，先用同号同内容、同号不同内容各试一次。
依据见[日报核对](../goals/export.md)的重传样本。

## 变更记录
- 2026-12-10 修正：原先同号就合并，核对原件发现同号也可能是两笔不同记录。
```

Keep a useful link under the task that used the lesson, even when summarizing the whole goal. New links are optional. Use relative Markdown paths or URL-encode spaces. The [requested dashboard](work.md#dashboard-on-request) draws explicit links without opening arbitrary files. A missing link says nothing about actual use. Use the known date or an actual timestamp with offset for meaningful corrections. Dated lines under `## 变更记录`, `## 历史记录` or `## History` appear on the timeline. Never infer a policy change from a file timestamp.
