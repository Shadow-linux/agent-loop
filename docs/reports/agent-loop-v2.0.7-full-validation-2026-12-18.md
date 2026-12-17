# Agent Team 两种开启命令验收

2026-12-18 · 2.0.7 同版本更新 · 本地 PASS

## 用户可见结果

[看板](../../skills/agent-loop/templates/dashboard/dashboard.js)在关闭或未设置时提供两个独立复制按钮。`$loop-team on 2` 请求每个会话最多同时打开两个子 Agent，主 Agent 不占名额。`$loop-team on` 沿用 Codex 当前限制。开启后提供 `$loop-team off`，关闭主动协作并保留并发配置。

网页只复制命令。[快捷技能](../../skills/agent-loop/codex/loop-team/SKILL.template.md)指导 Codex 按[项目规则](../../skills/agent-loop/references/project-guidance.md#project-limit)处理用户发来的请求、核对文件并刷新已有看板。宿主按加载的配置执行[并发限制](https://learn.chatgpt.com/docs/agent-configuration/subagents)。协作偏好不能证明实际发生了委派，数量也不代表累计调用或费用。

## 输入与环境

- `codex/2.0` 基线 `10cffecc805ca10c2d8be2596f882b440483e3b4`。隔离副本含 21 个已跟踪修改，无未跟踪输入。验收后仅新增本报告。
- 按仓库相对路径排序，每行记录文件 SHA-256、两个空格、路径和换行。383 个文件的清单 SHA-256 为 `af61b3b6847ed8d9598a674e6bdfa5bde391150eb733e2545a0ddd33f223d608`。技能包共 51 个文件，476,952 字节，清单 SHA-256 为 `c6191c8c15047e450ebfa38b74792b30b76b3f02aefd4a4bcf7b4cdd9efcbe70`。
- macOS 26.5 arm64、Python 3.14.5、Node 22.15.0、Playwright 1.62.1、Chromium 156、Codex CLI 0.145.0。使用临时 HOME、项目及已安装工具，未修改个人安装、全局配置或业务项目。

## 检查结果

| 检查 | 最终结果 |
|---|---|
| 在 `tests/` 执行 `python3 -B -m unittest -v test_loop_board test_codex_entry test_codex_shortcuts` | 定向 97 项通过，74.2 秒 |
| `python3 -B -m unittest discover -s tests -p 'test_*.py' -v` | 共 162 项通过，含定向项，84.4 秒 |
| 临时示例用 `loop.py board` 导出，再运行 `node tests/dashboard_browser.cjs "$page"` 和 `node tests/brief_browser.cjs` | 看板 10 组、独立网页 3 组通过，用时 26.7 和 3.9 秒 |
| `codex debug prompt-input` 与 `loop.py check --collaboration` | 引导、覆盖、截断和禁用工具等 11 组通过，13.7 秒 |
| [静态和完整性检查](../maintenance/full-validation-method.md#命令) | 技能元数据、两套引导、YAML、JSON、324 份 Markdown 围栏、相关链接、JS 语法、Python 编译、示例、Git 空白、前后文件摘要通过。仓库无 Shell 脚本 |

## 配置与执行的对照

1. **独立试用。** 测试 Agent 按技能在隔离项目中处理 `on 2 → 重复 on 2 → off → on`。原始项目上限 6，四次回读依次是 `on/2 → on/2 → off/2 → on/2`。已有看板依次刷新、跳过、刷新、刷新。无看板时没有新建。旧键 1 原样保留，冲突别名没有触发写入。核对了 5 份恢复副本及原件权限。
2. **命令识别。** 从同版本旧包升级，仅 `loop-team` 需要更新，再检查为 0 项。`codex exec --ephemeral` 接入仅限本机回环的固定响应服务。状态、两种英文开启、英文关闭、中文开关六次各加载一次该技能，普通问句没有加载。项目文件未变。
3. **宿主执行。** 在临时受信任项目放入试用保存的配置。经 `codex app-server --strict-config` 的 `config/read` 确认加载后，以离线测试响应依次请求创建子线程并保持前面的线程开放。上限 2 和重新 `on` 后保留的 2 都允许前两个，第 3 个返回 `agent thread limit reached`。旧键 `max_threads = 1` 在第 2 个请求时返回同一错误。没有调用线上模型执行这些请求。
4. **优先级。** 在隔离反例中，项目上限 2 可覆盖用户上限 1。未受信任项目会跳过项目层。技能要求保存前保护更低限制，不得更改信任或在上限无法落实时悄悄改用普通 `on`。结果受 [Codex 配置优先级](https://learn.chatgpt.com/docs/config-file/config-basic)约束。

## 反例与修复

| 风险 | 复现与回归 |
|---|---|
| 原版只有一条开启命令 | 新断言在原版仅读到 `$loop-team on`。[浏览器测试](../../tests/dashboard_collaboration.cjs)复验两个独立按钮、复制文字、键盘操作、拒绝剪贴板后的手动选中和示例页保护 |
| Medium，损坏配置误报限额 | 孤立回车被文本读取标准化后误读为上限 1。[配置读取](../../skills/agent-loop/scripts/board_project.py)改用二进制 TOML 解析。[回归测试](../../tests/test_loop_board.py)和 17 组对照均通过，未导出其他配置内容 |
| Low，关闭状态漏显已存值 | 项目保存上限 4 时，`on` 选项只写沿用限制。修复后显示保存值。两种主题和 5 组独立浏览器复验通过 |

## 六域复核

两位独立审查者分工复核下列六域。主 Agent 比对原件和证据，复现缺口并验证修复。评分只覆盖本次样本。

| 审查域 | 结论 | 核对内容 |
|---|---|---|
| 逻辑 | PASS 99 | 旧记录不覆盖当前偏好，状态查询与设置分开 |
| 自主执行 | PASS 98 | 两种开启、重复请求、缺页、保留更低上限和备份 |
| 接入 | PASS 98 | 两套引导、覆盖优先级、安装升级和同名冲突 |
| 开发与验证 | PASS 99 | 异常配置和显示反例修复，两种剪贴板路径复验 |
| 记忆 | PASS 99 | 票号 `007` 与 `7` 的打印差异在合计相同时仍可识别。历史任务和 ADR 可追溯，8 份业务及历史原件未改 |
| 建议与授权 | PASS 98 | 提问、引用、未知参数及一次性委派不变更偏好。已有配置和团队规则受保护 |

加权 98.55/100，STRONG。没有已知未解决的 Critical、High 或 Medium 缺陷。

## 限制与发布

- 试用、技能选择和宿主限额分别验证。未用线上模型在用户桌面会话执行全流程，未验证热加载。若现有会话未读取新配置，在受信任项目新开会话核对。
- Python 3.10 的兼容检查使用语法解析与模拟缺少 `tomllib`。此时看板省略具体项目值，仍可沿用 Codex 当前限制。未在 Python 3.10 真机或 Windows 重跑。
- 发布前仅调整了仓库变更记录中的归档标题和更新说明。重新检查 3 项入口测试、文档链接和围栏，均通过。新增本报告前 383 个文件的发布清单 SHA-256 为 `245d271018066ec34390b0b1f000d653add3a870ae3c634bebc4d8aba825b331`。安装目录、示例和回归测试与已验收输入逐字节一致。
- 本次沿用 `v2.0.7` 并按[发布约定](../maintenance/full-validation-method.md#发布与默认安装渠道)同步 `main`，不创建标签。远端下载包和自动检查按实际提交单独核对。
