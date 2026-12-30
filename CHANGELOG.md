# Agent Loop Changelog

## 2.1.3 — 2026-12-30

- 新增可选入口 `$loop-maintain` 和 `/loop-maintain`（仅此命令为 Beta）。后台定时巡检项目任务、整理项目记忆。默认关闭，首次开启默认每 6 小时，可选每 4、12 小时或每天定时。平台确认开启或恢复后先整理一次。重复开启复用计划，暂停保留记录。
- 看板增加「定时巡检」快照和可复制的命令。区分待确认、已开启、已暂停和实际巡检结果。安装、查看、登记子项目不启用定时任务。
- 维护只覆盖明确授权的项目。写回前核对单向登记、项目归属和笔记原文，跳过已撤销、独立维护或被并发修改的内容。

## 2.1.2 — 2026-12-30

- 新增可选命令 `$loop-manage` 和 `/loop-manage`。查看候选、纳入子项目和解除管理都从上层发起。只维护上层索引，保留下层原件和普通引用。只刷新已安装的入口不会自动新增命令。
- 看板「子项目管理」区分明确登记和普通线索，可从相对路径生成当前工具的命令。页面只读，命令需发到上层项目会话。
- 安装前识别单行 YAML 映射和十六进制转义中的同名快捷入口。看板排除示例小节和折叠内容中的管理样例，遇到同名项目提示核对路径。
- 在嵌套或平级项目间切换时，先确定目标、任务和记忆的归属。上层索引只指向原件，各项目保留自己的规则、进度和协作设置。整理索引不复制下层细节。
- 交付概览和普通 `start`、`check` 提示含关联线索的本地笔记，不读取其他项目。区分按时间显示的旧计划与 Agent 根据实际影响给出的下一步建议。
- 修正换行引用、私密续行、图片、任务标题和绕回本项目的相对路径可能造成的误报、漏报或路径外露。
- 保护独立项目的笔记和看板。跨过内层仓库或笔记根的目录别名会被拒绝，同一项目内部的普通别名仍可用。
- 从旧版升级时，请[更新主技能并补装快捷入口](skills/agent-loop/Usage.md#单向管理子项目)，重开会话后用 `$loop-board` 或 `/loop-board` 重新生成看板。无需迁移项目笔记。

## 2.1.1 — 2026-12-29

- 新需求和每个新任务各记创建时间，待办也有时间。进展、交付和核验沿用各自记录，范围调整可单记更新。看板区分需求自身的时间和最近的子任务活动，记忆区分创建、变更与文件修改。
- 修复旧交付或核验缺时间时可能盖过带时间的新进展、导致续接遗漏任务的问题。旧证据留在变更记录里。全无时间的旧笔记继续按行序读取，不回填猜测日期。
- 保留跨行要求中的未完成事项，避免私密续行里的链接路径和命令出现在看板或整理提示里。修正无效时区被当作记忆更新日期的问题。
- 时间和标点不能单独作为核验依据。在「下一步」与待办之间插入更新记录，仍能续接待办。私密清单下未完成的事项保留提示。

## 2.1.0 — 2026-12-29

- 主 Agent 在普通交付中主动找回任务、核对要求和整理相关记忆。一个目标可保留多条要求和例外，插单、换工具或用户改口后，可沿原记录继续。
- 看板分开显示本期要求、任务进度和核验依据，优先列出遗漏，支持打开关联需求。近期记录使用带时区的实际进展、交付和核验时间。
- 当最新核验说明被隐藏时，看板提示查阅原始笔记，旧结论移入历史。独立交付记录得以保留，未完成的事项仍可续接。
- 项目已有规范优先。遇到影响选型的疑问，按需查原始资料。完成后可建议关单并保留历史。关闭、归档和删除分别需要授权。
- 快捷入口支持 `--refresh-existing`，只刷新选定范围内已有的托管命令，保留未安装项和本地定制。主技能单独更新时只提示检查。

## 2.0.9 — 2026-12-25

- Agent 自主决定是否测试，优先定向。轻量且有价值的本地全量测试可直接执行，可能明显拖慢开发时先征得用户同意。
- 续接、协作收尾和看板缺少核验标记都不会自动触发补测。已授权的 Git 操作照常触发常规钩子和 CI，不额外手动重测。用户明确的限制仍然有效。
- 看板区分「已交付」和「已核验」，同一任务只计一次。新交付不会沿用旧核验结论，未勾选的待办仍可续接。记忆图谱优先显示下一步或当前交付，支持搜索交付正文。

## 2.0.8 — 2026-12-23

- Agent 根据改动影响选择定向测试、结构与集成检查或全量测试，跨会话复用仍有效的结果。满足交付和项目要求后及时收尾。
- 仅要求提交时，Agent 核对提交范围，说明已有证据的局限，不启动或委派测试。项目必检项或 Git 钩子会额外触发测试时，先说明冲突，保留项目限制。
- 提交前按需整理本次工作范围内的过时记录，保留未完成项。只提交暂存内容或代码时不改笔记。单独调用 `loop-tidy` 仍默认只预览。

## 2.0.7 — 2026-12-17

### 2026-12-18 同版本更新 · Loop Team 命令名称

- Codex 菜单显示「Loop Team · 团队协作」，安装提示和快捷命令列表统一使用「Loop Team」。看板侧栏和设置面板保留「Agent Team」。命令仍为 `$loop-team` 和 `/loop-team`。
- 已安装用户请在更新主技能后[刷新快捷入口](skills/agent-loop/Usage.md#安装和项目引导)并重开会话。重新生成看板后，快捷命令列表才会显示新名称。

### 2026-12-18 同版本更新 · 安装方式选择

- 首次安装或升级时，引导 Agent 核对 Codex 和 DeepSeek Harness 的桌面应用、命令行工具与现有副本。双平台新装优先共享，升级沿用兼容位置，尊重指定平台和项目范围。
- [安装说明](skills/agent-loop/Usage.md#安装和项目引导)增加两端通用的请求示例。快捷入口先按所选平台只读检查，再按授权安装或刷新。单独运行脚本的默认行为保持不变。

### 2026-12-18 同版本更新 · Codex 与 DeepSeek Harness 接续

- Codex 和 DeepSeek Harness 可在同一工作目录轮流继续任务。沿用项目引导、目标和记忆，核对实际文件、未提交工作与任务中的下一步。只读 `start` 增加 `openTasks` 帮助查找未完成的任务。
- 旧交付后新增的未核验任务和单独一行「下一步」后的首行正文可以在续接时看到。记忆图谱可按任务下一步、核验依据、交付摘要和记忆历史搜索。
- 一套主技能和五个可选快捷入口支持 Codex 的 `$` 与 Harness 的 `/`。快捷入口安装器支持 `--host both` 或 `--host dsh`，默认保持 Codex 行为。共享安装后请在两边各开一次新会话核对。
- 看板按导出工具提供对应命令。Agent Team 沿用同一项目引导中的协作偏好，只有 Codex 可用 `$loop-team on 2`。Harness 沿用自身限制。
- 看板侧栏的 Agent Team 文字每 5 秒从左向右显现一次。图标与协作状态保持静止。开启减少动态效果、强制颜色或打印时使用普通文字。
- 已安装早期 2.0.7 的用户请[更新主技能和快捷入口](skills/agent-loop/Usage.md#两个工具一起使用)，再用 `$loop-board` 或 `/loop-board` 重新生成看板。无需迁移现有项目笔记。

### 2026-12-18 同版本更新 · 两种开启方式

- [Agent Team](skills/agent-loop/Usage.md#agent-team) 提供两种开启方式。`$loop-team on 2` 设置每个会话最多并发 2 个子 Agent，保留更低上限。`$loop-team on` 沿用 Codex 当前的并发上限。`$loop-team off` 关闭主动协作并保留上限。
- 看板为两条开启命令分别提供说明和复制按钮。Python 3.11 及以上版本可展示已保存的项目上限。已有用户需更新主技能和快捷入口，再用 `$loop-board` 重新生成看板。

### 在原会话管理 Agent Team

- 同版本更新将看板侧栏、协作面板和 Codex 快捷入口的显示名称统一为 **Agent Team**。命令和已有协作偏好保持不变。
- 新增第五个可选快捷入口 [`$loop-team`](skills/agent-loop/Usage.md#agent-team)。单独发送只查项目偏好，加 `on` 开启、`off` 关闭，也支持「开启」和「关闭」。设置后更新已有看板，不创建新看板。
- 侧栏用绿色和橙色标签显示已开启和已关闭。点开可以复制对应的短命令，在目标项目的原会话里发送。复制不会修改设置或打开会话。旧页面的带码请求仍会核对来源。
- 已安装快捷入口的用户请在升级主技能后更新快捷入口，再新开会话查看 `$loop-team`。安装前检查现在能识别引号内带空格、带标签或锚点、使用 Unicode 转义的同名技能。
- 修复 HTML 属性中的示例被误读为协作偏好、交付或核验结果、记忆引用和历史审批的问题。保留真实的链接目标和原文件。
- 修复空目录首次生成看板后，重复保存相同协作偏好仍重写页面的问题。
- 升级后用 `$loop-board` 或 `$agent-loop 打开看板` 重新生成页面。已有协作偏好和项目笔记无需迁移。

## 2.0.6 — 2026-12-17

### 按需委派，核实后把成果记回原任务

- 看板新增[项目级子 Agent 协作](skills/agent-loop/Usage.md#子-agent-协作)。开关生成请求，用户在目标项目发送后，由 Codex 核对项目及引导版本、保存偏好并按请求更新快照。新会话从项目引导读取。旧项目默认不要求委派，无需迁移笔记。
- 开启后优先考虑有价值的并行调查、分工开发和独立复核。关闭时仍可明确要求本次使用子 Agent，单次要求不改变项目偏好。主 Agent 负责整合、验收和不可用时的接手。升级后请刷新已选装的快捷入口，重新生成看板。
- 协作时按交付物分工，主 Agent 核实反馈和整体结果，把有效依据与遗留项写回原任务。迟到的反馈按当前内容核对，避免任务重排后记错位置。无需新增卡片、日志或后台服务。
- 修复示例里的协作开关、交付结果和旧审批被当成真实记录的问题。项目开关在引导中独立成段，引导结构冲突时提示核对。
- 修复文档中的标签写法遮住待办、依据链接和历史标题的问题。看板按原顺序显示“下一步”清单，勾选项下的说明不再遮住后续待办。列表结束后空一行再写核验和交付结论。历史约定仍可查看和检索，缩进代码示例不再产生旧审批或关联。

## 2.0.5 — 2026-12-16

### 在原任务上按本轮约定核验

- 同一成果的修正和复查沿用原任务。按本轮约定核验，保留未完成的检查，后续计划可以留在原卡或关联已有需求。
- 看板、列表和详情优先展示下一步和核验依据，同卡多条待办或依据不再互相覆盖。需求和任务的变更记录默认折叠，仍可搜索和展开。无需迁移笔记，状态判断不变。
- 升级主技能后，请[刷新已安装的快捷入口](skills/agent-loop/Usage.md#安装和项目引导)，让 `$loop-start` 和 `$loop-check` 使用新指引。用 `$loop-board` 重新生成看板即可看到新版布局。

## 2.0.4 — 2026-12-16

### 精简 Codex 安装包

- 主技能从 375 个文件精简到 49 个，移到 `skills/agent-loop/`。安装时只带运行文件、中文手册和可选快捷入口的模板。开发文档、测试、示例和历史记录留在源码仓库。
- 快捷入口安装器能识别整体缩进的 YAML 中声明的同名技能，保留已有入口。嵌套字段里的名称不影响安装。
- 修复列表、引用和分隔线下的代码示例误报交付、生成错误关联或遮住后续任务的问题。任务与记忆可通过明确的文件链接引用旧 ADR，历史决定仍保留原件和历史标记。
- 从固定版本升级时请明确选择 `v2.0.4`，并刷新已选装的快捷入口。手动安装时只复制技能目录。升级前先核对旧副本和本地改动，按[安装说明](skills/agent-loop/Usage.md#安装和项目引导)操作。项目笔记无需迁移。

## 2.0.3 — 2026-12-15

### 切回任务时找回上下文，按需核对项目记忆

- 切换任务后从用户决定、实际产物和未完成事项恢复目标。遇到风险时用实际输入查找相关例外，核对适用范围再决定是否采用。
- 交付中精简相关记忆，保留下次回查的线索、反例、依据和有效链接。清楚的笔记无需改写。
- `check --memory` 可找到可见表格和摘要之外的内容，并标明正文与历史等命中位置。仍然只读，不返回整篇长文。
- 修复行内链接和引用式链接换行后将示例误报为“已核验”的问题，避免链接地址干扰记忆查询。

按[升级说明](skills/agent-loop/Usage.md#安装和项目引导)更新主技能和已选装的快捷入口，已有项目笔记无需迁移。

## 2.0.2 — 2026-12-15

### 主动复用错误经验，按需整理项目记忆

- 在授权交付中，Codex 主动查用相关记忆，把经核实、能改变下次做法的错误经验写回原主题，随手合并重复说明，修正过时结论并保留来源。无需额外命令，只读检查和整理预览不写入。
- 反复修不好时先检验之前的共同假设，按风险选择反例，用实测结果说明边界。优化以真实需求和可比较的基准为准。
- 看板和检查命令统一识别缩进、尾部井号与「历史记录」标题，避免历史核验或相邻任务的结果混入当前进度。摘要遗漏时回查记忆原文，整理时保留任务上的有效引用。
- 安装前检查同名技能时，识别另起一行且带引号或注释的名称。发现冲突时保留现有内容，不写入第二份快捷入口。
- 项目记忆图谱随窗口高度伸缩，底部保留图例、缩放工具和快照提示。并排显示时，右侧详情与图谱等高，较长的关联列表可独立滚动。

升级时请从 `v2.0.2` 分支更新主技能，刷新已选装的快捷入口。下次授权交付时，Codex 会保留团队约定并更新项目引导。已有笔记无需迁移，需要新版看板时用 `$loop-board` 重新生成。

## 2.0.1 — 2026-12-14

### 自动记录进展，按需查看看板和方案

- 已接入项目的普通开发请求和 `$loop-start` 都会在主要工作开始前复用或新建目标笔记，按可独立核验的结果拆分任务。独立的小改动仍可直接交付。
- Codex 随实际进展记录阶段结果、阻塞和剩余事项。核验后写明依据，交付前核对需求并更新可复用的项目记忆。只读、仅规划和限制写入的请求继续按原范围执行。
- 需要最新快照时说「打开项目看板」或使用 `$loop-board`。普通交付、整理及迁移不生成或刷新看板。页面标明生成时间，内容相同且权限安全时保留原快照。
- 默认在对话中说明方案和验收结果。文字或表格说清楚就不再问。重要取舍仍难看清时，Codex 可以随建议问一次是否需要网页。你明确要求或同意后才生成独立 HTML。直接选方案、拒绝或未回复都不会触发报告。看板仍按需生成。
- 目标笔记仅用二级标题表示任务。`### 变更记录` 和 `### History` 小节保留旧进展，既不新增待办，也不让过去的核验结果或下一步改变当前进度。
- 记忆详情保留缺少完整日期的变更说明和小节标题，避免把历史误记混入当前待讨论事项。完整有效的日期仍单独显示在时间轴。
- 快捷入口安装前也会检查长文件头和分行名称中的重名技能。任务重新开始后，即使进展中含有需隐藏的路径或网址，看板和只读查询也能显示「有进展」。
- 保留历史交付记录。任务明确续办或仍有下一步时，需求显示「有进展」。跨行代码示例中的核验标记和链接不会变成真实成果和引用。转义、未写完的行内链接和带无效标题的引用定义不再生成记忆连线。
- 看板采用彩色莫比乌斯带图标，两侧的圆弧和渐细的高光勾出柔软的翻折。升级后刷新已选装的快捷入口，下一次在项目中交付时，Codex 会按权限更新项目引导。旧笔记无需迁移。

## 2.0.0 — 2026-12-14

### 版本分支 · 看板阅读与任务展开

- 需求、任务和项目记忆的正文保留 Markdown 排版。长笔记可以按小节跳转，核验依据、交付记录和下一步分别显示。
- 在看板卡片或列表行内展开记录。需求详情默认展开第一项有进展的任务，可同时对照多项。查看关联记录后返回，保留展开项和阅读位置。
- 记忆详情底部的「查看记忆脉络」与「在图谱中定位」并排显示。
- 阅读器随离线快照一起生成。链接和图片只保留说明文字，笔记中的 HTML 不会作为页面元素执行。旧快照需要用 `$loop-board` 重新生成。

### 版本分支 · 项目记忆看板

- 全局图和直接关联图取消分页。需求、记忆和任务按实际引用聚拢，支持拖动、缩放、搜索定位和返回全图。未关联的历史任务默认收起，可展开或直接搜索。
- 脉络箭头按筛选结果逐条切换，记忆列表支持每页 10、20 或 50 条，页面内提供使用说明。
- 变更记录可以显示笔记中明确写下的日期和说明，文件修改时间单独列出。已有笔记无需迁移，更新技能后用 `$loop-board` 重新生成快照。

### 安装与项目接入

- 接入或在选用 Agent Loop 的项目中交付时，Codex 直接创建或更新生效的项目引导。改动前留存原件，保留团队命令和旧托管区内的定制。内容一致、只读检查或限定编辑范围时不重复写入。
- 安装器支持 `--check` 只读检查，显示四个可选快捷入口的用途，提示重复安装和自定义入口冲突。更新引导与安装快捷入口、迁移旧数据分开进行。
- 在新会话中使用 `$agent-loop` 即可接入，Dashboard 快捷命令面板支持复制接入、选装和四种日常操作的示例。
- 看板忽略新笔记里的缩进代码示例，按实际引用位置关联记忆。首次导出时，支持 POSIX 权限的系统只允许文件所有者读写快照。

### 自主交付

- 2.0 面向 Codex。给出目标后，当前会话根据实际工作选择方法、实现、验证、修复、复核并交接。没有独立后台执行器。
- 简单工作直接交付。跨会话工作直接写 Markdown，多项目标可以同时存在。取消试用版的状态流转、唯一活动槽、逐步 JSON 回报、固定编号和强制重试次数。
- 允许独立复核者按范围核对原件或修正笔记，由主 Agent 复核实际结果。重大决定、合同、外部操作和项目生命周期继续保留相应的人类授权。

### 项目记忆与看板

- `goals/` 存放目标与结果，`memory/` 留下会影响下次工作的结论、来源和适用范围。用普通链接建立关系。
- 固定离线网页支持交付概览、需求与任务看板和列表、记忆图、整理预览、深浅主题及键盘操作。看板展示记录，不能批准或阻止交付。
- `$loop-start`、`$loop-check`、`$loop-tidy` 和 `$loop-board` 可选。两套根引导都强调真实成果、可自主修正的笔记和局部阻塞。个人安装与项目接入分开。

### 升级注意

- 旧版的强制流程、阶段校验器、写入式迁移、独立 worker 和执行型 CLI 已退役。旧脚本调用方需要改用新入口。保留原项目，按 [迁移说明](skills/agent-loop/Usage.md#旧项目迁移) 由 Codex 整理。
- 旧需求、Feature、Task 与 ADR 可在历史视图查阅。旧编号只用于追溯。支持带中文、括号和空格的决策引用，按实际本地链接关联，不跟随外部目标。
- Python 只用于可选工具。命令使用 UTF-8 输出。技能源仓库的发布检查与业务项目的交付流程分开。

## 1.5.9 — 2026-08-29

_当前状态：正式稳定版；最终 Human Review、54/54 Shell contracts、464/464 Python tests、机械检查与六域审计通过，评分 99/100 STRONG。正式发布使用稳定分支 `v1.5.9`、tag `stable-v1.5.9`，默认安装通道 `main` 与三个已配置发布端使用同一发布提交；installed Skill 同步不属于本次发布授权。_

### Inline Task Review 与 Final Review
- 将快速且强制的 Task Completion Review 内联到 Task Done Gate；每个 `done` Task 保留 current evidence pointer，普通边界内修复以 fresh proof 刷新 currentness，无法真实刷新时返回 `review`。
- 全部 in-scope Tasks、Feature-wide Required Verification、authority、dirty-work attribution 与 rollback 前置 current 后，Agent 自动派发一次只读 Final Review Subagent；Feature Completion 与 Close 消费该证据，不再重复 Feature Close Review，Human Close Gate 保持不变。
- Task Auto-Run 完成最后 Task 后采用互斥终点：全部前置 current 时 dispatch Final Review；仅 Feature-wide verification 缺失/过期时进入 Verify；其他缺口返回 owning Task、authority recovery/Human Gate、workspace、rollback 或对应 stage owner。

### Agent-Owned Delegation 与 Review Repair
- Subagent dispatch 本身不新增 Human Gate；委派行为只继承当前 stage、已有授权/write grant 与 assignment boundary 的交集，Product、ADR、Contract、Git、Release、External Action 等既有 Human Gates 均保留。
- helper 缺失不再等同 runtime dispatcher 缺失；dispatch 失败先进入 Diagnose Failure 并重试可用 dispatcher，只在诊断证明没有任何 Subagent dispatch mechanism 后才允许 recorded controller fallback。
- Final Reviewer 的 helper resolution 采用只读嵌套协议：owner 先持久化协调 helper，reviewer 在实质审阅前形成 response-local review-helper 证据并返回，owner 使用 findings 前再持久化；reviewer 不写项目文件。
- dispatcher 诊断采用有界尝试集；所有仍被 runtime 暴露的机制均失败时记录明确的 runtime-dispatcher recovery blocker，禁止无限重试或把失败机制直接降级成 controller fallback。
- 同一可靠会话中的 Subagent brief/return 默认 response-local；仅跨会话恢复、复杂 handoff 或明确审计价值触发 `handoffs/*`。
- Final Review finding 使用 fail-closed disposition：blocking defect 与 verification gap 不得 residual-close，semantic/boundary conflict 返回 owner，只有 non-blocking improvement 可在完整 provenance 下接受或延期。
- 已知同一可写路径必须串行或使用已授权的真实隔离 worktree；普通 Review Repair 要求 fresh targeted proof，material boundary/risk/coverage/rollback 变化会使旧 Final Review 过期。

### 兼容、验证与版本同步
- Feature Monthly Archive 读取 current Final Review 证据，同时保留严格日期和证据形状约束的 pre-1.5.9 legacy dual-read；`2026-08-29` cutoff 当日由精确回归保护，历史记录不能形成当前授权。
- focused RED/GREEN、mutation、archive、root guidance、version assertions 与机械检查通过；修复后精确绑定输入的全量验证完成 54/54 Shell、464/464 Python，并通过六域语义审计与最终 Human Review。
- Skill/metadata/人类文档版本更新为 1.5.9，13 个 root managed blocks 使用 `1.5.9-20260829.1`；正式发布使用 `v1.5.9`、`stable-v1.5.9` 与同提交 `main`，installed Skill 同步保持独立授权边界。

## 1.5.8 — 2026-08-27

_当前状态：正式稳定版；最终 Human Review 与精确 Batch Release Gate 已接受，53/53 Shell contracts、420/420 Python tests、机械检查与六域审计通过，评分 96/100 STRONG。正式 tag 为 `stable-v1.5.8`；默认安装通道 `main` 与三个已配置发布端纳入同批同步，installed Skill 同步未授权。_

### Direct Edit Fast Path
- 在 persistent Lightweight Change 之前增加零产物 Direct Edit Assessment：只接受真正琐碎、确定、边界极小、可回滚、无未知消费者且能以最终 diff + 最小匹配检查精确证明的普通非 Bug 变更。
- Direct Edit 不创建 card、Plan、No-Plan Decision、新测试、notes、逐次项目记忆、canonical stage/status/mode 或默认目录；显式 Bug、公共契约、数据/状态/权限/安全/迁移、外部 endpoint、business/runtime multiplier、未知消费者、新测试义务和跨会话恢复会退出该路径。
- active Feature 内同一 accepted boundary、同一 tuning question 的可逆迭代不做逐值 formal check；人类选择最终值后只检查最终 diff 和最小匹配证据一次。既有 Feature/Bug 的 Required Verification 与 Existing Test Obligation 不因 Direct Edit 消失。
- Persistent Lightweight Change 继续保留月度执行卡、Adaptive Plan、Repair-First Verification、rollback 和 Memory Review；历史卡片保持兼容，不被 Direct Edit 追溯重写。

### Full Test Run Confirmation
- 新提议的完整 test matrix、六域 full validation、release validation 或同等广泛运行，必须展示 exact commands、branch/HEAD/dirty 输入、环境/target、成本和目标结论；一次确认只授权一次具体执行。
- Gate 2 已经精确展示命令和 clearly bound final-input rule 并接受的首次匹配执行不重复询问；Profile、实现许可、Commit、旧结果和泛化测试措辞不是授权。相关输入/HEAD、命令、target、失败/中断或 rerun 默认使确认失效；仅同一决定中的 explicitly bounded retry count and condition 可覆盖仍匹配的重试。
- Commit 不自动运行测试；Push 预期触发的自动 CI 先披露且不在本地重复，manual CI rerun 需要新授权，除非同一决定的 explicitly bounded retry count and condition 仍精确适用。拒绝可选全量只收窄结论，拒绝 release 所需全量会阻断 Release/readiness。

### 协调面与版本同步
- 同步 runtime/design、stage/checklist、Human Review、Submit/CI/Release、Checker formal repair、project guidance、root managed blocks、人类 README/Usage 与压力场景；不新增通用 force/skip 参数，也不弱化既有 Human Gates。
- Skill/metadata/人类文档版本更新为 1.5.8，13 个 root managed blocks 使用 `1.5.8-20260826.1`；正式发布使用稳定分支 `v1.5.8`、tag `stable-v1.5.8`，并将同一发布提交同步到默认安装通道 `main`。

## 1.5.7 — 2026-08-15

_当前状态：开发中（技术验收就绪）；alpha/v1.5.7 分支实施 Progressive Verification + Proof First 提案（`docs/proposal/v1.5.x/progressive-verification-proof-first.md`），已通过 RED 基线、52 Shell + 420 Python 全量回归、15 变异契约、对抗性压测、E2E 模拟与三轮独立评审（证据存 `docs/reports/`）。等待最终 Human Review 接受与发布 Gates。_

### Progressive Verification（Feature Verification Profile）
- 新增 Feature 通道内部验证策略 Feature Verification Profile（`focused | full | high-assurance`）：Gate 1 后 package 准备期记录档位、理由、硬下限与升级触发器，Work Breakdown / Test Design / Plan / Review 强度消费档位；不是 canonical stage、message intent、status、Mode、Gate 或 artifact tree，也不治理 Lightweight Change 与 Review Repair。
- 硬下限：auth、permission、payment、数据删除、migration、public API、安全敏感代码、跨模块核心逻辑无论 Agent 自评不得低于 `high-assurance`；下限清单与 Lightweight Change Assessment 的 Feature hard trigger 同源维护。
- 升降时间边界：Gate 2 接受前可凭新证据重算（含合理降档并记录 `Profile Recomputed At`）；执行期间只自动升档并留痕；Gate 2 后降档必须向人类展示理由并记录接受后生效。Auto-Loop 在无人类接受的 Gate 2 后降档前停止。
- Gate 2 审查表的 Verification 决策行呈现 Profile 字段（档位、理由、硬下限、升级触发器）；`notes.md` 顶层新增 `Verification Profile` / `Profile Rationale` / `Profile Floor` / `Escalation Triggers` / `Profile Recomputed At` 字段并同步两个 notes 模板。
- 档位命名在 `concepts.md` 显式消歧：与 Strict Mode（逐阶段控制）、Standard Product Definition（brief | standard）均不同义。
- Execute Task / Story 与 Verify 阶段指南复述升级触发器检查与 `Profile Escalation Log` 双记录义务（含与 Gate Drift Assessment 同时记录的易错提示）；Execute 段同步 Proof First 的 RED 证据适用。
- `skill-routing.md` 明确 Proof First 的 RED 证据定义对已加载的 TDD helper 同样生效，helper 默认不得强制为 RED 新写测试。
- `examples/` 维持历史快照惯例，不随模板演进回填（与 v1.5.1 双 Gate 字段以来的处理一致）。

### Proof First
- RED 证据定义放宽为任意可信、可复核的 failure-matched 证明：新写测试、既有失败测试、复现脚本、API/UI 复现证据（DOM/断言/控制台文本事实，非像素主观判断）；不为制造 RED 形式化新建测试。TDD 方法名、helper 路由与触发条件不变。
- 新 Feature 偏好 Behavior Proof First；显式 Bug 修复偏好 Reproduction First，原始复现即合法 RED。
- GREEN、Required Verification、Existing Test Obligation、Bug Verification Matrix 回归/安全列全部不变；只有义务之外的额外自动化保护进入 Additional Regression Test advisory。

### Test Oracle 增强
- `templates/tests.md` 与 `document-templates.md` 的 Test Design 模板新增 Core Invariants 与 Test Oracle 两节（深度随 Profile 档位自适应，`focused` 可并入最小有效集，`high-assurance` 要求完整覆盖）；Oracle Quality Check 显式检查"测试通过但核心需求未被验证"的缺口。

### 压测加固（对抗性子 Agent 压测后修复）
- 硬下限接触改为可操作定义：写入或新增运行时依赖即 contact，只读检查不算；跨模块核心逻辑与歧义接触（视为接触）一并定义；人类接受/紧迫/担责措辞不得压低下限，只有 floor 类目事实变化才可重算。
- RED 新鲜度：RED 证据必须在实现前对当前代码状态重新执行；历史失败日志仅为 Bug intake 证据，不再失败的证据使 RED 失效并转 Diagnose Failure / `cannot-reproduce` 评估。
- Review Repair Fast Path 出口：接触硬下限类目的修复退出 Fast Path，Feature Profile 经 Escalation Log 升至 `high-assurance` 或回到所属 Gate，堵住"接触级安全修改在 Review 内弱于 Execute"的盲区。
- 多触发器同时命中按每触发器一行记录并收敛至最高档；`high-assurance` 档再触发仅记录不升档。
- `high-assurance` Feature 的 No-Plan 仅限文档型任务；Strict Mode 下 Profile 记录仍为 Agent 自动记账并经 Gate 2 呈现。
- SKILL.md / root-AGENTS.md 的降档摘要补回"呈现变化后的风险证据"前置条件，防社工程引用缩写版。

### 减税落地与 mutation 测试（独立复核后补齐）
- Work Breakdown、Plan Gate、Review 三个 stage guide 章节分别定义三档可执行差异：focused 收窄分解粒度/Plan 周边分析/Review 深度，full 维持标准，high-assurance 强制回归安全任务、完整接口细节与 Standards Review；`plan.md` 的 construction-grade 核心（精确路径、证明命令、预期 RED/GREEN、回滚）任何档位不可削减，档位只缩广度不减精确度。
- `high-assurance` Feature 的 No-Plan 仅限文档型任务规则同步进 Plan Gate 章节，消除 runtime 单点。
- 新增 mutation 测试段：沙箱对照组 + 13 个语义翻转/删除变异（降直升高档为升一档、删硬下限、旧日志当 RED、删 notes Profile 字段、删三处档位差异、删 No-Plan 同步、翻转车道排除条款、翻转升档重绑、legacy 默认档降档、删 Plan owner 同步、删 Lightweight permission 触发），每个变异必须被契约测试捕获，防止断言空转；另加反语义断言禁止"可忽略既有义务"类措辞。

### 二轮独立复核修复（2026-08-16）
- 升档重绑包：执行期档位提升后必须先刷新受影响 Test Design、Plan 验证/回滚覆盖与回归范围至新档要求、补缺失回归/安全任务并重跑 Analyze Consistency 再继续；`data schema` 加入硬下限清单，与 Lightweight 硬触发对齐。
- 旧 Feature 兼容：pre-1.5.7 无 Profile 字段的 Feature 保持 reader-compatible——有效档位默认 `full`、立即核对硬下限、首个 Escalation Log 行可不重写历史 Gate 记录、字段在下次授权刷新时补记且永不回填历史。
- `focused` 的 Plan 收窄措辞改为"最小必要 proof paths，且必须包含全部 Existing Test Obligation"，消除与既有义务的张力。
- `implementation-planning.md` Construction-Grade Plan Requirements 与 workflow-checklists Plan Gate 清单同步三档差异与 No-Plan 限制，消除 owning surface 单点。
- GitHub Actions `cross-platform-checkers.yml` 在 macOS 腿新增运行 `validate-progressive-verification.sh`，契约损坏不再对 CI 不可见。
- 新增"升档重绑包"与"旧 Feature 默认 full"两个场景。

### 三轮复核修复与验证收尾（2026-08-16）
- 修正 workflow-checklists 档位名笔误（standard→full）并以三档全名断言 + 变异钉住；Execute/Verify 执行面同步升档重绑要求；proposal 硬下限清单补 data schema 并记录"对齐义务 + 共享锚点（permission/schema/public API/migration/cross-module 双面断言）"实施形态。
- 变异扩至 15 个（新增 checklist 档位名污染、runtime 下限锚点删除）。
- 补建 RED 基线（实施前父提交 e043d69 上契约测试 exit=1）并存档报告；全量验证报告按规范文件名与 8 要素重写（总分 90/STRONG、六域评分、问题路径行号、Git 授权状态）存档 `docs/reports/`；提案 `2.4 设计变更（双清单+共享锚点替代单一物理定义）经人类 2026-08-16 裁决批准，伪等价映射删除并改为无共享词面类目的人工逐项复核义务；提案状态更新为 implemented and validated，awaiting final Human release review。

### 本版不包含
- 不引入 `state.json` / `evidence.json` / `run.jsonl` 或任何第二套状态源；Markdown 保持单一状态源。Evidence-driven Runtime 保留为后续独立研究议题。
- 不取消、不弱化 Review、Drift、Notes 的授权/范围/恢复证据职责。

## 1.5.6 — 2026-08-15

_当前状态：正式稳定版；Human Review 已接受，Full-Worktree Git Fast Path 的 focused、全量 Shell/Python、机械检查及六域语义验证通过。正式 tag 为 `stable-v1.5.6`；默认安装通道 `main` 的同步仍保留独立 Human Gate。_

### Full-Worktree Git Fast Path
- 明确 commit / commit-and-push 请求只需一次轻量 Commit Confirmation：展示整个工作区变更摘要和 Agent 拟定的 commit message，不执行代码/质量 Review，也不因 Git 动作运行测试、Verify、Drift 或 Completion。
- 人类确认后 Commit 立即使用 `git add -A` 纳入 staged、unstaged、untracked 和 deleted 内容；Agent 不得擅自排除、恢复、清理、stash、拆分或丢弃人类工作。
- 缓存、生成物、疑似敏感文件和其他可疑内容只做显著提示，由人类接受全部或要求新范围；执行前发现 branch、冲突状态或工作区事实变化时重新确认。
- Commit 与被明确请求的 Push 可在同一次轻量确认中授权，Push 必须绑定精确 remote/ref 且只在 Commit 成功后执行；Git 成功不替代验证、完成、关闭或发布证据。
- 13 个 root managed blocks 同步到 `1.5.6-20260815.1`。

## 1.5.5 — 2026-08-12

_当前状态：正式稳定版；最终 Human Review 与精确 Release Gate 已接受，focused、全量 Shell/Python、机械检查及六域语义验证通过。人类明确接受发布前定向复核披露的 memory-root 名称碰撞、legacy Project Skill 双 root、Post-Merge 摘要 Gate 顺序及其测试覆盖风险，并决定不在本版修复。正式 tag 为 `stable-v1.5.5`；默认安装通道 `main` 的同步仍保留独立 Human Gate。_

### Review Repair 与 Lightweight Repair-First
- Feature Review 对已授权且分类为 `within-approved-boundary` 的实现修正默认使用 Review Repair Fast Path：先修实现，再做新鲜 targeted verification、受影响既有检查以及 diff/scope/risk/rollback 复核。
- 明确 eligible 的 Lightweight Change 同样 repair first，并继续保留 persistent Card、adaptive Plan、fresh verification、diff/scope/risk/rollback 与 Memory Review；不为制造 RED 而新建测试。
- Required Verification 与 Existing Test Obligation 仍是完成硬要求；只有 Additional Regression Test 作为具体 Regression Test Advisory，不会自行阻塞 Task Done、Lightweight completion 或 Feature Close。
- 初始 Feature 实现、显式 Bug 修复、人类要求 TDD 或 accepted Plan 要求 RED/GREEN 时继续 TDD；所有 Product、Requirement、ADR、Contract、Feature、Task Done、Submit、Close、Git、Release 与 Human Gates 保持不变。
- 本次变更不新增 canonical stage、message intent、status、mode、Gate、Checker outcome、artifact tree 或依赖。

### 发布前审计修复
- 修正 closed Bug 的 Reopen 顺序：准备 Reopen Review 时保持 `closed` 且不写生命周期；只有独立 Bug Reopen Gate 明确接受后，才追加 Reopen Record、恢复 `Resolution: unresolved` 并进入新的 Resolution Path Gate。
- 修正 Feature Monthly Archive 测试名称，使其准确表达 ambiguous reference 是供 Agent 判断的 advisory，不再误称为 Apply 硬阻断。
- 拆分原先合并表达的发布动作授权：Tag、Push、Release、Publish、Seal 保持独立 Human Gate；允许用一张 Batch Human Review 展示，但每行分别决定、按前置条件顺序执行，失败不会自动授权后续动作；13 个 root managed blocks 同步到 `1.5.5-20260812.2`。

### Nested Product Definition Checker 修复（2026-08-13 重建）
- 修复 `check-feature-context.py` 把已确认的 `Effective Product Definition` basename 错误按项目根解析的问题；Requirement README 指向 `design-package/product.md` 等 Requirement-local 嵌套位置时，匹配的 `product.md` 现在复用已解析并完成边界检查的 source。
- 错误 basename、`./product.md` 等显式路径和越界路径仍进入原有 `CHANGED` / boundary 检查，不放宽 Requirement、memory-root 或项目路径保护。
- 新增合法嵌套、错误 basename、显式 dotted path 与越界路径回归，并以同一修复提交重建 `stable-v1.5.5`。

## 1.5.4 — 2026-08-11

_当前状态：正式稳定版；最终 Human Review 与精确 Release Gate 已接受，focused、全量 Shell/Python、机械检查及六域语义验证通过。正式 tag 为 `stable-v1.5.4`；默认安装通道 `main` 的同步仍保留独立 Human Gate。_

### 开放 Feature Authority 与 Agent-owned Checker 轻门禁
- Feature Authority、Bug Authority、Human Authority 改为开放适配器族；Requirement Product Definition 保留为兼容子适配器，历史 Product Requirement Source-only Feature 无需批量迁移。
- 新增标准库 `feature_authority_support.py`，先解析真实 Authority，再检查本地路径边界、Bug Expected Behavior、Resolution Path/Fix Feature、归档 locator 与支持证据；未知但可检查来源返回 `CHANGED`，不直接硬阻断。
- Requirement Product Definition 与 Concept 专用 Checker 在非 Requirement Authority 上先返回 `NOT_APPLICABLE`，避免伪造缺失的 Requirement/Product 字段。
- 显式 Requirement Product Definition 的 primary authority 与 Product Requirement Source 必须指向同一 Requirement README；可识别但断链的 Onboarding symlink 保持 `BLOCKED`，且 Onboarding Python 入口继续支持直接执行。
- Feature Context Snapshot 的 Authority Facts 现在确定性绑定 Authority Summary 与 resolver 事实；摘要/缓存事实陈旧返回 `CHANGED`，等价相对路径或安全内部 symlink 指向同一 README 时保持单一权威，小写外部 ticket 不再误判为本地文件。
- Product、Concept 与 ADR 专用 Checker 把可读、可定位的结构/字段/语义缺口报告为 `CHANGED / 0`；非法 UTF-8、断链文件、路径越界、主源冲突与归档定位异常仍稳定返回 `BLOCKED / 1`，不再泄露 traceback 或 argparse exit 2。
- 新增三级 Agent Checker Rescue：Level 1 仅在已有授权和完整独立证据内自动继续；Level 2 只允许一次 `accepted-for-this-gate`；Level 3 对路径、计划哈希、事务/回滚、真实验证、语义和授权问题保持不可解救。
- Rescue 保留 canonical failure，不生成授权、不替代任何既有 Human Gate；只有确需修正可执行验证器时才进入原 Checker Self-Repair。
- Onboarding Checker 先判适用性，再逐 Flow 报告 Slice、Diagram、章节、证据、source/render、digest、状态与 placeholder 事实；等价措辞不因缺少固定英文 token 失败，`covered/PASS` 也不再充当语义证明。
- Lightweight Change scanner 将 bounded filename/date/field/section/state/placeholder 缺陷改为确定性的逐记录 findings，同时保留其余正常 pending/human-review 清单与触发器；memory-root、路径、symlink、枚举和不可界定布局仍硬阻断。
- ADR Requirement Model Checker 对普通非需求 ADR 返回 `NOT_APPLICABLE`，但任何已声明 Snapshot/Trace 的结构、引用、digest、coverage 或 Human Review 缺陷继续可见且不通过。
- 补齐 Feature/Bug/Human/custom/mixed/legacy、BOM/CRLF/Windows 路径、路径/符号链接越界、错域适用性与 Rescue 正反向回归，并把 Authority/Requirement Product Checker 加入 macOS/Windows CI 定义。
- Windows CI 测试启动器现在强制子 Python 以 UTF-8 输出，避免 ``` 等诊断文本按本地代码页编码后被 UTF-8 解码器误报；新增 legacy-codepage RED/GREEN 回归。

## 1.5.3 — 2026-07-28

_当前状态：开发中；已获准同步版本，尚未 commit、push、tag 或发布。_

### 轻 Gate Authority Alias 与 Root Guidance 漂移修复
- Feature entry symlink 现在作为 `feature-entry-symlink` 确定性事实返回，不再进入普通 Archive/Rehydrate move；Apply 会在创建 transaction 前复核 Feature container、source 与 target 的真实路径形态。
- 单一、可解析且位于项目内的 memory-root alias 可保留 `.agent-loop/...` 或 legacy 逻辑路径，并以 `memory-root-alias` 目标证据参与 plan SHA-256；断裂、循环、外部、文件、双根与重定向漂移继续物理拒绝。
- Windows 对有效相对 symlink 的 `resolve(strict=True)` 异常会回退到 link-target 链解析，因此内部 Markdown alias 与循环 alias 在 macOS/Windows 都产生相同的确定性事实分类。
- Feature Archive、Feature Context 和 Lightweight Change 统一使用同一 memory-root authority 规则，避免一个 surface 接受而另一个 surface 阻断。
- Root AGENTS checker 改为 `STRUCTURAL_CURRENT / 0`、`STRUCTURAL_CHANGED / 0`、`STRUCTURAL_INVALID / 1`；只比较 Agent Loop-owned block 正文，项目自有 block 由 Agent 对照 source 审核，写入仍走既有 Human Review。

### Feature Archive Reference Scan 软 Gate
- Scanner 不再跟随 symlink，也不因项目内兼容别名、外部/断裂/循环链接或不确定引用直接阻断计划；这些事实以确定性 `skipped_references` 行进入 plan SHA-256。
- Agent 负责检查规范路径、引用覆盖、冲突、风险和恢复条件，并决定推荐 exact-plan Batch Human Gate 或询问一个阻塞问题；普通 finding 不触发 Checker Recovery。
- `unsupported` 引用不再由 check/apply 作为授权拒绝条件；原始文件保持不变，Agent 与人类在最终计划中审阅其风险。
- Apply 仍只接受人类批准的 exact plan SHA-256，保留项目边界、transaction journal、post-check、rollback、stale-plan 和 stranded transaction 保护。
- 新增 internal/external/broken/cyclic/file symlink、advisory apply、链接重定向 stale-plan 和跨 surface 合同回归。

### Feature Context Fact Scan 软 Gate
- 保留 Feature Context Snapshot 和 Requirement/ADR 新鲜度不变量，把 checker 结果收敛为 `CURRENT / 0`、`CHANGED / 0`、`BLOCKED / 1`。
- 摘要、缓存字段、Product Slice 引用、生命周期/Product Review 和 ADR 状态变化改为事实报告，由 Agent 判断刷新、返回既有 Gate 或询问一个阻塞问题。
- `BLOCKED` 仅保留给缺失、双权威、路径越界、非真实 memory root、不可读 Requirement/Product/ADR 等物理权威矛盾。
- `CHANGED` 的成功退出码不代表执行授权；Task/Test/Plan/Execute/Verify 等阶段仍需 Agent 评估并刷新到 `CURRENT` 后才能依赖上下文。
- 新增 changed-fact 正例和物理边界负例，保留只读、CRLF/BOM 与 legacy Snapshot 兼容。

## 1.5.2 — 2026-07-28

_当前状态：正式稳定版；已完成 focused RED/GREEN、双 Agent 混沌测试、全量 Shell/Python、机械检查与六域语义验证。正式 tag 为 `stable-v1.5.2`；默认安装通道 `main` 的同步仍保留独立 Human Gate。_

### AI 主导的轻量 Feature Gates
- Feature Spec 只在真实的 Feature-local 范围、验收或实施边界歧义仍存在时调用 brainstorming；Product Slice、适用 ADR、范围、排除项和验收已经明确时直接继续，避免把辅助方法变成所有 Feature 的固定前置步骤。
- 保留 Feature Definition Review 与 Implementation Readiness Review，但把人类决策摘要收敛为 Goal/Scope/Acceptance/Exclusions 与 Execution Boundary/Verification/Risk/Rollback/start choice。
- 移除 Feature Gate 的本地 review Checker、摘要字段及 MATCH/CHANGED/INVALID 路由；Gate 接受、later-start 和多任务继续不再依赖脚本结果。
- Gate 2 保留完整 Package Files、accepted Story 快照、初始 Task、Active Plan、No-Plan、风险、验证和回滚证据，由 Agent 直接完成语义与事实检查。
- AI Drift Assessment 记录 Feature、Gate、分类、变化区域、直接证据、理由和时间；within-boundary 变化可继续，产品或执行边界变化仍返回对应 Human Gate。
- Gate 2 Task IDs 改为初始审阅分解，而非永久白名单；同一已接受 Story/Product Slice/Acceptance 内的新 Agent-ready Task 经当前边界评估后可继续，新增执行边界仍回到 Human Gate。
- Gate 2 的 `Accepted Stories`、初始 Task、Plan 与 No-Plan 记录保留为 Agent 语义证据，避免合法 Task 拆分、表格转义或历史说明触发伪 Gate 错误。
- Human 决定来源、清单完整性、Gate/action/time、产品语义、Task/Plan 绑定和边界判断均由 Agent 负责；缺失或冲突时停止在其真实拥有者，而不是本地解析器。
- package-only 后的 later-start 由 Agent 重新读取记录的 Package Files 和当前 Feature artifacts，核对接受边界、人类指令及停止条件，保留原 Gate 2 评审基线，并单独记录 Later Start 决定、授权时间、人类证据和当前 `Gate Mode`；上下文丢失且缺少可靠人类证据时只问一次确认。
- Gate 1 不再要求无模板落点的 Spec SHA-256；Feature 定义接受与后续语义漂移继续由 Agent 对照当前 Goal/Scope/Acceptance/Exclusions 判断。
- focused regression 改为按 owning Markdown section 验证 Gate 选择、later-start、独立 Contract/subagent/Git/Submit/Close/release stops，并用负向 mutation 防止其他章节的重复正确文本掩盖关键段落退化。
- 只有 package-only 与 approve-and-start 两个选择会写入 readiness accepted；revise 返回 preparing，pause 不伪造 accepted。
- Delivery Contract、Human-gated Task、subagent、Git、外部系统、Submit、Close 和 Release 等独立 Human Gates 保持不变。

## 1.5.1 — 2026-07-27

_当前状态：正式稳定版；已完成 focused、全量 Shell/Python、机械检查与六域语义验证。_

### Gate 2 Stable Digest 稳定投影与 Checker Issue 上报
- 保留原始 Package Digest，并为 Stable Digest 增加显式 `review-definition-v2`：任务完成、Review/Drift 和测试结果等白名单运行态变化不再错误阻断多任务 Feature Auto-Loop。
- Stable Digest 继续保护任务/测试的身份、顺序、映射、依赖、Gate、验收、验证、命令、断言、风险、接口和回滚；投影解析不明确时 fail closed。
- 新增只读 `check-feature-review.py --mode digest`，计算与 review/start/execute 使用同一实现；缺失/未知算法和 legacy 不安全迁移不会被自动接受。
- Checker Self-Repair 可生成脱敏上游 Issue Draft；真正创建 GitHub Issue 保留独立 Human Gate，且不授权 repair、Git、安装、同步或发布。

### Feature 开发只保留两次关键确认（Feature Construction Two-Gate Review）
- 人类先确认“做什么”；随后 Agent 自主准备任务、测试、E2E、代码上下文、实施计划、风险、验证和回滚，不再每完成一份文档就停下来询问。
- 完整实施包准备好后，人类一次确认“怎么做”，并可选择只保存文档，或确认后立即开始实现。
- 只保存文档后，未来一句“继续做这个功能”即可恢复；Agent 会先核对需求、技术决策和实施包是否变化，未变化时不重复整轮审阅。
- 多任务 Feature 可以在已经接受的任务范围内轮换当前 Plan；新增任务、稳定方案变化或上下文失效会重新回到开工确认。
- Delivery Contract、subagent、Git、外部系统、生产、提交、关闭和发布仍保留各自的独立 Human Gate。
- 新增 `scripts/check-feature-review.py`、持久化确认记录、实施包摘要以及漂移、恢复和 Plan 轮换回归测试。

### Feature 能可靠承接 Requirement 产品文档（Feature Context Snapshot）
- Feature 内新增派生的 Context Snapshot，直接指向当前 Requirement `product.md` 和适用 ADR；它只负责帮助实现，不会复制出第二份产品真相。
- Task、Test、Plan、恢复执行和 subagent handoff 都会先检查产品来源与 ADR 是否仍然有效，避免只读 Feature 目录时沿着过期上下文继续开发。
- 新增只读的 Python 3.10+ `scripts/check-feature-context.py`，以 `current | refresh-required | blocked` 明确告诉 Agent 可以继续、需要刷新或必须停止。
- 补强真实 memory root、时间戳、重复权威指针和旧版 Concept Foundation 兼容检查。
- Product 与 Decision Markdown 摘要统一换行后计算，并兼容旧版 LF/CRLF 原始摘要，避免 Windows checkout 仅因换行转换误报上下文漂移。

### Checker 出错时允许隔离诊断与临时修正（Checker Self-Repair）
- Agent 会先区分产物错误、环境能力问题、Checker 缺陷和原因未明，不会看到校验失败就直接绕过。
- 只有人类明确同意后，Agent 才能在隔离副本中做最小临时修正，并用 RED/GREEN 和反例证明它只解决当前 Checker 缺陷。
- 临时结果只对指定 Gate 有效；原始失败、回滚和失效条件都会保留，不能借此静默修改全局 Skill 或发布 Agent Loop。

### ADR Product Rule Trace 兼容修正（ADR Product Rule Trace Compatibility）
- 已确认的 Standard Product Definition 如果只有 Product Rules、确实没有 Concept IDs 或 Requirement Model IDs，可以在缺失字段写 `none`，同时仍必须完成 Product Rule 的技术落地覆盖。
- 正反向回归测试会阻止 `none` 隐藏来源中真实存在的 Concept 或 Requirement Model IDs。

### 安装与升级说明（Installation Documentation）
- GitHub 用户继续使用 `npx skills`；同时保留 Git clone 兼容安装方式以及 macOS/Linux、Windows 的同步示例。
- 全局 Skill 升级后，项目 `AGENTS.md` 仍需单独让 Agent 检查和刷新，不能因为升级自动覆盖项目文件。

## 1.5.0 — 2026-07-17

### Global Skill Installation
- Added one `npx skills` installation path for Codex、Kimi Code CLI、Claude Code 和 OpenCode without publishing a separate Agent Loop npm package.
- Documented global update and inventory commands, retained the manual Codex clone fallback, and clarified the Node.js runtime requirement.
- Added a post-update reminder that existing projects still need a Human-reviewed `AGENTS.md` managed-block refresh; global Skill update never authorizes automatic project-file mutation.
- Aligned first-version scope so explicit human-authorized installation is supported while automatic or unscoped global installation remains excluded.
- Defined `main` as the default public installation channel for the exact latest formal stable release commit; alpha branches remain explicit pre-release sources, and synchronizing a release to `main` retains a separate Human Gate.

### Adaptive Requirement Product Definition
- Consolidated new PRD ownership into one Human-reviewed Requirement `product.md` with adaptive `brief | standard` depth; Product Completeness, Concept Foundation, Requirement Product Model, and derived visuals remain internal Requirements Discussion methods rather than new stages.
- Stopped new Feature Product Brief authoring and made Feature `spec.md` consume a direct Product Requirement Source plus Product Slice, while retaining reader compatibility for legacy Requirement and Feature product sources.
- Added a shared new/legacy effective-product resolver, canonical `scripts/check-requirement-product-definition.py`, Product Slice and ADR dual-reader validation, Product Rule section-anchor coverage, visual semantic-digest freshness, focused fixtures, and mutation pressure.
- Routed optional PRD helpers through Agent Loop artifact paths and Human Gates; helper Feature Lists map to Product Capability Scope, native output/deployment is forbidden, and Product Review does not authorize implementation or Git actions.
- Closed independent-review gaps by allowing reasoned Brief-to-ADR trace-not-applicable handoff, accepting the unified ADR gate for legacy readers, enforcing snapshot-shape/freshness/review evidence, aligning `record-date` ownership and Scenario 65, and restoring explicit non-bypass Product Human Review semantics.
- Hardened review evidence and reasoned no-model ADR validation so all Product Slice checkers reject `unconfirmed` evidence consistently, while Brief and legacy not-needed paths reject fabricated Concept Definitions, Scope Inventory, or Technical Landing Trace sections before Human Review.

### Optional Visual Communication Adapter
- Added optional visual communication across Requirements Discussion, Feature Spec, Decision & Design, Onboarding, and review communication: Visual Triggers prefer an active project-local visual skill, then installed Archify; when materially useful Archify is absent, the Agent recommends exact installation/use before Mermaid/ASCII fallback, while Markdown remains semantic authority.
- Constrained Feature Spec visuals to the accepted Product Slice, feature responsibility, and feature-local implementation/acceptance path; accepted feature-local clarification returns to `spec.md`, while any new product meaning returns to Requirements Discussion.
- Added exact Installation Authorization and bounded Visual Scope Grant rules so no external skill install, generation, iteration, durable recording, review, Feature start, Git action, or release authorization can be inferred from another gate.
- Added validator-backed `source-render-v1` typed-source/render pairs for durable Requirement, ADR, and Onboarding visuals, with source IDs, semantic digests, render digests, freshness evidence, legacy-reader compatibility, and Mermaid/ASCII fallback.
- Established `render to converge, text to record`: working visuals support human consensus, accepted meaning is rewritten into the owning Markdown, and stale or HTML-only output cannot be claimed current.
- Added the complete Agent Loop capability map as an Archify `workflow` source plus showcase-validated interactive HTML and SVG, and reorganized `README.md` / `Usage.md` around formal capabilities and Agent-autonomy trigger prompts.

### Agent Ownership And Root Guidance
- Reduced the canonical root `AGENTS.md` template from 224 to 170 lines while retaining all 13 managed blocks and the startup-critical project-outcome ownership, Gate, completion, submit, and artifact-authority contracts.
- Replaced duplicated leaf-stage rows with an exact 16-row first-hop Workflow Gateway Map while keeping the complete Stage Order and routing precedence authoritative in `references/runtime.md`.
- Added exact Gateway tuple/reference/runtime-leaf coverage, line/CJK limits, and four mutation pressure checks; migrated live consumers to `block-version:1.5.0-20260721.2` without changing Skill version `1.5.0`.
- Aligned the root-writing guidance with the stale-intent contract, removed delegated Requirement details from the Root checklist, and made dual memory roots fail closed during general controller discovery.
- Clarified the root Stage Map signal so Lightweight Change Assessment is entered only for a human-requested, already-defined, actionable ordinary non-Bug change.
- Kept product meaning that is still being shaped in Requirements Discussion while preserving the existing Bug, active Feature, Lightweight eligibility, Human Choice, and Feature hard-trigger precedence.
- Made downstream Agents own the project outcome as well as workflow mechanics: investigate safely available evidence before asking and continue authorized work until verified completion or a concrete Human Gate.
- Added focused regression and pressure coverage for the Requirements Discussion and Agent Ownership boundaries, then refreshed all 13 root managed blocks to `block-version:1.5.0-20260721.1` without changing Skill version `1.5.0`.

### Lightweight Change Lane
- Added Agent-owned Lightweight Change Assessment before Feature construction for bounded ordinary non-Bug changes, while preserving explicit Bug Management and active Feature ownership precedence.
- Added a response-local Lightweight Execution Card with required background, goal/completion criteria, scope, rationale, risk, adaptive Plan, progress, targeted verification, rollback, Human Gates, and result/residuals.
- Made Plan depth and verification risk-driven: fact/config/path/domain/docs changes use syntax, parse, reference, residual, and bounded dry-run evidence; isolated behavior logic uses the smallest meaningful RED/GREEN.
- Added all-of eligibility, any-of Feature hard triggers, zero-write Human Choice with one Agent recommendation when uncertain, and scope-expansion stop before broader edits.
- Kept the lane out of canonical stages, message intents, Feature Types, Bug Resolution Paths, lifecycle/status models, Auto Modes, and default target-project directories/backlogs.
- Preserved Project Skill discovery/execution order plus production, external, paid-call, configuration-write, branch, submit, commit, push, PR, merge, tag, release, publish, Feature-close, and Bug lifecycle Human Gates.
- Added sixteen focused positive/negative pressure scenarios, a cross-surface RED/GREEN contract, coordinated runtime/design/root/human guidance, and fresh full-validation evidence.
- Hardened derived Feature Follow-up rules and focused negative assertions so generic adjustment wording cannot bypass Lightweight Change Assessment or create a Bug Record without explicit Bug management intent.
- Refreshed all 13 root managed blocks to `block-version:1.5.0-20260717` and synchronized every current version surface after explicit v1.5.0 approval.

- Superseded response-local-only execution control for new eligible work with one parser-valid card under `<memory-root>/changes/YYYY-MM/YYYY-MM-DD-<topic>.md` before target writes; creation month is stable, collisions use non-overwriting suffixes, and no Change archive/index lifecycle was added.
- Added `in-progress | completed | stopped` plus separate Memory Review/Result invariants, accidental recovery revalidation, sensitive-evidence limits, and Feature promotion for planned durable execution.
- Added a Python 3.10+ standard-library read-only scanner for unique/default/legacy/dual roots, exact monthly/card validation, deterministic pending/human-review inventory, and the three-pending / older-than-seven-days thresholds on macOS and Windows.
- Hardened scanner acceptance so filesystem enumeration failures return relative-path contract JSON, generated authoring markers cannot enter runtime cards, fenced Markdown evidence cannot create false headings/metadata, and valid branch names containing `@` remain parseable through the final SHA separator.
- Added Agent-owned high-evidence memory consolidation with exact pre-write disclosure, narrow rollback, changes-only-root protection, persistent human-review visibility, and code-first post-merge reconciliation.
- Refreshed all 13 current root managed blocks and live revision consumers to `block-version:1.5.0-20260718` without changing Skill version `1.5.0` or weakening any Git, production, external, release, Feature, or Bug Human Gate.

### Conflict-Driven Post-Merge Memory Reconciliation
- Replaced routine four-snapshot, all-path reconciliation with an observed-conflict entry rule: no conflict now returns `reconciliation-not-needed` with no scan, report, write, or reconciliation Human Gate.
- Limited normal inspection to the conflicting fact, its semantic owner, directly affected references or indexes, and the minimum current evidence needed to decide it.
- Made the Agent rewrite fact-determined current memory from the latest applicable verified evidence, while preserving human originals, accepted Product/Requirement meaning, accepted ADRs, Human Decisions, and append-only history.
- Kept small conflicts in the conversation and limited Human Review to a few genuinely unresolved alternatives with one Agent recommendation; concise reports are reserved for coupled conflicts, cross-session work, substantial recovery evidence, or explicit retention requests.
- Reserved four complete snapshots, all-path accounting, Desired Target Memory, exact Plan Hash, and transactional Apply/Post-check/Restore tooling for explicitly authorized Full Memory Audit / Recovery.
- Kept memory commit, push, release, and Source cleanup as independent Human Gates without changing the `1.5.0` Skill version.
- Narrowed the root Recovery signal and stop conditions so reversible fact-determined post-merge rewrites reach the conflict-driven route, kept Apply/Restore independently gated, added changed-path rollback evidence to optional durable reports, and refreshed all 13 managed blocks plus live revision consumers to `block-version:1.5.0-20260723.2` without changing Skill version `1.5.0`.

## 1.4.0 — 2026-07-17

### Post-Merge Memory Reconciliation
- Added Target-spine-led four-snapshot scanning, complete path accounting, semantic artifact roles, question-specific fact authority, and Desired Target Memory derivation after verified code integration.
- Added the on-demand Memory Merge Report with Start and exact Plan Hash Human Gates, three attention levels, Chinese actions, independent Memory Commit/Push/Release/Cleanup gates, and single-success replay protection.
- Added Python 3.10+ standard-library scan/check/apply/restore commands with exact inline or Git-blob bytes, bounded payloads, safe paths, transaction journals, atomic writes, zero-change post-check, crash-resumable finalize, and fail-closed exact restore.
- Hardened action/preimage/post-state binding, immutable same-path regular-blob imports, non-empty merge context, one-report-per-full-SHA enforcement, Source-only parent-directory convergence, and idempotent cleanup after a restored-journal crash window.
- Made CLI output deterministic UTF-8 on Windows code pages and kept `100644`/`100755` worktree checks portable: exact on POSIX, regular-file-mode equivalent only on native Windows, with bytes, kind, Git source, and transaction identity still exact.
- Preserved Requirement, ADR, Delivery Contract, Bug, Feature Archive, Project Skill, onboarding, customer-isolation, and original-source ownership without adding a canonical stage, message intent, automatic Git action, or default empty directory.
- Refreshed all 13 root managed blocks to `block-version:1.4.0-20260716.1` with one concise post-integration routing reminder and added focused pressure/transaction/full-validation coverage without changing Skill version `1.4.0`.

### Project Skill Discovery Guard
- Required reliable projects to inspect `.agent-loop/skills/INDEX.md` before negative Project Skill claims or generic Operational Support/fallback actions.
- Kept discovery progressive by matching active INDEX metadata first and loading/verifying only the matched Skill, while preserving the per-invocation Execution Gate.
- Made `project-skill-drift` fail closed so missing paths, invalid manifests, unsafe owners, or conflicting Skill sources cannot be bypassed through equivalent generic actions.
- Refreshed all 13 root managed blocks to `block-version:1.4.0-20260716` and added ordering-aware focused regression without changing Skill version `1.4.0`.

### Human-Guided Bug Management
- Added stable Bug identity, report provenance, deduplication, evidence, lifecycle, Resolution Path, reopen history, and Human-confirmed close records under `.agent-loop/bugs/` without adding a canonical stage or message intent.
- Kept Requirement authority limited to product goals and expected behavior, made Bug-to-Requirement links optional many-to-many, and prevented Bug handling from automatically changing Requirement lifecycle.
- Kept all code repair in existing Feature workflows while adding Bug links and Bug-specific verification evidence to Feature spec, tests, plan, notes, completion, submit, and Human Review surfaces.
- Changed Feature ownership discovery to a default 90-calendar-day metadata scan with evidence-driven extension, stable archive lookup, and rehydrate only after confirmed flow-back and before repair execution.
- Standardized Bug records on `bugs/YYYY-MM-DD-<bug-slug>/`, fixed intake order as Bug Index identity scan → Feature ownership scan → Bug create/update/reopen, and reserved `in-progress` for a Human-confirmed Feature repair target on `flow-back | linked-feature | maintenance-fix`.
- Preserved Report Origin as provenance rather than Owner, Assignee, permissions, or workload, and kept Bug close separate from Feature tests, Feature close, commit, push, branch, and release authorization.
- Refreshed all 13 root managed blocks to `block-version:1.4.0-20260715.1` and coordinated runtime/design, templates, checklists, archive/branch boundaries, human docs, pressure scenarios, and focused/full validation evidence.

### Human-Guided Branch Management
- Added an optional Branch Strategy Check that preserves clear existing conventions and recommends a Human-Guided profile only for confused rules, unclear target releases, or customer-isolation risk.
- Added human-confirmed durable strategy and Target Release Context fields in `project.md`, with volatile Current Branch Context kept in feature notes, plans, and Submit / Integrate evidence.
- Standardized retained `release/vX.Y.Z` and `customer/<customer>/vX.Y.Z` aggregation branches plus versioned `feature | bugfix | hotfix` development naming without adding a canonical stage or default `.agent-loop/branches/` artifact.
- Sealed formally released versions, routed later repairs to new patch versions, prevented wholesale customer-to-standard reverse merges, and required merge evidence plus human confirmation for temporary branch cleanup.
- Preserved separate Human Gates for strategy adoption and every create, switch, merge, delete, push, tag, release, or publish action; external finishing helpers cannot widen those grants.
- Scoped branch-specific fail-closed behavior to adopted, versioned, or customer delivery contexts so `not-needed` simple projects remain usable, and defined one exact Branch Action Gate for development-branch creation or switching.
- Made declined recommendations non-authoritative through `Profile: not-applicable` plus a required decline reason, and replaced the root managed reminder with a canonical English one-line router that projects may localize.
- Refreshed all root managed blocks to `block-version:1.4.0-20260715` and added RED/GREEN coverage for Auto Mode Git stops, optionality, declined memory, and root-language ownership.
- Coordinated runtime/design, stage/checklist/planning/submit rules, project-memory ownership, templates, root routing guidance, human docs, pressure scenarios, and regression coverage while aligning all version-bearing surfaces to `1.4.0` after explicit human approval.
- Added a focused RED/GREEN contract, fifteen branch-specific pressure scenarios, and a fresh six-domain full-validation report; validation performed no real branch, commit, push, tag, PR, merge, release, or publish action.

### Release Validation
- Revalidated the complete `stable-v1.3.0..alpha/v1.4.0` behavior set across the full Python/shell suite, focused Post-Merge Memory Reconciliation boundary, six-domain semantic audit, version synchronization, and mechanical checks.
- Recorded Human approval for the v1.4.0 Release Gate: commit and dual-push the release candidate, then create and dual-push branch `v1.4.0` and tag `stable-v1.4.0` only after the exact release commit passes the configured macOS/Windows × Python 3.10/3.x CI matrix.
- Kept GitHub Release publication and installed-Skill synchronization outside this authorization.

## 1.3.0 — 2026-07-11

### Version Baseline
- Started the 1.3.0 alpha development line from the refreshed `stable-v1.2.4` baseline.
- Updated version-bearing skill metadata and human-facing version labels to 1.3.0.
- Updated the root AGENTS managed-block revision to `block-version:1.3.0-20260711` for the first 1.3.0 template revision.
- Updated version-sync, root-guidance, and human-help regression expectations for the 1.3.0 development line.

### Core Flow Completeness
- Added Core Flow Inventory and Flow Slice Coverage so critical/important onboarding flows close across callbacks, consumers, retries, compensation, reconciliation, jobs, and business terminal states.
- Made timeline/sequence the primary per-flow narrative, kept overview/boundary and ASCII state-machine views complementary, and triggered lineage, transaction, async, decision, runtime, and troubleshooting diagrams only when their semantics apply.
- Added a Completeness Hard Gate before quality scoring, aligned coverage and batch review dimensions, and prevented missing critical slices from being averaged into `newcomer-ready`.
- Kept exactly two onboarding Human Gates and removed the default pressure to invent state diagrams for stateless content topics.

### Concept Foundation And Requirement Product Model
- Implemented trigger-based Concept Foundation inside Requirements Discussion / Requirement Product Grill without adding a canonical stage or top-level artifact.
- Added the Human Grill Contract: evidence inspection, Concept Candidate Inventory, one recommended definition with accept/reject impact, then exactly one downstream-blocking human question.
- Added `candidate | accepted | reopened | concept-foundation-not-needed` routing and a hard stop before business-flow, state, and product-data modeling while blocking product meaning remains unresolved.
- Added requirement-local Concept IDs, definitions, relationships, role/permission, commands/events, product state, Requirement Product Model, exception/recovery, and Concept-To-Product Traceability templates.
- Made Product Brief and Feature Spec consume accepted Concept/Model references rather than redefine product semantics; clarified that ADR consumes accepted PRD meaning and kept Concept-to-technical mapping out of Phase 1/2.
- Hardened Concept Foundation validation against unconfirmed concepts, missing candidate inventory, unresolved blockers, placeholder not-needed reasons, duplicate IDs, incomplete trace coverage, and unauthorized command actors.
- Added cumulative Concept Foundation Human Review Summary and append-only post-archive reopen handling through the requirement README `Effective Concept Foundation` pointer.
- Added focused regression, behavioral artifact validation, pressure scenarios, examples, and a full-validation report for Phase 1/2 while leaving Design Skill, E2E Skill, Jam Kits, and executable schemas out of scope.

### ADR Requirement Model Technical Landing
- Added Effective Requirement Snapshot resolution so requirement-driven ADRs freeze the current effective source, accepted Concept/Model IDs, compatibility judgment, and last check without copying product definitions.
- Added a source-wide Requirement Model Scope Inventory covering stable relationship, permission, command/event, flow, state, product-model, and exception IDs so coherent ADR scope cannot silently omit upstream models.
- Added the Requirement Model Technical Landing Trace with explicit `landed | covered-by-accepted-decision | feature-local | not-applicable` dispositions and hard coverage before ADR acceptance or dependent Feature Spec work.
- Split validation into `proposed` structural preflight and post-human-review `accepted` validation with recorded Human Review Evidence; added a reasoned trace-not-applicable branch for `concept-foundation-not-needed` sources.
- Added `Upstream Compatibility: review-required` as a blocking dependency judgment, not an ADR lifecycle status, and required superseding ADRs when accepted technical decisions no longer hold.
- Added a Decision & Design Human Review Summary for source, coverage counts, preserved semantics, operational triggers, Design Slice ownership, verification, and explicit acceptance/revision routing.
- Made Migration / Backfill, Compatibility, Rollout / Cutover, and Rollback / Reversibility operational landing conditional on concrete triggers instead of default empty sections.
- Added a domain-neutral trace validator, adversarial bypass regression, valid/invalid fixtures, focused regression, pressure scenarios, root-guidance coordination, and full-validation evidence without changing the skill version or stage model.

### Cross-Platform Python Script Runtime
- Replaced the four checker implementations with canonical Python 3.10+ standard-library entrypoints: `scripts/check-root-agents-blocks.py`, `scripts/check-onboarding-core-flow-coverage.py`, `scripts/check-concept-foundation-trace.py`, and `scripts/check-adr-requirement-model-trace.py`.
- Added 36 native `unittest` cases for valid, invalid, adversarial, BOM/CRLF, usage/exit-code, standard-library-only, runtime guard, compatibility-launcher, current-authority, read-only, determinism, and workspace-confinement behavior so the same suite can run on macOS and Windows.
- Kept the former `.sh` / `.rb` paths as one-cycle compatibility launchers only; active tests and current guidance now call the canonical Python entrypoints directly.
- Added fail-closed runtime guidance and native macOS/Windows invocation examples; no third-party Python package, shell emulation layer, or automatic runtime installation is required.

### Feature Monthly Archive
- Implemented directory-only monthly archival: each eligible, Human-confirmed closed feature directory moves intact into `features/YYYY-MM/`, without per-feature summaries, `historical/`, deletion, packing, or content compression.
- Added `features/archive.md` as the stable Feature ID-to-current-path locator while keeping feature artifacts, requirement sources, and accepted decisions authoritative.
- Added Python 3.10+ standard-library scan, check, apply, and restore commands with deterministic plan hashing, required `expected-plan-sha256`, conservative reference blocking, transaction journals, post-check, and verified failure recovery.
- Made ADR ownership, Feature Follow-up, recovery, templates, root guidance, and Stage Map resolve both flat and month-archived closed features while active, blocked, and paused features remain flat.
- Added a separate Human-gated rehydrate path before archived work can flow back; rehydrate moves the directory flat but does not change the closed lifecycle itself.
- Added focused archive/restore fixtures and macOS/Windows CI definitions for eligibility, no-mutation, stale plans, exact reference edits, idempotency, interrupted recovery, and locator consistency; current local evidence is `macOS-verified / Windows-test-defined`.
- Hardened recovery against self-consistent journal scope tampering, corrupt backups, and post-crash human edits; stranded transactions now block new scan/apply work, and inbound relative links into moving features are included in the exact reference plan.

### Pre-Release Validation
- Revalidated the complete `stable-v1.2.4..v1.3.0` behavior set across all six semantic audit domains, the full Python/shell suite, pressure scenarios, version synchronization, and mechanical checks.
- Recorded successful Windows/macOS × Python 3.10/3.x GitHub Actions evidence for commit `7253461` instead of treating the configured matrix as execution proof.
- Unified all five v1.3.0 capability proposals at the Release Human Gate and added a durable release-evidence contract so proposal, implementation, platform, report, and authorization status cannot silently drift backward.
- Recorded Human approval for the v1.3.0 Release Gate and bound `stable-v1.3.0` creation to successful Windows/macOS CI for the exact release-evidence commit.

## 1.2.4 — 2026-07-11

### Project-Local Skills
- Added Project Skill Creation / Update for durable target-project capabilities under `.agent-loop/skills/<skill-name>/`, with INDEX-based lifecycle, `bootstrap` / `on-demand` loading, and target-path ownership that never defaults to global skill directories.
- Added Gate 1 before project-skill creation or material update, RED/GREEN/REFACTOR authoring through `writing-skills` with complementary `skill-creator` support, and automatic activation only after validation passes.
- Added a per-invocation Execution Gate that separates read-only discovery/loading from commands, tools, file writes, external access, and other side effects; active state, bootstrap loading, auto modes, prior success, and prior approval do not authorize reuse.
- Updated runtime/design sources, root Stage Map and required stops, project guidance, project memory template, human docs, validation scenarios, and regression coverage in the same control-flow change.
- Updated the root AGENTS managed-block revision to `block-version:1.2.4-20260711.3` without changing the released skill version.

### Maintenance Validation
- Added a five-domain single-feature scoring method for focused logic, Human Gate, cross-surface consistency, pressure-resistance, and evidence audits.
- Added a feature-scoped contract test and a Project-Local Skills scoring report without making full-repository tests part of the feature score.
- Kept single-feature scoring in maintainer guidance only; it does not replace mandatory full validation for control-surface changes.

### Version Baseline
- Started the 1.2.4 development line from the current alpha branch so new behavior changes are recorded under 1.2.4 instead of the closed 1.2.3 section.
- Updated version-bearing skill metadata, human-facing docs, and root AGENTS template metadata to use 1.2.4 as the active skill version.
- Updated the root AGENTS managed-block revision to `block-version:1.2.4-20260711.1` so target projects can detect stale same-version guidance blocks and multiple managed-content revisions on the same day.
- Updated validation coverage so version sync checks fail if SKILL, plugin metadata, README, Usage, or root AGENTS template drift back to 1.2.3.

### Project Decisions / ADR Proposal
- Refined the Decision / ADR proposal into a lightweight Decision Lane: Decision Scan starts during requirement and product shaping, while decision files are created later only when long-term or cross-feature trade-offs need durable records.
- Added `to-prd` and `grill-with-docs` as upstream inputs for product context, domain language, implementation-decision candidates, and testing-decision candidates without adopting their native output paths.
- Expanded the proposed Decision And Design Record technical section to cover technology choices, component ownership, data source of truth, interfaces, transaction boundaries, consistency, idempotency, concurrency, failure recovery, observability, and verification closure.
- Implemented the lightweight Decision / ADR lane as a requirement-to-feature bridge with `references/project-decisions.md`, `.agent-loop/decisions/`, `templates/decision.md`, stage/checklist routing, and requirement/product/spec relationship fields.
- Clarified the human-facing ADR trigger: requirements discussion starts Decision Scan and records Decision Candidates, while ADR drafts wait for an accepted requirement source, feature-spec timing, and human confirmation.
- Added a project-level Decisions index and re-entry discovery rule so later Product Brief, Decision Scan, and Feature Spec work can find relevant accepted decisions before creating or duplicating an ADR.
- Added a Product Brief to Feature Spec decision gate so unresolved project-level decisions cannot be bypassed during product-to-spec synthesis.
- Reframed the lane as Decision & Design / ADR for requirement landing: Design Readiness now triggers on multi-feature delivery, end-to-end closure, shared domain/data/state, recovery, and non-functional goals even without a disputed technology choice.
- Added stable Design Slice Coverage from accepted decisions into owning feature specs, consistency analysis, review, drift, and feature completion so locally valid stories cannot leave shared design obligations unowned.

### Requirement / Product Grill Proposal
- Added a proposal for using `grill-with-docs` as a requirement and product clarification method before `to-prd` or Product Brief synthesis.
- Defined output mapping from `CONTEXT.md` and `docs/adr/` concepts into agent-loop artifacts such as requirement README, `product.md`, project Domain Language candidates, and `.agent-loop/decisions/`.
- Clarified that `grill-with-docs` asks targeted domain questions and surfaces decision signals, while `to-prd` synthesizes known context and Decision Scan decides whether long-term decisions need durable records.
- Clarified that grill questions should inspect relevant prior feature artifacts with targeted lookup before asking humans, and surface conflicts for a human choice between reuse, override, or new-scope handling.
- Implemented the Requirement/Product Grill lane across runtime guidance, stage guides, product/requirement references, helper adapters, workflow checklists, Usage, and validation scenarios.
- Added grill-enriched requirement and product templates so clarified terminology, flows, exceptions, source-of-truth data, historical conflicts, decision candidates, product journeys, tradeoffs, and success signals are captured structurally.
- Hardened the Product Brief Source Gate so chat or requirements discussion cannot directly create feature `product.md` without a requirement source and confirmed feature context.
- Documented the human-facing Requirement/Product Grill and Product Brief Source Gate usage in Usage and README so humans can trigger requirement shaping without accidentally starting feature-level Product Brief work.
- Kept Requirement/Product Grill as a clarification method inside the owning stage, with detailed requirement output in the requirement document and only source, lifecycle, phase, mapping, and decision-link summaries in requirement README.

### Root Workflow Navigation
- Added a Workflow Stage Map that uses canonical stage names and full `references/...` paths, keeps Agent Ownership immediately after Bootstrap, and directs target-project agents back to the skill for detailed stage procedures.
- Added repository maintenance and validation coverage so stage-name, routing-condition, and reference-path changes must review the root map and cannot leave missing or compound lane entries behind.
- Expanded the root map to cover the complete canonical navigation path, including Requirement Archive, Evidence-Graph onboarding, Requirement Checklist, contracts, test/design/consistency stages, Verify, Drift, and Pause / Close.

### Workflow Control Hardening
- Moved published source authority inside the distributable skill package: `references/design.md` owns the core model and `references/runtime.md` owns executable routing, gates, and state transitions; workspace-level design drafts no longer override shipped behavior.
- Split routing into Entry Context, Memory Health, Message Intent, and Work State axes with one ordered precedence ladder, eliminating overlapping `resume` / stale / operational / follow-up / blocked classifications.
- Made root fallback fail closed: unavailable controller state forces Strict Mode, suspends auto grants, and allows only chat or read-only entry/recovery/operational analysis.
- Closed the Delivery Contract pre-write loophole, required Analyze Consistency before Execute, and removed the human-pressure skip-RED path for behavior-changing work.
- Limited project memory to one Active Feature, defined Pause pointer mutation, and required skipped/deferred work to leave current feature scope before close.
- Added deterministic multi-phase requirement roll-up with `partially-implemented` and aligned requirement templates/index views.
- Separated Onboarding Spec acceptance from the later Onboarding Tasks Full Execution Gate, and unified ambiguous follow-up ownership under investigate-first until evidence is sufficient.
- Added regression coverage for critical control rules, routing/lifecycle state, full root stage coverage, and same-day managed-block revisions.

### Repository Validation
- Moved the Agent Loop repository's full semantic validation and pressure-test method out of the user-facing skill references into `docs/maintenance/full-validation-method.md`.
- Reduced root `AGENTS.md` to a mandatory maintainer entrypoint with explicit triggers for control-flow changes, RED/GREEN revalidation, Chinese scoring reports, and repository/user-runtime scope separation.
- Added a regression test that prevents the maintainer validation guide, six-domain audit contract, and `AGENTS.md` reference from drifting apart.
- Added an explicit repository perspective and audience-to-surface map so maintainers do not confuse skill-development guidance, distributed user-Agent runtime rules, generated target-project guidance, and human-facing documentation.

### Feature Monthly Compaction Proposal
- Added a discussion proposal for compacting fully completed historical feature workspaces into monthly buckets while keeping the current month flat.
- Defined `Slim With History` as the conservative default, retained historical implementation detail, and kept deep archive or deletion behind explicit Human Gates.
- Documented affected requirement, decision, project-memory, follow-up, drift, and validation indexes without treating the proposal as a published runtime capability.
- Added a proposal contract test so future edits preserve the safety gates, history-retention rules, and proposal-only boundary.

## 1.2.3 — 2026-06-19

### Release Shape
- 1.2.3 finalizes the split between safe project entry and durable project understanding: Project Entry Scan is for safe continuation, while Evidence-Graph + DDD Onboarding is for newcomer-facing knowledge base construction.
- The old Quick / Deep / Targeted onboarding modes, directory-first onboarding generation, and thin onboarding-db file spray are removed from the active workflow.
- The 1.2.3 changelog is grouped by final behavior area. Intermediate Deep Onboarding / graph-first experiments are treated as superseded by the final Evidence-Graph + DDD Onboarding model.

### Project Entry Scan
- Replaced existing-project onboarding with `references/project-entry-scan.md`, scoped to safe project memory, root guidance status, commands, boundaries, capabilities, and uncertainties.
- Project Entry Scan now explicitly does not create `.agent-loop/onboarding-db/`, module/flow docs, onboarding diagrams, `onboarding-spec.md`, or `onboarding-tasks.md`.
- Updated runtime, stage guides, workflow checklists, Usage, root AGENTS template, validation scenarios, and examples so existing projects enter through Project Entry Scan before feature work or durable onboarding docs.
- Existing legacy `.agent-loop/onboarding-db/` paths are treated as evidence only. Missing or stale onboarding references route to recovery/backfill instead of automatic regeneration.

### Evidence-Graph + DDD Onboarding
- Added `references/onboarding-knowledge-base.md` for newcomer-facing project understanding after Project Entry Scan or reliable project memory.
- Rebuilt `templates/onboarding-db/` around Evidence Graph, Onboarding Spec, Onboarding Tasks, single-file module playbooks, single-file flow playbooks, coverage matrix, and batch review.
- Onboarding now flows through Evidence Graph -> human-reviewed Onboarding Spec -> Onboarding Tasks -> module/flow/infra docs -> coverage scoring.
- After humans confirm Onboarding Spec / Onboarding Tasks, agents may complete the accepted onboarding-db plan in one continuous execution pass. Batches are agent organization and review units, not repeated human gates.
- Required content-rich Chinese onboarding docs and banned empty directories, thin README placeholders, planned/later placeholder files, unresolved `TBD` / `TODO` / `待补充`, and vague "see code" evidence.
- Required inferred content to be labeled as `推断` with evidence, confidence, and validation gaps.
- Module and flow docs default to architecture/boundary diagrams, ASCII state diagrams, and Timeline / sequence diagrams so readers understand boundaries, state changes, and process timing.
- Mermaid flowchart / sequenceDiagram is preferred for normal flow and timing; ASCII remains preferred for state machines, complex principle diagrams, and complex examples.
- Human examples are quality/detail references only. They must not be copied as fixed topic lists, topic counts, domain names, or project structures.

### Requirement Lifecycle / Backlog
- Added Message Intent classification for `chat` and `requirements-discussion` so ordinary discussion stays answer-only, while requirements discussion goes through Brainstorm / Clarify into human-reviewed requirement documents under `.agent-loop/requirements/`.
- Added requirement lifecycle/backlog rules so future or deferred work is captured in requirement sets and optional `requirements/INDEX.md`, not in `project.md`.
- Extended requirement set README and requirements index templates with lifecycle, backlog/deferred, in-progress, implemented, superseded, rejected, and reference-only views while keeping original source files stable.
- Added Requirement Conflict Review for large follow-up conflicts that should create a new requirement set or supersede the old one after human confirmation.
- Clarified that feature `product.md` and `spec.md` derive from requirement sets but never own requirement source or lifecycle.

### Delivery Phases
- Added optional requirement-level `Delivery Phases` for complex requirements that need MVP/later scope, staged delivery confirmation, or likely multiple downstream features before feature construction.
- Defined phase ownership under requirement set `README.md`, with optional `notes.phase-<n>-<slug>.md`; `requirement.md` remains stable source material rather than lifecycle state.
- Clarified that phases are human-readable delivery slices, not feature workspaces, tasks, plans, ADRs, or project memory.
- Required phased feature specs to reference one accepted phase or one single-phase slice. Agents stop before combining multiple phases unless the human first confirms a phase rewrite or merge.
- Added Drift Check / Requirement Reconciliation rules so phase status and `Feature Mapping` are backfilled in the requirement README when feature implementation changes requirement lifecycle state.

### Root Guidance And AGENTS Refresh
- Added Skill Re-entry Rule so root `AGENTS.md` is treated as a bootstrap cache, not a replacement for the `agent-loop` skill.
- Required agents to load/use the available `agent-loop` skill during Project Entry, Resume, Re-Adopt, stage boundaries, after context compaction, long-running sessions, or workflow uncertainty.
- Added per-managed-block `block-version` metadata and root AGENTS refresh protocol so same-version template changes can still detect missing or stale managed blocks.
- Added `scripts/check-root-agents-blocks.sh`, a read-only checker that reports missing, stale, broken, unexpected, or source-missing managed blocks before human-approved refresh.
- Clarified that target-project AGENTS refreshes must copy the full template block revision, such as `block-version:1.2.3-20260628`; bare skill-version-only, date-only, malformed, or missing revisions are stale.
- Added an explicit pre-commit artifact review reminder to root AGENTS Submit And Commit Rules so agents review feature docs, requirement records, code diff, verification evidence, drift, project memory, root/directory guidance impact, and unrelated changes before commit.

### Workflow Safety And Consistency
- Clarified Auto Mode stop conditions for Delivery Contract creation, acceptance, and breaking changes across runtime guidance.
- Added routing priority for `remote-entry` before `existing-project`, single-next-stage blocked routing, and no-direct-close Drift Check exits.
- Added explicit helper scan coverage for Work Breakdown, Test Design, E2E Discovery, and Technical Design / Code Context.
- Aligned Standards Review triggers across Task Done Gate, Review, Feature Completion Check, and workflow checklists.
- Hardened Submit / Integrate exits so successful submission routes to Feature Completion Check instead of direct Close.
- Added a shared blocked routing matrix covering Ask Human, Diagnose Failure, Verify, Pause, and Targeted Feature Scan.

### Complex Artifact Mode
- Replaced hard Complex Artifact recommendation thresholds with semantic assessment: story/task/test/file counts are signals, not sufficient triggers.
- Defined Complex Artifact Mode by "牵一发而动全身": recommend it only when a feature cannot be safely understood, planned, or verified as one cohesive change because it spans collaborating modules, services, workflows, ownership lanes, or release/operation concerns.
- Preserved human confirmation before creating `tasks/`, `tests/`, and `plans/` detail directories and added Feature Auto-Loop stop conditions for that creation.

### Templates, Docs, And Validation
- Updated README, Usage, SKILL package map, runtime, stage guides, workflow checklists, artifact rules, validation scenarios, and examples to match the final 1.2.3 model.
- Removed superseded references and templates: `project-onboarding-scan.md`, `onboarding-db.md`, `onboarding-db-templates.md`, `onboarding-diagnostics.md`, legacy deep-dive templates, and old deep-onboarding validation scripts.
- Added validation scripts for Evidence-Graph + DDD Onboarding and Project Entry onboarding reset, while keeping existing contracts for requirements, helper routing, root AGENTS refresh, operational support, and medium consistency.

### Human Help / Version Questions
- Added a human-help routing rule so CHANGELOG.md is the source of truth for version-change answers, Usage.md is the source of truth for human-facing trigger phrases, and README.md remains the overview/install/quick-start source.
- Clarified that every meaningful version should update `CHANGELOG.md`, while `Usage.md` changes only when human-facing usage, trigger phrases, or workflow explanation changes.
- Added validation coverage so future agents answer "what changed in 1.2.3?" and "how do I use this?" from maintained docs instead of memory.

## 1.2.2 — 2026-06-15

### Operational Support Guard
- Added Code-Guided Operational Support for requests to test, run, deploy, switch account/config/model/provider, check quota/rate limits, arrange rollout, diagnose production, or use existing code to solve an operational problem.
- Operational-support requests now default to read-only code/process analysis, checklist/runbook output, and explicit confirmation before code edits, config changes, deploys, destructive commands, secret handling, paid-quota calls, or production/staging external-service calls.
- Added validation scenarios for new resource account rollout, ambiguous account onboarding, and production model-switch diagnosis without defaulting to feature creation.

### Stage Helper / Superpowers Routing
- Made Stage Helper Capability Scan mandatory before high-risk stages including brainstorming, planning, TDD execution, systematic debugging, verification, review, submit, and approved subagent execution.
- Added mandatory Stage Helper Resolution with auditable records, canonical/unprefixed alias handling, unavailable/load-failed fallback records, and controller/path ownership protections.
- Clarified that helper methods cannot override agent-loop artifact destinations, human gates, task/feature status, project memory, drift, submit, pause, or close ownership.
- Added response-local pending resolution for pre-feature brainstorming and bounded subagent authorization so old approvals cannot silently expand scope.

### Root Guidance And Version Sync
- Added managed root `AGENTS.md` version metadata and stale-version detection so target projects can detect when local agent-loop guidance is newer than synced startup guidance.
- Added AGENTS cleanup / migration review so conflicting root guidance and long-term project memory in existing `AGENTS.md` / `CLAUDE.md` are surfaced for human decision.
- Added a Version Sync Checklist for this skill repository so approved version bumps update every version-bearing file together.
- Clarified root guidance sync using semantic version ordering for managed block metadata and visible synced-version text.

### Onboarding And Existing-Project Flow
- Clarified Quick Onboarding as a shallow evidence-labeled safe-continuation snapshot that does not create onboarding-db files or diagrams unless Deep or Targeted onboarding is explicitly selected.
- Added Targeted Onboarding routing when existing onboarding-db refresh requests narrow to one module, flow, async task, deployment path, state transition, or problem area.
- Tightened Project Entry workflow checks for stale root guidance, operational support, feature follow-up, submit rules, guidance boundaries, and requirement archive rules.

### Requirement Archive And Validation
- Removed legacy `inputs/` compatibility from current-version requirement archive rules; `.agent-loop/requirements/` is now the only canonical requirement archive path.
- Added/updated static routing contract tests for helper loading, restricted fallback, stage preconditions, resolution records, controller ownership, external path overrides, and Operational Support Guard.
- Updated README and human-facing Usage guidance for root guidance refresh, helper routing, and operational support entry points.

## 1.2.1 — 2026-06-11

### Feature Follow-up / Flow-back
- Added Feature Follow-up / Flow-back rules so bugs, regressions, post-close corrections, screenshots, QA feedback, small behavior tweaks, schema/API mismatches, and test failures are matched against recent features before creating a new feature.
- Added default 30-day recent-feature lookback, Candidate Match Matrix, Follow-up Intake records, and `flow-back` decisions for reopening or continuing the owning feature.
- Added pressure scenarios for post-close bug flow-back, linked new feature routing, unclear ownership investigation, generic errors, old-but-related issues, and declined reopen continuity.

### Maintenance Fixes
- Added `Feature Type: maintenance-fix` for narrow bugfixes or internal corrections with no owning recent feature.
- Added spec fields, workspace rules, project-memory impact checks, maintenance-fix risk wording, and validation coverage.

### Onboarding DB Expansion
- Made Deep Project Onboarding default to Expanded Onboarding DB Layout Mode, with Compact/Standard reserved for explicit human request or existing-layout preservation.
- Added Discovery Coverage Matrix, Expanded Minimum Required Set, Expanded Conditional Files, and completion checks so Deep onboarding covers discovered modules, flows, entities, async/job paths, deployment concerns, verification systems, and high-risk unknowns.
- Added categorized onboarding-db layout, module-map, data-model docs, entity lifecycle docs, model usage flow maps, boundary/directory/change-impact/state templates, and Chinese-default human-readable onboarding docs.
- Strengthened diagram rules with flowchart-first guidance, complete ERDs when persistent data exists, mandatory async/external sequence diagrams, “How To Read”, and step-by-step walkthroughs.
- Added guided newcomer onboarding, on-demand explanations, targeted diagram updates, startup diagnosis, state-change trace, design-decision routing, and change-impact analysis rules.

### Root Guidance And Submit Rules
- Added managed block marker rules for root `AGENTS.md`, including bootstrap, ownership, gates, completion, artifacts, architecture, commands, hard constraints, stale-marker handling, and no whole-file overwrite.
- Added root Submit And Commit Rules so target projects inherit submit gates and fallback commit message format.
- Corrected commit-message guidance: generic target projects use `<type>: <summary>`, while this agent-loop repository keeps version-scoped Chinese summaries.

### Helper Adapter Coverage
- Strengthened Superpowers adapter routing so available helper skills are preferred as stage methods while agent-loop keeps artifact paths, gates, task status, project memory, submit, and close control.
- Completed Stage Helper Capability Scan coverage for Product Brief, Brainstorm / Clarify, Feature Spec, Diagnose, Verify, Review, Feature Completion Check, Submit / Integrate, Pause / Close, and approved Subagent Execution.
- Added checklist-level validation so stage guides and workflow checklists stay aligned.

### Runtime And Documentation Alignment
- Strengthened runtime Agent Ownership so every response classifies state, recommends one next action, and avoids ending action reports with only “done”.
- Aligned design/runtime entry scenarios and main flow for Project Onboarding Scan, Feature Follow-up / Flow-back, active feature continuation, blocked state, and stale-memory re-adoption.
- Rewrote `Usage.md` as a Chinese human-facing guide focused on what humans can say to trigger agent-loop capabilities.

## 1.2.0 — 2026-06-07

### Existing-Project Onboarding
- Added Project Onboarding Scan as a formal capability with Quick, Deep, and Targeted modes.
- Added onboarding memory integrity checks so `project.md`, root guidance, and onboarding-db claims are verified before reliance.
- Added `references/project-onboarding-scan.md`, `references/onboarding-db.md`, `references/onboarding-db-templates.md`, and core `templates/onboarding-db/*` templates.
- Added Compact/Standard/Expanded layout rules, module/flow/data-model templates, deployment placement, subagent scan synthesis, Batch Human Review, and completion criteria.
- Added role-based README reading paths, bilingual glossary fields, guided newcomer onboarding, and targeted explanation/diagram update flows.

### Onboarding Diagrams And Domain Docs
- Added module call-chain requirements, flowchart-first diagrams, module-level call chains, sequence diagrams for async/external flows, data-model documentation, entity details, boundary maps, directory maps, state-flow docs, and state-trace docs.
- Changed onboarding-db documents to default to Chinese while preserving code symbols, file paths, commands, API names, and artifact names.
- Changed complex flows to split into `flows/<flow>.md` when cross-module, async, stateful, failure-prone, or repeatedly maintained.

### Root Bootstrap And Gates
- Added Root Agent Bootstrap Gate rules so root `AGENTS.md` is treated as the startup node for ownership, gate modes, stops, completion rules, artifact boundaries, and directory guidance.
- Changed `templates/root-AGENTS.md` into an Agent Loop Bootstrap protocol.
- Added Plan Gate rules so agents cannot create tasks and immediately execute without an accepted plan or recorded No-Plan Decision for trivial work.
- Hardened Task Auto-Run so it always requires an accepted task/story plan.

### Submit, Contracts, And Repository Rules
- Hardened Submit / Integrate so known drift still requires a minimum recorded Drift Check before submit.
- Changed Submit / Integrate commit guidance so meaningful commits are not described as one-line concise messages by default.
- Added this repository’s commit message rules requiring type + version scope, Chinese-first summaries, and multi-line bodies for meaningful changes.

### Validation And Examples
- Added validation scenarios for Quick/Deep/Targeted onboarding, missing onboarding memory, P0/P1/P2 scan ordering, module reading paths, layout decisions, subagent conflict synthesis, deployment fact placement, root guidance staleness, duplicated/divergent `CLAUDE.md`, and Batch Human Review.
- Added a v1.3.0 self-test harness proposal extension for real-project sampling and the `examples/ai-meeting-minutes-backend/` validation output container.

## 1.1.1 — 2026-06-04

### Memory Path Migration
- Changed the default target-project memory root from visible `agent-loop/` to hidden `.agent-loop/`.
- Kept visible `agent-loop/` as legacy-compatible memory that agents must read for the current run and migrate only after human confirmation.
- Updated generated root guidance, runtime rules, usage docs, templates, examples, and validation scenarios to prefer `.agent-loop/`.
- Preserved skill installation paths such as `~/.codex/skills/agent-loop/`.

## 1.1.0 — 2026-06-03

### External Skill Adapters
- Added `references/external-skill-adapters.md` to define Superpowers and external skill adapter rules.
- Added path override rules so external skill outputs are written to agent-loop artifacts instead of external default directories.
- Added gate override rules so external skills cannot bypass human gates, task status rules, feature close, submit, project memory, or Delivery Contract controls.
- Connected Superpowers adapters to Brainstorm / Clarify, Plan If Needed, Execute Task / Story, Diagnose Failure, Verify, Review, Submit / Integrate, and approved subagent execution.
- Added explicit Submit / Integrate adapter rules so external finishing skills cannot bypass diff inspection, verification, review, drift check, project memory status, or final human confirmation.

### Subagents And Human Gates
- Added Subagent Execution If Approved as a formal stage with workflow checklist and validation coverage.
- Hardened `templates/subagent-brief.md` so dispatched subagents cannot submit, update project memory/guidance directly, accept Delivery Contracts, approve breaking changes, or mark tasks `done`.
- Clarified that Feature Auto-Loop and Task Auto-Run do not imply subagent approval; bounded task-group approval requires explicit scope, boundaries, briefs, stop conditions, and main-agent review responsibility.
- Aligned autonomous execution stop conditions across README, Usage, project guidance, generated root guidance, and validation scenarios.

### Root Guidance And Legacy Memory
- Added legacy `agent-loop/` lookup and active-memory-root guidance to generated root `AGENTS.md`.
- Aligned Usage, README, stage guides, and workflow checklists with legacy `agent-loop/`, Product Brief ordering, Project Memory before Submit, and requirement-date semantics.
- Clarified that an empty local directory alone is not a remote-project signal; Remote Project Discovery now requires a remote-entry hint.
- Clarified that existing codebases with no agent-loop memory route through Existing Project Onboarding before recovery/backfill.

### Validation
- Added validation scenarios for Superpowers brainstorming and writing-plans path override, TDD with Task Done Gate, subagent approval, feature close, project memory update, Delivery Contract acceptance, release/publish actions, review-vs-done, subagent-return merge review, Feature Auto-Loop stops, Delivery Contract stops, and submit/close/release stops.
- Marked the Superpowers adapter proposal as implemented and documented external skill adapter behavior in README and Usage.

## 1.0.2 — 2026-06-03

### Release Branches
- Added the stable release branch naming rule: stable release branches use exact version names such as `v1.0.2`, not `release/1.0.2`.

## 1.0.1 — 2026-06-03

### Design Source Alignment
- Corrected the misspelled design source filename to `draft_agent_loop_struct.md`.
- Aligned `runtime.md` Stage Order and `design.md` Main Flow.
- Added `Re-Adopt Agent Loop Project if Needed` and `Targeted Feature Scan if Needed` to the design/runtime flow.
- Unified `Brainstorm` and `Clarify` into `Brainstorm / Clarify if Needed`.

### Repository Maintenance
- Added `AGENTS.md` and `CLAUDE.md` for skill repository maintenance guidance.
- Added a draft proposal for using Superpowers as agent-loop stage plugins without changing agent-loop artifact paths, gates, or task/feature ownership.

## 1.0.0 — 2026-06-02

### Delivery Contracts
- Added durable Delivery Contracts (`contracts.md` plus optional `contracts/`) for API, Service, Event, Async Workflow, Data, UI Behavior, Library, and Runtime boundaries.
- Added Contract Optionality: human confirmation is required before creating/updating contract files; simple single-person tasks and pure internal logic skip contracts by default.

### Gate Hardening
- Narrowed workflow bypass to one-off edits that do not affect feature behavior, interfaces, security boundaries, project memory, or submit/close state.
- Made minimum re-adoption reconciliation non-bypassable.
- Added two-stage submit confirmation: request, then diff/review/drift summary, then final approval.
- Required tasks missing applicable verification to remain `in-progress` or `blocked`; they cannot advance to `review` or `done`.

### Remote Project Routing And Verification
- Changed Remote Project Routing so an empty local directory alone no longer proves a remote project; human statement or remote-entry hint is required.
- Defined when API/integration and E2E/browser verification are applicable, including recorded reason, substitute proof, and risk for substitute verification.

### Re-Adoption And Enterprise Memory
- Added minimum safe reconciliation for stale projects: commands, tests, baseline failures, active feature state, boundaries, and conflicts.
- Added optional bounded subagent scanning for large/stale re-adoption.
- Added Enterprise Project Memory Mode with `project.md` as entry index and optional details under `.agent-loop/project/`.

### Templates, Examples, And Validation
- Added `templates/contracts.md`, `templates/delivery-contract.md`, `references/delivery-contracts.md`, and the complex SaaS example.
- Added validation scenarios for new-project init, stale re-adoption, contract breaking changes, Feature Auto-Loop, duplicate scenario numbering, and contract file skipping rules.
- Replaced `inputs/` with canonical `requirements/` in design sources.
- Aligned lifecycle around `Execute → Verify → Review → Drift Check`.

---

## Maintenance Rule

1. Add entries under the target version, not as a loose dated log.
2. Group entries by behavior area, gate, artifact, template, validation, or documentation theme.
3. Summarize behavior changes first; mention edited files only when the file itself is the user-visible artifact.
4. Record new human gates, artifact path changes, templates, examples, and validation scenarios.
