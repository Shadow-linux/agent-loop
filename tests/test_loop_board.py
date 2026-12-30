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


class ProjectLinkTests(ProjectTest):
    def test_indirect_alias_cannot_hide_a_nested_owner_by_returning_to_parent_storage(self):
        middle = self.root / "product"
        (middle / ".git").mkdir(parents=True)
        storage = self.root / "storage"
        (storage / "memory").mkdir(parents=True)
        (storage / "memory/map.md").write_text("# 存储", encoding="utf-8")
        try:
            self.memory.symlink_to("redirect", target_is_directory=True)
        except OSError:
            self.skipTest("No permission to create symlinks on this host")
        # Pass native relative targets to Windows. A broken link must not
        # count as evidence that the project boundary blocked a valid link.
        (self.root / "redirect").symlink_to(Path("product/.agent-loop"), target_is_directory=True)
        (middle / ".agent-loop").symlink_to(Path("../storage"), target_is_directory=True)
        self.assertEqual(self.memory.resolve(strict=True), storage)
        self.assertIn("crosses a nested project", self.cli("start", success=False)["error"])
        self.cli("board", success=False)
        self.assertFalse((storage / ".local").exists())
        (self.root / "redirect").unlink()
        (self.root / "redirect").symlink_to("storage", target_is_directory=True)
        self.assertEqual(self.cli("check")["counts"]["memory"], 1)

    def test_parent_alias_cannot_read_a_child_or_overwrite_its_snapshot(self):
        parent = self.root
        child = parent / "apps/product"
        note = child / "agent-loop/goals/launch.md"
        note.parent.mkdir(parents=True)
        note.write_text("# CHILD_ONLY\n## 不应合并", encoding="utf-8")
        try:
            self.memory.symlink_to((child / "agent-loop").relative_to(parent), target_is_directory=True)
        except OSError:
            self.skipTest("No permission to create symlinks on this host")
        self.assertEqual(self.memory.resolve(strict=True), child / "agent-loop")
        self.root = child
        page, _ = self.board()
        original = page.read_bytes()
        self.root = parent
        for args in (("start",), ("check",), ("tidy",), ("board", "--if-present"), ("board",)):
            with self.subTest(args=args):
                result = self.cli(*args, success=False)
                self.assertIn("crosses a nested project", result["error"])
                self.assertNotIn("CHILD_ONLY", json.dumps(result))
        self.assertEqual(page.read_bytes(), original)
        self.assertEqual(note.read_text(encoding="utf-8"), "# CHILD_ONLY\n## 不应合并")
        (child / "agent-loop").rename(child / "storage")
        (child / "agent-loop").symlink_to("storage", target_is_directory=True)
        self.assertEqual(self.memory.resolve(strict=True), child / "storage")
        self.assertIn("crosses a nested project", self.cli("check", success=False)["error"])
        self.cli("board", "--if-present", success=False)
        self.assertEqual((child / "storage/.local/dashboard.html").read_bytes(), original)
        (parent / ".git").mkdir()
        self.cli("board", success=False)
        self.assertFalse((parent / ".git/agent-loop").exists())

    def test_internal_alias_works_until_it_crosses_an_independent_root(self):
        storage = self.root / "shared/notes"
        (storage / "memory").mkdir(parents=True)
        (storage / "memory/map.md").write_text("# 本项目", encoding="utf-8")
        (storage.parent / "AGENTS.md").write_text("# 本目录排版规则", encoding="utf-8")
        (storage.parent / "agent-loop").write_text("ordinary file", encoding="utf-8")
        try:
            self.memory.symlink_to(storage.relative_to(self.root), target_is_directory=True)
        except OSError:
            self.skipTest("No permission to create symlinks on this host")
        self.assertEqual(self.memory.resolve(strict=True), storage)
        self.assertEqual(self.cli("check")["counts"]["memory"], 1)
        saved, _ = self.board()
        original = saved.read_bytes()
        (storage.parent / ".git").write_text("gitdir: ../elsewhere", encoding="utf-8")
        self.assertIn("crosses a nested project", self.cli("start", success=False)["error"])
        self.cli("board", success=False)
        self.assertEqual(saved.read_bytes(), original)

    def test_only_local_sources_surface_without_following_their_targets(self):
        outer = self.note("memory/projects.md", """# 团队索引
[甲](../../studio%20one/AGENTS.md) · [字幕][captions]
[乙](../../../sibling/agent-loop/goals/print.md)

[captions]: ../../studio%20one/.agent-loop/memory/captions.md#subtitles
""")
        self.note("goals/open.md", "# 准备\n## 校对\n查[印刷](../../shop/agent-loop/memory/check.md#proof)")
        self.note("memory/policy.md", "# 共享\n[政策](../../../.agent-loop/memory/policy.md)")
        self.note("memory/override.md", "# 项目\n[入口](../../client/AGENTS.override.md)")
        child = self.root / "studio one"
        original = outer.read_bytes()
        sources = ["goals/open.md", "memory/override.md", "memory/policy.md", "memory/projects.md"]
        missing = self.cli("start")
        self.assertEqual(missing.get("projectLinkSources"), sources)
        self.assertFalse(child.exists())
        (child / ".agent-loop/memory").mkdir(parents=True)
        (child / ".agent-loop/memory/captions.md").write_text("# NO_IMPORT", encoding="utf-8")
        (child / "AGENTS.md").write_text("DO_NOT_EXECUTE", encoding="utf-8")
        for host in ("codex", "dsh"):
            self.assertEqual(self.cli("start", "--host", host), missing)
            self.assertEqual(self.cli("check", "--host", host).get("projectLinkSources"), sources)
        for opts in (("--memory", "甲"), ("--task", "校对"), ("--history",), ("--collaboration",)):
            self.assertNotIn("projectLinkSources", self.cli("check", *opts))
        page, model = self.board()
        self.assertEqual(model["projectLinkSources"], sources)
        self.assertEqual(len(model["memory"]), 3)
        self.assertEqual(len(model["tasks"]), 1)
        self.assertFalse(model["relations"] or model["changes"] or model["warnings"])
        self.assertEqual(outer.read_bytes(), original)
        self.assertFalse((child / ".agent-loop/.local").exists())
        for value in (json.dumps(missing), page.read_text(encoding="utf-8")):
            for hidden in ("NO_IMPORT", "DO_NOT_EXECUTE", "studio%20one", "sibling/", "captions.md"):
                self.assertNotIn(hidden, value)

    def test_local_private_and_unrelated_links_do_not_announce_a_project(self):
        self.note("memory/index.md", """# 约定
[本项目](../../AGENTS.md) [本项目约定](../../.agent-loop/memory/index.md)
[本项目目录](../../agent-loop/goals/free.md) [设计](../../docs/guide.md)
[本地](../goals/order.md) [文档](https://example.org/AGENTS.md)
[异地](/tmp/other/AGENTS.md) [示例](file:///tmp/elsewhere/AGENTS.md)
[图片](../../photos/cat.jpg)
""")
        self.note("goals/order.md", "# 订单\n[来源](../memory/index.md)")
        self.note("memory/private.md", "# 密钥\npassword=HIDE [甲](../../client/AGENTS.md)")
        self.note("memory/example.md", "# 示例\n~~~\n[甲](../../client/AGENTS.md)\n~~~")
        self.assertNotIn("projectLinkSources", self.cli("start"))
        self.assertNotIn("projectLinkSources", self.cli("check"))
        _, model = self.board()
        self.assertNotIn("projectLinkSources", model)
        self.assertEqual(model["needs"][0]["linkedMemory"], ["memory/index.md"])

    def test_titles_wrapped_images_and_reference_definitions_keep_destinations_private(self):
        self.note("goals/title.md", "# 提醒\n## [约定](../../otherteam/AGENTS.md)\n查验")
        self.note("goals/reference.md", "# 引用\n[设计][r]\n\n[r]:\n  ../../otherteam/AGENTS.md")
        self.note("memory/quoted.md", "# 转述\n> [设计][r]\n>\n> [r]: ../../otherteam/AGENTS.md")
        self.note("memory/picture.md", "# 看图\n[![图](logo.png)](../../otherteam/AGENTS.md)")
        self.note("memory/wrapped.md", "# 看图\n[![图](logo.png)][r]\n\n[r]: ../../otherteam/AGENTS.md")
        self.note("memory/labels.md", "# 目录\n[详情 [约定 [二]]](../../otherteam/AGENTS.md)")
        sources = ["goals/reference.md", "goals/title.md",
                   "memory/labels.md", "memory/picture.md", "memory/quoted.md", "memory/wrapped.md"]
        _, model = self.board()
        for view in (self.cli("start"), self.cli("check"), model):
            self.assertEqual(view.get("projectLinkSources"), sources)
            self.assertNotIn("otherteam", json.dumps(view))

    def test_incomplete_reference_cannot_swallow_a_follow_up(self):
        self.note("goals/open.md", "# 订单\n## 导出\n已核验：初检。\n[核对]:\n下一步：确认签字。\n"
                  "## 发票\n已核验：样本。\n\n[rule]:\nNext:review.md\n"
                  "## 录音\n已核验：音轨通过。\n[QA]:\n进展：当前缺人声。\n")
        brief = self.cli("start")["goals"][0]["openTasks"]
        for tasks in (brief, self.cli("check")["tasks"], self.board()[1]["tasks"]):
            self.assertEqual([row.get("next", "") for row in tasks], ["确认签字。", "review.md", ""])
            self.assertTrue(all(row.get("state", "有进展") == "有进展" for row in tasks))

    def test_image_as_a_link_label_contributes_only_the_outer_reference(self):
        self.note("memory/local.md", "# 本地")
        self.note("goals/image.md", "# 发布\n## 外链\n[![图][logo]][r]\n\n[logo]: ../memory/local.md\n"
                  "[r]: ../../otherteam/AGENTS.md")
        self.note("memory/quote.md", "# 说明\n> [剪\n> 辑][r]\n>\n> [r]: ../../otherteam/AGENTS.md")
        self.note("memory/prefix.md", "# 说明\n\\![入口](../../otherteam/AGENTS.md)")
        model = self.cli("check")
        self.assertFalse(model["tasks"][0].get("linkedMemory"))
        self.assertEqual(model.get("projectLinkSources"), ["goals/image.md", "memory/prefix.md", "memory/quote.md"])

    def test_private_definitions_never_contribute_relationships_or_path_hints(self):
        self.note("memory/hidden.md", "# 项目\n- 密码：\n  [a]:\n    ../goals/hidden.md\n"
                  "  [b]: ../../otherteam/AGENTS.md\n  [c]: ../goals/open.md\n\n查[甲][a] [乙][b] [丙][c]")
        self.note("goals/open.md", "# 开放")
        for view in (self.cli("check"), self.board()[1]):
            self.assertNotIn("projectLinkSources", view)
            self.assertFalse(view["memory"][0]["origin"])
            self.assertNotIn("otherteam", json.dumps(view))
        self.assertEqual(self.cli("tidy")["changes"], [])

    def test_historical_summaries_keep_captions_without_destination(self):
        for link in ("[工作室](../../otherteam/AGENTS.md)", "[工作室](\n../../otherteam/AGENTS.md)",
                     "[工作室][r]\n\n[r]: ../../otherteam/AGENTS.md"):
            with self.subTest(link=link):
                self.note("decisions/old.md", "# ADR-0108: 现场复核\nStatus: accepted\n\n## Decision\n"
                          "需负责人签字。参见" + link)
                for view in (self.cli("check", "--history"), self.board()[1]):
                    self.assertIn("工作室", view["memory"][0]["desc"])
                    self.assertNotIn("otherteam", json.dumps(view))
                    self.assertNotIn("projectLinkSources", view)

    def test_multiline_reference_title_never_hides_work_or_exposes_a_path(self):
        self.note("goals/x.md", "# 检查\n## 应用\n[团队][r]\n\n[r]: ../../otherteam/AGENTS.md \"原始\n标题\"\n"
                  "下一步：仍需确认。")
        for view in (self.cli("check"), self.board()[1]):
            self.assertNotIn("otherteam", json.dumps(view))
            self.assertEqual(view["tasks"][0]["next"], "仍需确认。")

    def test_container_links_stay_local_without_fabricating_references(self):
        self.note("goals/doc.md", "# 提醒\n## 检查\n![封面](assets/[索引](../memory/rule.md))\n"
                  "[无效引用][r]\n\n[r]:\n> ../memory/rule.md")
        self.note("memory/rule.md", "# 本地\n没有引用。")
        self.note("memory/quote.md", "# 回顾\n> [剪辑](\n>   ../../otherteam/AGENTS.md)")
        self.note("memory/split.md", "# 多行\n> [剪\n> 辑](../../otherteam/AGENTS.md)")
        self.note("memory/ref.md", "# 索引\n> [剪辑][r]\n>\n>   [r]: ../../otherteam/AGENTS.md")
        self.note("memory/list.md", "# 清单\n- [剪辑][r]\n\n- [r]: ../../otherteam/AGENTS.md")
        self.note("memory/mixed.md", "# 清单\n- > [剪辑](\n  > ../../otherteam/AGENTS.md\n  > \"依据\")")
        for view in (self.cli("check"), self.board()[1]):
            self.assertFalse(view["tasks"][0].get("linkedMemory"))
            self.assertEqual(view.get("projectLinkSources"), ["memory/list.md", "memory/mixed.md",
                                                              "memory/quote.md", "memory/ref.md", "memory/split.md"])
            self.assertNotIn("otherteam", json.dumps(view))

    def test_images_private_continuations_and_round_trips_are_not_project_links(self):
        self.note("memory/picture.md", "# 图\n![图](../../team/AGENTS.md)\n![图][r]\n\n[r]: ../../team/AGENTS.md")
        self.note("memory/query.md", "# 参照\n[部门\n密码：NEVER](../../team/AGENTS.md)")
        self.note("memory/home.md", "# 本地\n[本地](../../../中文%20空间%20%231/AGENTS.md)")
        self.note("memory/note.md", "# 指南\n[说明](../../.agent-loop/memory/AGENTS.md)")
        _, model = self.board()
        for view in (self.cli("start"), self.cli("check"), model):
            self.assertNotIn("projectLinkSources", view)
            self.assertNotIn("NEVER", json.dumps(view))

    def test_legacy_entry_and_current_notebook_keep_their_own_preferences(self):
        self.note("memory/map.md", "# 指路\n[产品](../../apps/first/.agent-loop/goals/launch.md)")
        self.memory.rename(self.root / "agent-loop")
        sub = self.root / "apps/first"
        (sub / ".agent-loop/goals").mkdir(parents=True)
        (sub / ".agent-loop/goals/launch.md").write_text("# 试用\n## 取消", encoding="utf-8")
        guide = (LOOP.parents[1] / "templates/root-AGENTS.md").read_text(encoding="utf-8")
        (self.root / "AGENTS.md").write_text(guide, encoding="utf-8")
        (sub / "AGENTS.md").write_text(guide.replace("collaboration: off", "collaboration: on"), encoding="utf-8")
        start = self.cli("start")
        self.assertEqual(start.get("projectLinkSources"), ["memory/map.md"])
        self.assertFalse(start["goals"])
        self.assertEqual(start["collaboration"]["mode"], "off")
        self.root = sub
        local = self.cli("start")
        self.assertNotIn("projectLinkSources", local)
        self.assertEqual(local["collaboration"]["mode"], "on")
        self.assertEqual(local["goals"][0]["openTasks"][0]["title"], "取消")


class ManagedProjectTests(ProjectTest):
    def test_managed_section_inherits_the_parent_heading_until_the_next_title(self):
        self.note("memory/team.md", """# 示例
## 管理子项目
- 管理子项目 [演示](../../demo/AGENTS.md)
# 候选项目
## 子项目管理
- 管理子项目 [待选](../../maybe/AGENTS.md)
# History
## Managed projects
- 管理子项目 [已移除](../../old/AGENTS.md)
# 项目索引
## 管理子项目
- 管理子项目 [正式](../../active/AGENTS.md)
- 管理子项目 [章节引用](../../guide/.agent-loop/memory/intro.md#概述)
""")
        for result in (self.cli("start"), self.cli("check"), self.board()[1]):
            self.assertEqual(result.get("managedProjects"), [{"name": "正式", "source": "memory/team.md"}])

    def test_section_boundaries_keep_proposals_out_and_public_names_do_not_expose_paths(self):
        self.note("memory/team.md", """# 组合
- 管理子项目 [原项目](../../first/AGENTS.md)
- 管理子项目 [../../sensitive-folder/AGENTS.md](../../internal/AGENTS.md)
## 示例
- 管理子项目 [样本](../../demo/AGENTS.md)
## 建议
- 管理子项目 [暂定](../../future/AGENTS.md)
## 候选项目
- 管理子项目 [可能](../../perhaps/AGENTS.md)
## 管理子项目
- 管理子项目 [确定](../../confirmed/AGENTS.md)
### 尚未纳入
- 管理子项目 [备选](../../maybe/AGENTS.md)
""")
        self.note("memory/sample.md", "# 示例\n- 管理子项目 [演示](../../demo/AGENTS.md)")
        for result in (self.cli("start"), self.cli("check"), self.board()[1]):
            self.assertEqual(result["managedProjects"], [
                {"name": "原项目", "source": "memory/team.md"},
                {"name": "确定", "source": "memory/team.md"}])
            self.assertNotIn("sensitive-folder", str(result))

    def test_wrapped_definitions_and_nested_link_labels_conceal_the_destination(self):
        self.note("memory/ref.md", "# 参考\n[甲][r]\n\n- > [r]: ../../deepwork/AGENTS.md\n")
        self.note("memory/aside.md", "# 细节\n[甲 [乙 [丙 [丁]]]](../../deepwork/AGENTS.md)\n")
        for result in (self.cli("start"), self.cli("check"), self.board()[1]):
            self.assertNotIn("deepwork", str(result))
            self.assertEqual(result.get("projectLinkSources"), ["memory/aside.md", "memory/ref.md"])

    def test_folded_links_are_not_relations_or_cleanup_suggestions(self):
        self.note("memory/aa.md", "# 来源")
        self.note("goals/plan.md", "# 计划\n## 设计\n<details>\n<summary>示例</summary>\n\n"
                  "[示范](../memory/aa.md)\n[未知](../memory/missing.md)\n"
                  "[外部](../../lower/AGENTS.md)\n</details>\n")
        for result in (self.cli("check"), self.board()[1]):
            self.assertNotIn("projectLinkSources", result)
            self.assertFalse(result["memory"][0]["uses"])
            self.assertFalse(result.get("changes"))
        self.assertFalse(self.cli("tidy")["changes"])

    def test_deep_captions_cannot_expose_the_destination_or_hide_the_following_field(self):
        caption = "[小节 " * 32 + "说明" + "]" * 32
        self.note("goals/plan.md", "# 计划\n## 说明\n" + caption +
                  '(../../private-destination/box(2)/AGENTS.md "参考")\n下一步：复查标题。\n')
        for result in (self.cli("check"), self.board()[1]):
            self.assertNotIn("private-destination", str(result))
            self.assertEqual(result["tasks"][0]["next"], "复查标题。")
            self.assertIn("说明", str(result))

    def test_explicit_local_records_are_one_way_and_do_not_fetch_or_export_destinations(self):
        path = self.note("memory/portfolio.md", """# 工作室
- 管理子项目 [甲组](../../products/red%20box%23a/AGENTS.md)
- 管理子项目 [重复入口](../../products/red%20box%23a/.agent-loop/memory/rules.md)
- 管理子项目 [乙组](../../another/agent-loop/goals/bill.md)
- 管理子项目 [丙组](../../extra/AGENTS.override.md)
- [仅参考](../../other/AGENTS.md)
""")
        before = path.read_bytes()
        managed = [dict(name=name, source="memory/portfolio.md") for name in ("甲组", "乙组", "丙组")]
        missing = self.cli("start")
        self.assertEqual(missing.get("managedProjects"), managed)
        child = self.root / "products/red box#a"
        self.assertFalse(child.exists())
        (child / ".agent-loop/memory").mkdir(parents=True)
        (child / "AGENTS.md").write_text("CHILD_ONLY_RULE", encoding="utf-8")
        (child / ".agent-loop/memory/rules.md").write_text(
            "# CHILD_ONLY_MEMORY\n- 管理子项目 [上级](../../../../AGENTS.md)", encoding="utf-8")
        for host in ("codex", "dsh"):
            self.assertEqual(missing, self.cli("start", "--host", host))
            self.assertEqual(self.cli("check", "--host", host).get("managedProjects"), managed)
        for opts in (("--task", "甲"), ("--memory", "甲"), ("--history",), ("--collaboration",)):
            self.assertNotIn("managedProjects", self.cli("check", *opts))
        self.assertNotIn("managedProjects", self.cli("tidy"))
        page, model = self.board()
        self.assertEqual(model.get("managedProjects"), managed)
        self.assertEqual(model["projectLinkSources"], ["memory/portfolio.md"])
        for secret in ("CHILD_ONLY", "red%20box", "red box", "another/", "extra/"):
            self.assertNotIn(secret, page.read_text(encoding="utf-8"))
            self.assertNotIn(secret, str(missing))
        self.assertEqual(before, path.read_bytes())
        self.assertFalse((child / ".agent-loop/.local").exists())
        self.root = child
        self.assertNotIn("managedProjects", self.cli("start"))

    def test_normal_links_examples_history_and_non_children_are_not_commands(self):
        record = "- 管理子项目 [示例](../../shop/AGENTS.md)"
        self.note("goals/future.md", "# 以后\n" + record)
        self.note("memory/map.md", f"""# 索引
[管理子项目](../../product/AGENTS.md)
> {record}
    {record}
```md
{record}
```
<!-- {record} -->
- 管理子项目 [password=SECRET](../../apps/AGENTS.md)
- 管理子项目 [本项目](../../AGENTS.md)
- 管理子项目 [上级](../../../AGENTS.md)
- 管理子项目 [邻居](../../../other/AGENTS.md)
- 管理子项目 [越界](../../one/%2e%2e/%2e%2e/other/AGENTS.md)
- 管理子项目 [换行](../../one%0A/AGENTS.md)
- 管理子项目 [路径字段](../../a%5Cb/AGENTS.md)
<details>

{record}

</details>

- 管理子项目 [系统](/else/AGENTS.md)
- 管理子项目 [网页](https://example.org/AGENTS.md)
- 管理子项目 [说明](../../docs/readme.md)
- 管理子项目 [不完整](../../app/AGENTS.md) 待确认
## 变更记录
{record}
""")
        for result in (self.cli("start"), self.cli("check"), self.board()[1]):
            self.assertNotIn("managedProjects", result)
            self.assertIn("projectLinkSources", result)

    def test_same_label_does_not_merge_distinct_children_and_removal_keeps_plain_references(self):
        self.memory = self.root / "agent-loop"
        a = self.note("memory/index.md", "- 管理子项目 [同名](../../a/AGENTS.md)\n")
        b = self.note("memory/else.md", "- 管理子项目 [同名](../../b/AGENTS.md)\n")
        self.assertCountEqual(self.cli("check").get("managedProjects", []), [
            dict(name="同名", source=f"memory/{item.name}") for item in (a, b)])
        for path in (a, b):
            path.write_text(path.read_text(encoding="utf-8").replace("管理子项目 ", ""), encoding="utf-8")
        self.assertNotIn("managedProjects", self.cli("start"))
        self.assertIn("projectLinkSources", self.board()[1])


class RecordTimeTests(ProjectTest):
    def test_creation_dates_pending_work_without_starting_it(self):
        file = self.note("goals/sales.md", """# 日报
创建：2026-12-15 00:30 +08:00
只导出本店。
## 导出
Created: 2026-12-14T09:40:03-07:00
等列名。
## 旧任务
下一步：2027-01-01 00:00 +08:00 收到文件再开始。
""")
        original = file.read_bytes()
        os.utime(file, (1500000000, 1500000000))
        model = self.board()[1]
        goal, = model["needs"]
        new, old = model["tasks"]
        self.assertEqual(goal["createdAt"], "2026-12-14T16:30:00Z")
        self.assertEqual(new["createdAt"], "2026-12-14T16:40:03Z")
        self.assertEqual(goal["date"], new["createdAt"])
        self.assertEqual([goal["state"], new["state"]], ["待推进"] * 2)
        self.assertFalse(model["events"] or old["date"])
        for item in (goal, new, old):
            self.assertNotIn("updatedAt", item)
            self.assertEqual(item["document"]["body"], item["goal"])
        self.assertEqual((goal["goal"], new["goal"]), ("只导出本店。", "等列名。"))
        for host in ("codex", "dsh"):
            start, = self.cli("start", "--host", host)["goals"]
            self.assertEqual(start["createdAt"], goal["createdAt"])
            self.assertEqual(start["openTasks"][0]["createdAt"], new["createdAt"])
            self.assertNotIn("createdAt", start["openTasks"][1])
        self.assertEqual(file.read_bytes(), original)

    def test_own_update_and_children_have_separate_clocks(self):
        self.note("goals/orders.md", """# 订单
创建：2026-12-11 16:00 +08:00
更新：2026-12-11 16:05 +08:00 增加一列。
## 明细
Created: 2026-12-11T08:06Z
Updated: 2026-12-11T08:09Z Include store.
## 校对
Verified: 2026-12-10 23:30 -09:00 合计一致。
进展：2026-12-11 16:12 +08:00 已生成。
已交付：2026-12-11 16:25 +08:00 输出日报。
""")
        result = self.cli("check")
        goal, = result["needs"]
        detail, checked = result["tasks"]
        self.assertEqual(goal["updatedAt"], "2026-12-11T08:05:00Z")
        self.assertNotIn("verifiedAt", goal)
        self.assertEqual(detail["updatedAt"], "2026-12-11T08:09:00Z")
        self.assertEqual(detail["state"], "待推进")
        self.assertEqual(checked["progressAt"], "2026-12-11T08:12:00Z")
        self.assertEqual(checked["deliveredAt"], "2026-12-11T08:25:00Z")
        self.assertEqual(checked["verifiedAt"], "2026-12-11T08:30:00Z")
        self.assertEqual(goal["date"], checked["updatedAt"])
        self.assertEqual(checked["state"], "已核验")
        self.assertEqual(len(self.board()[1]["events"]), 5)

    def test_unordered_legacy_results_cannot_close_dated_work(self):
        self.note("goals/versions.md", """# 改版
进展：2026-12-28 15:30 +08:00 正在修改新版本。
已交付：旧版本。
## 报价
进展：2026-12-28 15:30 +08:00 正在修改新版本。
已核验：旧版已匹配。
## 文档
Delivered: Old English version.
Progress: 2026-12-28T07:30Z Updating.
Delivered: 2026-12-30 08:00 No offset.
Verified: 2026-02-29T13:00Z Bad date.
## 照片
已交付：2026-12-27T07:30Z 新照片。
已核验：2026-12-01 旧照片。
## 旧笔记
进展：初稿。
已核验：2026-12-27 旧稿已确认。
## 隐藏
已核验：2026-12-27T07:30Z 已匹配。
进展：继续修订。
已交付：旧版。
已核验：2026-12-27T09:45Z token=PRIVATE_SAMPLE
已核验：旧证据。
""")
        page, model = self.board()
        self.assertEqual([t["state"] for t in model["tasks"]],
                         ["有进展", "有进展", "已交付", "已核验", "有进展"])
        self.assertFalse(model["needs"][0]["handoff"]["summary"])
        self.assertIn("旧版已匹配", model["tasks"][0]["document"]["history"])
        hidden = model["tasks"][-1]
        self.assertTrue(hidden["proofHidden"])
        self.assertNotIn("verifiedAt", hidden)
        self.assertNotIn("PRIVATE_SAMPLE", page.read_text(encoding="utf-8"))
        self.assertNotIn("09:45", str(model))
        for host in ("codex", "dsh"):
            current, = self.cli("start", "--host", host)["goals"]
            self.assertEqual([r["title"] for r in current["openTasks"]], ["报价", "文档", "隐藏"])
            self.assertFalse(any(r.get("proof") for r in current["openTasks"]))
            self.assertEqual([r["state"] for r in self.cli("check", "--host", host)["tasks"]],
                             [r["state"] for r in model["tasks"]])

    def test_examples_and_private_text_never_supply_dates(self):
        self.note("goals/secret.md", """# 样例
> Created: 2026-12-01T10:00Z

创建：2026-02-30 08:00 +08:00
更新：2026-12-11 16:05 +08:00 git push PRIVATE_SAMPLE
## 旧任务
创建：2026-12-10 12:12
Updated: 2026-12-01T11:00Z
<details>
Created: 2026-12-02T10:00Z
Updated: 2026-12-02T11:00Z example
</details>
### 后续工作
创建：2026-12-31 00:00 +08:00
### 变更记录
更新：2026-12-01 00:00 +08:00 旧稿。
""")
        result = self.board()[1]
        self.assertNotIn("PRIVATE_SAMPLE", str(result))
        self.assertFalse(result["events"])
        for item in result["needs"] + result["tasks"]:
            self.assertNotIn("createdAt", item)
            self.assertNotIn("updatedAt", item)
            self.assertFalse(item["date"])

    def test_decorated_private_actions_hide_both_time_and_text(self):
        self.note("goals/sensitive.md", """# 校对
Updated: 2026-12-28T15:30Z - git push PRIVATE_SAMPLE
更新：2026-12-28 git push PRIVATE_SAMPLE
## 验证
已核验：2026-12-29T15:30Z - git push PRIVATE_SAMPLE
## 上传
Delivered: 2026-12-29 19:30 +08:00 · python3 PRIVATE_SAMPLE
## 校验
Verified: 2026-12-29T15:30Z ：git push PRIVATE_SAMPLE
## 说明
已交付：2026-12-29T15:30Z _git push PRIVATE_SAMPLE_
""")
        self.note("memory/secret.md", """# 规则
## 变更记录
- 2026-12-29T15:30Z 形成：git push [PRIVATE_SAMPLE](../memory/PRIVATE_SAMPLE.md)
- 2026-12-29：git push [PRIVATE_SAMPLE](../memory/PRIVATE_SAMPLE.md)
""")
        data = self.board()[1]
        self.assertFalse(data["events"])
        self.assertTrue(data["tasks"][0]["proofHidden"])
        self.assertEqual([t["state"] for t in data["tasks"]], ["有进展"] * 4)
        self.assertFalse(data["memory"][0]["history"] or self.cli("tidy")["changes"])
        for result in (data, self.cli("start"), self.cli("check")):
            self.assertNotIn("PRIVATE_SAMPLE", str(result))
            self.assertNotIn("15:30", str(result))

    def test_result_needs_more_than_a_date_and_punctuation(self):
        labels = ["已核验", "Delivered", "已交付", "Verified"]
        self.note("goals/pending.md", "# 预览\n" + "".join(
            f"## {label}\nProgress: 2026-12-28T09:00Z 新稿。\n{label}: 2026-12-28T11:00Z {mark}\n"
            for label, mark in zip(labels, ("·", "–", "…", "：—"))))
        model = self.board()[1]
        self.assertEqual([t["state"] for t in model["tasks"]], ["有进展"] * 4)
        self.assertEqual([r["date"] for r in model["events"]], ["2026-12-28T09:00:00Z"] * 4)
        for host in ("codex", "dsh"):
            self.assertEqual([r["title"] for r in self.cli("start", "--host", host)["goals"][0]["openTasks"]], labels)

    def test_fractional_clock_alone_or_with_private_command_is_not_evidence(self):
        self.note("goals/clock.md", "# 校对\n## 预览\nVerified: 2026-12-28T11:00:00.123Z\n"
                  "## 清单\n已核验：2026-12-28T11:00:00.123Z git push PRIVATE_SAMPLE\n")
        model = self.board()[1]
        self.assertEqual([t["state"] for t in model["tasks"]], ["待推进", "有进展"])
        self.assertFalse(model["events"])
        self.assertNotIn("PRIVATE_SAMPLE", str(model))

    def test_hidden_check_keeps_a_separate_legacy_handoff_but_cannot_inherit_proof(self):
        check = "已核验：2026-12-28T09:00Z token=PRIVATE_SAMPLE\n"
        self.note("goals/hand.md", "# 订单\n## 交付\n已交付：导出文件。\n" + check +
                  "## 核验\n" + check + "已核验：旧稿。\n## 继续\n" + check +
                  "进展：2026-12-28T09:30Z 用户新增要求。\n已交付：旧稿。\n")
        rows = self.board()[1]["tasks"]
        self.assertEqual([r["state"] for r in rows], ["已交付", "有进展", "有进展"])
        self.assertEqual(rows[0]["handoff"]["summary"], "导出文件。")
        self.assertTrue(all(r.get("proofHidden") and not r["proof"] for r in rows))
        self.assertNotIn("PRIVATE_SAMPLE", str(rows))

    def test_private_item_preserves_the_fact_of_nested_pending_work(self):
        self.note("goals/nested.md", "# 订单\n已交付：清单。\n## 导出\n已核验：2026-12-20T09:00Z 初稿。\n"
                  "- [x] 密码：已脱敏。\n  - [ ] [PRIVATE_SAMPLE](../memory/private-canary.md)\n")
        for view in (self.cli("check"), self.board()[1]):
            self.assertEqual(view["needs"][0]["state"], "有进展")
            self.assertIn("查看原始笔记", view["tasks"][0]["next"])
            self.assertNotRegex(str(view), "PRIVATE_SAMPLE|private-canary")
        self.assertEqual(len(self.cli("start")["goals"][0]["openTasks"]), 1)

    def test_folded_memory_examples_and_empty_changes_do_not_update_a_note(self):
        self.note("memory/decisions.md", """# 规则
<details>
## 变更记录
- 2099-12-13 09:15 +08:00 填写示例。
</details>
2026-12-27 仅为发货日期。
## 变更记录
- 2026-12-11 真实变化。
<details>
- 2099-12-15 09:15 +08:00 第二个示例。
</details>
- 2026-12-12 09:15 +08:00 —
- 2026-12-13 09:15 +08:00 密码：
  [PRIVATE_SAMPLE](../memory/private-canary.md)
""")
        model = self.board()[1]
        record, = model["memory"]
        self.assertEqual(record["updatedAt"], "2026-12-11")
        self.assertEqual(record["history"], [["2026-12-11", "真实变化。"]])
        self.assertIn("仅为发货日期", record["desc"])
        self.assertNotRegex(str(model), "PRIVATE_SAMPLE|private-canary")

    def test_timestamps_do_not_swallow_pending_work_or_plain_verbs(self):
        prior = "已核验：2026-12-20T09:00Z 已给初稿。\n下一步：\n"
        self.note("goals/followup.md", "# 表单\n" + "".join(
            f"## 任务 {n}\n{prior}{text}\n" for n, text in enumerate((
                "更新：补录门店联系人。", "创建：归档文件。",
                "更新：2026-12-28T11:00Z 追加签字。\n- 等待审批。",
                "Created: 2026-12-19T08:00Z\nSend draft.",
                "Updated: 2026-12-28T11:00Z Added reviewer.\nVerify signature."))))
        tasks = self.board()[1]["tasks"]
        self.assertEqual([r["state"] for r in tasks], ["有进展"] * 5)
        self.assertEqual([r["next"] for r in tasks], [
            "更新：补录门店联系人。", "创建：归档文件。", "等待审批。", "Send draft.", "Verify signature."])
        self.assertEqual(tasks[2]["updatedAt"], "2026-12-28T11:00:00Z")
        self.assertEqual(tasks[3]["createdAt"], "2026-12-19T08:00:00Z")
        self.assertEqual(len(self.cli("start")["goals"][0]["openTasks"]), 5)

    def test_private_continuations_cannot_escape_requirements_or_task_lists(self):
        private = "[PRIVATE_SAMPLE](../memory/private-canary.md)"
        self.note("goals/fold.md", "# 订单\n### 本期要求\n" + "".join(
            f"- [ ] 密码：\n{indent}{label}：2026-12-28T15:31Z {private}\n"
            for label, indent in (("进展", "  "), ("已核验", "  "), ("更新", "\t"), ("下一步", "  "))) +
            "- [x] 能导出。\n## 校对\n下一步：\n- [ ] 密码：\n"
            f"  更新：2026-12-28T15:31Z {private}\n- [ ] 主管签名。\n")
        data = self.board()[1]
        self.assertEqual([r["met"] for r in data["needs"][0]["requirements"]], [None] * 4 + [True])
        self.assertIn("主管签名", data["tasks"][0]["next"])
        for result in (data, self.cli("check"), self.cli("start"), self.cli("tidy")):
            self.assertNotRegex(str(result), "PRIVATE_SAMPLE|private-canary|15:31")

    def test_metadata_does_not_end_or_split_a_requirement(self):
        self.note("memory/visible.md", "# 公开要求\n保留现状。")
        self.note("goals/codes.md", """# 订单号
### 本期要求
更新：2026-12-28T15:30Z 用户补充导出要求。
- 保留前导零，参考[公开说明](../memory/visible.md)。
- [ ] 密码：
  更新：2026-12-28T15:31Z [PRIVATE_SAMPLE](../memory/private-canary.md)
- [x] 能导出。

已交付：2026-12-29T08:20Z 初稿。
""")
        model = self.board()[1]
        goal, = model["needs"]
        self.assertEqual(goal["state"], "有进展")
        self.assertEqual([item["met"] for item in goal["requirements"]], [None, None, True])
        self.assertIn("保留前导零", goal["next"])
        self.assertEqual(goal["linkedMemory"], ["memory/visible.md"])
        self.assertNotIn("PRIVATE_SAMPLE", str(model))
        self.assertNotIn("15:31", str(model))
        self.assertNotIn("private-canary", str(model))
        self.assertFalse(self.cli("tidy")["changes"])

    def test_memory_creation_and_history_stay_independent_of_file_date(self):
        path = self.note("memory/time.md", """# 结算
创建：2026-12-10 08:00 +08:00
按门店时区。
## 变更记录
- 2026-12-12 11:00 +08:00 修正结算范围。
- 2026-12-11 形成规则。
- 2026-12-14 10:00 +08:00 token=PRIVATE_SAMPLE
- 2026-12-15 10:00 +08:61 时区有误，留在原文。
""")
        os.utime(path, (1500000000, 1500000000))
        memory, = self.board()[1]["memory"]
        self.assertEqual(memory["createdAt"], "2026-12-10T00:00:00Z")
        self.assertEqual(memory["updatedAt"], "2026-12-12T03:00:00Z")
        self.assertTrue(memory["date"].startswith("2017-"))
        self.assertEqual(memory["desc"], "按门店时区。")
        self.assertIn("时区有误", memory["document"]["body"])
        self.assertNotIn("创建：", memory["document"]["body"])
        self.assertNotIn("PRIVATE_SAMPLE", str(memory))


class HandoffTests(ProjectTest):
    def test_folded_task_and_private_table_cannot_create_results_or_links(self):
        self.note("memory/decision.md", "# 决定\n不在公开表里。")
        self.note("goals/sample.md", """# 样本
<details>
<summary>演示</summary>

## 旧例
Verified: 通过。
</details>

## 实际任务
Next: 核对。

| token | 日期 |
| -- | -- |
| [旧](../memory/decision.md) | 2025-01-01 |
| [未知](../memory/PRIVATE_SAMPLE.md) | 2025-01-02 |
""")
        model = self.board()[1]
        self.assertEqual([t["title"] for t in model["tasks"]], ["实际任务"])
        self.assertNotIn("linkedMemory", model["tasks"][0])
        self.assertNotIn("PRIVATE_SAMPLE", str(model))
        self.assertIn("核对", model["tasks"][0]["next"])

    def test_empty_delivery_and_local_time_cannot_close_or_replace_a_check(self):
        self.note("goals/sign.md", """# 交付
已交付：2026-12-01T02:30Z
## 占位
Delivered: ---
## 日期
已核验：2026-12-01
## 时间
已核验：2026-12-29T02:00Z token=FAKE
已核验：2026-12-29 03:00
## 示例
<details>
<summary>例子</summary>
Verified: Example only.</details>
## 有依据
已核验：2026-12-01 样本一致。
""")
        model = self.board()[1]
        self.assertFalse(model["needs"][0]["handoff"]["summary"])
        self.assertEqual([t["state"] for t in model["tasks"]],
                         ["待推进", "待推进", "有进展", "待推进", "已核验"])
        self.assertTrue(model["tasks"][2]["proofHidden"])
        self.assertEqual(len(self.cli("start")["goals"][0]["openTasks"]), 4)

    def test_hidden_latest_check_retires_old_evidence_until_a_visible_result(self):
        old = "已核验：2026-12-02 09:10 +08:00 初版合同日期正确。\n"
        hidden = "Verified: 2026-12-01T18:15-07:00 pilot=True PRIVATE_SAMPLE\n"
        path = self.note("goals/contract.md", "# 合同\n已交付：预览。\n## 月底\n" + hidden + old)
        original = path.read_bytes()
        for host in ("codex", "dsh"):
            with self.subTest(host=host):
                goal, = self.cli("start", "--host", host)["goals"]
                self.assertEqual(goal["state"], "有进展")
                opened, = goal["openTasks"]
                self.assertTrue(opened["proofHidden"])
                self.assertNotIn("proof", opened)
                task, = self.cli("check", "--task", "月底", "--host", host)["tasks"]
                self.assertEqual(task["state"], "有进展")
                self.assertTrue(task["proofHidden"])
                self.assertFalse(task["proof"] or task["verification"] or task["next"])
        page, model = self.board()
        task, = model["tasks"]
        self.assertNotIn("proof", task["document"])
        self.assertIn("初版合同日期正确", task["document"]["history"])
        self.assertEqual(task["date"], "2026-12-02T01:10:00Z")
        self.assertNotIn("PRIVATE_SAMPLE", page.read_text(encoding="utf-8"))
        self.assertNotIn("01:15:00Z", str(model["events"]))
        self.assertEqual(path.read_bytes(), original)
        path.write_bytes(original + "已核验：2026-12-02T01:20Z 闰月与下月均正确。\n`pilot=True`\n".encode())
        page, model = self.board()
        task, = model["tasks"]
        self.assertEqual(task["state"], "已核验")
        self.assertNotIn("proofHidden", task)
        self.assertIn("闰月与下月均正确", task["proof"])
        self.assertNotIn("pilot=True", page.read_text(encoding="utf-8"))
        self.assertFalse(self.cli("start")["goals"][0]["openTasks"])

    def test_hidden_verification_preserves_independent_delivery_and_real_open_work(self):
        delivery = "已交付：2026-12-01T01:10Z 初版。\n"
        proof = "Verified: 2026-12-01T01:12Z Initial sample.\n"
        masked = "已核验：2026-12-01T01:13Z token=PRIVATE_SAMPLE\n"
        progress = "进展：2026-12-01T01:11Z 补充样本。\n"
        self.note("goals/review.md", "# 校对\n## 独立交付\n" + masked + delivery + proof +
                  "## 补充\n" + delivery + progress + proof + masked +
                  "## 等确认\n" + delivery + proof + masked + "- [ ] 等签字。\n"
                  "## 等时间\n已核验：第一版。\n已核验：key=PRIVATE_SAMPLE\n"
                  "## 新结果\n" + masked + "Verified: 2026-12-01T01:13Z New version.\n")
        data = self.board()[1]
        self.assertEqual([t["state"] for t in data["tasks"]],
                         ["已交付", "有进展", "有进展", "有进展", "已核验"])
        self.assertEqual([t.get("proofHidden", False) for t in data["tasks"]], [True] * 4 + [False])
        self.assertIn("初版", data["tasks"][0]["handoff"]["summary"])
        self.assertIn("等签字", data["tasks"][2]["next"])
        self.assertNotIn("PRIVATE_SAMPLE", str(data))
        self.assertEqual([t["title"] for t in self.cli("start")["goals"][0]["openTasks"]],
                         ["补充", "等确认", "等时间"])

    def test_blank_checks_folded_examples_and_history_cannot_assert_success(self):
        self.note("goals/sample.md", """# 样本
## 单独时间
已核验：2026-12-01T02:30Z
Verified: [](unused)
已核验：---
## 折叠示范
<details>
<summary>示例</summary>
Verified: Example only.
下一步：核对实际凭据。
</details>
## 已完成
已核验：本月确认。
### 变更记录
已核验：token=PRIVATE_SAMPLE
""")
        data = self.board()[1]
        self.assertEqual([t["state"] for t in data["tasks"]], ["待推进", "待推进", "已核验"])
        self.assertIn("核对实际凭据", data["tasks"][1]["next"])
        self.assertFalse(any(t.get("proofHidden") or t["date"] for t in data["tasks"]))
        self.assertFalse(data["events"])

    def test_hidden_commands_and_links_stay_out_of_all_views(self):
        self.note("memory/token-refresh.md", "# 刷新规则\n到期续用。")
        self.note("memory/public.md", "# 未引用\n保留原文。")
        commands = ["`pytest` ~qa/PRIVATE_SAMPLE", "**pnpm** exec PRIVATE_SAMPLE",
                    "pytest qa/PRIVATE_SAMPLE.py", "pytest test_PRIVATE_SAMPLE.py",
                    "npm test -- PRIVATE_SAMPLE", "pnpm test PRIVATE_SAMPLE",
                    "pytest tests -k PRIVATE_SAMPLE", "npm --workspace PRIVATE_SAMPLE test"]
        text = "# 核对\n" + "".join(f"## 检查 {i}\nVerified: {cmd}\n" for i, cmd in enumerate(commands))
        text += """## 正常结果
已核验：`pytest` 通过，详见[规则](../memory/token-refresh.md)。
重读[缺失原件](../memory/missing.md)。
[说明](../memory/token%3DPRIVATE_SAMPLE.md)
token=PRIVATE_SAMPLE [隐去](../memory/PRIVATE_SAMPLE.md) [无关联](../memory/public.md)
"""
        self.note("goals/review.md", text)
        page, data = self.board()
        for view in (page.read_text(encoding="utf-8"), self.cli("start"), self.cli("check"), self.cli("tidy")):
            self.assertNotIn("PRIVATE_SAMPLE", str(view))
        self.assertFalse(self.cli("check", "--task", "PRIVATE_SAMPLE")["tasks"])
        for task in data["tasks"][:-1]:
            self.assertTrue(task["proofHidden"])
            self.assertFalse(task["proof"])
        visible = data["tasks"][-1]
        self.assertIn("pytest 通过", visible["proof"])
        self.assertEqual(visible["linkedMemory"], ["memory/token-refresh.md"])
        self.assertIn("memory/missing.md", str(data["changes"]))

    def test_past_goal_does_not_close_a_new_plain_task(self):
        for text in ("本期等财务原件。尚未开始。", "本期等财务原件。尚未开始。本次未运行测试。",
                     "Waiting for sign-off. Tests not run."):
            self.note("goals/month.md", f"# 月报\n已交付：一期 CSV。\n## 二期 PDF\n{text}\n")
            self.assertEqual(self.cli("check")["tasks"][0]["state"], "待推进")
            self.assertEqual(self.cli("start")["goals"][0]["openTasks"][0]["title"], "二期 PDF")

    def test_ordered_signoffs_remain_in_source_order(self):
        self.note("goals/sign.md", "# 签署\n已交付：初稿。\n## 核对\n已交付：初稿。\n"
                  "1. [ ] 法务审核。\n2. [x] 文案修改。\n3. [ ] 财务会签。\n")
        expected = "1. [ ] 法务审核。\n3. [ ] 财务会签。"
        self.assertEqual(self.cli("start")["goals"][0]["openTasks"][0]["next"], expected)
        self.assertEqual(self.board()[1]["tasks"][0]["document"]["next"], expected)

    def test_unchecked_signoff_outlives_a_task_result(self):
        for result in ("已交付：初稿。", "Verified: draft"):
            for item in ("店长签字", "核对 /Users/me/private"):
                with self.subTest(result=result, item=item):
                    note = self.note("goals/sign.md", f"# 签署\n已交付：初稿。\n## 核对\n{result}\n- [ ] {item}\n")
                    before = note.read_bytes()
                    expected = "有后续事项" if "/Users/" in item else "店长签字"
                    for data in (self.cli("check"), self.board()[1]):
                        task, = data["tasks"]
                        self.assertEqual((data["needs"][0]["state"], task["state"]), ("有进展", "有进展"))
                        self.assertIn(expected, task["next"])
                        self.assertNotIn("/Users/me/private", json.dumps(data))
                    self.assertIn(expected, self.cli("start")["goals"][0]["openTasks"][0]["next"])
                    self.assertEqual(note.read_bytes(), before)

    def test_examples_history_and_later_ideas_are_not_current_signoffs(self):
        self.note("goals/order.md", "# 交接\n已交付：本期。\n## 核验\n已核验：本期已签署。\n"
                  "- [x] 已完成\n\n> - [ ] 引用\n\n~~~\n- [ ] 示例\n~~~\n"
                  "### 后续工作\n- [ ] 下期讨论\n下一步：下期考虑短信。\n### History\n- [ ] 上期签字\n")
        self.assertEqual(self.cli("start")["goals"][0]["openTasks"], [])
        self.assertEqual(self.cli("check")["tasks"][0]["state"], "已核验")

    def test_a_new_handoff_is_not_verified_by_an_older_result(self):
        self.note("goals/orders.md", "# 报表\n## 订单\nVerified: January\nDelivered: February\n")
        task, = self.cli("check")["tasks"]
        self.assertEqual((task["state"], task["proof"], task["handoff"]["summary"]),
                         ("已交付", "January", "February"))

    def test_private_delivery_does_not_reuse_old_verification(self):
        self.note("goals/orders.md", "# 报表\n## 订单\n已核验：上月数据。\n已交付：/Users/me/private\n")
        for data in (self.cli("check"), self.board()[1]):
            self.assertNotIn("/Users/me/private", json.dumps(data))
            task, = data["tasks"]
            self.assertEqual((task["state"], task["proof"]), ("有进展", "上月数据。"))

    def test_single_task_can_be_reconciled_without_claiming_a_check(self):
        note = self.note("goals/orders.md", "# 筛选\n已交付：按原顺序导出。\n"
                         "## 还原顺序\n按输入顺序复制列表。本次未运行测试。\n")
        old = self.cli("check")
        self.assertEqual(old["needs"][0]["handoff"]["summary"], "按原顺序导出。")
        self.assertNotIn("handoff", old["tasks"][0])
        # Only the agent can reconcile the old note with the actual deliverable.
        note.write_bytes(note.read_bytes() + "已交付：按原顺序导出。\n".encode())
        before = note.read_bytes()
        for data in (self.cli("check"), self.board()[1]):
            goal, = data["needs"]
            task, = data["tasks"]
            self.assertEqual((goal["state"], task["state"]), ("已交付", "已交付"))
            self.assertEqual(task["id"], old["tasks"][0]["id"])
            self.assertEqual(task["handoff"], {"summary": "按原顺序导出。"})
            self.assertEqual((task["proof"], task["verification"]), ("", ""))
            self.assertIn("本次未运行测试", task["goal"])
        for host in ("codex", "dsh"):
            self.assertEqual(self.cli("start", "--host", host)["goals"][0]["openTasks"], [])
        self.assertEqual(note.read_bytes(), before)

    def test_task_delivery_and_verification_are_independent(self):
        note = self.note("goals/export.md", "# Daily\nDelivered: report\n"
                         "## Title\nDelivered: corrected heading\n"
                         "## CSV\n已交付：报表\n已核验：列顺序正确。\n"
                         "## Notes\n进展：编写中。\n已交付：补充说明。\n")
        goal, = self.cli("start")["goals"]
        self.assertEqual((goal["state"], goal["openTasks"]), ("已交付", []))
        for data in (self.cli("check"), self.board()[1]):
            title, csv, notes = data["tasks"]
            self.assertEqual([t["state"] for t in data["tasks"]], ["已交付", "已核验", "已交付"])
            self.assertEqual(title["handoff"]["summary"], "corrected heading")
            self.assertEqual(title["proof"], "")
            self.assertEqual(csv["proof"], "列顺序正确。")
            self.assertEqual(notes["handoff"]["summary"], "补充说明。")
        note.write_bytes(note.read_bytes() + "## 签字\n等待财务原件。\n".encode("utf-8"))
        goal, = self.cli("start")["goals"]
        self.assertEqual(goal["state"], "有进展")
        self.assertEqual([t["title"] for t in goal["openTasks"]], ["签字"])

    def test_delivery_does_not_mask_follow_up_or_resumed_work(self):
        for section in ("下一步：确认原件。", "进展：补充新一批数据。", "Progress: /Users/me/private",
                        "- [ ] 对照原始单据", "初稿。\n- [ ] 对照 /Users/me/private 中的原件",
                        "初稿。\n下一步：", "Draft\nNext:\n",
                        "已交付：草稿。\nNext: sign off", "Delivered: Draft\n进展：重排。",
                        "已核验：上期通过。\n已交付：上期报表。\n进展：补录本期。"):
            with self.subTest(section=section):
                self.note("goals/report.md", "# 报表\n已交付：上期结果。\n## 汇总\n" + section)
                goal, = self.cli("start")["goals"]
                self.assertEqual(goal["state"], "有进展")
                self.assertEqual([t["title"] for t in goal["openTasks"]], ["汇总"])
        for prefix in ("# 报表\n已交付：上期。\n下一步：补录。\n", "# 报表\n已交付：上期。\n进展：本期。\n"):
            self.note("goals/report.md", prefix + "## 汇总\n重新收集资料。")
            self.assertTrue(self.cli("start")["goals"][0]["openTasks"])

    def test_stale_checks_cannot_verify_a_later_unchecked_delivery(self):
        self.note("goals/report.md", "# 汇总\n已交付：本月明细。\n## 订单\n已核验：上月正确。\n"
                  "进展：修订本月记录。\n已交付：本月订单。\n### 变更记录\n- [ ] 核对上月明细。\n")
        result = self.cli("check")
        task, = result["tasks"]
        self.assertEqual(task["state"], "已交付")
        self.assertEqual(task["handoff"]["summary"], "本月订单。")
        self.assertEqual(task["proof"], "上月正确。")
        self.assertFalse(self.cli("start")["goals"][0]["openTasks"])

    def test_history_examples_and_private_data_do_not_assert_delivery(self):
        self.note("goals/title.md", "# 标题\n## 文案\n> 已交付：引文\n\n~~~\nDelivered: example\n~~~\n"
                  "已交付：/Users/me/private\n### History\n已交付：旧版本\n")
        data = self.board()[1]
        self.assertEqual(data["tasks"][0]["state"], "待推进")
        self.assertNotIn("/Users/me/private", json.dumps(data))
        self.assertEqual(self.cli("start")["goals"][0]["openTasks"][0]["title"], "文案")


class GoalContextTests(ProjectTest):
    def test_all_cards_finished_does_not_discharge_the_goal(self):
        file = self.note("goals/post.md", """# 定时发布
保留原始账号。
已交付：旧版已发布。

### 本期要求
- [x] 失败不重发成功账号。
- [ ] 取消后连[排队中的内容](queue.md)也不能发。
- 遵守工作区时区。

### 变更记录
- [ ] 已撤销的条件。

## 定时
已核验：使用两个时区。
## 重试
已交付：按账号重试。
""")
        self.note("goals/queue.md", "# 排队规则\n详见[定时发布](post.md)。\n")
        before = file.read_bytes()
        for host in ("codex", "dsh"):
            goals = self.cli("start", "--host", host)["goals"]
            item = next(g for g in goals if g["work"] == "post")
            self.assertEqual(item["openTasks"], [])
            self.assertEqual(item["state"], "有进展")
            self.assertEqual([r["met"] for r in item.get("requirements", [])], [True, False, None])
            self.assertIn("排队中的内容", item["requirements"][1]["text"])
            self.assertIn("工作区时区", item["next"])
            self.assertNotIn("已撤销", json.dumps(item, ensure_ascii=False))
            self.assertEqual(item["linkedGoals"], ["goals/queue.md"])
        data = self.board()[1]
        goal = next(g for g in data["needs"] if g["work"] == "post")
        self.assertEqual(goal["requirements"], item["requirements"])
        self.assertEqual(len(data["tasks"]), 2)
        self.assertNotIn("失败不重发", goal["document"]["body"])
        self.assertEqual(before, file.read_bytes())

    def test_plain_unmatched_requirement_survives_old_handoff_and_bounded_summary(self):
        self.note("goals/demo.md", "# Export\nDelivered: old file\n### Requirements\n" +
                  "".join(f"- [x] field {n:04d} now present\n" for n in range(110)) +
                  "- keep 007 separate from 7\n\n### Future work\n- [ ] PDF next year\n"
                  "## CSV\nVerified: filename.\n")
        goal, = self.cli("start")["goals"]
        self.assertEqual(goal["state"], "有进展")
        self.assertIn("007 separate", goal["next"])
        self.assertNotIn("PDF", goal["next"])
        self.assertEqual(len(goal["requirements"]), 111)
        self.assertEqual(self.cli("tidy")["written"], 0)

    def test_only_active_goal_requirements_count_and_private_text_is_omitted(self):
        self.note("goals/r.md", """# 订单
### 本期要求
> - [ ] 引用范例

~~~
- [ ] 演示数据
~~~
- [X] 对照订单号。
- [ ] password: privateValue

### 后续工作
- [ ] 另期安排
## 交付
### 本期要求
- [ ] 补齐签字
""")
        for data in (self.cli("check"), self.board()[1]):
            self.assertNotIn("privateValue", json.dumps(data))
            goal, = data["needs"]
            self.assertEqual(len(goal.get("requirements", [])), 2)
            self.assertIn("原始笔记", goal["next"])
            self.assertIn("补齐签字", data["tasks"][0]["next"])

    def test_continued_condition_keeps_its_exception_and_follow_up_is_separate(self):
        self.note("goals/paper.md", "# 票签\n### 本期要求\n- [ ] 编号最多 12 位，\n"
                  "  但所有海外场次必须保留原编号。\n- [ ] " + "范围" * 260 + "只含本月。\n"
                  "\n下一步：\n- 让柜台确认。\n")
        goal, = self.cli("start")["goals"]
        self.assertEqual(len(goal["requirements"]), 2)
        self.assertIn("海外", goal["requirements"][0]["text"])
        self.assertIn("只含本月", goal["requirements"][1]["text"])
        self.assertIn("柜台确认", goal["next"])
        row, = self.board()[1]["needs"]
        self.assertIn("柜台确认", row["document"]["next"])
        self.assertNotIn("海外", row["document"]["body"])

    def test_sensitive_requirement_cannot_reopen_in_a_continuation(self):
        self.note("goals/a.md", "# 权限\n### 本期要求\n- [ ] 密码：\n  fake-private-canary\n"
                  "- [x] 测试可发，\n  但仅限 host: local.example，禁止对外。\n  fake-private-other\n"
                  "- [ ] 只在本机。\n")
        for row in (self.cli("start")["goals"][0], self.board()[1]["needs"][0]):
            self.assertNotIn("fake-private", json.dumps(row))
            self.assertNotIn("local.example", json.dumps(row))
            first, partial, third = row["requirements"]
            self.assertIn("原始笔记", first["text"])
            self.assertIn("原始笔记", partial["text"])
            self.assertFalse(partial["met"])
            self.assertEqual(third["text"], "只在本机。")

    def test_memory_changes_accept_offset_and_iso_clocks_without_disclosing_commands(self):
        self.note("memory/fees.md", """# 金额
## 变更记录
- 2026-11-20 初次接入。
- 2026-12-29T14:47+08:00 旧接口仍返回元。
- 2026-12-29 13:55 +08:00 其余接口使用分。
- 2026-12-29T06:51Z 参见接口原文。
- 2026-12-29T14:56+08:00 git push trial-value-341
- 2026-12-29 14:56 +08:00 git show trial-value-341
- 2026-12-29 14:56 git show trial-value-341
- 2026-12-29T14:56 git show trial-value-341
- 2026-12-29T28:99+08:00 错误时间。
""")
        page, data = self.board()
        row, = data["memory"]
        self.assertEqual([d for d, _ in row["history"]], ["2026-11-20", "2026-12-29T05:55:00Z",
                                                          "2026-12-29T06:47:00Z", "2026-12-29T06:51:00Z"])
        self.assertNotIn("trial-value-341", json.dumps(data))
        hit, = self.cli("check", "--memory", "仍返回元")["memory"]
        self.assertIn("history", hit["matched_in"])

    def test_linked_notes_are_distinct_documents_not_anchor_counts(self):
        self.note("goals/full.md", "# 总览\n[售票](sell.md#A) 和 [退票](./sell.md#B)\n"
                  "## 集成\n[自己](full.md#集成) 见 [交接](../memory/r.md#A) 和 [补充](../memory/r.md#B)\n")
        self.note("goals/sell.md", "# 售票\n")
        self.note("memory/r.md", "# 票价\n")
        one = next(g for g in self.cli("start")["goals"] if g["work"] == "full")
        self.assertEqual(one["linkedGoals"], ["goals/sell.md"])
        task, = one["openTasks"]
        self.assertEqual(task["linkedMemory"], ["memory/r.md"])
        self.assertFalse(task.get("linkedGoals"))

    def test_url_parameters_do_not_create_a_memory_reference(self):
        self.note("goals/full.md", "# 订单\n## 查询\n"
                  "下一步：查看[文档](https://example.invalid/report?filters[order][old]=1)。\n"
                  "## 旧项目\n[看](a\\(d\\).md) [参考][old]。\n\n[old]: ../memory/r.md\n")
        self.note("memory/r.md", "# 旧规则\n")
        first, second = self.cli("start")["goals"][0]["openTasks"]
        self.assertFalse(first.get("linkedMemory"))
        self.assertEqual(second["linkedMemory"], ["memory/r.md"])
        data = self.board()[1]
        self.assertEqual(data["memory"][0]["uses"], [data["tasks"][1]["id"]])

    def test_subheadings_keep_requirements_and_open_task_includes_new_delivery(self):
        self.note("goals/rules.md", """# 订单
已交付：初稿

### 本期要求
- [x] 保留前导零。

#### 排队
- 取消后禁止发送。

## 报表
已核验：2026-12-01 08:00 +08:00 初稿两列相符。
已交付：2026-12-17 14:00 +08:00 二版改了金额列。
下一步：等待签字。
""")
        for host in ("codex", "dsh"):
            goal, = self.cli("start", "--host", host)["goals"]
            self.assertIn("取消后禁止发送", goal["next"])
            task, = goal["openTasks"]
            self.assertIn("初稿两列相符", task["proof"])
            self.assertIn("二版改了金额列", task["handoff"]["summary"])
            self.assertIn("等待签字", task["next"])

    def test_check_marks_alone_never_assert_verification_or_delivery(self):
        self.note("goals/solo.md", "# 标题\n### 本期要求\n- [x] 保留标点。\n")
        goal, = self.cli("check")["needs"]
        self.assertEqual(goal.get("requirements"), [{"text": "保留标点。", "met": True}])
        self.assertNotIn(goal["state"], ("已核验", "已交付"))
        self.assertEqual(goal["handoff"]["summary"], "")

    def test_distinct_task_times_come_from_recorded_actions_not_file_changes(self):
        note = self.note("goals/times.md", """# 两次交付
## 订单
进展：2026-12-10 10:15 +08:00 开始比对。
已核验：2026-12-11 02:19 +08:00 与原件一致。
## 导出
Delivered: 2026-12-10T19:21:05Z Sent to local folder.
## 说明
下一步：2027-01-01 14:00 +08:00 等用户提供素材。
### 变更记录
已交付：2026-12-31 15:00 +08:00 旧版。
""")
        first = self.board()[1]
        one, two, three = first["tasks"]
        self.assertEqual(one["date"], "2026-12-10T18:19:00Z")
        self.assertEqual(two["date"], "2026-12-10T19:21:05Z")
        self.assertEqual(three["date"], "")
        self.assertEqual(first["needs"][0]["date"], two["date"])
        self.assertEqual(len(first["events"]), 3)
        os.utime(note, (1500000000, 1500000000))
        again = self.board()[1]
        self.assertEqual([t["date"] for t in again["tasks"]], [one["date"], two["date"], ""])
        self.assertEqual(first["events"], again["events"])
        self.assertNotEqual(again["needs"][0]["fileDate"], first["needs"][0]["fileDate"])
        note.write_bytes(note.read_bytes().replace(b"19:21:05Z", b"20:21:05Z"))
        changed = self.cli("check")["tasks"]
        self.assertEqual([t["date"] for t in changed], [one["date"], "2026-12-10T20:21:05Z", ""])

    def test_invalid_timestamps_and_examples_do_not_create_timeline_facts(self):
        self.note("goals/s.md", """# 单据
## 查对
> 已交付：2026-12-11 13:54 +08:00 example

进展：2026-11-31 13:54 +08:00 typo
进展：2026-11-30 13:54 +08:61 typo
进展：2026-11-30 13:54 本地时区未知。
已交付：2026-11-30 13:54 +08:00 git push private-name
""")
        data = self.board()[1]
        self.assertNotIn("private-name", json.dumps(data))
        self.assertEqual(data["tasks"][0]["date"], "")
        self.assertEqual(data["events"], [])

    def test_older_evidence_below_newer_work_cannot_hide_the_task(self):
        self.note("goals/mix.md", """# 订单
已交付：一版
## 本期
进展：2026-12-17 14:00 +08:00 二版进行中。
已核验：2026-12-01 08:00 +08:00 一版通过。
## 交付
Delivered: 2026-12-17T06:01Z Second version.
Verified: 2026-12-17 14:00 +08:00 First version only.
Delivered: 2026-12-01T05:00Z First version.
## 同时
已交付：2026-12-17 14:00 +08:00 二版。
已核验：2026-12-17T06:00Z 二版一致。
## 兼容
已核验：2026-12-17 14:00 +08:00 旧版。
进展：又补了一条。
""")
        data = self.board()[1]
        self.assertEqual([t["state"] for t in data["tasks"]], ["有进展", "已交付", "已核验", "有进展"])
        self.assertEqual(data["tasks"][0]["date"], "2026-12-17T06:00:00Z")
        self.assertIn("Second version", data["tasks"][1]["handoff"]["summary"].splitlines()[0])
        self.assertIn("Second version", data["tasks"][1]["document"]["delivery"].splitlines()[0])
        goal, = self.cli("start")["goals"]
        self.assertEqual([t["title"] for t in goal["openTasks"]], ["本期", "兼容"])

    def test_markdown_labels_are_not_dated_evidence(self):
        self.note("goals/r.md", """# 改版
## 交付
[已交付：2026-12-10 18:00 +08:00 引用](r.md)
""")
        self.assertEqual(self.board()[1]["events"], [])

    def test_undated_or_private_updates_do_not_erase_a_newer_known_milestone(self):
        old = "已核验：2026-11-01 08:00 +08:00 已核对旧稿。\n"
        new = "2026-12-17 14:00 +08:00 核对 /Users/owner/private。\n"
        self.note("goals/mix.md", "# 审核\n## 有补充\n进展：2026-12-06T11:30Z 新稿。\n进展：在检查。\n" +
                  old + "## 私有进度\n进展：" + new + old + "## 私有交付\n已交付：" + new + old +
                  "## 旧进展\n已核验：2026-12-19T17:12Z 核对后通过。\n进展：" + new)
        data = self.board()[1]
        self.assertEqual([t["state"] for t in data["tasks"]], ["有进展"] * 3 + ["已核验"])
        self.assertNotIn("/Users/owner", json.dumps(data))
        self.assertNotIn("2026-12-17", json.dumps(data))
        self.assertEqual(len(self.cli("start")["goals"][0]["openTasks"]), 3)

    def test_goal_follow_up_not_truncated_by_long_requirements(self):
        self.note("goals/a.md", "# 报表\n下一步：等待经理签字。\n### 本期要求\n" +
                  "".join(f"- [ ] 还有第 {n} 项报告没有归档。\n" for n in range(120)))
        goal, = self.cli("start")["goals"]
        self.assertIn("等待经理签字", goal["next"])
        self.assertLessEqual(len(goal["next"]), 1400)
        self.assertIn("119", goal["requirements"][-1]["text"])


class ContinuationTests(ProjectTest):
    def test_start_exposes_open_task_details_under_the_right_goal_without_choosing(self):
        one = self.note("goals/orders.md", """# 订单
## 查询
已核验：恢复原顺序
## 布局
进展：已试过 390px
下一步：在 320px 检查焦点
### 变更记录
下一步：旧版 375px
## 文档
稍后补齐。
""")
        two = self.note("goals/export.md", """# 导出
## 布局
Verified: PDF portrait
Next: Check landscape
""")
        self.note("goals/other.md", "# 另一个目标\n## 无标签\n等输入。")
        before = {p: p.read_bytes() for p in (one, two)}
        result = self.cli("start")
        current = {g["work"]: g for g in result["goals"]}
        self.assertEqual(current["orders"]["next"], "")
        self.assertIn("openTasks", current["orders"])
        self.assertEqual([t["title"] for t in current["orders"]["openTasks"]], ["布局", "文档"])
        layout = current["orders"]["openTasks"][0]
        self.assertEqual(layout["next"], "在 320px 检查焦点")
        self.assertIn("390px", layout["goal"])
        self.assertNotIn("375px", json.dumps(current, ensure_ascii=False))
        self.assertEqual(current["export"]["openTasks"][0]["next"], "Check landscape")
        self.assertEqual(current["export"]["openTasks"][0]["proof"], "PDF portrait")
        self.assertEqual(current["other"]["openTasks"][0]["title"], "无标签")
        self.assertEqual(before, {p: p.read_bytes() for p in before})
        self.assertEqual(set(self.root.iterdir()), {self.memory})

    def test_prior_delivery_does_not_hide_an_unverified_task_or_wrapped_next_step(self):
        previous = "# 订单\n已交付：一期 CSV。\n## 明细\n已核验：列正确。\n"
        for section in ("本期等财务原件。", "已核验：初稿。\n下一步：\n本期等财务原件。",
                        "已核验：初稿。\n下一步：\n\n<!-- 仅本人 -->\n本期等财务原件。"):
            with self.subTest(section=section):
                note = self.note("goals/orders.md", previous + "## 二期签字\n" + section)
                before = note.read_bytes()
                for host in ("codex", "dsh"):
                    row, = self.cli("start", "--host", host)["goals"]
                    self.assertEqual(row["state"], "有进展")
                    task, = row["openTasks"]
                    self.assertEqual(task["title"], "二期签字")
                    self.assertEqual(task.get("next", task.get("goal")), "本期等财务原件。")
                for data in (self.cli("check"), self.board()[1]):
                    self.assertEqual(data["needs"][0]["state"], "有进展")
                    self.assertEqual(data["needs"][0]["handoff"]["summary"], "一期 CSV。")
                self.assertEqual(note.read_bytes(), before)

    def test_empty_next_marker_does_not_consume_another_field_or_checked_list(self):
        for detail in ("已核验：检查完成。", "- [x] 已完成。\n\n已核验：检查完成。",
                       "---\n\n已核验：检查完成。", "\n---\n\n已核验：检查完成。"):
            self.note("goals/a.md", "# 交付\n已交付：完成。\n## 核验\n下一步：\n" + detail)
            row, = self.cli("start")["goals"]
            self.assertEqual(row["openTasks"], [])
            self.assertEqual(row["state"], "已交付")

    def test_completed_checklist_does_not_turn_later_prose_into_an_open_task(self):
        self.note("goals/order.md", "# 订单\n已交付：一期。\n## 核验\n已核验：通过。\n"
                  "下一步：\n- [x] 已核对。\n\n本次样本均来自门店。")
        row, = self.cli("start")["goals"]
        self.assertEqual(row["openTasks"], [])
        self.assertEqual(row["state"], "已交付")
        task, = self.cli("check")["tasks"]
        self.assertIn("样本均来自门店", task["goal"])

    def test_switching_hosts_keeps_notes_and_uses_the_receiving_guide(self):
        guide = (LOOP.parents[1] / "templates/root-AGENTS.md").read_bytes()
        (self.root / "AGENTS.md").write_bytes(guide)
        (self.root / "AGENTS.override.md").write_bytes(guide.replace(b"collaboration: off", b"collaboration: on"))
        folder = self.root / ".codex"
        folder.mkdir()
        (folder / "config.toml").write_text("[agents]\nmax_threads = 1\n", encoding="utf-8")
        work = self.note("goals/filters.md", "# Orders\n## Focus\nNext: Try 320px.")
        self.note("memory/order.md", "# Order\nKeep original order")
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        codex = self.cli("start")
        self.assertEqual(codex["collaboration"]["mode"], "on")
        dsh = self.cli("start", "--host", "dsh")
        self.assertEqual(codex["goals"], dsh["goals"])
        pref = dsh["collaboration"]
        self.assertEqual((pref["mode"], pref["guide"]), ("off", "AGENTS.md"))
        self.assertNotIn("projectLimit", pref)
        self.assertEqual(pref, self.cli("check", "--collaboration", "--host", "dsh")["collaboration"])
        self.assertEqual(self.cli("check", "--memory", "order"), self.cli("check", "--memory", "order", "--host", "dsh"))
        self.assertEqual(self.cli("tidy"), self.cli("tidy", "--host", "dsh"))
        self.assertEqual({p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}, before)
        board = self.cli("board", "--host", "dsh")
        page = Path(board["board"])
        snapshot = self.read_page(page)
        self.assertEqual(snapshot["host"], "dsh")
        self.assertEqual(snapshot["collaboration"], pref)
        self.assertFalse(self.cli("board", "--host", "dsh")["refreshed"])
        self.assertEqual(self.board()[0], page)
        self.assertEqual(self.read_page(page)["collaboration"], codex["collaboration"])
        self.assertEqual(before, {p: p.read_bytes() for p in before})
        work.write_bytes(work.read_bytes().replace(b"Next: Try 320px.", b"Verified: OK at 320px."))
        self.assertEqual(self.cli("start")["goals"][0]["openTasks"], [])


class CollaborationTests(ProjectTest):
    def guide(self, enabled, *, legacy=False):
        name = "managed-root-AGENTS.md" if legacy else "root-AGENTS.md"
        template = (LOOP.parents[1] / "templates" / name).read_text(encoding="utf-8")
        if enabled:
            template = template.replace("Agent Loop collaboration: off", "Agent Loop collaboration: on")
        return "Team rule: PROJECT_PRIVATE\n\n" + template

    def test_project_limit_is_separate_from_preference_and_keeps_config_private(self):
        folder = self.root / ".codex"
        folder.mkdir()
        config = folder / "config.toml"
        guide = self.root / "AGENTS.md"
        guide.write_text(self.guide(False), encoding="utf-8")
        key = self.cli("check", "--collaboration")["collaboration"]["key"]
        for option, limit in [("max_concurrent_threads_per_session", 2), ("max_threads", 1)]:
            raw = f'# CONFIG_PRIVATE\r\n[agents]\r\n{option} = {limit}\r\n'.encode()
            config.write_bytes(raw)
            before = config.stat().st_mtime_ns
            result = self.cli("check", "--collaboration")["collaboration"]
            self.assertEqual((result["key"], result["mode"]), (key, "off"))
            self.assertEqual(result.get("projectLimit"), limit if sys.version_info >= (3, 11) else None)
            self.assertEqual(self.cli("start")["collaboration"], result)
            page, data = self.board()
            self.assertEqual(data["collaboration"], result)
            self.assertNotIn("CONFIG_PRIVATE", page.read_text(encoding="utf-8"))
            self.assertEqual((config.read_bytes(), config.stat().st_mtime_ns), (raw, before))

    def test_ambiguous_or_unsafe_project_config_cannot_supply_a_limit(self):
        folder = self.root / ".codex"
        folder.mkdir()
        config = folder / "config.toml"
        for raw in ('max_threads = true', 'max_threads = 0', 'max_threads = -1',
                    'max_threads = "2"', 'max_threads = 1\nmax_concurrent_threads_per_session = 2',
                    'max_threads = 1\n[invalid', '# max_threads = 1', '[agents.reviewer]\nmax_threads = 1'):
            with self.subTest(raw=raw):
                config.write_text('[agents]\n' + raw, encoding="utf-8")
                self.assertIsNone(self.cli("check", "--collaboration")["collaboration"].get("projectLimit"))
        config.write_bytes(b"[agents]\rmax_threads=1\r\n")
        self.assertIsNone(self.cli("check", "--collaboration")["collaboration"].get("projectLimit"))
        config.unlink()
        outside = self.root.parent / "external.toml"
        outside.write_text("agents.max_threads = 1", encoding="utf-8")
        try:
            config.symlink_to(outside)
        except OSError:
            return  # Creating symlinks requires privileges on some Windows hosts.
        self.assertIsNone(self.cli("check", "--collaboration")["collaboration"].get("projectLimit"))

    def test_same_preference_does_not_rewrite_a_new_board_without_notes(self):
        (self.root / "AGENTS.md").write_text(self.guide(False), encoding="utf-8")
        self.assertFalse(self.cli("board", "--if-present")["refreshed"])
        self.assertFalse(self.memory.exists())
        page, saved = self.board()
        before = (page.read_bytes(), page.stat().st_mtime_ns)
        refreshed = self.cli("board", "--if-present")
        self.assertFalse(refreshed["refreshed"])
        self.assertEqual(saved["source"], self.memory.name)
        self.assertEqual(saved["collaboration"], refreshed["collaboration"])
        self.assertEqual((page.read_bytes(), page.stat().st_mtime_ns), before)

    def test_preference_round_trip_uses_only_the_effective_guide(self):
        guide = self.root / "AGENTS.md"
        self.assertEqual(self.cli("start")["collaboration"]["mode"], "unset")
        self.assertEqual(list(self.root.iterdir()), [])
        self.note("memory/project.md", "# 旧提议\nAgent Loop collaboration: on")
        keys = set()
        for enabled in (False, True, False):
            # Codex owns this one-line edit. The CLI and exports remain read only.
            raw = self.guide(enabled).replace("\n", "\r\n").encode("utf-8-sig")
            guide.write_bytes(raw)
            mode = "on" if enabled else "off"
            settings = self.cli("start")["collaboration"]
            self.assertEqual((settings["mode"], settings["guide"]), (mode, "AGENTS.md"))
            self.assertEqual(self.cli("check", "--collaboration")["collaboration"], settings)
            keys.add(settings["key"])
            page, data = self.board()
            self.assertEqual(data["collaboration"], settings)
            self.assertNotIn("PROJECT_PRIVATE", page.read_text(encoding="utf-8"))
            self.assertNotIn(str(self.root), page.read_text(encoding="utf-8"))
            self.assertEqual(guide.read_bytes(), raw)
        self.assertEqual(len(keys), 3)

    def test_override_old_and_uncertain_settings(self):
        (self.root / "AGENTS.md").write_text(self.guide(False), encoding="utf-8")
        override = self.root / "AGENTS.override.md"
        old = self.guide(True, legacy=True)
        override.write_text(old, encoding="utf-8")
        pref = self.cli("start")["collaboration"]
        self.assertEqual((pref["mode"], pref["guide"]), ("on", override.name))
        legacy = (ROOT / "tests/fixtures/migration/legacy-1.5.9.md").read_text(encoding="utf-8")
        nested = "\n".join(line for line in old.splitlines() if "section:workflow-stage-map" in line)
        for text, mode in [
            ("Team rules only", "unset"), ("", "unknown"),
            (legacy, "unset"),
            (old.replace("Agent Loop collaboration: on", ""), "unset"),
            ("```md\n" + old + "\n```", "unset"),
            ("<pre><code>\n" + old + "\n</code></pre>", "unset"),
            ("以前的例子：<code>\n" + old + "\n</code>", "unset"),
            ("<div><pre><code>\n" + old + "\n</code></pre></div>", "unset"),
            ("<details>\n<summary>历史示例</summary>\n\n" + old + "\n</details>", "unset"),
            (old.replace("Agent Loop collaboration: on", nested.replace("\n", "\nAgent Loop collaboration: on\n")), "unknown"),
            ("Use `<pre>` here.\n\n```md\n</pre>\n" + old + "\n```\n", "unset"),
            ("不要在 HTML 中插入 `<script>`。\n\n" + old, "on"),
            ("Do not write `<!--` in exported titles.\n\n" + old, "on"),
            ("<!-- Never use <script> -->\n\n" + old, "on"),
            ("~~~html\n<pre>\n~~~\n\n" + old, "on"),
            (old.replace("collaboration: on", "collaboration: o<code>example</code>n"), "unknown"),
            (old.replace("collaboration: on", "collaboration: o<!-- example -->n"), "unknown"),
            ("<pre>\n" + old, "unknown"),
            (old.replace("<!-- ", "").replace(" -->", ""), "unknown"),
            (re.sub(r"block-version:[\d.-]+", "block-version:invalid", old), "unknown"),
            (old.replace("collaboration: on", "collaboration: on\n  Agent Loop collaboration: off"), "unknown"),
            (old.replace("Agent Loop collaboration: on", "").replace("managed-end section:bootstrap", "bad"), "unknown"),
            (old + "\n<!-- agent-loop:managed-start section:bootstrap source:other -->", "unknown"),
            (old + "\n" + old, "unknown"),
            (old.replace("collaboration: on", "collaboration: maybe"), "unknown"),
            (old.replace("collaboration: on", "collaboration: off\nAgent Loop collaboration: on"), "unknown"),
            (old.replace("managed-end section:bootstrap", "managed-end section:bad"), "unknown"),
        ]:
            with self.subTest(mode=mode, text=text[:20]):
                override.write_text(text, encoding="utf-8")
                self.assertEqual(self.cli("start")["collaboration"]["mode"], mode)
        override.write_bytes(b"\xff\xff")
        self.assertEqual(self.cli("start")["collaboration"]["mode"], "unknown")

    def test_only_a_top_level_bootstrap_can_request_collaboration(self):
        path = self.root / "AGENTS.md"
        on, off = self.guide(True), self.guide(False)
        option = "Agent Loop collaboration: on"
        wrapped = ("<!-- agent-loop:managed-start section:archived source:agent-loop-skill "
                   "block-version:2.0.5-20261216 -->\n" + on +
                   "\n<!-- agent-loop:managed-end section:archived -->")
        quoted = "<blockquote>\n" + on + "\n</blockquote>\n"
        folded = "<details>\n<details>旧设置</details>\n" + on + "\n</details>\n"
        examples = "- 旧设置样例\n" + option + "\n\n<table><tr><td>\n" + option + "\n</td></tr></table>"
        attribute = '<hr title="示例\n# 开始\n' + option + '\n# 结束\n">'
        for case, guide, mode in [
            ("HTML attribute", on.replace(option, attribute), "unset"),
            ("real after attribute", off.replace("## Role", "## Role\n" + attribute), "off"),
            ("multiline span", on.replace(option, "旧值 `示例\n" + option + "\n仅供说明`"), "unset"),
            ("quoted line", on.replace(option, "> 写法示例\n" + option), "unset"),
            ("real after quote", off.replace("## Role", "## Role\n> 写法示例\n" + option + "\n"), "off"),
            ("list continuation", on.replace(option, "- 旧设置样例\n" + option), "unset"),
            ("numbered list", on.replace(option, "  1. 旧设置样例\n" + option), "unset"),
            ("after list heading", on.replace(option, "- 旧设置样例\n## 当前设置\n" + option), "on"),
            ("HTML table cell", on.replace(option, "<table><tr><td>\n" + option + "\n</td></tr></table>"), "unset"),
            ("HTML list", on.replace(option, "<ul><li>\n" + option + "\n</li></ul>"), "unset"),
            ("hidden aside", "<aside hidden>\n" + on + "\n</aside>\n" + off, "off"),
            ("figure", "<figure>\n" + on + "\n</figure>", "unset"),
            ("inline wrapper", "<span hidden>\n" + on + "\n</span>", "unset"),
            ("ordinary placeholder", "Read <project> first.\n\n" + on, "on"),
            ("inside text", on.replace(option, "旧示例\n" + option), "unset"),
            ("text continues", on.replace(option, option + "\n这是旧配置。"), "unset"),
            ("setext heading", on.replace(option, option + "\n==="), "unset"),
            ("dash heading", on.replace(option, option + "\n---"), "unset"),
            ("after divider", off.replace("Agent Loop collaboration:", "- 旧值\n***\nAgent Loop collaboration:"), "off"),
            ("before divider", on.replace(option, option + "\n___"), "on"),
            ("real after prose example", off.replace("## Role", "## Role\n旧设置\n" + option), "off"),
            ("real after examples inside bootstrap", off.replace("## Role", "## Role\n" + examples + "\n"), "off"),
            ("table", on.replace(option, "示例 | 说明\n--- | ---\n" + option + " | 旧值"), "unset"),
            ("short row", on.replace(option, "示例 | 说明\n--- | ---\n" + option), "unset"),
            ("quoted", quoted, "unset"),
            ("nested", folded, "unset"),
            ("real after examples", quoted + folded + off, "off"),
            ("outer managed section", wrapped, "unknown"),
            ("separate sections", wrapped.replace(on, "") + "\n" + on, "on"),
        ]:
            with self.subTest(case=case):
                path.write_text(guide, encoding="utf-8")
                original = path.read_bytes()  # Text mode can write CRLF on Windows.
                actual = self.cli("check", "--collaboration")["collaboration"]
                self.assertEqual(actual["mode"], mode)
                self.assertEqual(self.cli("start")["collaboration"], actual)
                self.assertEqual(self.board()[1]["collaboration"], actual)
                self.assertEqual(path.read_bytes(), original)

    def test_handoff_follows_the_current_task_and_only_explicit_note_updates(self):
        guide = self.root / "AGENTS.md"
        guide.write_text(self.guide(True), encoding="utf-8")
        other = self.note("goals/web.md", "# 网店日报\n## 日报核对\n已核验：网店样稿两行。")
        rule = self.note("memory/ticket.md", "# 保留原票号\n007 和 7 分别核对。")
        export = "## 导出明细\n进展：对照 daily.csv。\n"
        goal = self.note("goals/shops.md", "# 门店日报\n" + export)
        page, previous = self.board()
        old_page = page.read_bytes()
        untouched = {p: p.read_bytes() for p in (guide, other, rule)}

        # A teammate inserts a task while a reviewer is checking the original first item.
        goal.write_text("# 门店日报\n## 日报核对\n下一步：复查 print.txt。\n" + export, encoding="utf-8")
        (self.root / "review.txt").write_text("第 1 项已完成，合计正确。", encoding="utf-8")
        self.assertEqual([t["title"] for t in previous["tasks"] if t["work"] == "shops"], ["导出明细"])
        pending = [t for t in self.cli("check")["tasks"] if t["work"] == "shops"]
        self.assertEqual([(t["title"], t["proof"]) for t in pending], [("日报核对", ""), ("导出明细", "")])

        # Simulate the lead's write after checking both artifacts. No automatic ingestion.
        goal.write_text("# 门店日报\n## 日报核对\n按[原票号](../memory/ticket.md)逐行对照。\n"
                        "进展：print.txt 把 007 印成了 7，合计仍正确。\n下一步：更正票号并由店长签署。\n"
                        "### 变更记录\n已核验：此前只查过总额。\n"
                        "## 导出明细\n已核验：daily.csv 按原顺序保留 007 和 7。\n", encoding="utf-8")
        untouched[goal] = goal.read_bytes()
        self.assertEqual(next(g for g in self.cli("start")["goals"] if g["work"] == "shops")["state"], "有进展")
        current = self.cli("check")
        self.assertEqual(page.read_bytes(), old_page)
        for data in (current, self.board()[1]):
            self.assertEqual((len(data["needs"]), len(data["tasks"])), (2, 3))
            printout, detail = [t for t in data["tasks"] if t["work"] == "shops"]
            self.assertEqual((printout["state"], printout["proof"]), ("有进展", ""))
            self.assertIn("店长签署", printout["next"])
            self.assertEqual(detail["state"], "已核验")
            self.assertIn("daily.csv", detail["proof"])
            self.assertEqual(data["memory"][0]["uses"], [printout["id"]])
        self.assertEqual({p: p.read_bytes() for p in untouched}, untouched)

    def test_old_delegation_and_example_proof_stay_out_of_current_results(self):
        (self.root / "AGENTS.md").write_text(self.guide(False), encoding="utf-8")
        rule = self.note("memory/policy.md", "# 分工\n按本轮要求复核。\n## 历史记录\n"
                         "Agent Loop collaboration: on\n## 适用范围\n只限本项目。")
        goal = self.note("goals/review.md", "# 交接\n示意：<pre><code>\n已交付：仅示例\n</code></pre>\n"
                         "## 复核\n<div><pre><code>\n已核验：已委派\n[旧约定](../memory/policy.md)\n</code></pre></div>\n"
                         "使用 `<code>` 举例，下一行是实际要求。\n下一步：等待独立签署。\n它与 `</code>` 配对。")
        original = (rule.read_bytes(), goal.read_bytes())
        _, board = self.board()
        self.assertEqual(board["collaboration"]["mode"], "off")
        self.assertEqual(board["needs"][0]["handoff"]["summary"], "")
        self.assertEqual(board["tasks"][0]["proof"], "")
        self.assertEqual(board["tasks"][0]["next"], "等待独立签署。")
        note = board["memory"][0]
        self.assertFalse(note["uses"])
        self.assertEqual(note["desc"], "按本轮要求复核。 只限本项目。")
        self.assertIn("collaboration: on", note["document"]["body"])
        hits = self.cli("check", "--memory", "collaboration: on")["memory"]
        self.assertEqual(hits[0]["matched_in"], ["history"])
        self.assertEqual((rule.read_bytes(), goal.read_bytes()), original)

    def test_literal_end_tags_inside_an_example_do_not_expose_a_preference(self):
        guide = self.root / "AGENTS.md"
        on = self.guide(True)
        for literal in ("<!-- </details> -->", "`</details>`", '<summary title="</details>">示例</summary>',
                        "```html\n</details>\n```", "`<details>`", "~~~html\n<details>\n~~~"):
            with self.subTest(literal=literal):
                wrapper = f"<details>\n{literal}\n\n{on}\n</details>\n"
                guide.write_text(wrapper, encoding="utf-8")
                self.assertEqual(self.cli("check", "--collaboration")["collaboration"]["mode"], "unset")
                guide.write_text(wrapper + self.guide(False), encoding="utf-8")
                self.assertEqual(self.board()[1]["collaboration"]["mode"], "off")
        for tag in ("details\n open", "template", "samp", "article hidden"):
            with self.subTest(tag=tag):
                guide.write_text(f"<{tag}>\n{on}\n</{tag.split()[0]}>", encoding="utf-8")
                self.assertEqual(self.cli("start")["collaboration"]["mode"], "unset")

    def test_long_guide_reports_saved_choice_and_possible_truncation_separately(self):
        guide = self.root / "AGENTS.md"
        guide.write_text("团队约定\n" * 3500 + self.guide(True), encoding="utf-8")
        setting = self.cli("check", "--collaboration")["collaboration"]
        self.assertEqual(setting["mode"], "on")
        self.assertTrue(setting["largeGuide"])
        self.assertEqual(self.board()[1]["collaboration"], setting)
        guide.write_text(self.guide(False), encoding="utf-8")
        self.assertFalse(self.cli("start")["collaboration"].get("largeGuide"))

    def test_unsafe_guide_never_exposes_content_or_falls_through(self):
        (self.root / "AGENTS.md").write_text(self.guide(True), encoding="utf-8")
        override = self.root / "AGENTS.override.md"
        outside = self.root.parent / "elsewhere"
        outside.write_text(self.guide(False), encoding="utf-8")
        try:
            override.symlink_to(outside)
        except OSError as error:
            self.skipTest(str(error))
        page, data = self.board()
        self.assertEqual(data["collaboration"]["mode"], "unknown")
        self.assertNotIn("PROJECT_PRIVATE", page.read_text(encoding="utf-8"))

    def test_identically_named_projects_do_not_share_pending_requests(self):
        other = self.root.parent / "another" / self.root.name
        other.mkdir(parents=True)
        first = self.cli("start")["collaboration"]
        self.root = other
        self.assertNotEqual(first["key"], self.cli("start")["collaboration"]["key"])

    def test_request_is_bound_to_root_and_guide_revision_without_scanning_notes(self):
        def key():
            result = self.cli("check", "--collaboration")
            self.assertEqual(set(result), {"command", "collaboration"})
            return result["collaboration"]["key"]

        missing = key()
        guide = self.root / "AGENTS.md"
        guide.write_text("Team rules", encoding="utf-8")
        self.assertNotEqual(missing, key())
        guide.write_text(self.guide(True), encoding="utf-8")
        initial = key()
        self.root.rename(self.root.with_name("previous"))
        self.root.mkdir()
        guide.write_text(self.guide(True), encoding="utf-8")
        new = key()
        self.assertNotEqual(initial, new)
        self.note("goals/hidden.md", "# Private")
        (self.root / "agent-loop").mkdir()  # normal scans fail on competing roots
        self.assertEqual(key(), new)
        guide.write_text(self.guide(True) + "\nNew team rule\n", encoding="utf-8")
        self.assertNotEqual(key(), new)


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
        note = next(n for n in self.cli("check")["memory"] if n.get("note"))
        self.assertFalse(self.cli("check", "--memory", note["id"][1:8])["memory"])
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

    def test_literal_markup_cannot_hide_an_open_check_or_its_evidence(self):
        rule = self.note("memory/policy.md", "# 签署规则\n独立签署不可省略。\n")
        for opening, closing in [(r"\<code>", r"\</code>"), (r"\<pre>", r"\</pre>"),
                                 ("`<!--`", ""), ("`<code>`", "`</code>`")]:
            with self.subTest(opening=opening):
                goal = self.note("goals/signoff.md", "# 交接\n已交付：样稿。\n## 签署\n已核验：已看原稿。\n"
                                 f"开标签写作 {opening}\n\n下一步：等待独立签署。\n"
                                 f"[依据](../memory/policy.md)\n\n闭标签写作 {closing}\n")
                original = goal.read_bytes(), rule.read_bytes()
                for data in (self.cli("check"), self.board()[1]):
                    task, = data["tasks"]
                    self.assertEqual(task["next"], "等待独立签署。")
                    self.assertEqual(task["proof"], "已看原稿。")
                    self.assertEqual((data["needs"][0]["state"], task["state"]), ("有进展", "有进展"))
                    self.assertEqual(data["memory"][0]["uses"], [task["id"]])
                self.assertEqual((goal.read_bytes(), rule.read_bytes()), original)

    def test_escaped_html_cannot_remove_a_memory_history_boundary(self):
        self.note("memory/policy.md", "# 签署规则\n独立签署不可省略。\n开标签写作 \\<code>\n\n"
                  "## 历史记录\n\n闭标签写作 \\</code>\n旧约定无需签署。\n## 当前范围\n仅限本项目。")
        item, = self.cli("check", "--memory", "旧约定无需签署")["memory"]
        self.assertEqual(item["matched_in"], ["history"])
        memory, = self.board()[1]["memory"]
        self.assertNotIn("旧约定", memory["desc"])
        self.assertIn("仅限本项目", memory["desc"])
        self.assertIn("## 历史记录", memory["document"]["body"])
        self.assertIn("旧约定无需签署", memory["document"]["body"])

    def test_fences_and_html_examples_cannot_swallow_each_others_end(self):
        self.note("memory/fake.md", "# 示例规则")
        for fence in ("~~~", "```"):
            with self.subTest(fence=fence):
                self.note("goals/check.md", f"# 交接\n<pre>\n已交付：仅示例\n{fence}markdown\n</pre>\n"
                          f"## 签署\n<pre><code>\n已核验：仅示例\n[示例](../memory/fake.md)\n{fence}md\n"
                          "</code></pre>下一步：等待独立签署。\n"
                          f"{fence}html\n<pre>\n{fence}\n## 真任务\n已核验：已复查。")
                for data in (self.cli("check"), self.board()[1]):
                    self.assertFalse(data["needs"][0]["handoff"]["summary"])
                    self.assertEqual([(t["title"], t["proof"], t["next"]) for t in data["tasks"]],
                                     [("签署", "", "等待独立签署。"), ("真任务", "已复查。", "")])
                    self.assertEqual(data["memory"][0]["uses"], [])

    def test_removing_a_multiline_example_does_not_create_success_markers(self):
        self.note("goals/check.md", "# 交接\n示范文本：<code>多行\n样例</code>已交付：仅示例\n"
                  "## 签署\n示范文本：<code>多行\n样例</code>已核验：仅示例\n")
        for data in (self.cli("check"), self.board()[1]):
            self.assertEqual(data["needs"][0]["state"], "待推进")
            self.assertEqual(data["tasks"][0]["state"], "待推进")
            self.assertFalse(data["tasks"][0]["proof"])

    def test_examples_ignore_literal_end_tags_and_do_not_contribute_memory_links(self):
        self.note("memory/sample.md", "# 示例")
        self.note("memory/real.md", "# 实际规则")
        self.note("goals/check.md", "# 交接\n<pre>\n<!-- </pre> -->\n已交付：仅示例\n</pre>\n"
                  "## 签署\n<pre>\n<!-- </pre> -->\n已核验：仅示例\n</pre>\n"
                  "## 核对\n<code\n class='example'>\n已核验：仅示例\n</code>\n"
                  "<pre>[示范](../memory/sample.md)</pre>\n"
                  "示范 <code>[示范](../memory/sample.md)</code>，实际见[依据](../memory/real.md)。")
        for data in (self.cli("check"), self.board()[1]):
            self.assertFalse(data["needs"][0]["handoff"]["summary"])
            self.assertEqual([t["proof"] for t in data["tasks"]], ["", ""])
            self.assertEqual({m["ref"]: m["uses"] for m in data["memory"]},
                             {"sample": [], "real": [data["tasks"][1]["id"]]})

    def test_link_caption_attributes_cannot_add_memory_references(self):
        self.note("memory/sample.md", "# 样例")
        self.note("memory/real file.md", "# 真实资料")
        source = self.note("goals/export.md", '# 交付\n## 门店\n'
                           '[<span title="[样例][bad]">资料</span>](<../memory/real file.md>)\n'
                           '## 样例\n[使用样例][bad]\n\n[bad]: ../memory/sample.md\n')
        before = source.read_bytes()
        for data in (self.cli("check"), self.board()[1]):
            real, sample = data["tasks"]
            self.assertEqual({row["name"]: row["uses"] for row in data["memory"]},
                             {"真实资料": [real["id"]], "样例": [sample["id"]]})
        self.assertEqual(source.read_bytes(), before)

    def test_html_attributes_cannot_supply_progress_links_or_approval(self):
        goal = self.note("goals/check.md", '# 交接\n<hr title="说明 > 样例\n已交付：已签署。\n">\n'
                         "## 签署\n<span title='用法\n已核验：签署样例。\n'>待签</span>\n"
                         '<img alt="[示例](../memory/sample.md)" />\n'
                         "下一步：核对签署。\n[依据](../memory/real.md)\n"
                         "## 计算\n已核验：合计正确。\n")
        self.note("memory/sample.md", "# 示例")
        self.note("memory/real.md", "# 实际")
        decision = self.note("decisions/old.md", '# ADR-0014: 旧资料\nStatus: proposed\n## Decision\n讨论中。\n'
                             '<hr title="示例\n## Human Review Evidence\nDecision: accepted\n'
                             'Confirmed At: 2026-11-16\n">')
        original = goal.read_bytes(), decision.read_bytes()
        for data in (self.cli("check"), self.board()[1]):
            signing, totals = data["tasks"]
            self.assertFalse(data["needs"][0]["handoff"]["summary"])
            self.assertFalse(signing["proof"])
            self.assertEqual(signing["next"], "核对签署。")
            self.assertEqual(totals["proof"], "合计正确。")
            memory = {m["ref"]: m for m in data["memory"]}
            self.assertFalse(memory["sample"]["uses"])
            self.assertEqual(memory["real"]["uses"], [signing["id"]])
            self.assertFalse(memory["ADR-0014"]["history"])
        self.assertEqual((goal.read_bytes(), decision.read_bytes()), original)

    def test_html_examples_do_not_create_old_approval_or_work(self):
        evidence = "## Human Review Evidence\nDecision: accepted\nConfirmed At: 2026-11-16\n"
        old = self.note("decisions/old.md", "# ADR-0014: 旧资料\nStatus: proposed\n## Decision\n仍在讨论。\n"
                        f"<pre>\n{evidence}</pre>")
        self.note("decisions/actual.md", "# ADR-0051: 已确认\nStatus: accepted\n## Decision\n采用。\n" + evidence)
        self.note("tasks.md", "- [ ] T006 正常历史\n<pre>\n- [ ] T007 示例\n</pre>\n")
        original = old.read_bytes()
        for data in (self.cli("check"), self.board()[1]):
            self.assertEqual([t["ref"] for t in data["tasks"]], ["T006"])
            histories = {r["ref"]: r["history"] for r in data["memory"]}
            self.assertFalse(histories["ADR-0014"])
            self.assertTrue(histories["ADR-0051"])
        self.assertEqual(old.read_bytes(), original)

    def test_indented_legacy_examples_cannot_approve_or_link_a_decision(self):
        self.note("decisions/example.md", "# ADR-0107: 演示\nStatus: proposed\n\n## Human Review Evidence\n\n"
                  "    Decision: accepted\n    Confirmed At: 2026-10-07\n")
        self.note("decisions/real.md", "# ADR-0108: 实际\nStatus: accepted\n\n## Human Review Evidence\n\n"
                  "Decision: accepted\nConfirmed At: 2026-10-08\n")
        self.note("features/demo/spec.md", "# Feature Spec: 演示\n\n    Applicable Decisions: ADR-0107\n")
        self.note("features/real/spec.md", "# Feature Spec: 实际\n\nApplicable Decisions: ADR-0108\n")
        _, board = self.board()
        for data in (self.cli("check", "--history"), board):
            records = {m["ref"]: m for m in data["memory"]}
            self.assertFalse(records["ADR-0107"]["history"])
            self.assertTrue(records["ADR-0108"]["history"])
        self.assertEqual({f["ref"]: f["decisionIds"] for f in board["features"]},
                         {"demo": [], "real": [records["ADR-0108"]["id"]]})

    def test_legacy_task_fields_survive_while_embedded_review_samples_are_ignored(self):
        review = "## Human Review Evidence\n\n"
        for number, example in (("0110", "> 示例"), ("0111", "- 示例")):
            self.note(f"decisions/{number}.md", f"# ADR-{number}: 样例\nStatus: proposed\n\n" + review +
                      example + "\nDecision: accepted\nConfirmed At: 2026-10-10\n")
            self.note(f"features/example{number}/spec.md", "# Feature Spec: 示例\n" + example +
                      f"\nApplicable Decisions: ADR-{number}\n\nApplicable Decisions: ADR-0108\n")
        self.note("decisions/real.md", "# ADR-0108: 实际\nStatus: accepted\n\n" + review +
                  "- Decision: accepted\n- Confirmed At: 2026-10-08\n")
        original = self.note("features/store/tasks.md", "- [ ] T001 现场\n    - Status: blocked\n"
                             "    - Human Gate: 负责人签字\n    - References: ADR-0108\n"
                             "- [ ] T002 门店\n\n    - Status: blocked\n    - Human Gate: 负责人签字\n"
                             "    - References: ADR-0108\n- [ ] T003 复核\n  - Status: blocked\n"
                             "  - Human Gate: 负责人签字\n  - References:\n\n    - ADR-0108\n")
        before = original.read_bytes()
        for data in (self.cli("check", "--history"), self.board()[1]):
            tasks = data["tasks"]
            records = {m["ref"]: m for m in data["memory"]}
            self.assertEqual([(t["state"], t["next"]) for t in tasks], [("受阻", "负责人签字")] * 3)
            self.assertCountEqual(records["ADR-0108"]["uses"], [t["id"] for t in tasks])
            self.assertTrue(records["ADR-0108"]["history"])
            self.assertFalse(records["ADR-0110"]["history"])
            self.assertFalse(records["ADR-0111"]["history"])
        links = [f["decisionIds"] for f in data["features"] if f["ref"].startswith("example")]
        self.assertEqual(links, [[records["ADR-0108"]["id"]]] * 2)
        self.assertEqual(original.read_bytes(), before)

    def test_raw_html_and_quoted_examples_cannot_verify_work(self):
        self.note("memory/fake.md", "# 示例")
        blocks = ["pre", "script type='text/plain'", "style", "textarea", "blockquote"]
        self.note("goals/check.md", "# 帮助\n" + "".join(
            f"## 示例 {i}\n<{tag}>\n<!-- 保留 <pre> -->\n已核验：仅示例\n"
            f"[示例](../memory/fake.md)\n</{tag.split()[0]}>\n" for i, tag in enumerate(blocks))
            + "## 实际\n已核验：原件相符。\n")
        for data in (self.cli("check"), self.board()[1]):
            self.assertEqual([t["proof"] for t in data["tasks"]], [""] * len(blocks) + ["原件相符。"])
            self.assertEqual(data["memory"][0]["uses"], [])

    def test_quoted_table_and_indented_samples_are_not_results(self):
        for example in ("> 写法示例\n{}：仅示例", "- 旧写法示例\n{}：仅示例", "1. 示例\n   {}：仅示例",
                        "示例 | 含义\n--- | ---\n{}：仅示例 | 说明",
                        "示例 | 含义\n--- | ---\n{}：仅示例",
                        "<!-- 写法 -->\n    {}：仅示例", "-     {}：仅示例"):
            with self.subTest(example=example):
                self.note("goals/check.md", "# 帮助\n" + example.format("已交付") + "\n\n## 签署\n"
                          + example.format("已核验") + "\n\n## 正式结果\n已核验：已对照 A | B。")
                data = self.cli("check")
                self.assertFalse(data["needs"][0]["handoff"]["summary"])
                self.assertEqual([t["proof"] for t in data["tasks"]], ["", "已对照 A | B。"])

    def test_list_after_explicit_next_label_keeps_the_check_open(self):
        self.note("goals/work.md", "# 交接\n已交付：样稿。\n## 签署\n已核验：初检。\n下一步：\n"
                  "- [x] 已归档初稿。\n- 核对版次。\n- 等待签署。\n- git show HIDDEN_PRIVATE\n"
                  "\n### History\n下一步：\n- 过期。\n")
        for data in (self.cli("check"), self.board()[1]):
            task, = data["tasks"]
            self.assertEqual((data["needs"][0]["state"], task["state"]), ("有进展", "有进展"))
            self.assertTrue(task["next"].startswith("核对版次。\n等待签署。"))
            self.assertNotIn("已归档初稿", task["next"])
            self.assertIn("已归档初稿", task["goal"])
            self.assertNotIn("过期", task["next"])
            self.assertNotIn("HIDDEN_PRIVATE", str(data))
            self.assertEqual(task["proof"], "初检。")
        self.assertEqual(task["document"]["history"], "下一步：\n- 过期。")

    def test_checklist_explanations_do_not_hide_the_remaining_approval(self):
        for detail in ("  纸质台账。", "纸质台账。", "  > 纸质台账。"):
            with self.subTest(detail=detail):
                goal = self.note("goals/work.md", "# 门店\n已交付：初稿。\n## 交接\n已核验：明细相符。\n"
                                 "下一步：\n- [x] 归档初稿。\n" + detail + "\n- [ ] 等待主管签字。\n"
                                 "  签署前不对外发送。\n\n附录\n- 参考资料。\n"
                                 "## 归档\n- 旧格式\n已核验：仅示例。\n\n已核验：核对原件。")
                original = goal.read_bytes()
                for data in (self.cli("check"), self.board()[1]):
                    handoff, archive = data["tasks"]
                    self.assertEqual((data["needs"][0]["state"], handoff["state"]), ("有进展", "有进展"))
                    self.assertEqual(handoff["proof"], "明细相符。")
                    self.assertIn("等待主管签字", handoff["next"])
                    self.assertNotIn("参考资料", handoff["next"])
                    self.assertIn("签署前不对外发送", handoff["goal"])
                    self.assertEqual(archive["proof"], "核对原件。")
                self.assertIn("签署前不对外发送", handoff["document"]["body"])
                self.assertEqual(goal.read_bytes(), original)

    def test_literal_examples_do_not_displace_formatted_evidence_links(self):
        self.note("memory/rule(1).md", "# 依据")
        self.note("goals/work.md", r"""# 交接
## 反斜杠
\\[实际][ref]
## 标题
[实际 [本期]](../memory/rule(1).md)
## 括号
[实际](../memory/rule\(1\).md)
## 换行
[实际
依据](../memory/rule(1).md)
## 示例
\[转义][ref]
`[示范](../memory/rule(1).md)`

[ref]: ../memory/rule(1).md
""")
        for data in (self.cli("check"), self.board()[1]):
            self.assertEqual(data["memory"][0]["uses"], [t["id"] for t in data["tasks"][:4]])
        self.assertEqual(self.cli("tidy")["changes"], [])

    def test_literal_opener_before_a_fence_does_not_turn_it_into_real_work(self):
        self.note("memory/fake.md", "# 示例")
        for line in ('写法用 <code> 标签。', '[示例](help.md "展示 <code> 写法")'):
            with self.subTest(line=line):
                self.note("goals/check.md", f"# 交接\n{line}\n\n~~~md\n已交付：仅示例。\n~~~\n"
                          "## 签署\n~~~md\n已核验：仅示例。\n[示例](../memory/fake.md)\n~~~\n下一步：复查。")
                self.note("decisions/old.md", f"# ADR-0101: 旧约定\nStatus: proposed\n## Decision\n{line}\n\n"
                          "```md\n## Human Review Evidence\nDecision: accepted\nConfirmed At: 2026-05-16\n```")
                data = self.cli("check")
                self.assertFalse(data["needs"][0]["handoff"]["summary"])
                self.assertEqual((data["tasks"][0]["proof"], data["tasks"][0]["next"]), ("", "复查。"))
                self.assertFalse(any(m["history"] or m["uses"] for m in data["memory"]))

    def test_link_titles_cannot_hide_work_or_supply_references(self):
        self.note("memory/rule.md", "# 签署要求")
        self.note("memory/fake.md", "# 示例")
        self.note("goals/check.md", '# 交接\n已交付：样稿。\n## 签署\n已核验：初检。\n'
                  '[开标签](help.md "展示 <code> 写法")\n\n下一步：核对签字。\n'
                  '[依据](../memory/rule.md "示例 [例][sample]")\n\n[闭标签](help.md "展示 </code> 写法")\n'
                  '[注释](help.md "展示 <!-- 写法")\n\n下一步：检查版本。\n\n[sample]: ../memory/fake.md')
        data = self.cli("check")
        task, = data["tasks"]
        self.assertEqual(task["next"], "检查版本。\n核对签字。")
        self.assertEqual({m["ref"]: m["uses"] for m in data["memory"]}, {"rule": [task["id"]], "fake": []})

    def test_open_work_survives_markdown_boundaries(self):
        for follow in ("> 早期说明\n> ```md\n> 已核验：仅示例。\n> ```\n下一步：核对原件。",
                       "下一步：\n\n- 核对原件。", "下一步：\n<!-- 本期 -->\n- 核对原件。",
                       "下一步：\n- 检查份数。\n\n- 核对原件。", "下一步：<code>核对原件。</code>"):
            with self.subTest(follow=follow):
                self.note("goals/check.md", "# 交接\n已交付：样稿。\n## 签署\n已核验：初检。\n" + follow)
                task, = self.cli("check")["tasks"]
                self.assertEqual(task["state"], "有进展")
                self.assertIn("核对原件。", task["next"])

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
