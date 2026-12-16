"""Exercise a real CLI in empty, shared and imperfect project directories."""
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
LOOP = ROOT / "skills/agent-loop/scripts/loop.py"


class ProjectTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "中文 空间 #1"
        self.root.mkdir()
        self.memory = self.root / ".agent-loop"

    def note(self, key, body):
        file = self.memory / key
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(body if isinstance(body, bytes) else body.encode())
        return file

    def cli(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, "-B", str(LOOP), *args, "--root", str(self.root)],
            cwd=self.root, env=dict(os.environ, PYTHONIOENCODING="cp1252"),
            capture_output=True, timeout=15)
        self.assertEqual(result.returncode == 0, success, (result.stdout, result.stderr))
        return json.loads((result.stdout if success else result.stderr).decode())

    def board(self):
        result = self.cli("board", "--view", "memory")
        page = Path(result["board"])
        self.assertEqual(result["url"], page.as_uri() + "#memory")
        return page, self.read_page(page)

    @staticmethod
    def read_page(page):
        html = page.read_text(encoding="utf-8")
        payload = re.search(r'<script id="board-data" type="application/json">(.*?)</script>', html)
        return json.loads(payload[1])


class BoardTests(ProjectTest):
    def test_questions_and_optional_refresh_create_nothing(self):
        for args in (["start"], ["check"], ["tidy"], ["board", "--if-present"]):
            self.cli(*args)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_notes_and_checks_leave_the_snapshot_untouched_until_requested(self):
        note = self.note("goals/export.md", "# 订单导出\n## 查询\n进展：核对顺序。")
        page, initial = self.board()
        self.assertEqual(initial["tasks"][0]["state"], "有进展")
        prior = page.read_bytes()
        stamp = page.stat().st_mtime_ns
        note.write_bytes("# 订单导出\n已交付：核对通过。\n## 查询\n已核验：清空后顺序不变。".encode())
        self.note("memory/order.md", "# 空查询保留输入顺序")
        self.cli("start")
        self.cli("tidy")
        self.assertEqual(self.cli("check")["tasks"][0]["state"], "已核验")
        self.assertEqual(page.read_bytes(), prior)
        self.assertEqual(page.stat().st_mtime_ns, stamp)

        result = self.cli("board", "--view", "tasks")
        self.assertTrue(result["refreshed"])
        self.assertEqual(result["url"], page.as_uri() + "#tasks")
        latest = self.read_page(page)
        self.assertEqual(latest["needs"][0]["state"], "已交付")
        self.assertEqual(latest["tasks"][0]["state"], "已核验")
        self.assertEqual(latest["memory"][0]["name"], "空查询保留输入顺序")

    def test_generation_time_is_embedded_and_unchanged_until_a_new_export(self):
        note = self.note("goals/a.md", "# 导出")
        earliest = datetime.now(timezone.utc).replace(microsecond=0)
        page, _ = self.board()
        original = page.read_bytes()
        match = re.search(rb'<time id="snapshot-time" datetime="([^"]+)">', original)
        self.assertIsNotNone(match)
        generated = datetime.strptime(match[1].decode(), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        self.assertLessEqual(earliest, generated)
        self.assertLessEqual(generated, datetime.now(timezone.utc))
        # Simulate a prior export without depending on the wall-clock tick.
        older = original.replace(match[1], b"2020-01-01T01:02:03Z", 1)
        page.write_bytes(older)
        self.assertFalse(self.cli("board")["refreshed"])
        self.assertEqual(page.read_bytes(), older)
        note.write_bytes("# 导出\n进展：正在核对。".encode())
        self.assertTrue(self.cli("board")["refreshed"])
        self.assertNotIn(b"2020-01-01T01:02:03Z", page.read_bytes())

    def test_optional_export_only_writes_an_existing_board_when_contents_change(self):
        (self.root / ".git").mkdir()
        plan = "# 订单工具\n## 查询\n清空后保留原顺序。\n## 导出\n给财务 CSV。"
        note = self.note("goals/orders.md", plan)
        self.assertFalse(self.cli("board", "--if-present")["refreshed"])
        self.assertFalse((self.root / ".git/agent-loop").exists())
        page, initial = self.board()
        self.assertEqual([t["state"] for t in initial["tasks"]], ["待推进", "待推进"])
        os.utime(page, (1700000000, 1700000000))
        stamp = page.stat().st_mtime_ns
        result = self.cli("board", "--if-present")
        self.assertFalse(result["refreshed"])
        self.assertEqual(result["board"], str(page))
        explicit = self.cli("board", "--view", "tasks")
        self.assertFalse(explicit["refreshed"])
        self.assertEqual(explicit["url"], page.as_uri() + "#tasks")
        self.assertEqual(page.stat().st_mtime_ns, stamp)

        def refresh(text):
            note.write_bytes(text.encode())
            update = self.cli("board", "--if-present")
            self.assertTrue(update["refreshed"])
            self.assertEqual(update["board"], str(page))
            self.assertEqual(note.read_bytes(), text.encode())
            return self.read_page(page)

        start = refresh(plan.replace("清空后保留原顺序。", "进展：正在复现空查询丢序。"))
        self.assertEqual([t["state"] for t in start["tasks"]], ["有进展", "待推进"])
        partial = "# 订单工具\n## 查询\n已核验：清空后原顺序不变。\n## 导出\n进展：已写出 CSV。\n下一步：对照中文名称。"
        middle = refresh(partial)
        self.assertEqual([t["state"] for t in middle["tasks"]], ["已核验", "有进展"])
        self.assertEqual(middle["tasks"][1]["next"], "对照中文名称。")
        delivery = "# 订单工具\n已交付：查询与导出核对通过。\n## 查询\n已核验：清空保序。\n## 导出\n已核验：中文列回读一致。"
        final = refresh(delivery)
        self.assertEqual(final["needs"][0]["state"], "已交付")
        self.assertEqual([t["state"] for t in final["tasks"]], ["已核验", "已核验"])
        self.assertFalse(final["tasks"][1]["next"])
        self.assertEqual(len(list(self.memory.rglob("*.md"))), 1)

    def test_unrelated_goals_and_free_prose_coexist_without_a_state_protocol(self):
        old = self.note("goals/subtitles.md", "# 字幕\n旧标签：waiting-for-editor\n## 翻译\n下一步：等英文稿。")
        self.note("goals/orders.md", "# 报表\n## 姓名\n无需编号。\n## 日期\n")
        before = old.read_bytes()
        result = self.cli("start")
        self.assertEqual({g["title"] for g in result["goals"]}, {"字幕", "报表"})
        self.assertNotIn("next", result)
        self.assertEqual(len(self.cli("check")["tasks"]), 3)
        self.assertEqual(old.read_bytes(), before)
        self.assertEqual({p.name for p in self.memory.iterdir()}, {"goals"})

    def test_direct_note_correction_changes_the_view_without_reporting_transitions(self):
        key = "goals/cut.md"
        file = self.note(key, "# 放映版\n已交付：旧记录\n## 短片\n已核验：声画完整\n")
        page, first = self.board()
        self.assertEqual(first["tasks"][0]["state"], "已核验")
        actual = "# 放映版\n旧片无声。\n## 短片\n进展：在重剪。\n下一步：补音频。"
        file.write_bytes(actual.encode())
        self.cli("board", "--if-present")
        self.assertIn("补音频", page.read_text(encoding="utf-8"))
        self.assertNotIn("声画完整", page.read_text(encoding="utf-8"))
        self.assertEqual(file.read_bytes(), actual.encode())
        self.assertEqual(self.cli("check")["tasks"][0]["state"], "有进展")
        self.note(key, "# 放映版\nDelivered: 两秒成片\n## 短片\nVerified: 60 帧与音轨一致。")
        _, after = self.board()
        self.assertEqual(after["needs"][0]["state"], "已交付")
        self.assertEqual(after["tasks"][0]["proof"], "60 帧与音轨一致。")

    def test_a_plan_or_dependency_is_not_evidence_of_work_in_progress(self):
        self.note("goals/i.md", "# 邀请\n## 界面\n先取得项目批准。\n## 邮件\n下一步：等文案。")
        _, data = self.board()
        self.assertEqual({row["state"] for row in data["tasks"] + data["needs"]}, {"待推进"})
        self.note("goals/i.md", "# 邀请\n## 界面\n进展：正在试排。\n## 邮件\n下一步：等文案。")
        _, data = self.board()
        self.assertEqual([t["state"] for t in data["tasks"]], ["有进展", "待推进"])
        self.assertEqual(data["needs"][0]["state"], "有进展")

    def test_open_followup_keeps_previous_delivery_as_history(self):
        note = self.note("goals/finance.md", "# 月报\n已交付：上月样本已核对。\n"
                         "## 本月样本\n下一步：等待财务原件。\n## 日期\n已核验：日期正确。")
        before = note.read_bytes()
        _, data = self.board()
        self.assertEqual(data["needs"][0]["state"], "有进展")
        self.assertEqual(data["needs"][0]["handoff"]["summary"], "上月样本已核对。")
        self.assertEqual([t["state"] for t in data["tasks"]], ["待推进", "已核验"])
        self.assertEqual(note.read_bytes(), before)
        self.assertEqual(self.cli("check")["needs"][0]["state"], "有进展")
        for hint, state in [("进展：对照财务原件。", "有进展"), ("已核验：已对照财务原件。", "已交付")]:
            note.write_bytes(before.replace("下一步：等待财务原件。".encode(), hint.encode()))
            self.assertEqual(self.cli("check")["needs"][0]["state"], state)

    def test_one_task_keeps_all_current_checks_apart_from_later_work(self):
        file = self.note("goals/ui.md", """# 权限原型
## 成员菜单
已核验：管理员入口正确。
Verified: 只读菜单正确。
下一步：正式报表尚未提供。
Next: 实屏复核。
### 后续工作
另期接入分页。
### 变更记录
下一步：旧稿复查。
""")
        _, board = self.board()
        task_id = board["tasks"][0]["id"]
        for model in (board, self.cli("check")):
            task, = model["tasks"]
            self.assertEqual(task["state"], "有进展")
            self.assertEqual(task["next"].splitlines(), ["实屏复核。", "正式报表尚未提供。"])
            self.assertEqual(task["proof"].splitlines(), ["只读菜单正确。", "管理员入口正确。"])
        self.assertEqual(board["tasks"][0]["document"]["next"], task["next"])
        text = file.read_text(encoding="utf-8")
        file.write_text(text.replace("下一步：正式报表尚未提供。\nNext: 实屏复核。",
                                     "已核验：实屏和正式报表均已对照。"), encoding="utf-8")
        finished, = self.board()[1]["tasks"]
        self.assertEqual((finished["id"], finished["state"], finished["next"]), (task_id, "已核验", ""))
        self.assertIn("另期接入分页", finished["document"]["body"])

    def test_goal_history_cannot_finish_or_reopen_current_work(self):
        source = self.note("goals/report.md", """# 本月报告
已交付：本月报告。
### 变更记录
- 已交付：上月报告。
- 下一步：等待原件。

## 核对
进展：核对新样本。
### 变更记录
#### 旧检查
- 已核验：旧样本一致。
- 密钥：HIDDEN

## 发布说明
已核验：已对照实际输出。
### History
- Progress: rewriting
- Next: check with product

## 变更记录
### History
- Verified: superseded
### 当前核对
已核验：日期与来源一致。
""")
        original = source.read_bytes()
        page, data = self.board()
        for model in (data, self.cli("check")):
            goal = model["needs"][0]
            self.assertEqual((goal["handoff"]["summary"], goal["next"]), ("本月报告。", ""))
            first, second, third = model["tasks"]
            self.assertEqual((first["state"], first["proof"]), ("有进展", ""))
            self.assertEqual((second["state"], second["next"]), ("已核验", ""))
            self.assertEqual((third["title"], third["proof"]), ("变更记录", "日期与来源一致。"))
        self.assertIn("旧样本一致。", data["tasks"][0]["document"]["history"])
        self.assertIn("Next: check with product", data["tasks"][1]["document"]["history"])
        self.assertNotIn("旧样本一致。", data["tasks"][0]["document"]["body"])
        self.assertEqual(data["needs"][0]["document"]["body"], "")
        self.assertNotIn("HIDDEN", page.read_text(encoding="utf-8"))
        self.assertEqual(source.read_bytes(), original)

    def test_history_heading_variants_keep_old_evidence_out_of_current_results(self):
        self.note("goals/report.md", """# 本月报告
## 核对
进展：正在核对本月数据。
### 变更记录 ###
- 已核验：上月数据一致。
## 来源
已核验：本月原件齐全。
### 历史记录
- 下一步：等待上月原件。
## 日期
   ### HISTORY ##
- Verified: obsolete
### History#
下一步：核对本月日期。
""")
        self.note("memory/report.md", """# 取数范围
按收银日期核对。
  ## 变更记录 ##
- 2026-12-10 不再按上传日期核对。
## 历史记录
- 2026-12-11 补查跨日重传。
## History#
2026-12-12 示例日期
""")
        _, board = self.board()
        for model in (board, self.cli("check")):
            first, second, third = model["tasks"]
            self.assertEqual((first["state"], first["proof"]), ("有进展", ""))
            self.assertEqual((second["state"], second["next"]), ("已核验", ""))
            self.assertEqual((third["proof"], third["next"]), ("", "核对本月日期。"))
            memory = model["memory"][0]
            self.assertEqual(memory["history"], [["2026-12-10", "不再按上传日期核对。"],
                                                  ["2026-12-11", "补查跨日重传。"]])
            self.assertIn("示例日期", memory["desc"])
        self.assertIn("上月数据一致。", board["tasks"][0]["document"]["history"])

    def test_history_uses_original_headings_even_if_the_reader_redacts_them(self):
        self.note("goals/review.md", """# 本期核对
## 权限
已核验：已看过原型。
下一步：实屏复查。
### 历史记录
#### 早期版本
旧稿。
### 令牌：HIDDEN_VALUE
本期的公开说明。
### [History](other.txt)
链接标题后也是当前说明。
### 后续工作
正式接入时验证服务端。
""")
        page, board = self.board()
        task, = board["tasks"]
        self.assertEqual((task["state"], task["next"]), ("有进展", "实屏复查。"))
        self.assertEqual(task["document"]["history"], "#### 早期版本\n旧稿。")
        for text in ("本期的公开说明", "链接标题后也是当前说明", "正式接入时验证服务端"):
            self.assertIn(text, task["document"]["body"])
        self.assertNotIn("HIDDEN_VALUE", page.read_text(encoding="utf-8"))

    def test_indented_task_after_history_keeps_its_own_evidence_and_links(self):
        self.note("goals/admissions.md", """  # 入场 #
## 人数
进展：发现漏人，待复核。
### 历史记录
已核验：上月人数正确。
  ## 明细 ##
已核验：本月明细正确。
见[编号规则](../memory/ticket.md)。

    ## 代码示例
    已核验：示例而已。

   ## 窗口#
下一步：现场试用。
""")
        self.note("memory/ticket.md", " # 编号规则 #")
        _, board = self.board()
        for model in (board, self.cli("check")):
            self.assertEqual([t["title"] for t in model["tasks"]], ["人数", "明细", "窗口#"])
            first, second, third = model["tasks"]
            self.assertEqual((first["state"], first["proof"]), ("有进展", ""))
            self.assertEqual(second["proof"], "本月明细正确。")
            self.assertEqual(third["next"], "现场试用。")
            self.assertEqual(model["needs"][0]["title"], "入场")
            self.assertEqual(model["memory"][0]["name"], "编号规则")
            self.assertEqual(model["memory"][0]["uses"], [second["id"]])

    def test_later_progress_can_reopen_a_verified_task_without_discarding_evidence(self):
        prior = "# 导出\n已交付：上月已交。\n## 检查\n已核验：上月无差异。\n"
        resumed = prior + "进展：正在核对本月样本。\n"
        note = self.note("goals/report.md", resumed)
        _, data = self.board()
        self.assertEqual(data["tasks"][0]["proof"], "上月无差异。")
        self.assertEqual(data["tasks"][0]["state"], "有进展")
        self.assertEqual(data["needs"][0]["state"], "有进展")
        note.write_bytes((resumed + "已核验：本月也无差异。\n").encode())
        self.assertEqual(self.cli("check")["tasks"][0]["state"], "已核验")

    def test_redaction_keeps_resumed_work_open_without_disclosing_details(self):
        note = self.note("goals/monthly.md", "# 月报\n已交付：上月已交。\n"
                         "## 本月\n已核验：上月无差异。\n进展：核对 /Users/person/private 样本。\n"
                         "## 参考\nVerified: Prior month\nProgress: waiting for https://example.org/private\n"
                         "## 完成\n进展：核对 /home/me/private\n已核验：本月无差异。\n"
                         "## 示例\n已核验：样例正确。\n`进展：核对 /home/me/private`\n")
        before = note.read_bytes()
        page, board = self.board()
        for model in (board, self.cli("check")):
            self.assertEqual(model["needs"][0]["state"], "有进展")
            self.assertEqual([t["state"] for t in model["tasks"]], ["有进展", "有进展", "已核验", "已核验"])
            self.assertEqual(model["tasks"][0]["proof"], "上月无差异。")
            self.assertNotIn("/private", json.dumps(model))
        self.assertNotIn("/private", page.read_text(encoding="utf-8"))
        self.assertEqual(note.read_bytes(), before)
        note.write_text("# 月报\n已交付：上月已交。\n进展：核对 /Users/person/private\n", encoding="utf-8")
        self.assertEqual(self.cli("check")["needs"][0]["state"], "有进展")

    def test_graph_tracks_explicit_links_only_and_repair_is_local(self):
        self.note("goals/a.md", "# A\n## 查询\n按[规则](../memory/order%20rules.md)。\n## 另一项\n")
        self.note("memory/order rules.md", "# 空查询\n来源是[说明](../goals/a.md)和[设计](why.md)。")
        result = self.cli("tidy")
        self.assertEqual(len(result["changes"]), 1)
        self.assertFalse((self.memory / "memory/why.md").exists())
        self.note("memory/why.md", "# 设计\n需要保留已选行。")
        _, data = self.board()
        rule, = self.cli("check", "--memory", "空查询")["memory"]
        self.assertEqual(rule["uses"], [data["tasks"][0]["id"]])
        self.assertEqual(data["changes"], [])
        reason = next(note for note in data["memory"] if note["name"] == "设计")
        self.assertCountEqual(rule["origin"], [data["needs"][0]["id"], reason["id"]])

    def test_memory_search_distinguishes_a_table_from_an_old_mention(self):
        self.note("memory/desk.md", "# 对账\n按交接名单核对。\n## 变更记录\n"
                  "- 2026-11-01 K-17 和 K-18 都延时交班。\n")
        self.note("memory/staff.md", "# 交接名单\n| 柜台 | 时间 |\n| --- | --- |\n| K-17 | 04:00 |\n")
        self.note("memory/other.md", "# 其他\n不相关。\n")
        result = self.cli("check", "--memory", "k-17")
        rows = {r["ref"]: r for r in result["memory"]}
        self.assertEqual(set(rows), {"staff", "desk"})
        self.assertEqual(rows["desk"]["matched_in"], ["history"])
        self.assertEqual(rows["staff"]["matched_in"], ["body"])
        self.assertNotIn("document", rows["staff"])
        self.assertEqual(result["counts"]["memory"], 3)
        self.assertNotIn("matched_in", self.cli("check")["memory"][0])

    def test_memory_search_finds_late_mentions_without_returning_whole_notes(self):
        note = self.note("memory/late.md", "# 班次\n" + "例行记录。\n" * 12000 +
                         "仅夜市延迟交接。\n## History\n夜市曾在午夜交接。\n")
        before = note.read_bytes(), note.stat().st_mtime_ns
        items = self.cli("check", "--memory", "夜市")["memory"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["matched_in"], ["body", "history"])
        self.assertLessEqual(len(items[0]["desc"]), 1800)
        self.assertNotIn("document", items[0])
        self.assertEqual((note.read_bytes(), note.stat().st_mtime_ns), before)

    def test_memory_search_ignores_hidden_text_and_link_destinations(self):
        self.note("memory/privacy.md", "# 资料\n<!-- opaque -->\n```\nopaque\n```\n"
                  "[说明](../opaque.md)\n| 密码 | 柜台 |\n|---|---|\n| opaque | K |\n"
                  "## 变更记录\n- 2026-12-10 密码：opaque\n")
        self.assertFalse(self.cli("check", "--memory", "opaque")["memory"])

    def test_memory_search_includes_headings_and_unabridged_dated_events(self):
        self.note("memory/rule.md", "# 柜台\n  ## K17 班次 ##\n按签单。\n## 变更记录\n"
                  "- 2026-11-01 K17 一度停用。\n- 2026-12-01 " + "核对。" * 180 + "恢复J8。\n")
        self.assertEqual(self.cli("check", "--memory", "K17")["memory"][0]["matched_in"],
                         ["body", "history"])
        hits = self.cli("check", "--memory", "J8")["memory"]
        self.assertEqual([row["matched_in"] for row in hits], [["history"]])
        self.assertEqual(dict(hits[0]["history"])["2026-12-01"], "核对。" * 160)

    def test_memory_search_preserves_labels_but_excludes_nested_link_targets(self):
        self.note("memory/links.md", "# 资料\n| 柜台 | 资料 |\n|---|---|\n"
                  "| K | [班次](../opaque(1(2)).md) |\n"
                  "| L | [扫描 [旧版]](../opaque-square.md) |\n"
                  "| M | [![图](../opaque(1(2)).png)](../outer.md) |\n\n"
                  "[附注](\n../opaque-mline.md\n)\n[补充\n资料](../opaque-label.md)\n"
                  "[附录](../opaque-title.md \"多行\n说明\")\n")
        self.assertEqual(self.cli("check", "--memory", "opaque")["memory"], [])
        self.assertEqual(self.cli("check", "--memory", "班次")["memory"][0]["matched_in"], ["body"])
        body = self.board()[1]["memory"][0]["document"]["body"]
        self.assertNotIn("opaque", body)
        self.assertIn("扫描 [旧版]", body)
        self.assertIn("附注", body)
        self.assertIn("补充 资料", body)
        self.assertIn("附录", body)

    def test_memory_search_keeps_title_and_legacy_lookups_without_internal_flags(self):
        self.note("memory/shift.md", "# 门店口径\n仅限当地。\n")
        self.note("decisions/ADR-0001.md", "# ADR-0001: 旧单据\nStatus: accepted\n\n## Decision\n旧单据保留。")
        self.assertFalse(self.cli("check", "--memory", "True")["memory"])
        for term, field in [("门店口径", "summary"), ("shift.md", "summary"), ("旧单据", "legacy")]:
            with self.subTest(term=term):
                self.assertEqual([r["matched_in"] for r in self.cli("check", "--memory", term)["memory"]],
                                 [[field]])

    def test_local_evidence_stays_legible_in_the_snapshot(self):
        self.note("goals/search.md", "# 筛选\n## 排序\n已核验：`pytest` 通过，[样例](../../out.csv)顺序正确。")
        _, data = self.board()
        self.assertEqual(data["tasks"][0]["proof"], "pytest 通过，样例顺序正确。")

    def test_runner_commands_stay_private_but_the_observed_result_is_visible(self):
        self.note("goals/report.md", "# 清单\n## 导出\nnpm run check -- HIDDEN_INPUT\n"
                  "进展：`pnpm run test HIDDEN_RUN`\npytest -q HIDDEN_PATH\n"
                  "已核验：`pytest` 通过。")
        page, model = self.board()
        self.assertNotIn("HIDDEN_", page.read_text(encoding="utf-8"))
        self.assertNotIn("HIDDEN_", json.dumps(self.cli("check")))
        self.assertEqual(model["tasks"][0]["proof"], "pytest 通过。")

    def test_reading_view_keeps_structure_without_exporting_private_markdown(self):
        source = self.note("memory/rule.md", """# 角色与协作
首段 **默认** 只读。

## 角色分工
- [x] 查看 `日报`
- [ ] 另行授权

> 按[门店](../goals/report.md)区分。

| 角色 | 范围 |
| --- | --- |
| 访客 | 只读 |
| 密钥 | HIDDEN_CELL |
| 管理员 | 编辑 |

| 账号 | **密码** |
| --- | --- |
| 访客 | HIDDEN_TABLE |

角色 | 账号 | 密钥
--- | --- | ---
访客 | 本地 | HIDDEN_BORDERLESS

| 密码 |
| --- |
| HIDDEN_SINGLE_COLUMN |

> | 账户 | **密钥** |
> | :--- | ---: |
> | 本地 | HIDDEN_QUOTED_TABLE |

## api_key: HIDDEN_HEADING
> `git show HIDDEN_CODE`
- **密码**：HIDDEN_VALUE
![示意图](https://example.org/HIDDEN_IMAGE.png)
[外部文档](https://example.org/HIDDEN_URL)
<!-- HIDDEN_COMMENT -->
```sh
python3 HIDDEN_SCRIPT
```
## 变更记录
- 2026-12-01 形成：只读
""")
        self.note("goals/report.md", """# 日报
**统计范围** 包括所有门店。
已交付：`report.csv`
进展：`python3 HIDDEN_PROGRESS.py`
## 合并
### 检查范围
1. 按日期分组
2. 对照[原件](../memory/rule.md)
已核验：`pytest` 通过。
下一步：`git show HIDDEN_NEXT | more`
## 分发
已核验：python3 HIDDEN_PROOF.py
""")
        before = source.read_bytes()
        page, data = self.board()
        doc = data["memory"][0]["document"]["body"]
        for item in ("**默认**", "\n\n## 角色分工", "- [x] 查看 `日报`", "> 按门店", "| 访客 | 只读 |", "外部文档"):
            self.assertIn(item, doc)
        self.assertNotIn("变更记录", doc)
        self.assertIn("| 访客 | 只读 |\n| 管理员 | 编辑 |", doc)
        self.assertNotIn("HIDDEN_", page.read_text(encoding="utf-8"))
        self.assertEqual(data["needs"][0]["document"]["proof"], "`report.csv`")
        task = data["tasks"][0]
        self.assertEqual(task["document"]["proof"], "`pytest` 通过。")
        self.assertIn("### 检查范围\n1. 按日期分组\n2. 对照原件", task["document"]["body"])
        self.assertNotIn("已核验", task["document"]["body"])
        self.assertEqual(task["state"], "有进展")
        self.assertIn("原始笔记", task["document"]["next"])
        self.assertEqual(data["tasks"][1]["proof"], "")
        self.assertEqual(len(data["memory"][0]["uses"]), 1)
        self.assertNotIn("document", self.cli("check")["memory"][0])
        self.assertEqual(source.read_bytes(), before)

    def test_reader_keeps_long_notes_and_plain_paragraphs_beyond_the_summary(self):
        self.note("memory/long.md", "# 权限\n\n" + "保留原件。\n\n" * 420 + "## 末节\n最后的条件。")
        _, data = self.board()
        item = data["memory"][0]
        self.assertLessEqual(len(item["desc"]), 1800)
        self.assertTrue(item["document"]["body"].endswith("## 末节\n最后的条件。"))

    def test_reader_truncates_only_the_body_and_keeps_later_tasks(self):
        self.note("goals/draft.md", "# 文稿\n" + ("一段内容。\n\n" * 10000) +
                  "\n## 审阅\n下一步：读一遍。\n### History\n" + "旧" * 66000 + "\n### 现稿\n标题已更新。")
        _, data = self.board()
        document = data["needs"][0]["document"]
        self.assertTrue(document["truncated"])
        self.assertLessEqual(len(document["body"]), 65536)
        task = data["tasks"][0]["document"]
        self.assertEqual(task["next"], "读一遍。")
        self.assertIn("标题已更新", task["body"])
        self.assertTrue(task["truncated"])
        self.assertLessEqual(len(task["history"]) + len(task["body"]), 65536)

    def test_examples_and_link_labels_do_not_report_results_or_references(self):
        self.note("goals/a.md", "# 说明\n[已交付：示例](../other.md)\n## 示例\n"
                  "[参考\n已核验：案例](../other.md)\n"
                  "`已核验：参考写法`\n`[样例](../memory/fake.md)`\n"
                  "`[不存在](../memory/missing.md)` 和[实际](../memory/rule.md)\n"
                  "## 检查\n已核验：`pytest` 结果符合要求。\n"
                  "`Next: optional example`\n[下一步：案例](../other.md)")
        self.note("memory/fake.md", "# 示例")
        self.note("memory/rule.md", "# 实际")
        _, data = self.board()
        self.assertFalse(data["needs"][0]["handoff"]["summary"])
        self.assertFalse(data["tasks"][0]["proof"])
        self.assertIn("pytest", data["tasks"][1]["proof"])
        self.assertEqual(data["tasks"][1]["state"], "已核验")
        self.assertFalse(data["tasks"][1]["next"])
        self.assertEqual(data["changes"], [])
        self.assertEqual({n["ref"]: n["uses"] for n in data["memory"]},
                         {"fake": [], "rule": [data["tasks"][0]["id"]]})

    def test_multiline_code_is_not_a_verification_or_source(self):
        note = self.note("goals/doc.md", "# 文档\n## 示例\n说明 `示例\n已核验：示例\n"
                         "[规则](../memory/order.md)\n末行`。\n"
                         "``包装 `代码`\n进展：示例\n[规则](../memory/order.md)``\n"
                         "## 真任务\n已核验：`pytest` 通过，见[规则](../memory/order.md)。")
        self.note("memory/order.md", "# 订单")
        before = note.read_bytes()
        _, data = self.board()
        sample, actual = data["tasks"]
        self.assertEqual(sample["state"], "待推进")
        self.assertFalse(sample["proof"])
        self.assertIn("已核验：示例", sample["document"]["body"])
        self.assertEqual(actual["proof"], "pytest 通过，见规则。")
        self.assertEqual(data["memory"][0]["uses"], [actual["id"]])
        self.assertEqual(note.read_bytes(), before)

    def test_reference_definitions_require_a_valid_destination_and_optional_title(self):
        self.note("goals/doc.md", "# 文档\n## 示例\n[规则][a]\n\n[a]: ../memory/order.md 不是标题\n"
                  "## 实际\n[规则][b]\n\n[b]: ../memory/order.md \"原始规则\"\n")
        self.note("memory/order.md", "# 订单")
        _, data = self.board()
        self.assertEqual(data["memory"][0]["uses"], [data["tasks"][1]["id"]])

    def test_indented_examples_are_neither_work_nor_links(self):
        self.note("goals/readme.md", "# 使用说明\n\n    已交付：仅示例\n\n## 操作\n\n"
                  "\t已核验：示例\n    [示范](../memory/example.md)\n\n## 实际\n已核验：已验证。")
        self.note("memory/example.md", "# 示例规则")
        _, data = self.board()
        self.assertFalse(data["needs"][0]["handoff"]["summary"])
        self.assertEqual([t["proof"] for t in data["tasks"]], ["", "已验证。"])
        self.assertEqual(data["memory"][0]["uses"], [])

    def test_indented_samples_after_thematic_breaks_do_not_claim_work(self):
        self.note("goals/manual.md", "# 文档\n\n***\n    已交付：占位\n\n## 插图\n\n"
                  "  _ _ _\n    已核验：示例\n    [示例](../memory/fake.md)\n"
                  "\n---\n\t进展：仅示例\n\n## 正文\n已核验：已校对。")
        self.note("memory/fake.md", "# 示例")
        for model in (self.cli("check"), self.board()[1]):
            self.assertFalse(model["needs"][0]["handoff"]["summary"])
            self.assertEqual([t["state"] for t in model["tasks"]], ["待推进", "已核验"])
            self.assertEqual(model["memory"][0]["uses"], [])

    def test_fences_in_lists_and_quotes_do_not_hide_tasks_or_create_evidence(self):
        source = self.note("goals/retail.md", "# 零售\n- ~~~markdown\n  已交付：示例\n"
                           "  [伙伴](../memory/partner.md)\n  ~~~\n\n## 账目核对\n"
                           "进展：账目不齐。\n> ```md\n> [伙伴](../memory/partner.md)\n> ```\n"
                           "10. ~~~~\n    ~~~\n    已核验：示例\n    ~~~~\n"
                           "- ```\n  ## 假任务\n  已核验：假凭证\n"
                           "## 实际任务\n已核验：核对通过。\n[伙伴](../memory/partner.md)")
        self.note("memory/partner.md", "# 合作方")
        before = source.read_bytes()
        for model in (self.cli("check"), self.board()[1]):
            self.assertFalse(model["needs"][0]["handoff"]["summary"])
            self.assertEqual([(t["title"], t["state"]) for t in model["tasks"]],
                             [("账目核对", "有进展"), ("实际任务", "已核验")])
            self.assertEqual(model["memory"][0]["uses"], [model["tasks"][1]["id"]])
            self.assertNotIn("假凭证", str(model))
        self.assertEqual(source.read_bytes(), before)

    def test_fences_on_list_continuation_lines_end_with_the_item(self):
        self.note("goals/help.md", "# 帮助\n- 示例\n    ~~~md\n    已交付：仅示例\n    ~~~\n"
                  "## 核对\n- 使用方法\n  ```text\n  已核验：仅示例\n"
                  "## 实际记录\n已核验：已检查。\n")
        for model in (self.cli("check"), self.board()[1]):
            self.assertFalse(model["needs"][0]["handoff"]["summary"])
            self.assertEqual([t["proof"] for t in model["tasks"]], ["", "已检查。"])

    def test_examples_directly_after_indented_headings_remain_examples(self):
        self.note("goals/readme.md", " # 使用说明\n    已交付：仅示例。\n"
                  "  ## 操作\n    已核验：示例。\n"
                  "   ### 说明\n\t已核验：另一示例。\n"
                  "  ## 实际\n### History\n下一步：过期待办。\n###\n已核验：已验证。")
        self.note("memory/guide.md", "# 说明\n  ## 历史记录\n    2026-05-01 示例。\n"
                  "- 2026-06-01 实际变更。\n###\n\t2026-07-01 示例。")
        _, board = self.board()
        for model in (board, self.cli("check")):
            self.assertEqual(model["needs"][0]["handoff"]["summary"], "")
            self.assertEqual([t["proof"] for t in model["tasks"]], ["", "已验证。"])
            self.assertEqual(model["tasks"][1]["next"], "")
            self.assertEqual(model["memory"][0]["history"], [["2026-06-01", "实际变更。"]])

    def test_only_complete_markdown_links_are_task_evidence(self):
        self.note("goals/doc.md", r"""# 说明
## 语法示例
\[示意](../memory/rule.md)
[未闭合](../memory/rule.md
[多余文本](../memory/rule.md INVALID)
## 实际引用
[含标题](../memory/rule.md "来源")
## 带空格的路径
[含空格](<../memory/rule 2.md> '来源')
## 文件名括号
[示例](../memory/rule(3).md)
""")
        for name in ("rule", "rule 2", "rule(3)"):
            self.note(f"memory/{name}.md", "# 说明")
        _, data = self.board()
        uses = {m["ref"]: m["uses"] for m in data["memory"]}
        for n, name in enumerate(("rule", "rule 2", "rule(3)"), 1):
            self.assertEqual(uses[name], [data["tasks"][n]["id"]])
        self.assertEqual(data["changes"], [])

    def test_memory_timeline_only_reports_explicit_safe_dated_changes(self):
        source = self.note("memory/time.md", """# 门店日期
按门店时区分组。
2025-01-02 发货

## 变更记录
- 2026-01-03 形成：按[日报](../goals/report.md)核对。
- 2026-02-30 不存在
- 2026-02-03 修正：以收银时间为准。
- 2026-02-05 密钥：HIDDEN
- 2026-04-04 python3 HIDDEN_FILE.py
- 2026-04-05：`git show HIDDEN_COMMIT`
```text
2026-03-01 失效：示例
```
## 使用范围
仅限直营门店。
""")
        original = source.read_bytes()
        self.note("memory/old.md", "# 旧说明\n2026-01-01 交付订单\n## History\n没有可确认的日期")
        self.note("goals/report.md", "# 日报")
        page, data = self.board()
        new = next(m for m in data["memory"] if m["ref"] == "time")
        old = next(m for m in data["memory"] if m["ref"] == "old")
        self.assertEqual(new["history"], [["2026-01-03", "形成：按日报核对。"], ["2026-02-03", "修正：以收银时间为准。"]])
        self.assertEqual(new["origin"], [data["needs"][0]["id"]])
        self.assertIn("仅限直营门店", new["desc"])
        self.assertNotIn("修正：", new["desc"])
        self.assertTrue(old["date"])
        self.assertEqual(old["history"], [])
        self.assertNotIn("HIDDEN", page.read_text(encoding="utf-8"))
        self.assertEqual(source.read_bytes(), original)

    def test_memory_keeps_undated_history_separate_from_open_questions(self):
        source = self.note("memory/waitlist.md", """# 候补约定
## 留待讨论
提醒渠道待定。

## 变更记录
- 2026-12-15 采用同时邀请。
- 10 月 15 日 整理人误以为顺位邀请已定。
- 2026-02-30 日期有误，待核对。

## 使用范围
仅限工坊。

## History
- 2026-12-16 Checked with the team.
- 密钥：HIDDEN
""")
        original = source.read_bytes()
        page, data = self.board()
        record = data["memory"][0]
        doc = record["document"]["body"]
        self.assertIn("提醒渠道待定。\n\n## 变更记录\n- 10 月 15 日 整理人误以为顺位邀请已定。", doc)
        self.assertIn("2026-02-30 日期有误，待核对。\n\n## 使用范围", doc)
        self.assertNotIn("## History", doc)
        self.assertNotIn("采用同时邀请", doc)
        self.assertEqual(record["history"], [["2026-12-15", "采用同时邀请。"],
                                             ["2026-12-16", "Checked with the team."]])
        self.assertNotIn("HIDDEN", page.read_text(encoding="utf-8"))
        self.assertEqual(source.read_bytes(), original)

    def test_wrapped_reference_captions_are_not_progress(self):
        self.note("goals/a.md", "# 交接\n## 示例\n[参考\n已核验：案例][doc]\n"
                  "## 实际\n已核验：复查原件。\n[提示\n下一步：案例][doc]\n"
                  "## 后续\n[提示\n\n下一步：联系门店][doc]\n\n[doc]: ../memory/rule.md\n")
        self.note("memory/rule.md", "# 规则\n")
        _, data = self.board()
        example, actual, follow = data["tasks"]
        self.assertEqual(example["state"], "待推进")
        self.assertEqual(actual["state"], "已核验")
        self.assertEqual(actual["proof"], "复查原件。")
        self.assertTrue(follow["next"])
        self.assertCountEqual(data["memory"][0]["uses"], [example["id"], actual["id"]])

    def test_reference_style_link_belongs_to_the_task_using_it(self):
        self.note("goals/a.md", "# 筛选\n## 查询\n使用[原顺序][order]。\n## 重置\n独立。\n\n"
                  "[order]: ../memory/sort.md\n[unused]: ../memory/unused.md")
        self.note("memory/sort.md", "# 顺序")
        self.note("memory/unused.md", "# 未引用")
        _, data = self.board()
        self.assertEqual({n["ref"]: n["uses"] for n in data["memory"]},
                         {"sort": [data["tasks"][0]["id"]], "unused": []})

    def test_private_next_step_is_not_lost_or_disclosed(self):
        for marker in ("", "- ", "1. ", "2) "):
            with self.subTest(marker=marker):
                self.note("goals/filter.md", f"# 筛选\n已交付：桌面\n{marker}下一步：核对 /Users/person/private\n"
                          f"## 清空\n已核验：顺序保留\n{marker}`Next:` https://example.org/private\n"
                          f"## 对照\n已核验：本地记录\n{marker}`下一步`：核对 /Users/person/private\n")
                page, data = self.board()
                for row in (data["needs"][0], *data["tasks"]):
                    self.assertTrue(row["next"])
                    self.assertEqual(row["state"], "有进展")
                self.assertNotIn("/private", page.read_text(encoding="utf-8"))

    def test_unreadable_notes_and_examples_do_not_hide_other_work(self):
        self.note("goals/blank.md", "Just prose without fields.")
        self.note("goals/bad.md", b"\xff")
        self.note("goals/a.md", "\ufeff# 样例\r\n<!-- 已交付：假的 -->\r\n~~~\r\n## 假任务\r\n~~~\r\n## 真任务\n")
        _, data = self.board()
        self.assertEqual(len(data["needs"]), 2)
        self.assertEqual([task["title"] for task in data["tasks"]], ["真任务"])
        self.assertTrue(data["warnings"])

    def test_scripts_in_project_text_are_inert_and_the_csp_matches(self):
        self.note("goals/a.md", "# 你好 </script><img onerror=FAIL>\n## 标题 @@JS@@\n")
        self.note("memory/m.md", "# 范围\npassword: EXAMPLE_HIDDEN_VALUE\n仅限编辑部。")
        path, data = self.board()
        html = path.read_text(encoding="utf-8")
        self.assertNotIn("</script><img", html)
        self.assertNotIn("EXAMPLE_HIDDEN_VALUE", html)
        self.assertEqual(data["tasks"][0]["title"], "标题 @@JS@@")
        script = re.search(r"<script>(.*)</script>", html, re.S)[1]
        digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
        self.assertIn("script-src 'sha256-" + digest + "'", html)

    def test_git_snapshot_stays_private_and_does_not_replace_unrelated_files(self):
        (self.root / ".git").mkdir()
        self.note("goals/test.md", "# Goal\n")
        page, _ = self.board()
        self.assertEqual(page.parent, self.root / ".git/agent-loop")
        if os.name == "posix":
            self.assertEqual(page.stat().st_mode & 0o077, 0)
            page.chmod(0o644)
            self.assertTrue(self.cli("board", "--if-present")["refreshed"])
            self.assertEqual(page.stat().st_mode & 0o077, 0)
        page.write_bytes(b"personal HTML")
        self.cli("board", "--if-present", success=False)
        self.cli("board", success=False)
        self.assertEqual(page.read_bytes(), b"personal HTML")

    def test_no_traversal_of_linked_files_or_writable_directories(self):
        outside = self.root.parent / "outside"
        outside.mkdir()
        secret = outside / "private.md"
        secret.write_bytes(b"# DO_NOT_READ")
        self.note("goals/real.md", "# Real\n")
        try:
            (self.memory / "goals/foreign.md").symlink_to(secret)
            (self.memory / ".local").symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("No permission to create symlinks on this host")
        self.assertNotIn("DO_NOT_READ", str(self.cli("check")))
        self.cli("board", success=False)
        self.assertEqual(list(outside.iterdir()), [secret])
