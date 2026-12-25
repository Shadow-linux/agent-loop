# Agent Loop 2.0.9 发布验收

2026-12-25，`codex/2.0`，基线 `747ec272bfc32c7e4c7054772aea95f4b0d8b2b4`。**本机验收通过，支持发布。** 本版把测试选择交给 Agent，区分实际交付和核验依据，保留未完成的签字、检查和后续工作。

## 验收输入

基线 389 个已跟踪文件中修改 29 个，另有两份开发时的[测试时机对抗记录](agent-loop-v2.0.8-test-decisions-2026-12-25.md)和[看板交付与授权记录](agent-loop-v2.0.8-handoff-and-test-approval-2026-12-25.md)。两份记录对应中间快照。正式版允许自行选择轻量且有用的本地全量测试，也已移除需求结论自动下放给单个任务的行为。

以下清单按仓库相对路径排序，每行依次为文件 SHA-256、两个空格、路径和 LF。本报告在复验后另行加入，不进入分发目录。

| 最终输入 | 文件数 | 清单 SHA-256 |
|---|---:|---|
| 隔离验收副本 | 391 | `f4c90dcad75ee118a8c706b02aac65085bb595ae4f285946b9c0532dc4b0cad7` |
| `skills/agent-loop/` | 51 | `eba4601d93ae87468e2532afcb28ff6cf95ead9f95198da153c7e947953b5d42` |

## 关键反例与处理

- **Critical，已修复。** 初稿把一期的整体交付套到唯一的二期任务上，甚至“尚未开始，本次未运行测试”也可能被关闭。最终[读取逻辑](../../skills/agent-loop/scripts/board_project.py)只按任务自身记录展示结果。旧笔记缺任务结果时，Agent 在获准维护时对照实物。本次独立试用核对了实际按钮文案，补记对应任务后两端的 `openTasks` 都不再列出它，任务 ID 未变，核验依据仍为空。
- **High，已修复。** 交付草稿后追加未勾选的签字项会丢失，早期核验也可能盖过新交付。新版本保留签字顺序和私密待办占位，区分最近结果与历史证据。私密交付行不能使旧核验继续生效。7 例组合反例全部保留待办。四组隔离样例的 41 份原件散列一致。可复查[任务与续接测试](../../tests/test_loop_board.py)。
- **Medium，已修复。** 图谱曾把旧证据排在本期交付或下一步之前，长交付文本后段无法检索。[浏览器回归](../../tests/dashboard_reader.cjs)已覆盖当前摘要、长文检索、交付与核验分列、筛选、详情和进度计数。

## 运行记录

macOS 26.5 arm64，Python 3.14.5、Node 22.15.0、Ruby 2.6.10、Playwright 1.62.1、Chromium 156。使用临时 HOME、临时项目和本机已有工具。未写个人安装或业务项目。

- 定向运行 `python3 -B -m unittest -v test_loop_board.HandoffTests test_loop_board.ContinuationTests test_codex_entry.EntryTests test_codex_shortcuts.CodexShortcutTests.test_shared_install_is_one_set_of_portable_shortcuts_for_two_hosts`，在 `tests/` 下通过 20 项。
- 按[发布验收命令](../maintenance/full-validation-method.md#命令)检查最终副本，耗时约 47 秒。仓库根目录 `python3 -B -m unittest discover -s tests -p 'test_*.py'` 通过 186/186，包含上述定向项。中间版 184 项通过后，独立复核仍发现组合反例，已修复并补测，未累计两轮数字。
- `node tests/brief_browser.cjs` 和 `node tests/dashboard_browser.cjs` 读取临时导出，覆盖离线报告、5 种窗口宽度、Markdown、140 节点图谱及协作命令。YAML、JSON、Markdown 围栏、入口引用、脚本语法、7 个版本标记和 Git 空白均已复查。无 Shell 脚本可运行。
- 在隔离目录从 2.0.8 更新，两套根引导均进入 Codex 的提示输入及 DeepSeek Harness 的指令加载模块，主技能和五个快捷入口均可发现。没有调用两个平台的线上模型对比遵循率。

## 六域复核

三名独立审阅者分工复查，维护者核对原件、失败记录和修复后的实际输出。下表按[维护方法](../maintenance/full-validation-method.md)加权为 98.05/100，STRONG。评分限本次样例。

| 域 | 分数 | 已核对内容 |
|---|---:|---|
| 逻辑 | 98 PASS | 计划和执行分开，需求与任务各自保留结果，旧交付不隐藏新任务 |
| 自主执行 | 99 PASS | 旧任务据实补记，签字和未完成项保序，缺少验证不会制造测试任务 |
| 接入 | 97 PASS | 根引导、覆盖项、重复入口、两端共用笔记、冲突时保留原件 |
| 开发与验证 | 99 PASS | 隔离订单样例复现编号混淆后通过 3 例，缺音轨样例修复后对照解码散列 |
| 记忆 | 98 PASS | 关系图摘要、文字搜索、旧任务、ADR 和迁移原件 |
| 建议与授权 | 97 PASS | 对照快慢全量、用户禁测、次数、自动钩子与项目门槛，提交和推送分开授权 |

最终快慢测试和 Git 钩子的取舍做了独立情境判断。实际钩子执行记录属于前述中间快照。技能提供引导，无法保证模型的每次选择或拦截外部自动化。看板只反映导出时的记录，不会自动修订缺失的旧笔记。

按本次发布请求和常设安排，目标为 GitHub `Shadow-linux/agent-loop` 的 `v2.0.9` 和同一提交的 `main`。不创建标签，不操作其他远端。远端分支、默认下载及推送 CI 在发布后另行核对。

## Windows 定向复核

首次发布提交 `0503e46` 的[自动检查](https://github.com/Shadow-linux/agent-loop/actions/runs/51749533201)中，Windows Python 3.x 通过，3.10 在单元测试步骤返回 1。公开日志未提供异常栈。在本机 Python 3.12 将未指定编码的 `Path.open` 模拟为 CP1252，复现了新增中文样例在默认解码时的 `UnicodeDecodeError`。改为按 UTF-8 字节追加签字任务后，相同环境的 `HandoffTests` 11/11 通过。远端实际结果以修正提交的检查为准。

唯一变动的验收输入为 `tests/test_loop_board.py`。按同一方法计算，391 个文件的新清单为 `6cc1ff102d2b70c651bc89b9d8f59787eec0915f2cf2e3922d7789366fcea530`。51 个安装文件逐字节未变。
