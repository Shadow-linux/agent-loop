# Codex 2.0 自主交付与项目看板全量验证

2026-12-13 · 源码维护验收 · 技能版本仍为 1.5.9 · 开发分支 `codex/2.0`

## 结论

**74.65 / 100，FRAGILE（未满 75）。** 54 个 Shell 脚本和 612 个 Python 测试通过，六域审计发现 8 项 High、11 项 Medium，没有已证实的 Critical。原始脚本没有覆盖所有合法的中断、复核处置和跨功能切换。此次输入不能据此进入发布。以下结论严格对应首次验证的输入，在后续修复中保留为基线。

## 输入、授权与证据

- 本次验证针对工作树，基线提交为 `48a8460b92130b20edd132ceb19884cf8e9c8145`。共 523 个已跟踪及非忽略未跟踪文件，有 26 个修改、42 个新增，索引无暂存改动。这份事后报告未计入。
- 本机 macOS 26.5 arm64，Bash 3.2.57、Python 3.14.5、Ruby 2.6.10、Git 2.50.1、Node 22.15.0。在已展示命令、工作树清单、成本和判断范围后，人类单独确认本地执行一次。脚本 `validate-dashboard-once.sh` 的 SHA-256 为 `c59a36b6a946c2a32b0feb0c7e91c9ad72c016dc3b28f9948867ab5e1bb5f3f9`。
- 脚本前后分别核对分支、HEAD、暂存区、状态、路径、权限和内容。输入 SHA-256 均为 `cf0a2e07c4816dff691d7ee2881602e17b312e638deeb15c4fa0e00653444a3f`。本轮输入补丁 SHA-256 为 `ea296c686a00a6d00a5ad68e04b1102dfa6428d1fe3e1a03fd9cd5ac664c8127`，从基线归档还原后核对了全部 523 个文件的内容与可执行位，零缺失、零多余。
- 对 `tests/*.sh` 匹配的文件逐个执行 `bash "$test_file"`，54/54 通过。执行 `python3 -B -m unittest discover -s tests -p 'test_*.py'`，612/612 通过，128.262 秒，无跳过。YAML、JSON、脚本语法、366 份 Markdown 围栏、新文件行末空格、两份 JS 语法和 `git diff --check` 全通过。组合退出码 0。脚本内部调用的检查不重复计数。
- 六域分别由独立审查者只读推演。主审交叉核对控制源、阶段指南、清单、模板、示例、实现、场景与测试，合并同源问题。除下述可执行证据外，表中均为规则和代码路径的推演。未访问真实业务项目，验证脚本未派发真实 Codex CLI 或触发外部 CI。未做跨平台实机验收。
- 人类只授权本轮验证。未授权提交、推送、PR、合并、打标签、发布或变更默认安装渠道。修复后的新工作树需要另行确认方可重跑全量。

## 六域评分

| 审计域 | 权重 | 结果 | 分数 | 核对结论与需补回归 |
|---|---:|---|---:|---|
| 逻辑正确性 | 20% | CONFLICT | 72 | 权限和票据基础有效。补主管职责、阶段屏障、局部写入与复核处置。 |
| 自主推进 | 15% | CONFLICT | 66 | 正常可补 AC 缺口并保留失败依据。补暂缓中的 Helper 留证、升级重绑、技术失败诊断。 |
| 项目接入与知识 | 15% | GAP | 82 | 主接入顺序及双 Gate 有效。补远程、轻量变更、需求来源、多流程图及目录链接。 |
| 开发与测试 | 20% | CONFLICT | 74 | Plan 与完成条件可达。补证据类型、升级档位、复核修复和误报路径。 |
| 项目记忆 | 15% | GAP | 82 | 单一活动功能与普通汇总可达。补索引详情变更、低置信度、切换与边界汇总。 |
| 下一步建议 | 15% | CONFLICT | 73 | 基础入口隔离明确。补阻塞分流、已移除工作、具体任务与验收定位。 |

## 本次输入的问题

以下行号固定在验证时的输入。高风险项优先。

1. **High · 主管职责**。`scripts/delivery_host.py:23–36,85–104` 把临时执行者当作受派者，又要求它直接写 `done`、裁决发现并维护记忆。`scripts/deliver.py:89–95` 和 `scripts/delivery_loop.py:390–394` 自动采纳并继续。按 `references/stage-guides.md:1356,1486,1494`，主管须核对实际输出。连续运行遇主管专属动作应把已有票据和证据交给主管，不能另起一个人类审批。
2. **High · 复核失败后的出口**。`scripts/delivery_loop.py:291–299,332–351,363–368`、`scripts/delivery_planner.py:106–107,149–155` 在独立复核失败后只能挑任务修复或停止。误报有反证也无法消除，普通修复一定重派。`references/stage-guides.md:1496–1514` 允许有据驳回，要求根据修复后覆盖是否仍有效决定是否重审。应保留原问题和复验证据，区分误报、可留存的非阻断项、普通修复与实质变更。
3. **High · 部分实施后受阻**。`scripts/delivery_loop.py:178–181,281–284` 禁止带改动票据直接重放是正确的，但也拒绝唯一当前任务如实进入非终态或报告阻塞。`references/runtime.md:900–909` 允许记录原状态和阻塞。应在不改变范围和旧评审凭据的前提下记录中断，恢复时核实解除依据。
4. **High · 跨阶段派发**。`scripts/delivery_project.py:167–189` 没有完整识别 `templates/tasks.md:64–68` 的阶段验证条件。`scripts/delivery_planner.py:117–131` 会在上一阶段暂缓时选中后续无显式依赖任务。未表示的屏障应交回主管按原流程核实。
5. **High · 验证依据变更**。`scripts/delivery_store.py:200–202` 排除工作流目录，`scripts/delivery_project.py:318–335` 只追踪主摘要和当前功能。直接使用的 Enterprise 详情单独变更时，`scripts/delivery_loop.py:175–181,275–280` 无法准确判断是否有副作用。应绑定索引所指的文件存在性和摘要，避免扫描无关记录。
6. **High · 局部暂缓**。`references/skill-routing.md:36–45` 要求阶段前留存 Helper 解析，`scripts/delivery_loop.py:286–289` 却要求暂缓时整份记录摘要不变。仅添加必要的解析证据就无法暂缓。应严格限定可接受的留证增量，继续拒绝其他变更。
7. **High · 档位提升后续接**。`references/runtime.md:207` 要求提升后在原授权内重新绑定验证。`scripts/delivery_project.py:301–309`、`scripts/delivery_loop.py:142–145,175–181` 固定了档位与测试设计，却没有区分安全收紧与真正的授权变化。需有主管核实后的受限路径，禁止抹掉已有失败与执行预算。
8. **High · 阻塞归因**。`scripts/delivery_project.py:231–254` 未保留阻塞原因。`scripts/delivery_planner.py:96–102` 把再次失败与技术障碍归到人类确认。`references/runtime.md:462–472` 要求先诊断、可验证则验证，确需裁决才询问。阶段人工确认的不同 Markdown 列表符号也应一致识别，已合并入第 4 项。
- **Medium · 切换后漏报**。`scripts/delivery_planner.py:88–93` 优先提示权限问题。`scripts/delivery_loop.py:99–117` 仍保留旧票据，`scripts/board_project.py:98–122,171–192` 却不再提示。切换功能时要单列脱敏告警，隔离旧预算、事件与同号任务。
- **Medium · 记忆置信度**。`templates/project/architecture.md:39–42` 允许全文证据为低置信，`scripts/board_memory.py:127–157` 只查条目。低置信的观察会误显为生效，应继承全文置信度且冲突从严。
- **Medium · RED 证据**。`references/autonomous-delivery.md:53`、`scripts/delivery_host.py:20` 的提示排除了当前可复核的脚本、API 和 UI 失败证据。应遵循 `references/runtime.md:175–177`，同一失败必须当场复现并在修复后重新验证。
- **Medium · 已有验证分档冲突**。`references/stage-guides.md:1463` 与 `references/runtime.md:207` 对同一已知失败反复出现的要求不同。按 runtime 从 `focused` 升到 `full`，若同时发现测试判据弱则直接升到 `high-assurance` 并修订测试设计。
- **Medium · 已有 Phase 汇总缺口**。`references/requirement-management.md:49–50,195,224–244` 对部分实施及混合未决阶段没有完整规则。所有阶段都被替换或拒绝时仍可推断为已实现。须有实际实施事实，不能凭终态数量宣布完成。
- **Medium · 已获准删除范围的任务**。`scripts/delivery_planner.py:100–102,143–144` 把所有 `skipped` 当作尚待批准。需区分已核实移除与仍占验收、被依赖或证据不足的任务。
- **Medium · 推荐不具体**。`scripts/board_project.py:98–114,171–186` 遗失目标验收项和部分任务定位。`templates/dashboard/dashboard.js:596,695–710` 会把无关的提案置于当前决定。应保留唯一目标，避免替用户制造待决问题。
- **Medium · 接入提示不完整**。`scripts/board_project.py:148–158`、`scripts/board_inventory.py:297–310` 丢失 `remote-entry`、只有 `changes/` 和 `Memory Result: human-review` 的差异。参照 `references/runtime.md:585–594` 保持远程优先、轻量变更扫描和只读提示。
- **Medium · 需求来源误指**。`scripts/board_inventory.py:125–138` 当缺少有效指针且多个文件并存时直接选择 `product.md`。与 `scripts/check-feature-context.py:192–204` 的准入事实不一致。保留历史材料并将来源标待核对。
- **Medium · 已有多流程检查**。`scripts/check-onboarding-core-flow-coverage.py:228–230,265–281,425–446` 把所有流程的图号互用，或先命中普通主题行。应匹配完整流程编号、限定 Gate 表段并保留缺图检测。
- **Medium · 已有目录检查**。`scripts/check-onboarding-core-flow-coverage.py:81–83,160–175` 未逐层检查 `08-review` 父目录。外部链接下的普通文件会被读取，应在选择候选前检查路径归属。

## 通过的场景与未通过的边界

| 场景 | 交叉检查与结论 |
|---|---|
| 普通 Chat、模糊目标、状态查询 | `SKILL.md:44–46`、`references/stage-guides.md:293–321` 和四个技能入口保持意图分离。闲聊不建文档，启动先看当前目标和证据。检查与整理预览不派工。 |
| 新旧项目、远端与不可靠索引 | `references/runtime.md:404–466` 和根导航先识别远端、过期记忆和 Active Feature。真实代码优先于 Agent 摘要，原始人类材料按字节保留。单一旧根可预览，双根拒绝自动选择。 |
| Evidence Graph 与 DDD 接入 | `references/workflow-checklists.md:276–370` 和 `references/onboarding-knowledge-base.md` 分开 Onboarding Spec、Onboarding Tasks 与后续 Full Execution Gate。缺可靠证据不推定知识已齐。 |
| 复杂需求 | `references/runtime.md:239–268,355–403` 与 `references/workflow-checklists.md:66–106,394–407,510–540` 支持 Standard 产品定义、人工确认、Decision Scan、必要的 ADR、Feature Product Slice。接受的 ADR 和实现冲突时回到 Drift Check 或 Decision Scan。 |
| 简单需求 | Brief 仍需 Product Human Review。无需 ADR 时直接走适用的产品切片，`product.md` 保持产品含义的权威。未新建 Feature Product Brief。 |
| 两个 Gate、Contract 与计划 | `references/workflow-checklists.md:482–509,595–609,660–735` 中只接受包不启动。默认无 Contract，写入、接受或破坏性变更仍需独立依据。实施必须已有有效的计划或合法的 No-Plan 事实。 |
| 初始行为与显式 Bug | 匹配当前失败的 RED 后需要 GREEN。非行为工作须说明 N/A。受限 Review Repair 和明确可用的 Lightweight Change 进入 Repair-First。运行说明的证据范围另见上文。 |
| 当前证明与评审 | `references/runtime.md:894–939` 要求验证、已有测试义务、Task Completion Review、偏差处置。额外回归建议只在当前义务满足后才不阻塞。历史勾选和局部验证不够完成整体验收。复核处置的冲突另列。 |
| 生命周期与多阶段 | 同时只允许一个 Active Feature。Pause 撤销继续执行的依据，Resume 默认 Strict。Close、Reopen 和功能切换保留独立人类决定。已完成阶段加延期阶段仍是部分实施。全为取消的反例单列。 |
| Follow-up 与 Submit | `references/stage-guides.md:827–906` 先调查归属。`references/submit-and-integrate.md:53–114` 先处理阻塞、复核、漂移和验证，再请求相应 Git 操作。`ready-for-review` 不会自行提交、发布或关闭。 |
| 跨功能记忆与看板 | 归档与完成分开，当前和历史同名 T001 不共享证据。仅 Feature 层引用不推断任务使用。固定离线模板转义嵌入数据，刷新失败不会重复派发。待核实记忆与跨功能警示的边界仍有问题。 |

## RED、GREEN 与证据边界

- 接入阶段先观察到快捷命令缺失、按编号检查失败、旧需求状态被误判为缺失、原文按逗号拆断、旧根路径冲突和待确认任务被显示为执行中。已以 `tests/test_loop_board.py`、`tests/test_board_inventory.py`、`tests/test_board_memory.py` 和 `tests/test_codex_shortcuts.py` 固定对应边界。初版窄屏整理视图溢出 28 像素，部分关系线标签有裁切，已修复并复查。
- 定向结果为 81 项 Python 用例、16 项根引导用例、两条根引导 Shell 入口通过。它们与全量重叠。浏览器单独验证固定模板、五种视图、宽窄屏、明暗、减少动态效果、快捷键和同号任务。157 项任务、165 个节点的样例验证分组与搜索。浏览器数据来自隔离项目和样例，未连接用户真实项目。
- 本轮脚本的 GREEN 仅能证明已有断言。语义审计里确认的反例作为下一轮 RED 基线。不能用上面的 612 项结果证明后续修复通过，也没有用较早版本的评分代替本次结论。

## 未采纳或降级的意见

- 不把需要主管核实人类授权和测试含义当作缺陷。工具只能核对已读事实，不能从字符串、已经存在的网页或进度文件授予权限。
- 切换后的未回报动作仍由底层票据保护，未发现实际重复执行，故按显示与推荐风险处理。低置信项目摘录同样只影响展示，不能写回项目。
- 无法安全投影的旧结构允许回到原控制器。拒绝猜测编号、设计切片、缺失映射和不支持的环境比自动迁移安全。浏览器使用离线数据，宿主在边界更新快照，已打开的页面需手动重新载入。

## 修复后的定向复查

本节单独记录第一次全量验证结束后的改动。它不改变上面输入的六域评分，也不代替新输入的全量验证。

| 对应问题 | 先观察到的失败 | 修复与定向复查 |
|---|---|---|
| 主管职责、独立复核、阻塞路径 | 5 组压力场景出现 4 个断言失败和 3 个错误。临时执行者接到完成裁决，误报要求填写修复目标，普通修复无条件重派。 | `tests/test_delivery_cli.py` 和 `tests/test_delivery_loop.py` 验证主管接回原票据、驳回反证充分的误报、非阻断项处置、普通修复与实质变化分流。复验失败先回诊断，禁止直接重试。 |
| 部分实施、局部暂缓、范围移除与记忆 | 6 组用例有 3 个失败、3 个错误。已索引的测试说明变化未被察觉，记录技能解析后任务无法暂缓。 | `tests/test_delivery_loop.py`、`tests/test_delivery_planner.py` 和 `tests/test_delivery_project.py` 覆盖真实阻塞的原状态、他项保护、仅追加解析依据、已获准移除范围且不再承担验收或依赖的任务、企业记录变动和跨步证据时效。 |
| 验证要求与证据 | 升级复验先出现 1 个失败和 3 个错误。补充断言确认旧测试设计和执行中已撤回的证据均能被误用。指南还丢失了一句既有检查要求。 | 主管先核对 Test Design、Plan 与一致性，再按更严格的档位续接。失败与额度保留，旧项目缺档位沿用 `full`。不得用续接降级或改变范围。保留验证阶段检查，明确当前脚本、API 和 UI 复现可以提供 RED。 |
| 跨阶段与跨功能 | 四种阶段条件都能被忽略。切换权限后未结动作被覆盖，检查结果丢失 AC 编号，远程入口按本地项目建议。 | 共用 `scripts/stage_barrier.py` 识别阶段字段。快捷入口保留目标、脱敏警示、轻量变更扫描与远程入口提示，旧预算不挂到新功能。 |
| 历史需求、记忆和汇总 | 旧需求指针不唯一、低置信摘要、取消阶段被算作已交付、已完成变更遗漏人工记忆核对。 | 清单和图谱分别通过 20 和 16 项。阶段汇总先要求真实实施，冲突保留现状并核对。原文和历史关系不自动迁移。 |
| 项目接入 | 多流程图号和表段混用、父目录链接与单流程模块共用图表共 6 个反例。 | `tests/test_onboarding_core_flow_coverage.py` 18 项通过，校验完整 Flow/Slice/Diagram ID、Gate 结果列与目录边界。 |

最终定向 Python 用例 **211/211** 通过，54.613 秒。命令如下。

```sh
python3 -B -m unittest tests.test_delivery_project tests.test_delivery_loop tests.test_delivery_planner tests.test_delivery_cli tests.test_delivery_console tests.test_delivery_guidance tests.test_autonomous_delivery tests.test_board_inventory tests.test_board_memory tests.test_loop_board tests.test_codex_shortcuts tests.test_onboarding_core_flow_coverage tests.test_python_checker_contract tests.test_root_agents_blocks tests.test_root_agents_lossless_slimming
```

另外单独执行了 `validate-root-agents-block-refresh.sh`、`validate-v1.2.4-root-stage-coverage.sh`、`validate-v1.2.4-state-lifecycle-repairs.sh`、`validate-progressive-verification.sh` 和 `validate-onboarding-core-flow-completeness.sh`，均通过。浏览器按新模板复查 980 个状态，157 项任务的样例在 5 个窗口宽度下未丢失直接关联。实际隔离样例在 17 步中修复一次失败，两项验收均有当前证明，停在等待人类查看结果。该实验由确定性执行器驱动，独立只读探针代替真实模型审阅。
