# 需求和任务时间 · 定向验收

2026-12-29，`codex/2.0`，基线 `9794fdde384ce30a9f5306051eea11fd937d70a6`。本次检查本地未发布改动。输入为 27 个已跟踪文件，含引导、读取逻辑、看板、三个示例需求、说明和回归用例。生成本报告前无未跟踪文件。分发目录共 51 个文件，按相对路径排序后，将逐文件 SHA-256、两个空格、路径和换行拼接再计算 SHA-256，结果为 `b5cbfe84ce71c922abead42caddc1bdfc352e5fad5ca99831704aa412922e8be`。

## 决策和边界

主 Agent 按系统时钟在每个新需求和新任务下写一次创建时间，待办包括在内。条件随需求记录。进展、交付和核验使用实际发生时间，另有实质变化再写更新。读取器区分自身与子任务，创建和范围说明不改变状态。文件改动、截止日期和历史原文不能充当新活动。没有新目录、后台写入、补时间门槛或旧数据批量迁移。

## 反例与复测

| 输入 | 修复前观察 | 最终结果 |
|---|---|---|
| 12 月 28 日的进展后面写了无时间的旧核验 | 显示已核验，续接漏掉任务 | 显示有进展，旧结果在历史中可查。纯旧记录保留行序 |
| 一个文件中有新建待办、旧待办和已核验任务 | 无法单独取得创建时间 | 新待办显示创建，旧待办时间未知。文件被触碰不影响动作日期 |
| 需求自身交付后，子任务在另一个时区核验 | 需求只显示子任务的时间 | 需求自身与子任务分开。上海 11 月 16 日 09:20 与洛杉矶 11 月 15 日 17:20 表示同一事件 |
| 要求清单中插入更新行，私密条目跨行并含链接 | 开发中发现要求丢失、私密续行或路径进入预览 | 保留未达要求，过滤私密内容、路径和命令，公开引用仍可见 |
| 记忆中带错误时区的修订晚于真实修订 | 非法时区可能被截成日期 | 留在原文，真实修订仍为最近变更。旧资料仅记到日时保留原精度 |

[Python 回归](../../tests/test_loop_board.py) 中 `RecordTimeTests` 最初 5 组在原实现上失败。再补 2 组并扩充隐私断言，最终 7 组全部通过。另用内存排列核对 576 组跨时区混合记录、36 组隐藏动作、96 组明确待办，共 708 组通过。排列检查属于读取器行为，不能换算成 708 次真实项目交付。

## 两次独立接手同一个临时项目

两个没有继承对话的 Agent 先后担任临时项目主 Agent。项目使用本次根引导和源码技能，任务中没有提示日期、字段或记录格式。以下时间均为 UTC+08:00。

1. 第一位按源表制作门店发货清单，装箱指引要等规格。21:24 自主记录 1 条需求和 2 个任务的创建时间，并为保留单号前导零的规则留下时间和来源。清单核验通过，装箱仍为待办。另一个旧目标中，无时间的旧核验未盖过新进展。
2. 第二位收到每箱最多 3 件、不可跨门店混装的要求。复用原任务，21:25 写下变更，21:26 记录实际核验和整体交付。需求与两个任务的标识和创建时间均未变化。前一个任务的核验仍为 21:24。
3. 主审按源表重算，三个单号分别为 `007` 2 件、`7` 3 件、`008` 5 件，四箱分别为 2、3、3、2 件。两轮的 `check` 和 `start.goals` 在两种宿主参数下分别一致。发货需求的可续接任务从一项降至零，独立的标签任务仍可续接。输入、原标签笔记及项目引导哈希未变，第二轮保留原清单，两个 Agent 都没有主动生成看板。

这是一组项目的两次试用。未恢复历史缺时数据，也未对用户的实际项目作任何写入。保留上述观察和回归用例，移除临时项目。

## 受影响范围

macOS 26.5 arm64，Python 3.14.5，Node 22.15.0，Playwright 1.62.1 和本地 Chromium。以下命令在仓库根目录执行，样例、快捷入口和临时项目与个人安装隔离。

```sh
PYTHONPATH="$PWD/tests" python3 -B -m unittest test_loop_board test_codex_entry test_board_memory \
  test_codex_shortcuts.CodexShortcutTests.test_shared_install_is_one_set_of_portable_shortcuts_for_two_hosts \
  test_codex_shortcuts.CodexShortcutTests.test_refresh_existing_only_replaces_stale_managed_shortcuts_in_the_chosen_project \
  test_codex_shortcuts.CodexShortcutTests.test_refresh_existing_preserves_customizations_and_checks_receipts_before_writing
sample=$(mktemp -d)
cp -R examples/notebook/.agent-loop "$sample/"
python3 -B skills/agent-loop/scripts/loop.py board --root "$sample"
node tests/dashboard_browser.cjs "$sample/.agent-loop/.local/dashboard.html"
git diff --check
git diff --cached --check
```

Python 153 项通过，耗时 34.729 秒。[浏览器检查](../../tests/dashboard_reader.cjs) 13 组通过，耗时约 19 秒。另用离线示例查看需求和任务，三条需求与六个任务均可读到各自创建时间。YAML、JSON、Markdown 围栏、JavaScript 语法和 Git 空白检查通过。

本次为定向复核，未执行全仓发布验收。宿主差异通过本地 `--host codex` 和 `--host dsh` 路径复查，未启动两个独立客户端。引导能影响 Agent 的行为，无法保证任意模型每次都遵循。未更新个人安装、真实项目或远端。
