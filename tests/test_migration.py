"""Legacy material is a reference, never an execution queue."""
import hashlib
import shutil

try:
    from .test_loop_board import ProjectTest, ROOT
except ImportError:
    from test_loop_board import ProjectTest, ROOT


def originals(folder):
    return {f: hashlib.sha256(f.read_bytes()).hexdigest() for f in folder.rglob("*")
            if f.is_file() and ".local" not in f.parts}


class HistoryTests(ProjectTest):
    def test_legacy_and_current_root_spellings_with_both_line_endings(self):
        source = ROOT / "examples/complex-saas-project"
        for name in (".agent-loop", "agent-loop"):
            for eol in (b"\n", b"\r\n"):
                with self.subTest(name=name, eol=eol):
                    self.memory = self.root / name
                    shutil.copytree(source, self.memory)
                    for p in self.memory.rglob("*.md"):
                        p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", eol))
                    before = originals(self.memory)
                    self.assertEqual(self.cli("start")["goals"], [])
                    history = self.cli("check", "--history")
                    self.assertEqual(len(history["tasks"]), 7)
                    self.assertTrue(all(t["archived"] for t in history["tasks"]))
                    self.assertTrue(history["memory"])
                    self.assertTrue(all(n["state"] == "历史参考" for n in history["memory"]))
                    self.note("goals/invites.md", "# 邀请\n## 核对权限\n下一步：先看真实项目。")
                    _, data = self.board()
                    self.assertEqual(len(data["tasks"]), 8)
                    self.assertEqual(len(self.cli("start")["goals"]), 1)
                    self.assertEqual(self.cli("tidy")["written"], 0)
                    after = originals(self.memory)
                    self.assertEqual(before, {p: after[p] for p in before})
                    shutil.rmtree(self.memory)

    def test_previous_preview_records_are_not_commands_or_approvals(self):
        record = self.note("work/old.json", '{"status":"approved","next":"not a command"}')
        self.note("goals/new.md", "# 新目标\n## 不依赖旧数据\n")
        before = originals(self.memory)
        result = self.cli("check")
        self.assertTrue(result["warnings"])
        self.assertEqual(len(result["needs"]), 1)
        self.assertNotIn("not a command", str(result))
        self.assertEqual(originals(self.memory), before)
        self.assertTrue(record.exists())

    def test_current_notes_can_cite_an_exact_historical_decision_path(self):
        self.note("decisions/0035.md", "# ADR-0035: 零售\n## Decision\n按门店核对。")
        self.note("decisions/other.md", "# ADR-0035: 另一项目\n## Decision\n不相关。")
        self.note("goals/daily.md", "# 日报\n## 核对\n[依据](../decisions/0035.md#decision)\n"
                  "## 另一项\n同一个编号 ADR-0035。")
        self.note("memory/store.md", "# 门店规则\n[来源](../decisions/0035.md)")
        before = originals(self.memory)
        for model in (self.cli("check"), self.board()[1]):
            notes = {item["path"]: item for item in model["memory"]}
            old = notes["decisions/0035.md"]
            self.assertEqual(old["state"], "历史参考")
            self.assertEqual(old["uses"], [model["tasks"][0]["id"]])
            self.assertEqual(notes["memory/store.md"]["origin"], [old["id"]])
            self.assertFalse(notes["decisions/other.md"]["uses"])
        self.assertEqual(originals(self.memory), before)

    def test_ambiguous_roots_cannot_silently_overwrite_a_board(self):
        self.note("goals/test.md", "# 目标")
        (self.root / "agent-loop").mkdir()
        before = originals(self.root)
        self.cli("board", success=False)
        self.assertEqual(before, originals(self.root))
        self.assertFalse(list(self.root.rglob("dashboard.html")))
