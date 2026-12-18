# 2.0.7 安装方式选择验收

2026-12-18 · 本地通过 · 同版本更新

## 范围

在 `codex/2.0` 的 `cc00722724c4d913d0c761e085269907007e5292` 上修改 README、CHANGELOG、[主技能](../../skills/agent-loop/SKILL.md)、[使用手册](../../skills/agent-loop/Usage.md)、[安装引导](../../skills/agent-loop/references/project-guidance.md#choose-the-installation)和[判断场景](../maintenance/validation-scenarios.md)。隔离验收时只有这六个已跟踪文件变化，无未跟踪输入。本报告在验收后补入。脚本、模板、项目接入和交付逻辑不变。

安装包 51 个文件。按仓库相对路径排序，每行写入文件 SHA-256、两个空格、相对路径及 LF，清单 SHA-256 为 `01831c10945225aa1875214125cffda477631c40c4246a4e8122db6ad0d9a884`。

## 反例和改进

本机有 Harness 桌面应用，PATH 中没有 `dsh`。在临时个人目录放入共享主技能和 Harness 私有的 `local.md`，后者声明 `loop-team`。仅用 `--host codex --check` 未发现冲突，使用 `--host both --check` 拒绝覆盖并指出原文件。实际写入路径也拒绝，目录内容摘要未变。脚本默认值仍为 Codex。现在由 Agent 同时查应用与命令，结合用户范围和现存副本决定检查哪些目录。直接调用脚本仍需自行选参数。

复核发现「只更新 Codex」和「从 Codex 发起更新」容易混淆。已明确前者与共享安装冲突时不写共享文件，后者可沿用共享配置。Harness 项目命令的 `--host dsh` 限定到 `loop.py`。中英文首次安装请求均引导读取目标版本的说明。纯咨询不安装，普通交付跳过盘点，快捷入口单独按明确请求写入。

## 核验

在 macOS arm64、Python 3.14.5、Ruby 2.6.10、Node 22.15.0、Codex CLI 0.145.0 上使用临时 HOME、工具目录和项目。定向检查用 `python3 -B -m unittest discover -s tests -p 'test_codex*.py'`，28 项通过，约 4 秒。其后按[验收命令](../maintenance/full-validation-method.md#命令)执行完整回归，约 52 秒。

- `python3 -B -m unittest discover -s tests -p 'test_*.py' -v` 通过 174/174，包含定向用例。YAML、JSON、Markdown 围栏与相对链接、脚本语法、Git 空白检查通过。
- `node tests/brief_browser.cjs` 及在临时示例生成看板后运行的 `node tests/dashboard_browser.cjs` 通过。含离线加载、阅读、140 节点、复制命令、五秒动效和静态回退。
- `codex debug prompt-input` 检查 11 组项目引导输入，含覆盖文件、空文件和长文截断预期。独立安装试用用该命令和 Harness 应用自带的 `FileSystemSkillProvider.list/get` 核对新进程中的入口。没有在用户目录安装，没有调用付费模型验证安装选择。

逐例使用独立临时目录，复制主技能到所选目录，从临时 Git 根调用该副本的 `python3 -B scripts/install_codex_skills.py`（脚本取绝对路径）。先加 `--check`，再使用相同参数去掉该选项，最后重新检查。通过组确认没有待更新项，原有团队规则与笔记不变。拒绝组对比写入前后全部文件。

| 场景 | 结果 |
|---|---|
| 单独 Codex、单独 Harness | 分别用 `--host codex` 和 `--host dsh`，对应工具各发现 6 个不同入口 |
| 共享新装、从上一提交原位升级 | `--host both`，两端各发现相同 6 个入口，旧版备份完整，升级无需重写相同快捷入口 |
| 仅项目、Harness 自定义目录 | 加 `--dest`，项目共享没有写个人技能目录，自定义路径含空格和中文，入口均可发现 |
| 私有同名命令、共享根不一致 | 双平台预览与安装均拒绝，原件未变 |

以上八组的参数由测试指定，证明对应路径的行为。Agent 能否在任意机器自主选对参数仍受所读引导和可见信息影响。未验证桌面输入框自动补全。旧版引导未更新时应从目标版本的安装说明开始。

## 六域复核

三名独立复核者分域只读评估，维护者对照实际差异、试用结果与修订后的文字复查。分数是本次证据判断。

| 领域 | 结果 | 依据与边界 |
|---|---|---|
| 逻辑 | 94 PASS | 咨询、更新主技能、更新命令及交付区分，见 runtime 和 project-guidance |
| 自主执行 | 92 PASS | 具备足够信息时直接选择，冲突仅暂停受影响范围，未验证所有桌面布局 |
| 接入 | 94 PASS | 两种模板和覆盖优先级、双端发现及冲突保护，见上述加载与安装检查 |
| 开发与验证 | 95 PASS | 原件保护和重复安装有回归，媒体交付规则未变，本次未新增媒体实作 |
| 记忆 | 97 PASS | 旧资料和 ADR 保持来源属性，迁移与图谱测试通过，无新增自动迁移 |
| 建议与授权 | 96 PASS | 初审 90 WEAK，单工具范围歧义为 Medium，补齐禁止越界写入后复核通过 |

加权 94.65，STRONG。无未解释的高风险项。按维护者请求沿用 2.0.7，目标为 GitHub 的 `v2.0.7` 和同一提交的 `main`。不创建标签，不更新个人安装。远端结果和推送触发的 CI 单独核对。
