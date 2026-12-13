# Agent Loop 2.0.0 自主交付验收 · 修复前基线

2026-12-13 · `codex/2.0` · 基于 `stable-v1.5.9` 的未发布工作树

## 发布判断

**首轮未通过，暂缓发布。** 54 个 Shell 脚本和 688 个 Python 用例全部通过，但六域审查发现未解决的架构偏差仍可能被标为已验证。主审将这项状态绕过提高为 Critical。去重后共 1 项 Critical、9 项 High、6 项 Medium。下列评分仅适用于首轮输入。修复和版本对齐后的工作树需要独立复验。

## 范围与证据

- 分支起点为 `48a8460b92130b20edd132ceb19884cf8e9c8145`。测试对象包含工作区的 76 处修改和 67 个新增文件，共 548 个非忽略文件，索引无暂存变更。首轮元数据仍是 1.5.9。
- 本轮按已展示的清单运行一次 `bash validate-goals-final-once.sh`。命令文件 SHA-256 为 `8629fdc5d7d911f439dd6b997a99e3d53d4fdcbcc93b9ca1c908556f02c307da`。开始和结束的工作树摘要均为 `89fddab8622012ee2fb27f7a7a1a395c3bfa0cf3f9c8eb2831ca31b3978fe2b8`。六域只读审查结束时再次核对，摘要相同。
- 本机为 macOS 26.5 arm64，Python 3.14.5、Bash 3.2.57、Ruby 2.6.10、Git 2.50.1、Node.js 22.15.0、Codex CLI 0.145.0、FFmpeg 8.1.2。项目夹具和模拟用户目录全部隔离。无模型作业，无真实项目迁移。
- 机械检查依次执行 `bash tests/*.sh` 范围内的每个脚本一次、`python3 -B -m unittest discover -s tests -p 'test_*.py'` 一次，以及 YAML、JSON、374 份 Markdown 围栏、Shell 与 JS 语法、Git 差异和未跟踪文件空白检查。Python 发现集中有 40 个模块，耗时 168.741 秒。脚本总退出码为 0。内嵌测试不和发现集相加。
- `examples/autonomous_delivery.py --board` 的受管样例和 `examples/local_delivery.py --media` 的本地交付样例均成功。Playwright/Chromium 对受管界面检查 6 种宽度，对本地界面检查 5 种宽度。后者包括真实渲染与解码。样例采用确定性驱动，不能证明模型在所有项目上都能自主完成。
- 每个审查域由独立审查者只读核对。主审使用同一份代码、临时项目和反例复核。以下行号对应修复前输入，当前源文件行号会随修复移动。

## 六域结果

| 审查域 | 权重 | 分数 | 结果 | 主要依据 |
|---|---:|---:|---|---|
| 规则与状态 | 20% | 78 | GAP | 归属、旧进度和新任务互斥 |
| 自主推进 | 15% | 75 | GAP | 未回报动作、修复记录和撤销 |
| 项目接入与知识库 | 15% | 78 | GAP | 换行、目录解析和正式知识库 |
| 开发与验证 | 20% | 72 | GAP | 偏差、验证条件、改名后的恢复 |
| 记忆 | 15% | 76 | GAP | 重新生效、合并和历史检索 |
| 下一步建议 | 15% | 82 | GAP | 真实阻塞与旁路警告的顺序 |

加权原始分为 **76.65 / 100**。按维护方法的 Critical 上限，本轮判为 **FRAGILE**。该分数不延用到修复后的版本。

## 首轮问题与回归依据

| 编号 | 严重度 | 入口和复现结果 | 回归位置 |
|---|---|---|---|
| C1 | Critical | `scripts/delivery_project.py:257–268`、`scripts/delivery_loop.py:538–544`、`scripts/board_inventory.py:274–286`。标记 `Drift: unresolved: ADR-7` 的任务进入整体验证，历史视图也可能显示完成。 | `test_delivery_loop.py`、`test_board_inventory.py` |
| H1 | High | `scripts/work_store.py:203–220`。CRLF 或缩进章节可隐藏活动功能、远程入口和未解决的归并。三个 CRLF 反例实际写出了本地任务。 | `test_work.py` |
| H2 | High | `scripts/delivery_project.py:109–122`。受管任务处于远程入口或待人类决定的记忆归并时仍发出执行票据。本地进度查询也可能继续建议写入。 | `test_delivery_loop.py`、`test_work.py`、`test_loop_board.py` |
| H3 | High | `scripts/board_project.py:19–32`、`scripts/work_board.py:99–103`。正式功能交接关闭后，旧检查点遮蔽新目标的编号与修订。 | `test_delivery_loop.py` |
| H4 | High | `scripts/delivery_loop.py:273–281`。领取实施票据并写入代码后，另起一轮可跳过原回报。 | `test_delivery_loop.py` |
| H5 | High | `scripts/delivery_project.py:264–268,326–332`、`scripts/delivery_loop.py:452–465`。验证期间将集成测试改为冒烟测试，或静默修改任务详情，仍能沿用旧依据。 | `test_delivery_loop.py` |
| H6 | High | `scripts/work.py:162–164`。改名后，新文件因旧路径缺失被拒，原文件已不存在，重验没有可用出口。 | `test_work.py` |
| H7 | High | `scripts/work.py:49–64,185–214`。核实规则停用后未保留依赖，交付前恢复该规则仍建议直接交付。 | `test_work_memory.py` |
| H8 | High | `scripts/work_memory.py:38–75`。不同分支替换同一版本后无法查看或核对，机器时钟不同也可能打断读取。 | `test_work_memory.py` |
| H9 | High | `scripts/work.py:57–58,228–235`。实现改动同时使记忆来源过期，原始失败无法入账，重新核对后可遗漏原用例复验。 | `test_work_memory.py` |
| M1 | Medium | `scripts/delivery_loop.py:195–197,266–285,331–350`。已有未完成本地交付时，受管入口仍可派发。 | `test_delivery_loop.py` |
| M2 | Medium | `scripts/work.py:43–46,265–268`。用户明确放弃目标后缺少保留未完成历史并释放归属的方式。 | `test_work.py` |
| M3 | Medium | `scripts/loop.py:136–141`。同路径 ADR 修改后旧词被新记录覆盖，快照仍在但不可检索。 | `test_migration.py` |
| M4 | Medium | `scripts/board_project.py:188–189`、`templates/dashboard/dashboard.js:656–661`。历史文件编码警告遮蔽未回报动作的核对建议。 | `test_loop_board.py` 与离线浏览器实测 |
| M5 | Medium | `codex/loop-start/SKILL.md:14–18`、`references/runtime.md:11–13`、`scripts/check-onboarding-core-flow-coverage.py:258–265`。正式新人知识库入口含混。空延期说明被认作 CURRENT。 | `test_goal_guidance.py`、`test_onboarding_core_flow_coverage.py` |
| M6 | Medium | `scripts/checker_support.py:47–73`。目录解析到项目外且系统未标识为符号链接时缺少第二次边界核对。模拟可重现，未声称 Windows 实机复现。 | `test_python_checker_contract.py` |

## 通过的压力场景与限制

- 问答、计划和整理预览均保持只读。明确的本地目标可直接完成。多个可验收结果按依赖排序，局部受阻时独立任务继续。可用的辅助技能与执行器按归属使用，缺失时保留安全回退和明确阻塞。
- 复杂受管需求使用 Standard Product Definition、Decision Scan、按需 ADR 和 Feature Product Slice。简单需求可使用 Brief 并省略 ADR。Requirement 持有原始材料和产品含义，Product Human Review 与已确认的有效来源仍是受管实施的前提。Delivery Contract 的创建、接受和破坏性变更分别保留人类决定。
- 初始 Feature 与显式 Bug 遵循 RED。非行为变更可说明 N/A。限定范围的 Review Repair 和符合条件的 Lightweight Change 可先修复，但仍有当前验证和既有测试义务。新增测试建议仅在原义务满足后成为非阻塞建议。偏差核对的执行漏洞单列为 C1。
- 正式入口保持单一活动 Feature，Pause、Resume、Close、Reopen 及 Simple/Enterprise 记忆更新由对应流程管理。部分 Phase 只汇总为部分交付。过期索引与 accepted ADR 偏差按规则回查真实来源。Follow-up 先调查，提交和集成独立核对阻塞、验证及授权。
- 核对了根引导、运行规则、阶段指南、清单、模板、场景和脚本。文档压力场景由语义推演与对应回归共同支撑。未将文档检查当作真实商业项目端到端试运行。

## RED 与定向修复结果

1. 修复前保留了上述可达路径。新增或扩展的第一组 8 个和第二组 9 个反例均触发失败，修正后 17 个通过。第三组补充正式知识库入口、非符号链接目录边界和 2.0.0 版本同步，修复前失败，修复后通过。
2. 扩展到 184 个相关测试时，发现旧精简任务的接口新增无必要字段。改为只在存在额外约束时绑定其摘要，补上历史看板偏差用例后，185 个相关测试通过。另有 16 个版本与引导 Shell 检查和 41 个 Python 用例通过。各组覆盖重叠，不能相加当作全量结果。
3. 从 `stable-v1.5.9` 直接读取原模板，交叉覆盖两种记忆目录与 LF、CRLF。预览、导入、更新和还原四组往返均成功，恢复后原文逐字节一致。两种宽度的离线界面核实了撤销历史、未回报动作优先及新目标续接。
4. 补测带缩进或缺省活动指针、无活动功能的远程入口时发现状态建议仍有差异，已让界面与执行器共用归属检查。修复后重跑涉及看板、本地任务、记忆、受管交接和迁移的 52 个相关用例，全部通过。后续全量结论以新的冻结输入为准。

## 复核取舍与发布权限

主审把能直接越过任务完成条件的 C1 从 High 上调为 Critical。目录联接风险采用模拟路径，按 Medium 记录，真实平台结果待 CI 核实。改名死锁按 High 记录，因为会持续占用唯一工作位置。多个入口对同一事实的误判合并记录。脚本无法独立证明宿主实际执行过测试，使用说明已明确这个限制。

用户要求验收通过后正式发布 2.0。当前报告仅记录首次输入与后续定向检查。提交、更新默认分支、创建与推送正式标签、远端推送需另行明确。首次授权已用完，不能沿用到修复后的 2.0.0 工作树。未发布、未迁移真实项目、未更新个人技能。
