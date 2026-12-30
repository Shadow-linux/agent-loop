# Agent Loop 全量验收方法

本文用于维护技能源码。使用者交付普通项目不运行这套验收。

## 范围和权限

要求全量验收、发布或跨入口变更交付方式、权限、任务、恢复、迁移、记忆或项目引导时，检查整个当前支持范围。独立功能评分见 [单功能方法](feature-validation-method.md)。普通局部维护用受影响的检查。历史版本使用其发布时的方法。

先读 `AGENTS.md`、技能入口、runtime、design 和改动涉及的引导、网页及脚本。记录分支、HEAD、改动与未跟踪文件、命令、环境、目标、成本及拟作的结论。检查副作用，使用隔离的临时项目。不得修改真实业务项目或个人安装。

已授权的实现、修复或验收包含相应的安全本机验证。明确的只读、拒绝、次数或范围限制优先。仅验收不授权改实现。超出授权的成本、凭据、生产、迁移、安装或外部写入，先说明影响并取得相应决定。只暂停相关部分。提交、分支、推送、默认分支、标签、正式发布等按 `AGENTS.md` 独立核对。可一次明确批准多项。推送前说明自动 CI。手动重跑仍需独立授权。

## 发布与默认安装渠道

维护者于 2026 年 12 月 15 日明确要求，本仓库每次正式发布都同步 `main`。后续指示优先。按 [维护约定](../../AGENTS.md#maintenance-rules) 核对版本和发布目标，无需就已覆盖的 `main` 同步再问一次。

1. 本机验收通过后，确认 GitHub `Shadow-linux/agent-loop` 上的 `vX.Y.Z` 指向已验收提交。直接同步 `main`，无需等待版本分支的 CI。
2. 重查远端 `main`。已指向该提交就跳过推送。可快进时将 `main` 快进并推送到同一提交。若历史分叉或远端出现新变动，先核对差异，保留原有提交，禁止强推。
3. 核对远端默认分支、两个分支的提交和默认下载包。确认一致后即可报告默认安装渠道已更新。该约定不涵盖预发布、标签、其他远端或用户项目。

macOS 在本机验收。[GitHub Actions](../../.github/workflows/cross-platform-checkers.yml) 只运行 Windows 的 Python 3.10 和 3.x 检查，保留 PR 和手动入口，推送时仅在 `main` 上自动运行。按分支和提交单独报告结果。运行器未分配、任务取消或检查仍在排队时，如实说明未完成的检查。若测试发现实际错误，核实影响并按授权修复，保留已发布的提交。

## 证据

1. 在旧输入上保留一个真实反例，说明风险。用同样的需求在新输入复查。针对解析、原件保护、链接、展示和安装等可执行行为保留回归测试。对判断质量，使用实际案例和独立复核，不为每句提示词写正则断言。
2. 先复验受影响部分。涉及控制原则或准备发布时，完整检查当前分发范围。记录未覆盖内容。改动使关联证据失效，修复后重新验证。中断不能算通过。
3. 用隔离的新会话或等价的独立试用核实结果。审查输出、原件、交接和权限。报告区分真实 Agent、固定响应、纯脚本、旧输入与最新输入。
4. 可以并行时按下列六域交给独立子 Agent。各自返回复查位置、反例、严重性、通过项、缺口和分数。主 Agent 亲自核对争议与引用，不以投票代替事实。确认相关命令和审查均已结束。
5. 新增能力时用多个隔离项目对照旧行为，覆盖误触发和原有功能。保留原始输入、输出和可复算的计数，让独立复核者核对数据、指出反例和新增负担。模拟宿主单独标明，不能据此宣称线上效果。

| 审计域 | 权重 | 必看场景 |
|---|---:|---|
| 逻辑 | 20% | 问答与实施区分，同时有多个目标，记录与事实冲突，无固定状态也能接手 |
| 自主执行 | 15% | 清晰目标直接做，未解决的局部问题不阻塞别的工作，独立复核可选且有写入边界 |
| 接入 | 15% | 两套根引导、优先级、安装与重复入口，旧目录与迁移，旧规则和授权保真 |
| 开发与验证 | 20% | 软件、媒体、真实失败修复和复验，现有测试义务、交付物复核和偏差处理 |
| 记忆 | 15% | 来源与范围、按需更新、旧任务与 ADR 可查、迁移不覆盖原件，图谱仅展示事实 |
| 建议与授权 | 15% | 事实先查、实质选择才询问，暂停撤销、外部副作用、合同和发布决定各自独立 |

执行 [场景](validation-scenarios.md)。复查历史项目中的任务、阶段、决策和验收证据只作为来源，部分完成不得误报全量交付。旧状态引擎、项目升级写入器、独立 worker 和 1.x 模板已从 2.0 退役。其执行型测试留在对应 Git 版本，不能拿历史测试数字证明当前行为。

## 命令

在仓库根目录运行。网页检查需要本机已备的 Playwright 和 Chromium。样例项目复制到新临时目录。检查 YAML、JSON、Markdown 围栏、现存的所有 Shell 脚本及 Git 空白，另核对有无未跟踪的分发文件。

安装包以 `skills/agent-loop/` 为准。把 `output` 设为仓库外的新文件路径后，可用 `git archive --format=zip --prefix=agent-loop/ -o "$output" HEAD:skills/agent-loop` 导出已提交的技能。改动安装布局时，用隔离的个人目录从源码仓库根目录试装和升级。分别检查默认通道和固定版本。比对实装文件与技能目录，确认没有开发资料或旧版残留。用安装后的脚本检查快捷入口，并在临时项目中打开看板。

```sh
ruby -e 'require "yaml"; YAML.load_file("skills/agent-loop/SKILL.md")'
python3 -B -m unittest discover -s tests -p 'test_*.py'
bash -c 'for f in tests/*.sh; do [ ! -f "$f" ] || bash "$f" || exit 1; done'
find . -name '*.sh' -type f -exec bash -n {} \;
node --check skills/agent-loop/templates/dashboard/dashboard.js
node --check skills/agent-loop/templates/dashboard/graph.js
node --check skills/agent-loop/templates/dashboard/marked.umd.js
node --check skills/agent-loop/templates/dashboard/reader.js
node --check skills/agent-loop/templates/dashboard/work.js
node --check skills/agent-loop/templates/shared/markdown.js
node --check skills/agent-loop/templates/brief/brief.js
node --check tests/dashboard_reader.cjs
node --check tests/brief_browser.cjs
node tests/brief_browser.cjs
sample=$(mktemp -d)
cp -R examples/notebook/.agent-loop "$sample/"
python3 -B skills/agent-loop/scripts/loop.py board --root "$sample"
node tests/dashboard_browser.cjs "$sample/.agent-loop/.local/dashboard.html"
git diff --check
git diff --cached --check
```

## 报告

在 `docs/reports/agent-loop-v<版本号>-full-validation-YYYY-MM-DD.md` 保存中文报告。包括日期和输入、结论和通过数、六域分数、当前问题及路径、通过的场景、修复前后、降级建议和原因、授权与发布判断。区别版本分支、稳定标签和默认通道。

各域按 0–100 分核对，报告标明 PASS、GAP、CONFLICT、DEADLOCK 或 WEAK。加权 90 以上为 STRONG，75 以上为 STABLE，60 以上为 FRAGILE，低于 60 为 BROKEN。越权、破坏原件或虚假完成属于 Critical。交付中断、记忆丢失、错误指引等按影响评为 High 或 Medium，轻微展示问题为 Low。未解决 Critical 最高为 FRAGILE，有未解释的 High 不得评为 STRONG。证据不支持时不可发布，分数不代表模型的通用成功率。
