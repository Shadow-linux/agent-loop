"""Exercise a real CLI in empty, shared and imperfect project directories."""
import base64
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
LOOP = ROOT / "scripts/loop.py"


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
        html = page.read_text(encoding="utf-8")
        payload = re.search(r'<script id="board-data" type="application/json">(.*?)</script>', html)
        return page, json.loads(payload[1])


class BoardTests(ProjectTest):
    def test_questions_and_optional_refresh_create_nothing(self):
        for args in (["start"], ["check"], ["tidy"], ["board", "--if-present"]):
            self.cli(*args)
        self.assertEqual(list(self.root.iterdir()), [])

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

    def test_local_evidence_stays_legible_in_the_snapshot(self):
        self.note("goals/search.md", "# 筛选\n## 排序\n已核验：`pytest` 通过，[样例](../../out.csv)顺序正确。")
        _, data = self.board()
        self.assertEqual(data["tasks"][0]["proof"], "pytest 通过，样例顺序正确。")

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
        self.note("goals/draft.md", "# 文稿\n" + ("一段内容。\n\n" * 10000) + "\n## 审阅\n下一步：读一遍。")
        _, data = self.board()
        document = data["needs"][0]["document"]
        self.assertTrue(document["truncated"])
        self.assertLessEqual(len(document["body"]), 65536)
        self.assertEqual(data["tasks"][0]["document"]["next"], "读一遍。")

    def test_examples_and_link_labels_do_not_report_results_or_references(self):
        self.note("goals/a.md", "# 说明\n[已交付：示例](../other.md)\n## 示例\n"
                  "`已核验：参考写法`\n`[样例](../memory/fake.md)`\n"
                  "`[不存在](../memory/missing.md)` 和[实际](../memory/rule.md)\n"
                  "## 检查\n已核验：`pytest` 结果符合要求。")
        self.note("memory/fake.md", "# 示例")
        self.note("memory/rule.md", "# 实际")
        _, data = self.board()
        self.assertFalse(data["needs"][0]["handoff"]["summary"])
        self.assertFalse(data["tasks"][0]["proof"])
        self.assertIn("pytest", data["tasks"][1]["proof"])
        self.assertEqual(data["changes"], [])
        self.assertEqual({n["ref"]: n["uses"] for n in data["memory"]},
                         {"fake": [], "rule": [data["tasks"][0]["id"]]})

    def test_indented_examples_are_neither_work_nor_links(self):
        self.note("goals/readme.md", "# 使用说明\n\n    已交付：仅示例\n\n## 操作\n\n"
                  "\t已核验：示例\n    [示范](../memory/example.md)\n\n## 实际\n已核验：已验证。")
        self.note("memory/example.md", "# 示例规则")
        _, data = self.board()
        self.assertFalse(data["needs"][0]["handoff"]["summary"])
        self.assertEqual([t["proof"] for t in data["tasks"]], ["", "已验证。"])
        self.assertEqual(data["memory"][0]["uses"], [])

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
                          f"## 清空\n已核验：顺序保留\n{marker}`Next:` https://example.org/private\n")
                page, data = self.board()
                for row in (data["needs"][0], data["tasks"][0]):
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
        page.write_bytes(b"personal HTML")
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
