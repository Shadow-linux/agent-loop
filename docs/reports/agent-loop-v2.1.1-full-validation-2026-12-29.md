# Agent Loop 2.1.1 发布验收

**本机通过，六域复核 96.8 / 100。** 新需求、新任务和待办都能独立记下创建时间。创建、更新、交付和核验分开显示。缺少旧时间不阻塞工作，系统不会根据文件修改时间回填。

## 候选范围

- 2026-12-29，分支 `codex/2.0`，基线 `9794fdde384ce30a9f5306051eea11fd937d70a6`。28 个已跟踪修改和 1 份新增的[定向验收记录](agent-loop-record-times-2026-12-29.md)。内容限于时间处理与续接、隐私、看板、工作引导、示例、回归、版本和使用说明。发布输入另附本报告。
- 版本入口、插件元数据、安装链接、使用手册、更新记录和两份根引导共七个托管区块均同步至 2.1.1。旧版本历史保持原样。安装布局未变，分发目录只包含 51 个文件，共 537,697 字节。
- 按相对路径排序，逐行拼接文件 SHA-256、两个空格、路径和换行后再计算 SHA-256。验收前后 397 个文件的摘要均为 `d08337e9682e0763b4fa679b161106e85ac39b03e471b80f332c8005d4cc4fb8`，不含本报告。分发目录摘要为 `dcce3975762a15fa26c599bdf7fec754308f7eaf808114a8da43484425407700`。

## 独立复核与修复

三名复核者分查六个方面，主维护者确认反例、修复并复验。分数只描述这批证据覆盖的场景。

| 审查范围 | 结果 | 核查依据 |
|---|---|---|
| 逻辑，20% | 97 PASS | [笔记读取与排序](../../skills/agent-loop/scripts/board_project.py)按需求与任务分段。无时间的旧核验不能遮住新进展，纯旧记录保留行序 |
| 自主执行，15% | 97 PASS | [续接入口](../../skills/agent-loop/scripts/loop.py)保留缺输入和待签名的任务。创建时间不启动工作，现有时间不随改名或翻阅重置 |
| 接入，15% | 97 PASS | 两份引导、五个快捷入口、覆盖文件与同名冲突、受管更新和旧记录兼容，参见[入口测试](../../tests/test_codex_entry.py) |
| 开发与验证，20% | 96 PASS | 实际运行 [Markdown 回归](../../tests/test_loop_board.py)和[离线阅读检查](../../tests/dashboard_reader.cjs)。新进展卡片保留旧核验原时间，核验依据须有内容 |
| 记忆，15% | 96 PASS | [正文和引用过滤](../../skills/agent-loop/scripts/board_text.py)保护私密续行。记忆创建、有效变更和文件日期可区分。样例中的 7 项旧任务和 28 条旧记忆保留历史标记 |
| 建议与授权，15% | 98 PASS | [运行指引](../../skills/agent-loop/references/runtime.md)和[授权边界](../../skills/agent-loop/references/design.md)仍区分查看、交付、关闭和删除。日期缺失不引发强制测试、迁移或发布 |

### 同一输入的前后结果

1. **Critical，已修复。** 核验后写「下一步」，下一行是「更新：补录联系人」或带时区的更新后再列审批。前一候选丢失待办，五组样例都显示已核验。修复后五组均为有进展并可被 `start` 找回。分隔符、孤立时间和带小数秒的时刻也不能单独证明核验或交付。
2. **High，已修复。** 命令前附冒号、强调符号，或私密清单续行带制表符和链接时，旧读取方式可能暴露参数和目标路径。以合成内容复现后，正文、行动记录、关系和整理提示均检查。隐去父项内容时保留未完成签名的安全提示，防止误结单。
3. **Medium，已修复。** 隐藏核验不能借用旧证明。没有其他带时间的动作时，保留独立交付。折叠示例、错误时区及纯标点不再把记忆推到最新。卡片仍能区分新进展和旧核验。

## 本机执行

macOS 26.5 arm64，Python 3.14.5、Node 22.15.0、Playwright 1.62.1 和本机 Chromium。基于已有依赖，临时样例及测试安装目录与个人配置隔离。修复后先通过 55 项定向测试和 4 组看板阅读检查，再按[发布验收方法](../maintenance/full-validation-method.md#命令)并行执行完整测试。2026-12-29 13:33:36 至 13:34:17 UTC，Python **232 项全部通过**，用时 40.721 秒。离线看板 **13 组**、简报 **3 组**通过。另复查 708 组时间排列，覆盖乱序、时区、隐私和未完成事项。

```sh
PYTHONPATH=tests python3 -B -m unittest test_loop_board.RecordTimeTests test_loop_board.GoalContextTests test_loop_board.HandoffTests test_loop_board.ContinuationTests test_codex_entry
python3 -B -m unittest discover -s tests -p 'test_*.py'
node tests/brief_browser.cjs
sample=$(mktemp -d)
cp -R examples/notebook/.agent-loop "$sample/"
python3 -B skills/agent-loop/scripts/loop.py board --root "$sample"
node tests/dashboard_browser.cjs "$sample/.agent-loop/.local/dashboard.html"
ruby -e 'require "yaml"; YAML.load_file("skills/agent-loop/SKILL.md")'
git diff --check
git diff --cached --check
```

额外检查了 338 份 Markdown 的围栏、3 份 JSON、分发与工作流 YAML、各模板及测试 JavaScript 语法、受管区块和分发边界。仓库没有需要执行的 Shell 测试。本次未更改安装布局。

## 限制与发布边界

- 两个独立 Agent 在功能候选上接续发货与装箱的试用见[定向记录](agent-loop-record-times-2026-12-29.md)。发布阶段重新验证两种宿主参数及示例原件，未重新运行在线模型、真实项目迁移或完整媒体制作。没有后台监听，时间的准确性仍依赖主 Agent 及时记下事实。
- 如果无时交付与多个有时间的公开、隐藏核验相互冲突，可能保守显示为有进展。先看原笔记和实际成果，不能据此重复执行。隐私过滤不能保证识别任意秘密，仍需避免把敏感值写入项目笔记。
- 没有未解决的 Critical 或 High 问题。按当前正式发布请求，目标是 GitHub `Shadow-linux/agent-loop` 的 `v2.1.1` 分支与默认 `main`。不创建标签、不改个人安装。远端提交、下载内容和 Windows CI 在推送后另行核对。
