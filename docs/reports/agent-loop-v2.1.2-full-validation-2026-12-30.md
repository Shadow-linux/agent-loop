# Agent Loop 2.1.2 发布验收

2026-12-30，UTC+8。发布范围为单向管理子项目、工作归属、关联线索和下一步建议。按[维护约定](../maintenance/full-validation-method.md)验收。**本机通过**。远端分支、下载包和 Windows CI 以推送后同一提交的核对结果为准。

## 依据与输入

- `codex/2.0` 基线为 `61d07e723bd2c756e5ebff5d93c062c483c7357d`。在已验收的功能候选上同步版本和安装地址、更新两套项目引导日期，并修正嵌套示例计入管理清单的反例。未改变委派权限，未引入跨项目后台同步。
- 复验时有 34 个已跟踪修改和 4 个未跟踪文件，分别为两个入口文件和两份前期验收记录。功能树 402 个文件，不含本文，清单 SHA-256 为 `638fc1267da0850fe2a4e75aa094331135778191a7ad16fabc4e30fdbeecf112`。分发目录为 `skills/agent-loop/` 下的 53 个文件，清单为 `68736176d49220d47c95b6136c4a32c8c03714b6d2596eb026faca2c69affd49`。计算方法见[命令专项报告](agent-loop-v2.1.1-loop-manage-validation-2026-12-30.md#复现范围与结果)。
- [项目归属与建议](agent-loop-v2.1.1-full-validation-2026-12-30.md)和[命令交接与对抗](agent-loop-v2.1.1-loop-manage-validation-2026-12-30.md)记录的是升版前不同输入。后者末轮 30 个会话含管理操作 27 次，未发现管理命令改动下层文件。两次另行授权的交付都采用子项目的编号。历史样本与本次复验分开统计。

## 真实反例与修复

一级「示例」「候选项目」或「History」之下的二级管理标题曾重新启用展示。用同一份含有演示、已移除及真实登记的笔记，修复前 `start`、未过滤的 `check` 与看板三者均显示 3 项，修复后仅显示 1 项真实登记。[新增回归](../../tests/test_loop_board.py)含三条无效项加一条正式项，先失败后通过。下一段正式一级标题恢复识别。普通章节链接仍只作参考，管理行直接链接文件。

以临时使用者身份另做两个新的独立 Codex 会话，各自读取最终安装的技能。两个上层索引均在「示例」和「候选项目」一级标题下嵌套正式格式的管理小节。一场以 Codex 语法查看，报零登记和两个候选，前后文件一致。另一场以 Harness 语法纳入，只有上层索引新增了指向 `../../products/Kite%20Studio/AGENTS.md` 的管理行，原示例、候选、历史及下层文件均保留。回读显示一个正式登记。上述结果限于这些输入。

## 最终分发包的本机结果

macOS 26.5 arm64，Python 3.14.5、Node 22.15.0、Playwright 1.62.1、Chromium 156、Ruby 2.6.10。沿用已有工具。按[验收命令](../maintenance/full-validation-method.md#命令)分别执行，临时目录隔离。01:41:09 至 01:42:00 UTC 并行复验。

| 项目 | 结果 |
|---|---|
| 定向 | `PYTHONPATH=tests python3 -B -m unittest test_codex_shortcuts test_codex_entry test_loop_board.ManagedProjectTests test_loop_board.ProjectLinkTests` 63 项通过，约 13 秒。另检查看板子项目交互 |
| Python | `python3 -B -m unittest discover -s tests -p 'test_*.py'` 256 项通过，约 51 秒，包含上述子集 |
| 页面 | 在临时项目导出看板后运行 `node tests/dashboard_browser.cjs` 15 组通过，约 22 秒。运行 `node tests/brief_browser.cjs` 3 组通过，约 4 秒 |
| 静态 | YAML、JSON、Markdown 围栏、两份根引导公共正文、脚本语法、Git 空白通过。未发现 `tests/*.sh` |
| 安装 | 双宿主新装得 6 个可选命令。由原 v2.1.1 分别对 Codex、Harness 和共享目录升级，仅刷新为 5 个，明确补装为 6 个，重复安装未再修改。安装来源逐文件一致 |
| 读取 | 两种笔记根、两个宿主、四个脚本入口，共 16 组都观测到上层索引读取，未观察到访问下层。仅反映本机访问时间标记和文件差异 |
| CLI | Codex 0.145.0、DeepSeek Harness 0.4.0-rc.1，真实客户端连接本机固定响应服务，查看、添加、解除、普通问答 8/8 路由正确。另检查 3 个 Codex 上下文的入口唯一性和各自引导 |
| 媒体 | FFmpeg 8.1.2 脚本对照缺音轨、修复与读回，10 帧、48,000 个采样及原件哈希符合预期，未据此推断完整 Agent 剪辑能力 |

## Windows 链接样本复核

首发提交 `b43cc6a` 的 [Windows 检查](https://github.com/Shadow-linux/agent-loop/actions/runs/52656998098) 中，Python 3.10 和 3.x 各运行 256 项，均有 1 项失败。`test_internal_alias_works_until_it_crosses_an_independent_root` 在读取 `shared/notes` 时就报告链接无法解析，尚未进入项目归属判断。仅检查拒绝结果也可能把损坏的链接误判为隔离成功。

在 `codex/2.0` 上仅修正 [三组链接测试](../../tests/test_loop_board.py) 和本文。四个多段相对目标改用原生路径，先确认链接确实可达，再分别断言同项目可读、跨项目按归属拒绝和快照不变。macOS 执行 `PYTHONPATH=tests python3 -B -m unittest -v test_loop_board.ProjectLinkTests test_loop_board.ManagedProjectTests`，22 项通过，约 5 秒。53 个分发文件与首发提交逐字节相同。Windows 结果以修正提交对应的自动检查为准。

## 六域审阅与剩余限制

独立审阅与主会话复核分开记录。保留各域原分。加权 93.55/100，STRONG，分数不代表成功概率。

| 领域 | 权重 | 原分 | 发现与处理 |
|---|---:|---:|---|
| 逻辑 | 20% | 91 | GAP → PASS。嵌套示例误报为 Medium，已复现修复，三个入口与独立会话复验 |
| 自主执行 | 15% | 93 | PASS。区分登记和业务。未验证同句同时委派两件事的所有表述 |
| 接入 | 15% | 95 | PASS。两套引导共七个版本标记一致。遗漏新增模板和展示元数据会破坏安装，打包时须逐一核对 |
| 开发与验证 | 20% | 94 | PASS。保留失败样本和正反对照，显示范围依赖约定标题 |
| 记忆 | 15% | 94 | PASS。原件保留，补充登记行直指文件、章节引用另列的说明 |
| 建议与授权 | 15% | 95 | PASS。建议和链接均不扩权，受限时应直接查获准的原件 |

未见未解决的 Critical 或 High。非约定的自由标题可能造成展示误判，必要时核对上层索引及项目原件。快照不证明真实路径可用，未验证在线 Harness 模型、并发冲突、任意多层循环或所有 Markdown 写法。Windows 结果由推送后自动检查提供。

发布目标为 GitHub `Shadow-linux/agent-loop` 的新分支 `v2.1.2`，再将默认 `main` 快进到相同提交。保留 `v2.1.1`，不建标签，不改其他远端或个人安装。若远端基线变化则先核对差异，不强推。
