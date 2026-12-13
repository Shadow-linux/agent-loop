# Agent Loop Usage

**版本：** 2.0.0（正式稳定版）

Agent Loop 2.0.0 默认由 Codex 按目标自主拆解、实现、验证、修复和交付，内置项目记忆与离线看板。正式安装使用 `stable-v2.0.0`，默认安装通道为 `main`。

这是一份给人类使用的触发指南。你不需要记住 Agent Loop 的阶段名；只要说明目标、边界和你希望 Agent 自主推进到哪里，Agent 负责判断项目状态、选择流程、维护产物并在真正的 Human Gate 停下。

## 自主交付

2.0.0 仅正式适配 Codex。项目引导、四个快捷入口、会话内交付和可选的 `run --codex` 委派按 Codex 验收。Python 3.10+ 可以独立检查记录、预览迁移和生成看板，导出的 HTML 可以离线打开。其他客户端的自动发现和执行行为尚未验收。

> 做一个订单筛选，清空关键词后恢复原有顺序。你负责实现和验证，把结果和使用方式给我。

> 按镜头清单剪出一份预览片，保留原片。核对取片时间、音画和完整解码，交付成片和看板。

Codex 先看当前请求、已有约束和必要的文件。小修改可以直接完成。需要跨步骤续接、分工或留下历史时，它会按能独立验收的结果拆任务，处理依赖，执行检查，修复失败，复验并交付。你不用先建 Feature、写任务清单或逐步确认技术选型。只要求分析、计划、查进度或预览整理时，保持只读。

项目已有专用技能时，Codex 会先看当前记忆目录下的 `skills/INDEX.md`，按场景核对匹配的生效条目、路径和校验记录。你可以直接描述目标。找到技能并不授予执行权限。没有索引的新目录可以直接工作。

**何时需要你。** 目标有实质歧义、必要资料缺失、决定冲突或授权不足时，Codex 会集中询问，独立工作继续。授权交付后，它会按需要完成安全的本地验收、修复和复验，包括必要的全量测试。只要求验收时不会自行修改实现。交付约定文件的创建、接受与破坏性变更，以及分支变更、提交、PR、合并、发布、暂停、关闭等各有独立的授权条件。

**谁在执行。** 当前 Codex 会话负责实际工作。脚本负责保留进度、检查记录和文件变化、给出下一项可做的事。它不能证明被填写的测试真的运行过，也不会在会话关闭后自行工作。恢复时先对照现场和未完成记录。

明确要求撤销某个本地目标时，Codex 会记录你的决定，保留历史并允许开始新目标。暂停仍可续接。任务中途改名或移除文件时，需要说明原路径去向并重新验证。项目记忆在两个分支中发生分歧时，先核对来源。规则恢复后，使用过停用决定的未交付任务也要再次检查。

例如，剪辑进行到一半，你说“把竖版改为方形，横版保留”。对同一目标，Codex 会用 `revise` 记录这次决定和新验收条件，保留原任务编号、依据、依赖和失败记录，重新检查受影响的成片与下游任务。新增独立成片可以直接补任务。Agent 不能为了通过测试自行放宽要求。 每次复验替换当前凭据时，旧文件摘要、复验和评审结论会保存在原工作记录的历史事件里。

若两条本地工作记录同时占用项目，`check` 会在 `conflictingWork` 列出编号、版本和目标，Agent 会先核对归属。只有你明确撤销指定目标，才按该编号和版本记录撤销。执行环境不符、记忆整理或合并未完成、旧操作尚未回报时，先恢复现场。

记忆审计显示“已恢复”时，只代表写入已经回滚，原冲突仍待核对。定向解决后标记“已解决”，完成全量审计后标记“已完成”。其他阻塞仍需处理。切换到严格模式后，按原流程完成复核并获准关闭同一功能，即可保留原检查点并继续新目标。如果只是暂停，即使已有交接记录，也要保留续接位置。

执行中发现一条任务需要遵守的新规则，Codex 可以用 `reconcile` 的 `add_uses` 把已核实的记忆追加到任务，保留原来的引用，并复验受影响的任务和后续结果。启动脚本丢失可执行权限也会触发复验。

### 先体验一次

在本分支根目录选一行执行，输出目录要在仓库外且尚不存在。第一行只需 Python 3.10+，第二行需要本地 FFmpeg、ffprobe 和 libx264。示例使用固定驱动和合成素材，不会访问真实项目或调用模型。

```sh
python3 -B examples/local_delivery.py --out "/tmp/loop-example"
python3 -B examples/local_delivery.py --media --out "/tmp/loop-media-example"
```

脚本最后会打印离线看板路径。打开任务可查看去重与中文导出两次失败和修复。媒体示例还会把首个镜头的取片时间从第 1–4 秒改为第 2–6 秒，重读清单后生成 `preview.mp4`。原清单 `list.csv` 和后续清单 `cut.csv` 同时保留。

### 项目记忆怎样更新

| 需要保留的内容 | 谁来核实 | 什么时候更新 |
|---|---|---|
| 当前目标、依赖、失败、验证与成品 | Codex 查看现场 | 跟踪任务有进展或交付时更新工作记录 |
| 可重复的项目事实和经验 | Codex 读取文件并运行检查 | 核实后写入，来源文件改变或缺失则转为待核实 |
| 已确认的规则、偏好、长期决策 | 原始决定或明确的用户说明 | 保留具体来源和适用范围，含义变化要有新的决定依据 |
| 值得验证的观察 | 暂不作为执行依据 | 补证后才可替代，普通猜测不保存 |

Codex 按范围和主题检索。同一主题有冲突时，暂停引用该主题，核对后追加版本。被替代和已停用的依据保留，过去的任务继续指向使用时的版本。在途任务更新引用后要重新验证。已确认的 ADR 仍是原始依据。敏感数据、原始对话和一次性授权不进入长期记忆。

直接说“查一下导出格式为什么这样定，当时哪些任务用过它”。在看板选择 **项目记忆 → 图谱 → 查看详情**，能看到范围、来源、关联任务与后续版本。脚本也支持 `python3 -B scripts/loop.py check --root "/项目目录" --memory "导出"`。在新结构中，每个目标对应 `work/` 里一条可续接记录，交付时提炼的记忆保存在同一条交付记录中，单独补充的版本进入 `knowledge/`。只保留对后续工作有用的内容。

### 让 Codex 在新会话里认识项目

Agent Loop 负责组织交付。你定目标、边界和关键决定，Codex 从项目记忆和实际代码恢复进度，按验收结果拆解任务，按授权实施、验证、修复、复核和交接。日常交流直接说目标就可以。只问进度时，它只检查，不启动执行。

第一次接入，或给旧项目更新引导时，在能使用本分支的 Codex 会话中试用这句话。 普通非 Git 目录请直接打开包含项目引导文件的根目录，核对当前会话实际加载的指令。

> 用 Agent Loop 检查这个项目的 Codex 启动引导。保留我的项目规则，先给我看需要补充或更新的区块。

确认后，Agent 将角色、能力和可选命令放在根目录 `AGENTS.md` 的 `bootstrap` 区块。旧版中若有强制流程，须同时核对其他区块，避免两套控制规则并存。任务进度仍在原来的项目记录里。安装四个快捷入口不会改写任何项目的启动文件。

新开会话后可以问“根据你已经收到的项目指令，你负责哪些事，哪些事需要我决定？只说明，不执行。” 这能区分启动时可见的指令和之后按需加载的技能。参考 [Codex 项目指令](https://learn.chatgpt.com/docs/agent-configuration/agents-md)和[技能加载方式](https://learn.chatgpt.com/docs/build-skills)。

`$loop-check` 可以只读检查引导。未安装快捷入口时，在本分支根目录运行下面的命令。

```sh
python3 -B scripts/loop.py check --root "/path/to/project"
```

`guidance.file` 指出检查的根文件。`profile` 根据入口来源识别精简版 `local` 或完整版 `managed`。`detected` 表示入口版本和内容匹配。`reviewSections` 另列缺失、多余、修订或来源不同的区块，也会标出授权规则和技能维护正文的改动。先核对项目定制，不自动覆盖。`shadowed` 提示检查根目录的 `AGENTS.override.md`，`oversize` 提示核对默认 32 KiB 预算和实际配置。深层目录可能有额外指令。此检查无法证明技能已加载。Codex 项目无须额外建立 `CLAUDE.md`。

### Codex 快捷入口和项目看板

只安装主技能时，可以使用 `$agent-loop` 或直接描述目标。四个快捷入口是可选的 [Codex Skills](https://learn.chatgpt.com/docs/build-skills)。在安装的 2.0 技能目录中运行下面的脚本，入口会写入 `~/.agents/skills`。

```sh
python3 -B scripts/install_codex_skills.py
```

安装器只维护四个入口，保留已有的 `agent-loop`、项目文件和手动修改的副本。入口引用当前源码的绝对路径，移动或升级后请从新位置重跑。用 `--dest "/指定目录"` 可选择其他技能目录。新开 Codex 会话，在 CLI 中输入 `$` 或 `/skills` 检查名称。在桌面端通过技能列表选择。若同名入口显示两次，先核对 `~/.agents/skills` 和旧的 `~/.codex/skills` 是否各有一份，备份本地修改后只保留需要的版本。

| 要做的事 | 可直接输入 | 行为边界 |
|---|---|---|
| 开始或续接 | `$loop-start 继续上次的邀请功能` | 先核对现场和已有授权。目标清楚后，Codex 负责拆解、实施、验证、修复和本地交付 |
| 检查 | `$loop-check T003 还缺哪些验收证据？` | 只读检查任务、阻塞和当前验收，不派发任务或运行测试 |
| 整理 | `$loop-tidy 先看旧模板和记忆有哪些冲突` | 列出受影响的文件、原因和建议。保留原文，后续修改沿用原有授权规则 |
| 看板 | `$loop-board 打开项目记忆` | 生成或刷新本地快照，可查看概览、需求、任务、记忆和整理预览 |

普通任务隶属一次交付，正式流程的任务仍隶属原 Feature。无需单独的 task 命令。要查某项任务，用 `$loop-check` 带上功能名和任务号，或在任务页搜索。脚本可用 `check --task T001` 查询所有同名记录，加 `--work` 和交付编号，或 `--feature` 和功能目录名可限定范围。历史归档和验收通过分别展示。旧勾选、缺少证据和当前证明失效会提示核对。

想直接体验项目看板，可以从本分支根目录运行第一行，使用一个尚不存在的文件名。第二行读取指定项目中的记录，也支持没有 Git 的普通文件夹。

```sh
python3 -B examples/autonomous_delivery.py --board project-dashboard.html
python3 -B scripts/loop.py board --root "/项目根目录" --view memory
```

返回的 `board` 是本地绝对路径，`url` 是带视图定位的文件链接。支持 `overview`、`needs`、`tasks`、`memory`、`tidy`。页面离线运行，不需要启动服务器。用 `⌘K` 或 `Ctrl+K` 查看命令示例。网页只用于查看、搜索和追溯。

#### 从需求找到任务与决策

1. 打开「需求」或「任务」。首次进入默认显示看板，点右上角的「列表」切换。两种视图共用搜索和筛选。窄屏可左右滑动，也可点状态名跳到对应列。
2. 点卡片标题看详情，点蓝色功能名查看范围、用户故事、验收标准、执行任务和设计决策。在任务页搜索 `T001` 会列出各功能里的同号任务，可再按功能筛选。展开「历史记录」可查已归档资料。
3. 在充值实验中，打开「充值入账」的 `T002`，点前置任务 `T001`，可核对它的验证方法、证据和执行回报。点 `ADR-0001` 在记忆图谱中查看关联，点「返回任务」回到原来的筛选结果与详情。详情左上角的返回按钮可逐级回退。
4. 交付后的任务会标明“交付时已验证”。已撤销目标保留“撤销前的验证记录”，不计入本轮通过数，也不要求重验。进行中的任务如果提示复验，先核对证据和工作区。
5. 用右上角的外观按钮选择「跟随系统」「浅色」或「深色」。浏览器允许时，本地只保存外观和两页各自的视图偏好。禁用存储时仍可在当前页面切换。

看板只读，卡片按记录分列，不能拖动改状态。「可自主执行」表示任务的拆解方式，实际执行仍需核对授权。任务全部完成也不会自动把需求标记为已交付。

#### 刷新与兼容性

- **界面由固定模板生成。** 同一套模板控制界面、颜色和动画，尊重系统的减少动态效果偏好。旧快照保持生成时的样子，可用本分支的 `$loop-board` 重新导出后刷新页面。
- **功能详情来自现有记录。** 看板读取 `spec.md`、`tasks.md` 以及编号匹配的任务详情摘要。未标号的验收标准保留文字，无法唯一定位的前置任务不生成跳转。功能内设计决策和项目级 ADR 分开显示。
- **项目记录仍在原处。** 看板从一个有效的 `.agent-loop/` 或旧版 `agent-loop/` 目录读取需求集、当前和历史功能、月度归档、轻量变更、项目记忆与决策。没有对应记录的会话和临时改动不会自动补成历史。遇到双目录或来源不明时先核对，不搬迁或改写旧项目。
- **图谱只连接有依据的记录。** 从记忆可查看原始文件、引用任务和被替代的规则。`Applicable Decisions` 只表示功能引用。任务明确引用，或同一功能的 `Design Slices` 与 `Implements Decisions` 唯一匹配，才显示关联任务。缺失的理由与日期保留为空，待核实观察不作为执行依据。
- **首次运行 `$loop-board` 后**，网页保存在当前工作树 Git 私有目录的 `agent-loop/dashboard.html`，普通文件夹则保存在项目记忆目录下的 `.local/dashboard.html`。交付命令在派发、续接和停止时尝试刷新已有页面。其他会话修改、手工编辑后可再次执行 `$loop-board`。浏览器需重新载入。看板不会在后台唤醒 Agent。刷新失败时单独检查网页，切勿重派任务。
- **按项目内部资料处理快照。** 页面可含需求摘要、任务证据与决策内容，不要写入密钥或转发未经核对的快照。删除这个生成的 HTML 文件可停止后续自动刷新，不影响项目记录和交付检查点。

### 已有项目怎么接入

先用 `$loop-check` 读取现有记录。旧目录、Feature、任务详情和 ADR 在看板里仍可追溯。已经由原流程管理的工作保留原流程，普通的新目标不必为了留历史而新建正式 Feature。

#### 先预览，再选择需要的迁移

直接说“检查旧项目能迁移哪些资料，给我看范围和引导差异，先不要写入”。Codex 可以从本分支根目录执行以下只读命令。

```sh
python3 -B scripts/loop.py migrate --root "/项目目录"
python3 -B scripts/loop.py migrate --root "/项目目录" --part guidance
```

- 第一行列出可识别的旧文档、需求、Feature、任务和记忆。确认后，在原记忆目录的 `history/` 下新增带摘要的结构化索引。保留旧 Markdown、任务详情路径、原有 ADR 和证据。相同输入不会产生副本，源资料变化会提示重新核对。
- 第二行单独展示根引导差异。没有根文件时可新建。只自动替换已知未自定义的 1.5.9 原版或此前预览版托管区段，保留区段外的文字。覆盖文件、区段内的定制内容和未知版本需单独比对。已有正式管理要求时继续沿用，不能直接移除。
- 检查每项预览的 `path`、`digest` 和实际影响。你确认具体方案后，Codex 在对应命令上加 `--apply` 及同一份摘要，一次只操作当前项目。摘要用于校验输入，不代表你已经授权。遇到活动交付、归属冲突或文件变化，先核对原工作。
- 用 `check --history` 读取已导入的历史记录，`check --memory` 搜索词可查 `legacyKnowledge`。旧记忆保留当时状态，作为待核实资料，只有重新查证后才可写入新记忆。过期快照不会覆盖现在的工作。看板从原文读取，不重复显示历史快照。 多次迁移后仍可按旧决定原文检索历史快照，`snapshot` 标明出处。损坏的索引会提示核对，其余有效索引仍可查。
- 替换旧引导时保留本地备份。可用 `migrate --part restore` 预览恢复，当前文件若又被改过则保留它。新建的根文件没有旧版本。更新后重新打开 Codex 会话，核对实际入口。完整边界见[项目引导](references/project-guidance.md)。

#### 继续已批准的正式 Feature

下面的兼容流程只用于需要正式管理的工作。可用 `python3 -B examples/autonomous_delivery.py --html delivery-demo.html` 体验旧项目的修复和交接，或[查看已有样例](docs/reports/autonomous-delivery-demo.html)。

先让 Agent 用 `python3 /技能绝对路径/scripts/deliver.py status --root /项目根目录` 只读查看。指定 `--html` 会额外将网页写入该工作树的 Git 私有目录，返回 `console` 路径。打开该文件即可查看快照。运行中重新打开或刷新文件查看最近一次导出。证据中请勿放密钥和隐私数据。

- 保留 `.agent-loop/` 或既有 `agent-loop/` 目录、需求原文、决策、任务编号和历史证据。`deliver.py` 的调度和 `--html` 快照只针对当前活动功能。`loop.py board` 另提供全项目视图。若两套目录共存，先消除来源歧义。
- 找得到活动功能、旧文档却缺少完整授权或验收编号时，`status` 可展示原目标、任务和待映射的验收原文。预览编号只标记显示顺序。原来勾选的任务需要复验。代码中已有的行为可以直接验证，无需人为制造改动。
- 若已有稳定编号，直接读取。若只有自由文本，先让 Agent 列出原文与编号的建议对应关系。只在原有授权允许时补齐当前活动包中的标注，例如 `spec.md` 的 `- [AC1] [US1] 验收原文` 与 `tasks.md` 的 `Acceptance: AC1`。产品含义变化回到 Gate 1，实施边界变化回到 Gate 2。无需重写旧项目或迁到其他平台。
- 默认为当前对话里的 Agent 用 `step` 连续推进。中断时先检查未回报动作。遇到保存的候选结果，先按原票据核实并回报。若要释放中断的票据，先核实执行者已经退出、没有候选结果且没有产生实际改动。未解决的失败和已用额度保留。
- 无关任务的暂缓各自保留。例如第一项缺夹具、第二项缺字体，补齐字体后，主管可用 `resume --resolve-deferred T002` 附上原授权与核对依据，仅恢复第二项。用户无需手动操作。 若任务已拆分换号，先核对原任务、替代关系和暂缓原因，再用原编号单独解除。若在严格模式中获准移除任务，保留该编号与移除依据，清理验收映射和依赖，核对剩余任务后再关闭。
- 整体验证或最终复核失败后，若已有其他人修复，主管会核对改动与原失败证据。确认补丁确实解决了问题后，按一次修复计入额度，并重跑原失败项。 上游修复同时解决下游问题时也按此处理，避免为产生新的文件差异而重复修改。
- 原验收条件或授权已变更，且旧回报已无法采用时，主管先确认执行已结束、检查现场与候选回报，再按原功能和票据用 `resume --retire-ticket` 归档旧记录。需要重新核对权限才能接续。已切换到逐阶段确认，或只接受实施包且尚未授权启动时，也能记录旧操作未采纳。若仅修好了测试环境，主管用 `restored` 记录恢复证据，仍需重跑原失败检查。详见[受管交付与恢复](references/autonomous-delivery.md)。
- 如果要让本机 Codex CLI 接连执行多步，需明确允许它读取这个项目并使用已配置的模型服务。`run --codex` 每次委派启动一个独立进程，可能产生费用。先约定任务、验证范围、最大步数、修复次数和单步超时。进程退出后不会定时唤醒。 委派的实施与修复仅能执行获准的定向检查。有次数限制、只读或不同步骤权限不一致时用 `step`，交给当前会话掌握边界。
- 需要执行正式任务验证、裁定任务是否完成、核对整体验证、处理复核意见或更新记忆时，执行器会把已有的工作交还当前 Codex 主管。主管查证后自动继续，无需为内部交接增加人工确认。独立复核发现误报可以凭反证驳回。普通范围内的修复要复验原问题并检查覆盖，覆盖失效才重新派发独立复核。 失败回报中的 `failure_review` 表示先由主管诊断、核对验证要求，再领取修复任务。不会提前消耗修复次数。
- 任务受阻时，先保留实际改动和原状态。技术问题先查原因，确实缺权限或决定时才询问。已有未回报动作时，切换功能也会看到提醒。提高验证要求后，主管可以在原授权内重新核对验证包，保留旧失败记录和已经使用的额度。 交接时要保留复核裁定原文、核对原验证依据，并在 `project.md` 的 `Current Work` 更新明确的下一步。
- 只含轻量变更的旧项目会列出待整理记录并保留人工核对项。远程入口会提示先核实实际工作区。来源冲突的需求、低置信度的记忆都需要核对。已经取消的阶段不计作实施成果。

命令、支持的文档格式、故障处理和授权边界见[执行协议](references/autonomous-delivery.md)。现有工作流仍可处理暂时无法识别的项目。旧项目的磁盘数据和网页不能替人授权。

## 安装和升级

以下安装说明对应已发布版本。后面的产品、Feature、Bug、归档和生命周期示例适用于已有受管项目、项目要求或明确选择的正式流程。日常用法见[自主交付](#自主交付)。

### 外部环境：GitHub

升级前先检查 `~/.codex/skills/agent-loop` 和 `~/.agents/skills/agent-loop` 及其链接。保留本地修改，将旧副本备份到技能扫描目录之外。实测这两个位置同时保留 1.5.9 和 2.0 时，Codex 会列出两个主技能和旧模板占位符。升级后在新会话中输入 `$`，确认每个已安装入口只出现一次。

先安装 Codex 主技能。需要四个快捷入口时，再执行第二条命令。自定义安装路径时，使用实际安装的 2.0 目录。Windows 上的 Python 命令也可用 `python -B`。

```bash
npx -y skills add Shadow-linux/agent-loop --global --skill agent-loop --agent codex --yes
python3 -B "$HOME/.agents/skills/agent-loop/scripts/install_codex_skills.py"
```

<details>
<summary>旧版多客户端分发示例，仅供兼容参考</summary>

以下命令还会向 Kimi Code CLI、Claude Code 和 OpenCode 分发文件。2.0 未验收这些客户端的技能发现、项目引导或自主执行。只使用 Codex 时请用上方命令。

```bash
npx -y skills add Shadow-linux/agent-loop \
  --global \
  --skill agent-loop \
  --agent codex \
  --agent kimi-code-cli \
  --agent claude-code \
  --agent opencode \
  --yes
```

</details>

以后升级和检查安装状态：

```bash
npx skills update agent-loop -g
npx skills list -g
```

不指定分支时，安装与升级读取 `main`；Agent Loop 的正式发布流程会让 `main` 与最新稳定版本保持同一提交。`alpha/*` 只用于明确指定版本的预发布验证，不会成为默认安装来源。

### 兼容安装：Git clone

无法使用 `npx`，或者需要从 Git 镜像安装时，从下面两个来源中选择一个：

```bash
# Public GitHub
git clone --branch stable-v2.0.0 --depth 1 \
  https://github.com/Shadow-linux/agent-loop.git \
  ~/.local/share/agent-loop-source

# Private Git mirror
git clone --branch stable-v2.0.0 --depth 1 \
  <git-mirror-url> \
  ~/.local/share/agent-loop-source
```

镜像同步会移除目标目录中的额外文件，先确认路径并备份个人改动。macOS 和 Linux 使用以下命令。

```bash
mkdir -p ~/.agents/skills/agent-loop
rsync -ac --delete \
  --exclude='.git' \
  --exclude='.DS_Store' \
  --exclude='__pycache__/' \
  ~/.local/share/agent-loop-source/ \
  ~/.agents/skills/agent-loop/
```

Windows PowerShell：

```powershell
$Source = "$HOME\.local\share\agent-loop-source"
$Target = "$HOME\.agents\skills\agent-loop"
New-Item -ItemType Directory -Force $Target | Out-Null
robocopy $Source $Target /MIR /XD .git __pycache__ /XF .DS_Store
if ($LASTEXITCODE -ge 8) { exit $LASTEXITCODE }
```

升级时执行 `git fetch --tags`，明确切换到新的 `stable-v<version>`，再重复同步。默认安装目标是 `~/.agents/skills/agent-loop`。已启用快捷入口的用户还需从更新后的技能目录重跑安装脚本。

### 升级后刷新项目 guidance

全局 Skill 更新不会自动修改已有项目的 `AGENTS.md`。进入仍在维护的 Agent Loop 项目后，对 Agent 说：

```text
Agent Loop 版本已更新，请更新项目的 AGENTS.md。
```

Agent 应先检查差异，只更新过期的 Agent Loop managed blocks，并保留人类编写的内容；实际写入仍需 Human Review。

## 最重要的用法：让 Agent 真正拥有项目

### 接管并持续维护

把下面这段直接发给 Agent：

```text
用 Agent Loop 帮我接管这个项目。
先看看现在做到哪了，之后在已经确认的范围内继续推进；需要我决定时再问我。
```

这会授权 Agent 做安全的只读检查和当前任务范围内的正常实现工作，但不会授权生产、付费、外部副作用、Git 提交或发布等独立门禁。

### 从一个已接受需求自主开发

```text
产品方案已经确认了，先准备这个功能。
范围让我确认一次；实现方案、任务和测试都准备齐以后，再一起给我确认。
```

### 只让当前任务自动跑完

```text
这个任务已经说清楚了，你把它做完并验证。
先不要开始别的任务，有变化再问我。
```

Auto-Loop 不是无限授权。Agent 仍然必须停在需求变化、关键设计、安全/数据/公共接口变化、不可用环境、重复失败、无关 dirty work、生产或外部动作、Git、提交、发布、pause 和 close 等边界。

## Agent 会怎样选择执行通道

以下为正式流程内部路由。普通本地交付遵循[简短运行规则](references/runtime.md)。

| 人类意图 | 默认路径 | 不会发生什么 |
|---|---|---|
| 问问题、解释规则、查看状态 | Chat | 不默认创建 Requirement 或 Feature |
| 测试、部署准备、运行、诊断、切换环境 | Operational Support | 不默认写代码或碰生产 |
| 需求目标、范围、概念或产品行为仍在形成 | Requirements Discussion | 不提前创建 Feature |
| 真正琐碎、确定、边界极小、可回滚且能一次精确检查的普通非 Bug 变更 | Direct Edit Fast Path | 不创建卡片、Plan、新测试或逐次记忆 |
| 已明确、低风险、可回滚，需要持久 scope/rollback/memory review 但仍可在当前会话完成的普通非 Bug 变更 | Lightweight Change Lane | 不为了形式创建完整 Feature，但保留可供意外中断恢复的执行卡；计划跨会话或 handoff 仍进入 Feature |
| 行为/API/状态/数据/权限/安全/架构/迁移或影响不明 | Feature | 不走轻量旁路 |
| 人类明确称为 Bug | Bug Management → Feature repair | 不把 Bug 降级成轻量 Change |
| 代码已合并，已观察到 `.agent-loop/` 记忆冲突 | Post-Merge Memory Reconciliation | 无冲突不扫描、不写报告；有冲突只处理受影响事实 |

如果 Agent 无法确定 Direct Edit、Lightweight 与 Feature 的边界，它应零写入地给出少量真实选项、一个推荐及证据，然后问你。

## 项目接管、恢复与理解

### 初始化或接管

```text
这是个新项目，用 Agent Loop 帮我建起来，再告诉我建议先做什么。
```

```text
帮我接管这个已有项目，先看看现在的真实状态，再告诉我从哪里继续。
```

Agent 会区分新项目、已有项目、远程项目、恢复、re-adopt 和 stale-memory，并只接受一个逻辑 memory root。唯一的项目内目录别名可以保留 `.agent-loop/` 或 legacy 逻辑路径；断裂、循环、项目外、文件别名或双根冲突仍会停止。

### 恢复中断的工作

```text
继续上次的工作。先看看现在是什么状态，再从合适的位置接着做。
```

### 远程项目

```text
代码在远程机器或容器里，先找到真实的项目和运行环境，再帮我接管。
```

### 让新人看懂

```text
帮新人整理一份项目说明，让他能看懂业务、主要流程、代码放在哪，以及怎么跑起来。
```

Onboarding 是项目理解资料，不替代 Requirement、Feature、任务状态或项目记忆。

Agent 会检查核心流程完整性，并按需要使用架构/边界图、ASCII 状态图、Timeline / 时序图（Timeline / Sequence）帮助新人理解证据链。遇到 Visual Trigger 时仍按 active project-local visual skill → installed Archify → materially useful recommendation → Mermaid/ASCII fallback 选择；已有或 fallback 内嵌图可以保留 Mermaid flowchart / sequenceDiagram 或 ASCII 文本源，长期 Archify 图则保留经验证的 `source-render-v1` 对。

## 版本更新和使用帮助

### 我想知道版本更新或用法

这些说法都会路由到人类文档，而不是凭 Agent 记忆回答：

```text
2.0.0 更新了什么？
当前 2.0.0 使用的是什么流程？
和 1.2.2 比有什么变化？
现在 agent-loop 怎么用？
```

版本变化以 `CHANGELOG.md` 为准，触发方式以 `Usage.md` 为准，总览、安装和 quick start 以 `README.md` 为准。

## 需求沟通到产品文档

### 开始需求设计前

```text
我有个需求还没想完整，先别写代码。
帮我把用户、主要流程和边界聊清楚；如果完整设计会比较耗 token，先提醒我。
```

Agent 应先检查现有产品、代码、领域材料和历史决策，激活相关产品案例、模式和理论，形成候选 Product Frame，而不是让人类从空白开始设计。

Requirement Product Definition 起草后，Requirement `product.md` 会承接术语、主流程、异常路径、事实源、历史冲突、验收场景和 Decision Candidates。新 PRD 只在 `.agent-loop/requirements/<date>-<topic>/product.md`；已有 legacy Feature `product.md` 继续可读。

### 完整产品共识循环

```text
按完整产品设计来。
你先给出框架和推荐方案，再按模块和我逐步确认，直到流程、状态、数据和异常都说清楚。
```

Standard depth 可以触发：

- Concept Foundation：概念 ID、规范名称、身份、所有权、生命周期和边界
- Roles and Permissions：角色、可见性、授权与责任
- Commands and Events：人类/系统动作、反馈与事件
- Business Flow：主流程、分支、前置和终止条件
- State Model：状态、转移、终态、失败与恢复
- Product Data and Facts：产品对象、关系、事实来源和不变量
- Exceptions and Recovery：异常、重试、补偿、人工处理
- Cross-block Impact：一个决定影响的其他模块

不适用的视图写具体原因，不制造空表。Agent 每次先给推荐，不把设计工作推回给人类。

### 视觉辅助

```text
这里光看文字不太好懂，画张图给我确认。
图里确认下来的结论也记进产品文档。
```

Agent 优先使用 active project-local visual skill，然后使用已安装 Archify。不要因为 Archify 尚未安装就先把 Mermaid 当成默认画图方案：如果 Archify 能实质改善本次审核，Agent 先推荐 [Archify](https://github.com/tt-a1i/archify)，单独展示来源、revision、命令、目标、影响、doctor 和 fallback，并请求明确授权。只有 Archify 不值得安装、人类拒绝、环境不支持或安装/使用失败时，才降级到 Mermaid/ASCII。

每次生成前先给出一个有边界的 Visual Scope Grant，说明要回答的问题、权威 source IDs、图类型、工作输出、review 目的和同一问题的迭代边界。

视觉规则是 `render to converge, text to record`。工作图帮助达成共识；`product.md` 才是产品语义权威。要长期保存的图必须是带 source/render digest 和验证证据的 `source-render-v1` 对。

在 Feature Spec 中，图只能解释已接受的 Product Slice、Feature 责任和 Feature-local 实现/验收路径。已接受的局部澄清回写 `spec.md`；如果图暴露新产品含义，停止 Feature Spec 并返回 Requirements Discussion，不在该阶段直接修改 Requirement `product.md`。

### 大需求分阶段

```text
这个需求比较大，帮我拆成几个可以逐步交付的阶段，但要保留完整产品方案。
```

一个 Feature 默认只实现一个已确认 phase 或更小切片。合并多个 phase 需要回到 Requirement lifecycle 重新确认。

### 确认产品方案并记录

```text
这版产品方案符合我的想法。帮我收好最终结论和还没解决的问题，先不要开发。
```

```text
确认，就按这版产品方案记录。
```

Product Review、Requirement Record / Archive、ADR acceptance、Feature start 和 implementation 是独立门禁，不能互相代替。人类原始文字、图片、PRD 和原型保持 byte-stable；Agent 在新的 `product.md` 中解释和固化，不自动改写原件。

Product Human Review 确认“这份产品定义准确”，但不会自动接受 Requirement lifecycle、创建 Feature、执行代码或授权 Git。

## 产品方案确认后还要不要做 ADR

```text
产品方案已经确认，看看开发前还缺不缺整体技术设计。
```

你也可以直接问：

```text
这个需求会拆成多个功能，开发前先看看整体设计够不够。
有重要的技术取舍再单独找我确认。
```

简单工作可记录 `design-not-needed`。需要共享技术落地时：

```text
需要整体技术设计。根据已经确认的产品方案给我一个推荐方案，先让我看看。
```

Decision & Design / ADR 消费产品语义，不重新定义产品。新的 decision draft 默认是 `proposed`。发现产品歧义时回到 Requirements Discussion；发现既有 accepted 技术决策不兼容时保留原记录并通过 Human Review supersede。

ADR 先用 `Effective Requirement Snapshot` 锁定已确认的 Product Definition，再用 Requirement Model Scope Inventory 和 Requirement Model Technical Landing Trace 把产品流程、状态、数据、权限与异常逐项落到技术设计，避免只凭摘要重新解释需求。

## 做一个边界明确的小修改

```text
把这个明确的文案错字改掉。
把按钮间距从 12px 调到 16px；我可能会再试几个值，等我确认最终值后再检查一次。
```

Agent 先做 **Direct Edit Assessment**。只有目标已经确定，而且改动真正琐碎、确定、边界极小、可回滚、没有未知消费者，并能通过一次最终 diff + 最小匹配检查证明时，才直接修改。Direct Edit 不创建执行卡、Plan、No-Plan Decision、新测试、notes 或逐次项目记忆；失败、歧义或范围扩大时立即停止或升级。

同一 accepted Feature 边界里的同一属性调参，可以先连续尝试几个可逆值。中间值不逐次测试、不逐次写卡片；你选定最终值后，Agent 才对最终 diff 做一次最小匹配检查。换了属性、目标或边界，就重新判断。

下面这些即使只有一行，也不是 Direct Edit：公共 API/Schema/CLI 契约、数据或状态、角色权限、安全、迁移、外部 endpoint/环境、未知消费者，以及价格、配额、超时、重试、容量等 **business/runtime multiplier**。人类明确说是 Bug 时先走 Bug Management；需要跨会话恢复、新测试、handoff、长期观察或持久证据时，至少升级到 Lightweight Change。

例如：已确认的内部文档 typo、不会影响消费者的展示文案、结构不变的单个 metadata 显示字段，可能符合 Direct Edit；“把生产脚本的旧域名换掉”必须先判断它是内部确定性引用，还是外部 endpoint/环境迁移，不能仅凭“字符串替换”走旁路。

当工作仍然低风险、边界明确且可回滚，但需要持久记录时，才使用 Lightweight Change Lane。执行卡位于：

```text
.agent-loop/changes/YYYY-MM/YYYY-MM-DD-<topic>.md
```

Lightweight 卡必须在第一次目标写入前记录背景、完成标准、范围、旁路理由、风险、Plan、进度、验证、回滚、Human Gates、结果和 Memory Review。明确符合轻量边界后，Agent 先应用披露的有限变更，再做新鲜、failure-matched 的 targeted verification，重跑受影响的既有检查，并复核 diff、范围、风险、回滚和记忆影响；不会为了制造 RED 而新建测试。

初始 Feature 实现和显式 Bug 修复仍使用 TDD。Direct Edit 不调用 Plan/TDD helper，也不会借此取消所属 Feature/Bug 已有的测试义务。Feature Review 中已经属于 accepted boundary 的实现修正，以及明确 eligible 的 Lightweight Change，默认 repair first、fresh verify，再给出具体回归覆盖建议。Required Verification 和 Existing Test Obligation 始终是完成硬要求；只有 Additional Regression Test 是建议。

例如，Agent 可以在同一轮结果中报告，不需要为建议另开 Gate：

```text
已完成边界内修复：旧域名已替换，限定 dry-run、配置解析和受影响的部署脚本检查均以新鲜结果通过。
建议补两项回归保护：
1. 在配置解析单元测试中覆盖旧域名输入，防止兼容映射回退；优先级高。
2. 在部署脚本集成测试中断言生成产物不含旧域名，防止模板回归；优先级中。
这些 Additional Regression Tests 不替代上述 Required Verification，也不会自行创建新 Gate。
```

以下任一情况升级 Feature：公共接口、数据、状态、权限、安全、架构、依赖、迁移、未知消费者、复杂业务/runtime 参数、handoff/subagent、长期观察、复杂证据或范围扩大。跨会话恢复首先使 Direct Edit 失效；是否用 Lightweight 或 Feature 再按影响判断。

三张 `completed + Memory Review: pending` 卡，或最早 pending 超过七个完整日历日，会触发 Agent 主动整理稳定项目事实。高置信度事实可在精确披露 owner、证据和 rollback 后写入现有可靠记忆；语义不确定时保留给人类确认。

## 开始实现一个功能

```text
这份需求已经确认，先把其中的【具体范围】做出来。
```

典型产物：

```text
.agent-loop/features/YYYY-MM-DD-<feature>/
  spec.md
  tasks.md
  tests.md
  plan.md
  notes.md
  contracts.md        optional
```

Feature `spec.md` 只选择产品切片，不重新定义产品。复杂任务可按触发条件使用 `tasks/`、`tests/`、`plans/`、`handoffs/` 和 `contracts/` 子目录；不要默认展开。

Feature 已经有明确的 Feature Authority、已接受 Feature 边界、适用 Product Slice / ADR、范围、排除项和验收时，Agent 不会为了形式调用 brainstorming，而是直接整理 Feature Spec。只有仍存在一个具体的 Feature-local 范围、验收或实施边界问题时才使用它；它只能辅助收敛局部定义，不能改写来源权威、产品、Bug Expected Behavior 或已接受 ADR。

Feature 工作从 `spec.md` 里的开放 **Feature Authority** 和本地 **Feature Context Snapshot** 开始。Scanner 先识别 Requirement Product Definition、Bug、Human、existing Feature 或自定义来源，再收集适用路径、ID、locator、摘要与新鲜度事实。Snapshot 的 `Authority Facts` 必须按 resolver 输出的确定性分号顺序记录（包含 Authority Summary）；摘要或事实变化会得到 `CHANGED`，而指向同一 Requirement README 的等价安全路径不会被误判为双权威。`CURRENT` 可依赖适用事实，`CHANGED` 交给 Agent 判断影响，专用 Checker 错域时返回 `NOT_APPLICABLE`，只有来源缺失、双指针、路径/符号链接越界等物理权威矛盾才返回 `BLOCKED`。退出码 0 不授权实施；Agent 负责修复或返回已有 Human Gate。Snapshot 只是派生执行上下文，不是第二份产品真相；只有复杂且长期运行的 Feature 才会在现有 Complex Artifact Human Gate 后增加可选 `context.md`。

同样的边界也用于 Onboarding、Lightweight Change 和 ADR 专用检查。Onboarding 没有可识别的当前结构时是 `NOT_APPLICABLE`；可安全枚举但缺少 Slice、图、章节、证据、source/render 或 digest 时是 `CHANGED`；只有不可读、路径越界或 source/render 权威冲突才是 `BLOCKED`。`covered`、`PASS` 和固定英文标题只是记录事实。轻量 Change 扫描会保留所有正常卡片的 pending/human-review 与触发器，只把有 filename/date/field/section/state/placeholder 问题的卡片逐条列出。普通非需求 ADR 不跑需求模型落地检查；一旦声明 Snapshot/Trace，缺陷就不能再退回“不适用”。

你不需要记住 Feature 的内部阶段。正常只会在两个时点找你：

1. **确认做什么**（Feature Definition Review）：你确认目标、范围、验收和明确排除项。
2. **确认怎么做**（Implementation Readiness Review）：Agent 给出执行边界、验证、风险/回滚和完整实施包，你决定只保存文档还是立即开工。

第一次确认后，Agent 会自行完成任务拆分、测试设计、E2E 判断、代码理解和实施计划，不会每写一份文档就停下来问一次，也不会提前改目标代码。

#### 第一次：范围没问题

```text
范围没问题。把实现方案、任务和测试都准备齐，再一起给我看。
```

#### 第二次：方案没问题，直接开始

```text
方案没问题，开始做吧。
```

如果这次只想把方案留好，可以说：

```text
方案没问题，先把文档保存好，暂时不要写代码。
```

以后要继续，不必重新解释全部背景：

```text
继续做这个功能。开始前先确认需求和方案没有变化。
```

Agent 会核对保存的范围、产品来源、技术决策和完整实施包。内容没变就直接继续；范围、任务或稳定方案发生变化时，才会再次请你确认。

任务拆分、测试设计、E2E、技术设计和 Plan 仍然会完成，只是不再逐项打断你。Subagent 派发由 Agent 自主管理，不新增确认；被委派的写入或操作只能继承已有授权。Delivery Contract、Git、外部系统、生产、提交、关闭和发布仍保留各自的 Human Gate。同一时间最多一个 Active Feature；切换时会先保存恢复点。

### 判断是否需要交付约定

```text
这个改动会影响其他模块或调用方吗？有必要再补交付约定，不要为了形式加文档。
```

Delivery Contract 不是默认 artifact。创建、接受和 breaking change 各自需要 Human Gate。

## Bug 管理与修复

```text
这是一个 Bug：【描述现象】。
先帮我查清楚正确行为和问题可能在哪，暂时不要改代码。
```

```text
确认，按你推荐的方式修复这个 Bug。
```

Bug Record 管身份、来源、事实、证据、生命周期、Resolution Path、reopen 和 close；Requirement 管产品目标与预期行为；所有代码修复由 Feature 工作流承担。

Bug 与 Requirement 是可选多对多关系。产品含义不清时回到 Requirements Discussion。默认 Feature ownership metadata scan 为 90 个日历日，但不是硬边界；路径、符号、验收、回归或归档 locator 有证据时继续向更早历史查找。Bug Close、Feature Close、commit 和 release 是独立门禁。

## 运行、测试和排障

```text
先帮我弄清楚这个项目怎么启动和测试，不要改代码。
```

```text
帮我看看这个线上故障该怎么排查。要碰生产或外部系统时先问我。
```

```text
这个操作已经重复做过几次了，看看能不能整理成项目里的固定能力。
```

Operational Support 默认先只读检查代码、配置、脚本、部署流程和环境事实。需要代码变更时先做 Direct Edit Assessment，再按证据路由 Lightweight、Feature 或 Bug；不会用“运维”名义绕过写入门禁。

### 自主验收和限次验收

授权交付后，Codex 先检查测试命令会做什么，再完成定向测试和必要的本机全量测试。修复后重新验证最新输入。旧提交的通过结果不能证明新改动也通过。若只要一次验收，可直接这样说。

```text
只在本机跑一次这套测试，报告失败原因，不修复、不重跑。
```

如果验证需要新费用、生产写入、外部调用、安装、迁移或其他超出范围的操作，Codex 会说明具体命令、输入、目标、成本和影响，询问缺少的决定。拒绝可选测试会缩小结论范围，缺少发布必需的证据则不能发布。

可以一次明确批准已逐项列出的发布方案，包括版本、目标分支、远端、创建与推送标签、默认分支、自动 CI 及前置条件。每个动作独立核对。只授权验收不会触发发布。

### 临时修正 Agent Loop Checker

如果校验器本身可能有问题，可以说：

```text
这个 Agent Loop Checker 可能有问题。
先保留原始失败并判断是文档、环境还是 Checker；
如果确实是 Checker 缺陷，给我一个隔离临时修复方案，
我确认后只用于当前 Gate。
```

Agent 会先原样重跑并保留命令、结果、目标与当前输入，再做三级 Agent Checker Rescue：

- Level 1：独立证据完整、安全边界完好、语义不变且仍在已有授权内，Agent 记录判断后继续，不额外打断人类；
- Level 2：只有少量残余风险时，在本来就需要的人类 Gate 内请求一次 `accepted-for-this-gate`；
- Level 3：路径越界、计划哈希、事务/回滚、真实验证失败、语义冲突或缺少已有授权时停止，不能解救。

Rescue 不会把 canonical Checker 改成 PASS，不会生成执行授权，也不会替代 Product、ADR、Feature Gate 1/2、Task Done、Verification、Submit、Close、Git、Release 或 External Action Gate。Checker 不适用于当前 Authority 时会返回 `NOT_APPLICABLE`，未知但可检查的 Authority 会返回 `CHANGED`，由 Agent 判断影响和下一条路。

只有可靠判断确实需要修正可执行 Checker 时，才进入 Checker Self-Repair。此时 Agent 会展示原 Checker 路径和 digest、最小复现、规则依据、补丁范围、RED/GREEN、反例检查、临时目录、回滚和失效条件。人类确认前不会写补丁；默认只修改隔离副本，不会静默改全局 Agent Loop。

临时结果只能作为当前指定 Gate 的人类批准替代证据。原始 canonical 结果仍记录为失败，换了文件、Checker、命令或 Gate 就失效；正式修复仍需回到 Agent Loop 源码、补回归测试并通过正式验证。

Agent 还可以先生成一个已脱敏的上游 GitHub Issue 草稿。真正创建 Issue 是独立的外部变更：它会先展示准确仓库、标题、完整正文、删去的敏感信息、标签/提交方式和影响范围，等人类单独确认。没有可用登录能力时只返回草稿与阻塞，不会自行安装工具、索取或泄露凭据。Issue 授权不包含临时修正、全局 Skill 修改、Git、安装、同步或发布。

### Feature Gate 完全由 Agent 与人类证据驱动

新 Feature 的 Gate 保留完整 Package Files、accepted Story 快照、初始 Task 分解、Active Plan、No-Plan、风险、验证和回滚证据。Agent 直接判断清单是否完整、Gate/action/time 是否一致，以及变化是否仍在已接受边界内。Feature Gate 不再要求本地摘要或 Feature review Checker。

后续文件变化由 Agent 对照 Goal/Scope/Acceptance 和已接受执行边界分类为 `within-approved-boundary | feature-definition-change | implementation-boundary-change | unresolved`，并记录变化区域、直接证据、理由和时间。只有确实改变产品定义、执行边界或无法确定时，才回到 Gate 1、Gate 2 或一次阻塞问题。

Gate 2 保存 accepted Story 快照、初始 Task 分解、Active Plan 和 No-Plan 记录，并由 Agent 阅读和判断。这样同一 Story/Product Slice/Acceptance 内的 Task 拆分、替换、表格转义或历史说明不会因为解析器猜错而变成伪 Gate 错误；新增执行边界仍必须由 Agent 路由到人类确认。

Human Gate 的来源由 Agent 从可靠会话或保留的人类决定证据判断。人类作出 Gate 2 选择后，Agent 直接记录 accepted、决定、Auto-Loop 和时间，作为原始评审基线。later-start 仍只需人类明确说开始：Agent 重新读取 Package Files 与当前 Feature artifacts，检查 package-only baseline、接受边界和停止条件，保留原 Gate 2 字段，另行记录 Later Start 决定、时间、人类指令证据并更新当前 `Gate Mode`。如果上下文丢失且找不到可靠决定证据，才问一次确认。清单遗漏、Plan/No-Plan、决定/动作绑定和边界变化均由 Agent 停止或路由。

## 把重复操作变成项目能力

```text
这套操作以后还会重复，帮我看看是否值得做成项目技能。
```

Gate 1 批准后，Agent 在当前项目唯一的记忆目录下创建技能。新项目的默认结构如下。

```text
.agent-loop/skills/
  INDEX.md
  <skill-name>/
    SKILL.md
    validation.md
```

验证通过可把 Skill 从 `proposed` 变为 `active`，但每次真实调用仍需要与本次范围绑定的 Execution Gate。发现 Skill 不等于授权执行；上次成功也不授权下一次。

项目 Skill 不一定显示在运行时原生 Skill 列表中。Agent 先查当前记忆目录下的 `skills/INDEX.md`，再判断能否使用通用方法。旧项目沿用 `agent-loop/skills/` 保存技能、索引和验证记录。不要同时创建 `.agent-loop/`。如果两套目录已并存，先核对归属并恢复。

## 分支管理

### 我想让 Agent 推荐分支管理方式

```mermaid
flowchart TB
    MAIN0["main<br/>标准产品主干<br/>只保存可复用的通用能力"]

    subgraph STANDARD["标准版本 v1.0.0"]
        R0["release/v1.0.0<br/>标准发布聚合分支<br/>不带工作主题"]

        SCOPE{"Human Scope Gate<br/>人类决定本版本范围<br/>以及拆成多少个开发分支"}

        F1["feature/v1.0.0/user-login<br/>新功能开发分支"]
        F2["feature/v1.0.0/user-detail<br/>新功能开发分支"]
        B1["bugfix/v1.0.0/login-timeout<br/>普通缺陷修复分支"]
        H1["hotfix/v1.0.0/login-security<br/>紧急缺陷修复分支"]
        MORE["……<br/>可以继续增加任意数量的开发分支"]

        R1["release/v1.0.0<br/>同一发布分支<br/>已聚合全部目标功能"]

        VERIFY{"Verification + Review<br/>测试、审查、漂移检查"}
        RELEASE_GATE{"Batch Human Review<br/>Tag / Push / Release / Publish / Seal<br/>各自独立决定"}
        STABLE["v1.0.0 正式发布快照<br/>Tag / Release 标记"]
        KEEP_R["保留 release/v1.0.0<br/>用于追溯和版本维护"]
        DELETE_S["删除已经合并的<br/>feature / bugfix / hotfix 分支"]

        R0 --> SCOPE
        SCOPE --> F1
        SCOPE --> F2
        SCOPE --> B1
        SCOPE --> H1
        SCOPE --> MORE

        F1 -->|"合并"| R1
        F2 -->|"合并"| R1
        B1 -->|"合并"| R1
        H1 -->|"合并"| R1
        MORE -->|"合并"| R1

        F1 -.-> DELETE_S
        F2 -.-> DELETE_S
        B1 -.-> DELETE_S
        H1 -.-> DELETE_S

        R1 --> VERIFY
        VERIFY --> RELEASE_GATE
        RELEASE_GATE -->|"批准"| STABLE
        STABLE --> KEEP_R
    end

    MAIN0 -->|"从通用基线建立版本"| R0

    STABLE -->|"同步已验证的通用能力"| MAIN1["main<br/>同一主干的新状态<br/>成为后续标准版本基线"]

    subgraph CUSTOMER["客户版本 acme v1.0.0"]
        C0["customer/acme/v1.0.0<br/>客户发布聚合分支<br/>不带具体工作主题"]

        CSCOPE{"Customer Scope Gate<br/>人类确定客户定制范围<br/>以及拆成多少个开发分支"}

        CF["feature/acme-v1.0.0/custom-login<br/>客户功能开发分支"]
        CB["bugfix/acme-v1.0.0/custom-timeout<br/>客户缺陷修复分支"]
        CH["hotfix/acme-v1.0.0/custom-security<br/>客户紧急修复分支"]
        CMORE["……<br/>其他客户开发分支"]

        C1["customer/acme/v1.0.0<br/>同一客户发布分支<br/>已聚合全部客户能力"]

        CVERIFY{"客户版本验证与审查"}
        CRELEASE{"Batch Human Review<br/>Tag / Push / Release / Publish / Seal<br/>各自独立决定"}
        CSTABLE["acme v1.0.0<br/>客户正式发布快照"]
        KEEP_C["保留 customer/acme/v1.0.0<br/>用于客户维护和追溯"]
        DELETE_C["删除已经合并的<br/>客户临时开发分支"]

        C0 --> CSCOPE
        CSCOPE --> CF
        CSCOPE --> CB
        CSCOPE --> CH
        CSCOPE --> CMORE

        CF -->|"合并"| C1
        CB -->|"合并"| C1
        CH -->|"合并"| C1
        CMORE -->|"合并"| C1

        CF -.-> DELETE_C
        CB -.-> DELETE_C
        CH -.-> DELETE_C

        C1 --> CVERIFY
        CVERIFY --> CRELEASE
        CRELEASE -->|"批准"| CSTABLE
        CSTABLE --> KEEP_C
    end

    STABLE -->|"以标准正式版本为基线"| C0

    C1 -.->|"禁止整条客户分支反向合并"| ISOLATION["客户定制代码<br/>不得污染 main 或标准 release"]

    subgraph NEXT["正式发布后的下一轮维护"]
        WORK{"发布后出现什么工作？"}

        NEW_FEATURE["新功能<br/>feature/v1.1.0/new-topic"]
        NORMAL_BUG["普通缺陷<br/>bugfix/v1.0.1/bug-topic"]
        URGENT_BUG["生产紧急缺陷<br/>hotfix/v1.0.1/security-topic"]

        NEXT_MINOR["release/v1.1.0<br/>下一个功能版本"]
        NEXT_PATCH["release/v1.0.1<br/>下一个补丁版本"]

        WORK -->|"计划功能"| NEW_FEATURE
        WORK -->|"普通修复"| NORMAL_BUG
        WORK -->|"紧急修复"| URGENT_BUG

        NEW_FEATURE --> NEXT_MINOR
        NORMAL_BUG --> NEXT_PATCH
        URGENT_BUG --> NEXT_PATCH
    end

    STABLE --> WORK
    NEXT_PATCH -->|"客户决定是否升级基线"| CUSTOMER_NEXT["customer/acme/v1.0.1<br/>新的客户发布版本"]
```

```text
这个项目还没有分支规范，先看看现状并推荐一套；我确认前不要动分支。
```

可选推荐模型：

```text
main
release/v1.0.0
customer/acme/v1.0.0
feature/v1.0.0/user-login
bugfix/v1.0.0/login-timeout
hotfix/v1.0.0/login-security
```

规范模式也可概括为 `feature|bugfix|hotfix/vX.Y.Z/<topic>`；客户专属开发分支使用 `feature|bugfix|hotfix/<customer>-vX.Y.Z/<topic>`。

`release` 和 `customer` 是长期聚合/发布分支；`feature`、`bugfix`、`hotfix` 是合入目标版本后删除的临时开发分支。Agent 只在现有规范混乱、目标版本不清或客户隔离有风险时推荐；清晰的既有规范优先。

采用策略、创建、切换、merge、删除、push、tag、release、publish 和版本 sealed 都是不同 Human Gate。同一张 Batch Human Review 可以一次展示这些动作，但每个动作仍须独立决定，并且只授权表格中精确列出的对象、目标、顺序和前置条件；前一项失败时，依赖它的后续动作不会继续。

## 按月份归档已关闭功能

```text
帮我看看 2026 年 5 月和 6 月有哪些已关闭功能可以归档，先给我方案，不要直接移动。
```

确认精确 plan SHA-256 后，Agent 才把完整 Feature 目录移动到：

```text
.agent-loop/features/YYYY-MM/<feature-id>/
```

`features/archive.md` 用稳定 Feature ID 定位当前位置。Scanner 只读收集普通 Markdown 引用和未跟随的 symlink/不确定引用事实，不会因为这些发现自行判定“允许”或“禁止”归档。Feature 入口本身是 symlink 时只报告 `feature-entry-symlink`，不生成普通移动；安全的内部 memory-root alias 保留 `.agent-loop/...` 逻辑路径，并把目标事实绑定进 plan hash。Agent 检查真实路径、引用覆盖、冲突、风险和恢复条件，再推荐继续到精确 plan SHA-256 Human Gate，或只问一个阻塞问题。人类批准后，执行器先复核真实 move shape，再创建 transaction，只应用这一份 exact plan，并保留 rollback 和项目写边界。

Archive 不压缩、不删除、不改变产品或决策权威。需要再次修复时先独立 rehydrate scan 和 Human Gate；rehydrate 不自动 reopen Feature。普通引用 finding 不进入 Checker Recovery；只有真实的 checker 实现矛盾、执行环境失败或事务恢复问题才进入各自恢复路径。

## 代码合并后校准项目记忆

代码必须先完成 merge 并验证。之后说：

```text
代码已经合并并验证。只处理已经观察到的项目记忆冲突：
事实足够就用最新验证结果定向修正，无法判断时再给我少量选项。
如果没有冲突，不要扫描全部记忆，也不要创建报告。
```

普通流程是：

```text
发现真实冲突？
├─ 否 → reconciliation-not-needed；不扫描、不写文件、不增加 Human Gate
└─ 是 → 只查看冲突事实、语义 owner、直接引用和最少证据
         ├─ 最新验证事实能确定唯一结果 → Agent 定向重写、验证并保留窄回滚
         └─ 仍有多个合理含义 → 在会话内给出少量选项和一个推荐
```

Target 是当前理解的起点，不是永远正确的一方；Source 经验已经由 Git 合入。Agent 用最新且适用于当前问题的代码、测试、配置或环境证据修正 Agent 维护的当前事实，同时保留人类原始材料、已接受的 Product Definition、ADR、Human Decision 和追加式历史。代码能证明“现在实现了什么”，不能静默改写“产品本应是什么”。

小冲突优先在当前会话里核对，不为了一个答案创建文件。只有多个相互关联的冲突、工作需要跨会话延续、回滚/恢复证据较复杂，或人类明确要求留档时，才创建精简的 `memory-merges/MM-<merged-code-short-sha>-<topic>/README.md`；它只记录真实冲突、证据、实际改写、定向验证、回滚和仍待决定的问题。

如果确实需要取证式全量检查，要明确说：

```text
请执行 Full Memory Audit / Recovery。
对整个 Agent Loop memory root 做四快照和全路径核对，先给我审计范围与计划，不要直接 Apply。
```

只有这条显式授权的 Recovery 路径才使用 Base / Source / Target-before / Result 四快照、全路径清单、Desired Target Memory、精确 Plan Hash、事务 Apply / Post-check / Restore 和对应工具。普通无冲突或小冲突处理不会自动升级成 Full Memory Audit。

确定性、边界明确且可回滚的定向修正由 Agent 负责，不额外制造 reconciliation Human Gate；只有无法从事实判断的语义选择才交给人类。Full Memory Audit / Recovery 的审计范围和 Apply/Restore、memory commit、push、release 与 Source cleanup 仍是相互独立的 Human Gate。

## 提交、暂停与关闭

```text
这些改动准备提交了，先帮我完整检查一遍，暂时不要提交。
```

这是普通 Submit/readiness 检查。Agent 会复核 feature 文档、requirement 记录、代码 diff、验证证据、drift、project memory、root/directory guidance 影响和 unrelated changes，但不会执行 Git mutation。

```text
把当前工作区全部 commit，不要自动跑测试，也不要丢掉或排除任何文件。
```

### 整个工作区 Git 快速路径

明确要求 commit 或 commit and push 时，Agent 只展示一次轻量 Commit Confirmation：仓库、branch/HEAD、全部 staged/unstaged/untracked/deleted 变更摘要、风险提示、Agent 拟定的 commit message，以及 Push 被请求时的精确 remote/ref。这不是代码或质量 Review，也不会触发测试。人类接受后，Commit 使用 `git add -A` 纳入整个工作区；Agent 不会自行 exclude、restore、clean、stash、split 或 discard 文件。缓存、生成物或疑似敏感文件只会被显著提示，是否调整范围由人类决定。

如果没有附加条件，本次 Git 动作不会运行测试，记录为 `not run for this Git action; no completion or release-readiness claim`。如果人类明确说“测试通过后提交”，测试才成为精确前置条件。Commit 和 Push 可以在同一次轻量确认中授权，但仍按 Commit 成功后再 Push 的顺序执行；Commit 不自动授权未请求的 Push，任何未列出的 PR、merge、tag、release、publish、seal、deploy、close 或 cleanup 也不获授权。

当 Push 会按仓库配置自动触发 CI 时，Agent 会提前披露大致 workflow/target，不会为了 Push 再在本地重复同一套全量。自动 CI 失败后的 manual rerun/workflow dispatch 是新的外部动作，需要展示 exact workflow/ref/inputs 并重新确认；只有同一决定已经给出 an explicitly bounded retry count and condition，且 workflow/ref/inputs 未变时，才可复用该精确边界。可选全量被拒绝不自动阻止 Commit；仓库要求的 release full validation 被拒绝时，Release 和 release-readiness 仍然阻塞。

确认后立即执行 `git add -A`；若执行前发现 branch、冲突状态或工作区事实已经变化，则停止并刷新轻量确认。Commit/Push 失败时保留 worktree/index 并报告，不通过 reset/clean/restore/stash 隐藏问题。Git 成功也不等于 Feature 已验证、完成、关闭或可发布。

```text
帮我看看这个功能是不是真的可以关闭，还有没有风险或后续工作。
```

每个 Task 完成时先做内置的快速 Task Completion Review，并保留当前证据指针；全部 Task 的指针和 Feature 级验证都有效后，Agent 自动派一个只读 Final Review Subagent 对整个 Feature 做一次独立审阅。只读审阅者先形成并返回 response-local helper resolution，不写项目文件，再由主 Agent 持久化。协调 helper 缺失但运行时仍能派 Subagent 时继续派发，只有运行时确实没有派发机制才使用 controller fallback；多个 dispatcher 连续失败时采用有界尝试并形成明确恢复 blocker，不会无限重试。修复普通边界内问题后由主 Agent 补新鲜验证并刷新受影响的 Task 指针，不重复派审阅者；若输入边界发生实质变化，才重新做 Final Review。Feature Completion Check 复用这份当前证据，关闭仍需要独立的 Human Close Gate，不能由测试或审阅通过自动推导。

## 常用产物

| 路径 | 作用 |
|---|---|
| `.agent-loop/project.md` / `project/*.md` | 长期项目事实、当前工作与恢复动作 |
| `.agent-loop/onboarding-db/` | 新人项目理解和证据图 |
| `requirements/<set>/product.md` | Human-reviewed Brief/Standard 产品定义 |
| `decisions/*.md` | 条件触发、Human-accepted 的共享技术决策 |
| `changes/YYYY-MM/*.md` | 持久轻量执行卡 |
| `bugs/<bug>/README.md` | Bug identity、证据、Resolution Path 和 close |
| `features/<feature>/spec.md` | Feature Context Snapshot、Product Slice 与行为规范 |
| `features/<feature>/context.md` | 仅复杂 Feature 可选的扩展派生上下文，不拥有产品真相 |
| `features/<feature>/tasks.md` | 任务分解和状态 |
| `features/<feature>/tests.md` | 测试设计和验收矩阵 |
| `features/<feature>/plan.md` | 当前 task/story 的实施计划 |
| `features/<feature>/notes.md` | 决策、证据、drift、恢复和 review |
| `skills/INDEX.md` | project-local Skills 的状态、触发和范围 |
| `memory-merges/<merge>/README.md` | 仅在复杂、跨会话或显式要求时保存精简冲突、证据、改写、验证和回滚 |

`project.md` 记录当前工作和当前恢复动作，不承担需求待办；未来、deferred 和 backlog 项进入 Requirement lifecycle 与可选 `requirements/INDEX.md`。

## 检查项目根目录的 AGENTS.md

```text
帮我看看项目根目录的 AGENTS.md 有没有落后。先告诉我差异，不要直接覆盖。
```

当脚本可用时，Agent 使用 Python 3.10+ 运行 `scripts/check-root-agents-blocks.py`。`STRUCTURAL_CURRENT / 0` 表示 marker、revision、source 与 Agent Loop-owned 正文一致；`STRUCTURAL_CHANGED / 0` 仍需 Agent 判断；`STRUCTURAL_INVALID / 1` 只表示 marker 或路径结构不可安全解释。项目自有 block 的语义由 Agent 对照 source 审核，任何写入仍需单独确认。

## 你不需要记住阶段名

这些自然语言都应该被正确路由：

```text
接管并持续维护这个项目。
先别写代码，帮我把需求聊清楚。
这个需求比较复杂，先告诉我需要讨论多久、会不会比较耗 token。
先提出产品框架，再按模块和我逐步确认。
用图帮助我确认流程和状态。
产品方案已经确认，看看开发前还缺什么整体设计。
这个改动很小，请选最轻但可靠的方式处理。
这是一个 Bug，先确认正确行为和可能归属。
这个功能的范围已经确认，接下来你自主推进。
帮我跑通测试和部署流程，但先不要碰生产。
这套操作以后还会重复，请帮我整理成项目能力。
给这个项目推荐分支规范。
把两个月前已经关闭的功能按月份归档。
代码合并完了；无记忆冲突就不处理，有冲突只按最新验证事实定向校准。
提交前做一次完整检查。
检查这个功能是否真的可以关闭。
```

Agent 的责任是把人类目标翻译为正确的下一步，并保持项目可验证、可恢复、可继续。

## Human Gate 原则

以下授权永不因为 Auto-Loop、历史批准或其他门禁而自动获得：

- 改写人类原始需求材料
- 接受 Product Definition、ADR 或 Delivery Contract
- 合并 Delivery Phases 或改变已接受范围
- 创建或实质更新 project-local Skill，以及每次实际执行
- 生产、预发、secret、付费、外部调用、配置写入或破坏性操作
- branch create/switch/merge/delete
- commit、push、PR、tag、release、publish、seal
- Feature pause/close、Bug close、archive/rehydrate Apply、Full Memory Audit / Recovery Apply/Restore

Agent 可以完成安全检查、形成推荐并准备精确计划；人类只处理真正需要判断或授权的部分。
