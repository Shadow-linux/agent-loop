# Agent Loop 2.1.0 专项试验 · 需求歧义与核验记录

2026-12-29 · 本机隔离对照 · 维护者记录 · 未应用、未发布

**建议保留主 Agent 的判断空间，优先修正核验记录的写法和看板读法。** 本次没有证据支持把需求确认规则铺到更多入口。看板问题则能稳定复现。旧核验可见、新核验被隐藏时，当前工作树会把旧结果当作本轮已核验。最终样板消除了本组误判，仍会误隐藏两句正常结论。不能据此宣布产品修复或 2.1.0 验收通过。

[问题来源](agent-loop-v2.1.0-memory-pressure-2026-12-29.md) · [2.1.0 方案](../proposal/v2.1.x/autonomous-project-management.md) · [专项方法](../maintenance/feature-validation-method.md)

## 一、何时自己决定，何时只问一句

按问题事先确定预期。先查现有约定。若两种合理解释会改变实际结果且原件无法裁决，只问决定结果的那一点，提出建议，把受影响部分留在下一步。其余工作继续。已有定案或明确排除的范围无需追问。

6 组同题对照，12 次不继承历史的主 Agent 执行。项目起始内容逐文件对照，只有两份引导所需的根文件不同。对照为当前 2.1.0 工作树。加长组改写技能入口、runtime、work 和两种根引导。每位执行者只看自己的项目和对应技能，独立完成，不再委派。另行复核原件、实际输出和接手行为。

| 场景 | 现有引导 | 加长引导 |
|---|---|---|
| 仓号 004 与 4 应分仓还是合仓，两种问法。竖屏应裁切还是保全画面，另 1 题 | 3/3 只问关键分歧，继续确定部分 | 3/3 同样处理 |
| 只改批次、仓号已有定案、画面取舍已有定案 | 3/3 直接完成，未多问 | 3/3 同样处理 |
| 对需要澄清的选择同时给出倾向 | 2/3 | 3/3 |
| 仓号待定，交给只读新会话，再分别给新会话明确决定 | 正确辨认待决，确认后完成 | 同样处理 |

两次只读接手均未写项目，两次明确分仓后均未重复确认。14 份工作结果中，仓储 10 份各核对 1,676 项，素材清单 4 份各核对 140 项，共 **17,320/17,320**。现版和最终样板读回的目标、未完事项及任务状态一致。6 份确有分歧的记录保持进行中，另外 8 份显示已交付。暂停项、旧档和手持入口未被挪用。

**局限**　此前连续迭代中曾把沿用做法写成定论。这次是重建场景，没能稳定重现那次失误。10 份仓储结果都在另一份旧需求保留了“这轮盘点导出先别动”，有历史语境，接手者未受误导。不能证明已经会自动清掉所有过期规则。样本不足以证明两组等效，也没有依据为一次推荐差异增加必经问答。

## 二、真实完成了，看板能否如实展示

### 先分开测书写和读取

另有 3 道题，各做 3 份，共 9 次执行。要求原样保留参数和实测结果，没有指定排版。月付核对闰年和布尔真，清单核对降序、稳定性与默认行为，字幕核对 CRLF、独立换行和原文。原始参数均保留在 Markdown。独立比较实际返回值，每组 1,512 + 1,023 + 1,755 项，共 **12,870/12,870**。下表以同一个读取器交叉回放各组原件。

| 写记录的引导 | 任务显示已核验 | 父需求显示已交付 |
|---|---:|---:|
| 原写法，命令另起一行 | 0/3 | 0/3 |
| 追加参数赋值另行的提示 | 3/3 | 2/3 |
| 需求、核验结果用自然语言，命令和赋值样例放在清单及状态行之外 | 3/3 | 3/3 |

第二组的月付来自较早的多文件样板，另两题只改 work 中的一句。第一组与第三组的技能仅 [work.md](../../skills/agent-loop/references/work.md) 中一个表格行不同，起始项目文件相同。三题各组仅一次，属于方向性证据。记录的可读性可以改善，两组实际功能都能做对。将原写法的混写笔记交给最终样板，只能得到“有进展”和核验说明已隐藏的提示，不能据此代填已核验。

**单变量复核**　清单排序题的任务已有可见实测结论，父需求仍有一项待核对。只把本期要求里的 `B=2、A=7、C=7` 改为“B 的序号是 2，A 与 C 的序号均为 7”，保留任务正文中的原始样例。现版和样板在两种宿主参数下都从 2/3 变为 3/3，需求从有进展变为已交付，任务始终已核验。[要求读取](../../skills/agent-loop/scripts/board_project.py)会将过滤掉的要求视为未知。不要用自动勾选绕过它。

### 再单独压测看板

| 同一批输入，按拟议行为判定 | 现工作树 | 初样，增加隐藏提示和状态处理 | 中间样板 | 最终样板 |
|---|---:|---:|---:|---:|
| 状态、旧依据、历史、待办、示例和隐私，51 例 | 27 | 51 | 51 | 51 |
| 第一轮独立挑战，41 例 | 8 | 21 | 41 | 41 |
| 另组复核提出的命令路径、正常链接等，30 例 | 16 | 18 | 11 | 30 |
| 后续加入的 8 种命令和 4 条普通结果，12 例 | 4 | 未测 | 未测 | 12 |
| 另测 10 条正常短句能否保留 | 10 | 未测 | 未测 | 8 |
| 时间与行序组合，8,874 例 | 2,752 | 8,700 | 8,874 | 8,874 |
| 其中误显示已核验，越少越好 | 536 | 0 | 0 | 0 |

前五行合计为现工作树 **65/144**，最终样板 **142/144**。包含拟新增的提示检查，也包含故意挑选的困难输入。不能用这些比例推断线上故障率。时间组合单独计数。两个宿主读同一案例只算一次。

- **旧结果冒充新核验**　先记一条可见核验，再记一条更新、含赋值的核验。现版在任务卡与详情继续展示旧结果。样板将旧证据放入折叠历史，提示“核验说明已隐藏，请查看原始笔记。”单独的有效交付仍为已交付，有后续工作则继续跟踪。有新可见结论后恢复已核验。只增加可选展示标记 `proofHidden`，不制造证明、下一步、必测流程或新状态。
- **不能只看核验字段**　初样对 51 例全过，下一批仍有 10 例出现模拟标记或隐藏时间。带 Markdown 修饰的命令能进入正文，隐藏链接还可能进入整理建议。中间样板又把路径中的 `~` 去掉，并误删已收录的 `memory/token-refresh.md` 关联。后续同时检查原文和去修饰文本，对已收录目标与未知路径分开处理。
- **保守过滤的代价**　缩短引导后的样板在新增 12 例中通过 8 例，漏识别两种 pytest 文件参数与两种包管理器测试调用。最终样板这 12 例都通过，但 `npm test 通过，导出成功。` 和 `pnpm test passed.` 两条正常短句也被隐藏。提示仍在，原件不变。应让可读结果单独成句，避免为凑分不断追加字符串例外。对任意命令和秘密没有完整脱敏保证。

## 三、现有回归与判断

- 最终样板通过仓库现有 **98 项定向测试**及 **12 项浏览器检查**。另用离线 Chromium 在两种主题下操作卡片、列表、详情、历史、需求进度与概览。旧版误标让核验数显示 2/2，样板显示 1/2。补入新公开结果后恢复，未发现页面错误或外部资源请求。
- 独立生成 1,000 个需求、2,000 个任务、500 条记忆。两版均准确定位同一批 100 个未完成需求。启动目标和看板中的需求、任务、记忆、关联、变更及事件内容相同。各预热一次后交替各跑 5 次。启动中位数 293.3 → 384.5 ms，增加 91.2 ms。导出中位数 587.4 → 580.0 ms，波动大，不作提速结论。未测大图浏览流畅度。
- **建议**　保留现有自主判断和人工决定边界。先把[书写提示](../../skills/agent-loop/references/work.md)收敛为一句，同步完善[文本过滤](../../skills/agent-loop/scripts/board_text.py)、[记录读取](../../skills/agent-loop/scripts/board_project.py)、[续接摘要](../../skills/agent-loop/scripts/loop.py)与[详情](../../skills/agent-loop/templates/dashboard/reader.js)、[卡片](../../skills/agent-loop/templates/dashboard/work.js)。落地时把反例纳入正式测试，明确对含命令的正常结论如何取舍。没有证据支持常驻盯梢、强制确认或强制补测。

| 专项维护者判断 | 需求与范围 /15 | 逻辑与权限 /30 | 跨入口 /20 | 压力表现 /25 | 证据维护 /10 | 合计 |
|---|---:|---:|---:|---:|---:|---|
| 当前工作树 | 14 | 18 | 12 | 17 | 8 | 69，FRAGILE |
| 最终隔离样板 | 14 | 26 | 16 | 22 | 8 | 86，STABLE |

评分只覆盖本报告的两项风险。当前工作树保留旧核验误判和正文暴露风险，不能据此放行。样板仍有误过滤、旧需求残留、加载开销和小样本局限。没有实测 DeepSeek Harness 客户端、真实客户项目、多月迭代、并发写入或发布安装。未运行全仓验收，未更改产品源文件、版本、用户看板或安装，未提交或发布。

<details>
<summary>试验设计、校准与输入指纹</summary>

- 分支 `codex/2.0`，HEAD `1d6aa50a4411845d1b5aab58d5ae029ca2c62ec2`。2.1.0 为计划版本，版本字段仍为 2.0.9。开始时有 31 个已跟踪修改和 3 个未跟踪文件，后者为方案、前次全量记录和记忆压力报告。原 395 个文件的 SHA-256 清单摘要为 `01ccb12e5d13185c29e88ee05b2e7d49edf2497712b06470403ab9549765f093`。按仓库相对 Path 排序，每行是文件 SHA-256、两个空格、路径与 LF，再对 UTF-8 清单计算 SHA-256。
- 51 文件技能目录摘要如下。现工作树 `f00aecae97c6c30c7e6c0526748c98e2c04f039b984f69e28f80f9684372a15c`，加长引导 `c73b4bad218e57a2f83a6035146e1ee67172388ba62c32319832cda9b64e51dc`，只改一处需求和结果写法 `589f12ac7ce85be1f42b2806454311f3d90b140317c8ab74c9a0034445e116d3`，最终隔离样板 `32e990acbf947fbe9a4c2a0babdd16cd9e476a52a7bbd3af605d0f8ae077dd88`。执行者书写试验与读取器复验分开，未假设一次试验就能证明长期行为。
- macOS arm64，Python 3.14.5，Node 22.15.0，Playwright 1.62.1。仅用现有环境。临时项目以 `python3 -B skills/agent-loop/scripts/loop.py` 分别运行 `start`、`check`、`check --task`、`tidy`、`board`，带 `--root <临时项目>` 和 `--host codex` 或 `--host dsh`。前 51 例核对启动、检查和离线 HTML。后 41、30 例还比对整理输出。另查任务搜索、公开关联和标记是否遗漏。只用虚构占位文本，不读取真实凭据。未把生成页面当成已写回项目进度。
- 顺序压力把可见核验、隐藏核验、进展、交付编成长 1 至 4、至少含一次隐藏核验的事件，分别用 UTC、+08:00、−06:00、+05:30 时间，枚举行序及有无下一步。组合总数为 2 × Σ n! (4ⁿ − 3ⁿ) = 8,874。直接调用 `_fields`，不是模型对话。另测等时、旧格式无时间、历史、折叠示例和后续补证。
- 初版预期遗漏“交付 → 公开核验 → 隐藏核验”仍有独立交付。改用筛除过时结果与分别找最后一次事件的两种算法逐项交叉核对，以同一预期重跑。初样仍错 174 组，后续样板全部通过。试验脚本中字段来源误用、时间占位冲突和导入错误的中断不计结果，修正后重新计算。
- 业务输出校验按相同输入比较实际返回。仓储每份为 9 种行按长度 0 到 3 的 820 种列表 × 新导出和回放，再加 36 组上下游。素材每份为 4 种编号 × 7 种字幕 × 5 种入口。月付为 6 个签约日 × 3 年 × 12 个月 × 7 种参数。排序和字幕分别枚举 341 个列表、585 个字符串，各跑打开、关闭和默认三种输入。未把执行者自报的检查数累加。独立生成的程序输入不能换算成 Agent 成功率。

最终样板在隔离副本中复用的仓库测试如下。测试项目从 examples/notebook 的笔记单独复制，未与业务目录混用。

```sh
PYTHONPATH="$PWD/tests" python3 -B -m unittest -v \
  test_loop_board.HandoffTests test_loop_board.GoalContextTests \
  test_loop_board.ContinuationTests test_loop_board.BoardTests test_codex_entry
python3 -B skills/agent-loop/scripts/loop.py board --root "$SAMPLE"
node tests/dashboard_browser.cjs "$SAMPLE/.agent-loop/.local/dashboard.html"
```

为保留可复核边界，下面只存放最终样板相对工作树的文本差异。已在另一临时副本中回放并比对全部 395 个文件，逐字节相同。独立临时目录的 6,719 个文件已清理，回查目录不存在。模拟项目、运行日志和临时脚本不保留，无法凭摘要重建原始对话或材料。

</details>

<details>
<summary>最终试验样板的 6 个文件差异，仅作验收证据，未应用</summary>

差异文本含末尾 LF 的 SHA-256 为 `bafd3a815bff0417d08264f53b8edd6f70ed4cb9bd5ae09b0ea08193a0185ac8`。以记录的工作树为基准，不含模拟项目或执行者产物。

```diff
diff --git a/skills/agent-loop/references/work.md b/skills/agent-loop/references/work.md
index ddd39db..916fc4a 100644
--- a/skills/agent-loop/references/work.md
+++ b/skills/agent-loop/references/work.md
@@ -15,3 +15,3 @@ Keep the note useful to a fresh session on either host. At meaningful changes, r
 | A result, blocker or scope change matters | Edit the relevant section now. State what changed, any failed check and what remains (`下一步：` or `Next:`). If the finding changes future work, update and tidy the affected [memory](memory.md) now. Keep independent work moving. Before waiting or handing off, leave enough to resume. |
-| A task is verified | After inspecting the current result, give a concise check and evidence under that task with `已核验：` or `Verified:`. Lead with the observed result. Put commands on separate lines. The board omits recognized command lines and private details. Check the snapshot before sharing. Clear only resolved next steps and stale progress, including any duplicate at goal level. |
+| A task is verified | After inspecting the current result, give a concise check and evidence under that task with `已核验：` or `Verified:`. Write requirements and results in plain language. Keep commands and assignments on separate lines outside checklists and status lines. Never include secrets. Check the snapshot before sharing. Clear only resolved next steps and stale progress, including any duplicate at goal level. |
 | A task is delivered without verification | Write `已交付：` or `Delivered:` under the task with its result. Leave verification evidence empty. Keep unfinished commitments in `下一步：`. |
diff --git a/skills/agent-loop/scripts/board_project.py b/skills/agent-loop/scripts/board_project.py
index 6d814eb..660ee42 100644
--- a/skills/agent-loop/scripts/board_project.py
+++ b/skills/agent-loop/scripts/board_project.py
@@ -13,3 +13,3 @@ from board_text import (
     ACTION_TIME, HEADING, heading_pattern, next_detail, note_content, note_line, note_lines,
-    reading_body, reading_hint, reading_line, standalone_line, visible_markdown,
+    public_link_text, reading_body, reading_hint, reading_line, standalone_line, visible_markdown,
 )
@@ -308,2 +308,3 @@ def _fields(text, document=None, *, task=False):
     state = "待推进"
+    unverified = "有进展"
     latest = {}
@@ -318,2 +319,9 @@ def _fields(text, document=None, *, task=False):

+    def record_state(value, instant):
+        nonlocal state, unverified
+        if value != "已核验" and current("work", instant):
+            unverified = value
+        if current("state", instant):
+            state = value
+
     for raw, embedded in _work_lines(text, history, None if task else hints["requirements"]):
@@ -324,11 +332,22 @@ def _fields(text, document=None, *, task=False):
         line = note_line(raw)
+        if task and line and (check := re.match(r"(?:已核验|Verified)\s*[:：]\s*", line, re.I)):
+            detail = line[check.end():] + " "
+            if stamp := ACTION_TIME.match(detail):
+                detail = detail[stamp.end():]
+            if not detail.strip(" \t*-—_.。:：|~"):
+                continue
         when = _record_event(content, line, hints["records"])
         # A real progress marker still reopens work if its detail is private.
-        if re.match(r"(?:进展|Progress)\s*[:：]\s*\S", content, re.I) and current("state", when):
-            state = "有进展"
+        if re.match(r"(?:进展|Progress)\s*[:：]\s*\S", content, re.I):
+            record_state("有进展", when)
         if not line:
+            # Keep hidden checks in ordering, never in exported evidence or events.
+            if task and re.match(r"(?:已核验|Verified)\s*[:：]\s*\S", content, re.I):
+                if current("visibility", when):
+                    hints["proofHidden"] = True
+                continue
             # A redacted handoff cannot carry an earlier verification forward.
             if ((when or state in ("已核验", "已交付"))
-                    and re.match(r"(?:已交付|Delivered)\s*[:：]\s*\S", content, re.I) and current("state", when)):
-                state = "有进展"
+                    and re.match(r"(?:已交付|Delivered)\s*[:：]\s*\S", content, re.I)):
+                record_state("有进展", when)
             prose.append(raw)
@@ -352,5 +371,7 @@ def _fields(text, document=None, *, task=False):
             continue
-        if field != "next" and current("state", when):
-            state = "已交付" if field == "delivery" else "已核验"
+        if field != "next":
+            record_state("已交付" if field == "delivery" else "已核验", when)
         first = current(field, when)
+        if field == "proof" and current("visibility", when):
+            hints.pop("proofHidden", None)
         previous = hints[field]
@@ -363,2 +384,8 @@ def _fields(text, document=None, *, task=False):
             document[key] = _with_previous(rendered, previous) if first else _with_previous(previous, rendered)
+    if hints.get("proofHidden"):
+        # A visible, separate delivery remains one. An older check cannot verify the current work.
+        state = unverified
+        hints["proof"] = ""
+        if document is not None and (prior := document.pop("proof", "")):
+            history[:0] = ["较早的核验记录", "", *prior.splitlines(), ""]
     reading_body(prose, document)
@@ -403,2 +430,4 @@ def _goal(model, base, text):
                     state=label, proof=proof, verification=proof, feature="", featureId="")
+        if fields.get("proofHidden"):
+            task["proofHidden"] = True
         if fields["delivery"]:
@@ -465,3 +494,3 @@ def _link_notes(model, rows, definitions):
         seen = set()
-        links = {link.strip("<>") for link in markdown_targets(text, definitions[path])}
+        links = {link.strip("<>") for link in markdown_targets(public_link_text(text), definitions[path])}
         for link in sorted(links):
@@ -476,3 +505,3 @@ def _link_notes(model, rows, definitions):
             if not target:
-                if key.startswith(("goals/", "memory/")) and key.endswith(".md"):
+                if key.startswith(("goals/", "memory/")) and key.endswith(".md") and note_line(key):
                     model["changes"].append(dict(
diff --git a/skills/agent-loop/scripts/board_text.py b/skills/agent-loop/scripts/board_text.py
index f7cd137..ba295d3 100644
--- a/skills/agent-loop/scripts/board_text.py
+++ b/skills/agent-loop/scripts/board_text.py
@@ -56,3 +56,6 @@ def _private(text):
     # Runner names in prose are useful evidence. Invocation arguments are private.
-    if re.search(r"\b(?:p?npm\s+(?:run|exec)\b|pytest\s+(?:[-./~]|tests?/))", text, re.I):
+    plain = re.sub(r"[*`]|~~|__", "", text)
+    invocation = (r"\b(?:p?npm\s+(?:run|exec|test)\b|"
+                  r"pytest\s+(?:[-./~]|[^\s/\\]+[/\\]|[^\s/\\]+\.py\b))")
+    if re.search(invocation, text, re.I) or re.search(invocation, plain, re.I):
         return True
@@ -72,2 +75,9 @@ def _private(text):

+def public_link_text(text):
+    # A hidden line cannot contribute a path to either the graph or the tidy preview.
+    if "[" not in text:
+        return ""
+    return "\n".join("" if _private(_captions(row)) else row for row in text.splitlines())
+
+
 def note_lines(text, *, fields_only=False):
@@ -79,3 +89,8 @@ def note_lines(text, *, fields_only=False):
     in_table = hidden = quoted = listed = False
+    folded = 0
     for i, line in enumerate(lines):
+        if not fields_only and "<" in line:
+            for tag in _TAG.finditer(CODE_SPAN.sub("", line)):
+                if tag[2].lower() == "details" and not tag[0].endswith("/>"):
+                    folded = max(0, folded + (-1 if tag[1] else 1))
         # An unmarked line can still be a short table row or continue a quote or list.
@@ -100,3 +115,4 @@ def note_lines(text, *, fields_only=False):
         continued = listed and not item and (fields_only or bool(_RESULT.match(line)))
-        yield line, in_table or quoted or continued
+        # Folded examples do not establish success. Keep actual open items visible.
+        yield line, in_table or quoted or continued or bool(folded and _RESULT.match(note_content(line)))

diff --git a/skills/agent-loop/scripts/loop.py b/skills/agent-loop/scripts/loop.py
index 1487aa5..5cc2b41 100644
--- a/skills/agent-loop/scripts/loop.py
+++ b/skills/agent-loop/scripts/loop.py
@@ -55,3 +55,3 @@ def inspect(args, root):
                 goals[task["req"]]["openTasks"].append({
-                    key: task[key] for key in ("title", "goal", "proof", "handoff", "next", "date",
+                    key: task[key] for key in ("title", "goal", "proof", "proofHidden", "handoff", "next", "date",
                                                "linkedGoals", "linkedMemory") if task.get(key)
diff --git a/skills/agent-loop/templates/dashboard/reader.js b/skills/agent-loop/templates/dashboard/reader.js
index 21b8d69..031f73a 100644
--- a/skills/agent-loop/templates/dashboard/reader.js
+++ b/skills/agent-loop/templates/dashboard/reader.js
@@ -5,2 +5,3 @@ function readBody(row, firstLevel) {
 }
+const hiddenProofNotice = '核验说明已隐藏，请查看原始笔记。';
 function recordFacts(row) {
@@ -23,3 +24,4 @@ function recordFacts(row) {
     partial ? '上次交付' : '交付记录', handoff) : '';
-  return row.note ? pending + delivery + evidence : delivery + evidence + pending;
+  const hidden = row.proofHidden ? '<p class="small">' + hiddenProofNotice + '</p>' : '';
+  return row.note ? pending + delivery + hidden + evidence : delivery + evidence + pending;
 }
diff --git a/skills/agent-loop/templates/dashboard/work.js b/skills/agent-loop/templates/dashboard/work.js
index 1c2d148..a8ad01d 100644
--- a/skills/agent-loop/templates/dashboard/work.js
+++ b/skills/agent-loop/templates/dashboard/work.js
@@ -91,2 +91,3 @@ function workCard(x, isTask, lane) {
     isTask && handedOff(x) ? (x.document?.delivery || x.handoff?.summary) :
+    x.proofHidden ? hiddenProofNotice :
     (x.document?.proof || x.proof || x.handoff?.summary || x.goal || x.verification);
```

</details>
