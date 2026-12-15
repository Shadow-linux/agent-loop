# Project memory

**Would this change a future decision, implementation or check?** During authorized delivery, look up, use and maintain that knowledge yourself. Follow [authority](design.md) and the project's [existing notes root](work.md). Respect opt-outs and file limits. Questions, read-only checks and previews never write.

## Use what is relevant

Before choosing a method, and when a familiar symptom returns, follow relevant task links and search the topic or symptom in `memory/`. Check the original Markdown even when a summary misses it. A table or a later paragraph may hold the answer. Compare the source with today's scope and artifacts. Apply a matching lesson, for example by trying its counterexample first. A note cannot authorize action or prove today's result.

## Learn from the work

When evidence settles something reusable, update the existing `memory/<topic>.md` promptly, before switching tasks or handing off. Start a short topic only if none fits. This applies even to a small fix that needs no new goal.

- Keep stable facts, confirmed preferences, consequential decisions and lessons from mistakes. A single costly or easy-to-repeat error can qualify. If a correction changes how the team should work, capture it without waiting to be told to remember.
- For a failure, explain where the assumption breaks, what demonstrated it and what to do or check next time. Cite the source, such as a reproducer, project test, explicit decision or relevant goal. If the evidence only disproves an assumption, record just that limit when useful. Leave theories out.
- Keep progress, temporary workarounds and useful debugging context in the [goal](work.md). Skip incidental slips, command logs, raw chats, secrets and temporary permissions. An existing ADR can be a source. No new ADR or fixed fields are needed.
- For a [choice](briefs.md), preserve the user's actual decision and rationale. A report, preview, silence or one-off format choice establishes no preference or permission.

## Tidy as you go

As soon as you find conflicting, stale or repetitive guidance during delivery, reconcile the affected notes. No need to invoke `$loop-tidy`. State the current rule once, distinguish different scopes and replace stale advice with the supported conclusion. For a meaningful change, keep a short explanation with the earlier conclusion, source and date if known. Preserve originals, team edits and valid links. Leave unrelated topics alone. Reusing an unchanged lesson needs no edit.

Where evidence conflicts, flag only the disputed part and do not rely on it. Check the originals and relevant outcomes. Ask only about a real choice the evidence cannot settle. An [independent review](runtime.md#optional-second-opinion) can help. Re-read edited notes against their sources and recheck affected work. Never regenerate the dashboard just to check notes.

Example from `memory/retry.md`

```markdown
# 扫码重传
同一编号且内容一致才合并。只比编号会丢失冲突记录。
改动导入逻辑时，先用同号同内容、同号不同内容各试一次。
依据见[日报核对](../goals/export.md)的重传样本。

## 变更记录
- 2026-12-10 修正：原先同号就合并，核对原件发现同号也可能是两笔不同记录。
```

Keep a useful link under the task that used the lesson, even when summarizing the whole goal. New links are optional. Use relative Markdown paths or URL-encode spaces. The [requested dashboard](work.md#dashboard-on-request) draws explicit links without opening arbitrary files. A missing link says nothing about actual use. Dated lines under `## 变更记录`, `## 历史记录` or `## History` appear on the timeline. Never infer a policy change from a file timestamp.
