# Visual explanations for human decisions

**Default to chat.** Give the result, evidence and recommendation directly. Use a short comparison table when helpful. Routine work, milestones, a large change, a generic “report”, permission to leave materials or a prior page never trigger a new HTML file. Deliver any specifically requested document in its requested format.

- **Asked for a page?** A clear request for this HTML report, webpage or interactive comparison is enough. Deliver it within scope without reconfirming. A requested product website or dashboard is its own deliverable and needs no extra brief.
- **Is the user weighing a consequential choice?** Investigate and recommend a path. If your answer already shows the trade-off, stop there. Only when a page would reveal a difference that is still hard to see may you mention it once alongside the unresolved choice. For example, “我建议保留跨页勾选。切换筛选和撤销选择的先后顺序会影响导出范围，需要一页能自己试这两步的对照吗？”
- **No clear request or acceptance?** Skip the page, including drafts. Never wait on the format, repeat the offer or substitute an unsolicited file. If the user chooses a solution, use that decision within scope. If they decline or do not answer, stay in chat. Continue independent work. Clarify only a material decision that still blocks its dependent work.

## What to show in a requested brief

Use the reader's language. Lead with the actual question or result. Choose and combine what helps.

- **Requirements.** Show different interpretations through a concrete example, the user journey, boundaries, edge cases and expected outcome. A switchable preview can expose a disagreement before implementation.
- **Decisions.** Compare realistic alternatives on the same criteria. For an architecture change or migration, show affected components, original data, cost, risk, reversibility and rollback. Explain your recommendation and the trade-off. Distinguish established facts from assumptions.
- **Delivery.** For results that are hard to assess in chat, show the original goals beside observed outcomes, before and after, artifacts, checks, remaining gaps and release risks. Label simulations and missing coverage. If nothing requires a choice, omit the question and deliver without waiting.

In chat, include the local link, the conclusion and any specific decision still needed. Keep independent work moving. Reading a page, changing a preview, a suggested answer or silence never grants permission. Check the user's actual reply against the options, scope and [authority boundaries](design.md). If the reply is ambiguous, clarify only what matters. An agreed design does not authorize publishing it.

During authorized work, put confirmed decisions with the affected goal. Carry reusable decisions, rationale, scope and a checkable source into [project memory](memory.md). Record the conclusion itself so it survives a temporary page. Never turn a proposed choice, a page interaction or a one-time permission into policy.

## Private output

- A question, status check, read-only review, plan or cleanup preview alone stays in chat. Respect no-write, no-report and named-file limits. Asking for a document or prototype covers that output only. A read-only shortcut stays read-only. No automatic project enrollment, new notes or implementation for an explanation alone.
- Keep this page separate from the [dashboard](work.md#dashboard-on-request). Use original evidence for the comparison. Leave the dashboard out of both preparation and follow-up. Use the host's private artifact folder or an explicitly permitted destination. Omit sensitive material, private paths, credentials, raw logs and unrelated records. Attach no external resources. Keep the page local.
- Use the selected skill's [renderer](../scripts/brief.py) for a single offline file. It reads no project files. Supply only reviewed content. Use an absolute trusted skill path and an existing private output directory. In this example `$SKILL` is the installed skill directory and `$OUT` is the permitted folder. Keep user text as data, never Python or shell source.

```sh
python3 -IB - "$SKILL" "$OUT" <<'PY'
import sys
sys.path.insert(0, sys.argv[1] + "/scripts")
from brief import write_brief

print(write_brief(
    "首屏先展示什么？", "两种开场都保留结尾的品牌画面。",
    project="短片 · 方案预览", kind="决策比较", directory=sys.argv[2],
    views={
        "先看效果": (["成片\n3 秒", "演示\n12 秒"], "先交代结果。"),
        "先讲问题": (["访谈\n6 秒", "演示\n9 秒"], "背景更充分，但少了三秒演示。"),
    },
    sections={"依据": "脚本总长 **18 秒**，结尾固定 3 秒。以上为推演。"},
    recommendation="优先展示成片，保留完整的操作演示。", question="开场是否必须保留访谈原声？",
))
PY
```

Only title and summary are needed. The built-in controls default to Chinese. Pass `language="en"` for an English report. Optional `views` map a label to a pair of step strings and commentary. Each step may have a second line for a value. The summary, commentary, section bodies, recommendation and question support Markdown. Omit options you don't need. Use the shared visual style and local-only controls. Link any real deliverable separately in chat. Share the actual file by absolute path. If an interaction is uncertain, a focused check may help. If output is unavailable or unsafe, give an inline comparison, disclose any missing requested file and continue independent work.
