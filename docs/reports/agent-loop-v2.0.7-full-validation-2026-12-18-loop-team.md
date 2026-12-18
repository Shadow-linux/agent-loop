# 2.0.7 同版本更新验收 · Loop Team

2026-12-18，`codex/2.0`，基线 `b4addf0017e7981f31fae103c46a9aa82bf1b276`。本地通过。

## 验收范围

隔离副本包含八处已跟踪文件改动，涉及 README、CHANGELOG、使用手册、菜单元数据、安装提示、看板快捷命令列表和两份回归测试。无未跟踪输入。本报告随后加入，未改变分发内容。51 个分发文件按仓库相对路径排序，每行写入文件 SHA-256、两个空格、路径和 LF，清单 SHA-256 为 `c84907893c4127d49f9811c10fe9b41ef23390f36df0ca2fd59f7c7cd62c588f`。

截图中的命令实际名一直是 `loop-team`。仅修正菜单文件后，[新增安装测试](../../tests/test_codex_shortcuts.py)仍失败，输出中出现「查看 Agent Team 偏好」。修复安装提示和[快捷列表](../../skills/agent-loop/templates/dashboard/dashboard.js)后，Codex 与 Harness 命令分别保留 `$loop-team` 和 `/loop-team`。看板侧栏、设置面板仍显示 Agent Team。

## 结果

macOS arm64、Python 3.14.5、Node 22.15.0，隔离个人目录与示例项目。没有改动用户安装或业务项目。

- `python3 -B -m unittest discover -s tests -p 'test_codex*.py'` 通过 29 项。Playwright 单独运行 [dashboard_collaboration.cjs](../../tests/dashboard_collaboration.cjs) 通过。
- 按[仓库验收命令](../maintenance/full-validation-method.md#命令)执行约 45 秒。Python 175/175 通过，包含前述 29 项。报告页、看板两套浏览器检查通过，涵盖命令复制、五秒动效与静态回退。YAML、JSON、围栏、相对链接、脚本语法和 Git 空白检查通过。Codex 11 组合成引导输入符合预期。
- 用临时目录依次预检、安装、重查。Codex、Harness、共享、仅项目、自定义目录、同版本升级六组均发现对应端的六个唯一入口。另两组私有命令冲突和共享根不同均保留原件。入口发现使用 `codex debug prompt-input` 与 Harness 本机 `FileSystemSkillProvider.list/get`。未操作桌面菜单，客户端缓存刷新时点未验证。
- 沿用旧安装路径，替换主技能后用 `install_codex_skills.py --host both --check` 预览，仅一个快捷入口待更新。刷新后五个快捷入口中仅 `loop-team/agents/openai.yaml` 和该入口的校验文件变化。初次临时比对脚本混用相对和绝对路径，修正后在全新目录重跑八组通过。用新旧 `loop.py board` 先后导出同一项目，确认旧快照的快捷列表被更新。

## 六域复核

三名独立复核者只读检查，维护者对照结果确认。加权 97.6，STRONG。分数仅表示本次验收判断。

| 领域 | 结果 | 依据 |
|---|---|---|
| 逻辑 | 98 PASS | 命令显示、调用标识、面板名称分开核对 |
| 自主执行 | 97 PASS | 保留查询、切换和平台上限边界，未引入主动委派 |
| 接入 | 97 PASS | 原位升级可识别元数据变化，旧文档锚点保留 |
| 开发与验证 | 96 PASS | 安装提示反例、浏览器双端复制及刷新回归均通过 |
| 记忆 | 99 PASS | 记录格式、图谱和迁移未改，示例笔记保留 |
| 建议与授权 | 99 PASS | 查看与复制不写项目，旧版用户需自行选择刷新入口 |

无发布阻塞。按用户要求同版本发布到 GitHub 的 `v2.0.7` 并同步 `main`，不建标签。远端分支、下载内容与 CI 在推送后另核。
