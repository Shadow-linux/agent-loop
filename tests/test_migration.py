"""All projects are disposable copies. No hook, model, user installation or real legacy checkout."""
from __future__ import annotations

import json
from pathlib import Path
import re
import unittest

from tests import test_work
from tests.test_board_inventory import DONE


class MigrationTests(unittest.TestCase):
    cli = test_work.WorkTests.cli

    def setUp(self):
        test_work.WorkTests.setUp(self)
        self.memory = self.root / "agent-loop"
        self.memory.mkdir()
        self.project = self.memory / "project.md"
        self.project.write_text("Status: active\n## Current Work\nActive Feature: none\n", encoding="utf-8")
        self.agents = self.root / "AGENTS.md"
        self.record("requirements/list/README.md", "# Requirement Set: 清单\nRequirement ID: R-LIST\nStatus: accepted\n")
        self.spec = self.record("features/list/spec.md", """# Feature Spec: 清单筛选
Status: closed
## Product Requirement Source
- Requirement Set: agent-loop/requirements/list/README.md
## Applicable Decisions
- ADR-0001
""")
        self.record("features/list/tasks.md", DONE + "\n  - Detail: tasks/1.md\n")
        self.record("features/list/tasks/1.md", "Task ID: T001\n## Goal\n保留原顺序\n## Code Context\nPRIVATE_RAW\n")
        self.record("decisions/ADR-0001.md", "# ADR-0001: 排序\nStatus: accepted\n## Decision\n保留原顺序。\n")

    def record(self, name, text):
        path = self.memory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def contents(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

    def guide(self):
        # Keep the source independent of current policy. The fixture is the exact stable-v1.5.9 template.
        body = (test_work.ROOT / "tests/fixtures/migration/legacy-1.5.9.md").read_text(encoding="utf-8")
        # Recreate the 1.5.9 Codex preview, including the two edited block revisions.
        body = re.sub(r"(section:(?:bootstrap|workflow-stage-map) source:\S+ block-version:)\S+",
                      r"\g<1>1.5.9-20261213", body)
        body = body.replace("Before development work:", """Agent Loop is this project's delivery controller. As Codex, recover the current goal, decisions and pending work from project memory and live evidence. Within approved scope, break Features into tasks, implement, verify, repair, review and maintain the handoff. The human sets direction and retains all Human Gates.

Accept plain language. Answer questions directly and keep status checks read-only. Optional Codex shortcuts are `$loop-start` (start or resume), `$loop-check` (inspect progress), `$loop-tidy` (preview cleanup) and `$loop-board` (export the local dashboard). The installed `loop-start` skill identifies its matching `agent-loop` controller path. Looking up that path starts no work. No shortcut grants approval.

Before development work:""")
        body = body.replace("No observed memory conflict means",
                            """For authorized Feature Auto-Loop work, follow `references/autonomous-delivery.md` inside Runtime Continuation to compare the goal with current proof and resume safely. A checkpoint never grants authority.

No observed memory conflict means""")
        return ("# 本项目\n保留项目说明。\n" + body[body.index("<!-- agent-loop:managed-start"):]
                + "\n## Own rules\n不可发布。\n").replace("\n", "\r\n").encode()

    def test_stable_guidance_and_preview_are_known_with_either_memory_spelling(self):
        stable = (test_work.ROOT / "tests/fixtures/migration/legacy-1.5.9.md").read_bytes()
        for source in (stable, self.guide()):
            for old in (source, source.replace(b".agent-loop/", b"agent-loop/"),
                        source.replace(b"source:.agent-loop/", b"source:agent-loop/")):
                with self.subTest(size=len(old)):
                    self.agents.write_bytes(old)
                    diff = self.cli("migrate", "--part", "guidance")["diff"]
                    self.assertIn("+| Clear new goal or matching open delivery", diff)
                    self.assertEqual(self.agents.read_bytes(), old)
        self.agents.write_bytes(stable.replace(b"source:.agent-loop/", b"source:agent-loop/", 1))
        self.cli("migrate", "--part", "guidance", error=True)

    def test_rehearse_then_import_without_activating_or_duplicating_past_work(self):
        before = self.contents()
        preview = self.cli("migrate")
        self.assertEqual(self.contents(), before)
        self.assertEqual(preview["counts"], dict(needs=1, features=1, tasks=1, memory=1))
        self.assertNotIn("PRIVATE_RAW", str(preview))
        self.cli("migrate", "--apply", "bad", error=True)
        self.assertEqual(self.contents(), before)
        done = self.cli("migrate", "--apply", preview["digest"])
        self.assertEqual(done["status"], "applied")
        for name, content in before.items():
            self.assertEqual((self.root / name).read_bytes(), content)
        self.assertFalse((self.root / ".agent-loop").exists())
        self.assertFalse((self.memory / "work").exists())
        snapshot = self.contents()
        self.assertEqual(self.cli("migrate", "--apply", preview["digest"])["status"], "unchanged")
        self.assertEqual(self.contents(), snapshot)
        status = self.cli("check", "--history", "--memory", "排序")
        self.assertEqual(status["migration"]["status"], "current")
        history = status["history"]
        self.assertEqual(history["tasks"][0]["ref"], "T001")
        self.assertEqual(history["tasks"][0]["featureId"], history["features"][0]["id"])
        self.assertEqual(history["tasks"][0]["detail"], "features/list/tasks/1.md")
        self.assertEqual(status["legacyKnowledge"][0]["state"], "review")
        self.assertNotIn("PRIVATE_RAW", str(status))
        self.assertFalse(status.get("work"))
        self.assertEqual(status["counts"]["tasks"], 1)
        self.cli("start", "--goal", "新交付")
        self.assertEqual(self.cli("check")["counts"]["tasks"], 2)
        self.assertEqual(self.cli("start")["migration"]["status"], "current")

    def test_nested_product_source_and_its_decision_survive_migration(self):
        path = "requirements/list/design-package/product.md"
        self.record("requirements/list/README.md", "# Requirement Set: 清单\nRequirement ID: R-LIST\n"
                    "Status: accepted\n## Effective Product Definition\nSource: design-package/product.md\n")
        self.record(path, "Requirement ID: R-LIST\n## Goal\n保留清单次序\n## Applicable Decisions\n- ADR-0001")
        self.record("requirements/list/sources/product.md", "## Goal\nPRIVATE_RAW\n"
                    "## Applicable Decisions\n- ADR-0002")
        self.record("decisions/ADR-0002.md", "# ADR-0002: 分类\nStatus: proposed\n## Decision\n按类别分组")
        before = self.contents()
        plan = self.cli("migrate")
        self.cli("migrate", "--apply", plan["digest"])
        history = self.cli("check", "--history")["history"]
        need, = history["needs"]
        self.assertEqual((need["source"], need["goal"]), (path, "保留清单次序"))
        ids = {row["ref"]: row["id"] for row in history["memory"]}
        self.assertEqual([edge["to"] for edge in history["links"] if edge["from"] == need["id"]],
                         [ids["ADR-0001"]])
        self.assertNotIn("PRIVATE_RAW", str(history))
        for name, content in before.items():
            self.assertEqual((self.root / name).read_bytes(), content)

    def test_modified_source_invalidates_preview_and_earlier_import(self):
        first = self.cli("migrate")
        self.spec.write_text(self.spec.read_text(encoding="utf-8") + "\n## Scope\n更新筛选\n", encoding="utf-8")
        self.cli("migrate", "--apply", first["digest"], error=True)
        self.assertFalse((self.memory / "history").exists())
        second = self.cli("migrate")
        self.cli("migrate", "--apply", second["digest"])
        self.spec.unlink()
        self.assertEqual(self.cli("check", "--history")["migration"]["status"], "stale")
        self.assertEqual(self.cli("check")["counts"]["tasks"], 1)
        self.assertTrue(any(c["kind"] == "迁移记录" for c in self.cli("tidy")["changes"]))

    def test_history_remains_searchable_when_the_current_decision_changes_in_place(self):
        self.cli("migrate", "--apply", self.cli("migrate")["digest"])
        self.assertEqual(len(self.cli("check", "--memory", "排序")["legacyKnowledge"]), 1)
        self.record("decisions/ADR-0001.md", "# ADR-0001: 分组\nStatus: accepted\n## Decision\n按日期分组。\n")
        old = self.cli("check", "--memory", "排序")["legacyKnowledge"]
        self.assertEqual([(m["source"], m["state"]) for m in old], [("history", "review")])
        new = self.cli("check", "--memory", "分组")["legacyKnowledge"]
        self.assertEqual([(m["source"], m["state"]) for m in new], [("original", "review")])

    def test_rationale_only_edits_keep_both_searchable_decision_versions(self):
        path = "decisions/ADR-0001.md"
        decision = (self.memory / path).read_text(encoding="utf-8")
        context = "\n## Requirement And Decision Context\n| Item | Description |\n|---|---|\n"
        original = decision + context + "| Problem To Solve | 导入次序不稳定 |\n"
        self.record(path, original)
        plan = self.cli("migrate")
        first = self.cli("migrate", "--apply", plan["digest"])
        self.assertEqual(self.cli("migrate")["status"], "unchanged")
        self.record(path, original.replace("导入次序不稳定", "便于逐行对账"))
        self.cli("migrate", "--apply", self.cli("migrate")["digest"])
        rows = self.cli("check", "--memory", "ADR-0001")["legacyKnowledge"]
        self.assertEqual([(m["source"], m["state"]) for m in rows],
                         [("original", "review"), ("history", "review")])
        self.assertEqual(rows[1]["snapshot"], "history/" + Path(first["path"]).name)
        for reason, row in zip(("便于逐行对账", "导入次序不稳定"), rows):
            self.assertEqual(row["why"], reason)
            self.assertEqual(self.cli("check", "--memory", reason)["legacyKnowledge"], [row])

    def test_sensitive_rationale_keeps_the_old_snapshot_shape_and_remains_readable(self):
        path = "decisions/ADR-0001.md"
        decision = (self.memory / path).read_text(encoding="utf-8")
        self.record(path, decision + "\n## Rationale\nAPI_KEY=PRIVATE_VALUE\n")
        snapshot = self.cli("migrate", "--apply", self.cli("migrate")["digest"])
        self.assertNotIn("PRIVATE_VALUE", Path(snapshot["path"]).read_text(encoding="utf-8"))
        self.record(path, decision.replace("排序", "分组"))
        result = self.cli("check", "--history", "--memory", "排序")
        self.assertNotIn("why", result["history"]["memory"][0])
        self.assertEqual([m["source"] for m in result["legacyKnowledge"]], ["history"])

    def test_memory_search_spans_distinct_imports_and_keeps_one_selected_history(self):
        def snapshot():
            plan = self.cli("migrate")
            return Path(self.cli("migrate", "--apply", plan["digest"])["path"])

        initial = snapshot()
        self.spec.write_text(self.spec.read_text(encoding="utf-8") + "\n## Scope\n新列表\n", encoding="utf-8")
        repeated = snapshot()
        self.assertNotEqual(initial, repeated)
        original = (self.memory / "decisions/ADR-0001.md").read_bytes()
        adr = self.record("decisions/ADR-0001.md", "# ADR-0001: 分组\nStatus: accepted\n## Decision\n按日期分组。\n")
        current = snapshot()
        before = self.contents()
        result = self.cli("check", "--history", "--memory", "ADR-0001")
        self.assertEqual(result["migration"]["status"], "current")
        self.assertEqual(result["migration"]["path"], "history/" + current.name)
        self.assertEqual([m["name"] for m in result["history"]["memory"]], ["分组"])
        self.assertEqual([(m["name"], m["source"], m["state"]) for m in result["legacyKnowledge"]],
                         [("分组", "original", "review"), ("排序", "history", "review")])
        old, = self.cli("check", "--memory", "排序")["legacyKnowledge"]
        self.assertIn(old["snapshot"], {"history/" + p.name for p in (initial, repeated)})
        self.assertEqual(self.contents(), before)
        adr.write_bytes(original)
        restored = self.cli("check", "--history")
        self.assertEqual(restored["migration"]["path"], "history/" + repeated.name)
        self.assertEqual([m["name"] for m in restored["history"]["memory"]], ["排序"])
        self.assertNotIn("legacyKnowledge", restored)
        self.assertEqual(self.cli("check", "--memory", "分组")["legacyKnowledge"][0]["source"], "history")

    def test_bad_history_cannot_hide_valid_snapshots_or_live_sources(self):
        first = self.cli("migrate", "--apply", self.cli("migrate")["digest"])
        self.record("decisions/ADR-0001.md", "# ADR-0001: 分组\nStatus: accepted\n## Decision\n按日期分组。\n")
        broken = Path(self.cli("migrate", "--apply", self.cli("migrate")["digest"])["path"])
        broken.write_text("{", encoding="utf-8")
        (broken.parent / ("legacy-" + "a" * 64 + ".json")).mkdir()
        before = self.contents()
        status = self.cli("check", "--memory", "ADR-0001", "--history")
        self.assertTrue(status["warnings"])
        self.assertEqual(status["migration"]["status"], "stale")
        self.assertEqual(status["migration"]["path"], "history/" + Path(first["path"]).name)
        self.assertEqual([m["name"] for m in status["history"]["memory"]], ["排序"])
        self.assertEqual([(m["name"], m["source"]) for m in status["legacyKnowledge"]],
                         [("分组", "original"), ("排序", "history")])
        self.assertEqual(self.contents(), before)
        Path(first["path"]).write_text("invalid", encoding="utf-8")
        status = self.cli("check", "--memory", "ADR-0001", "--history")
        self.assertEqual(status["migration"]["status"], "invalid")
        self.assertEqual(status["history"], {})
        self.assertEqual([(m["name"], m["source"]) for m in status["legacyKnowledge"]], [("分组", "original")])

    def test_guidance_upgrade_preserves_surroundings_and_backup_recoverability(self):
        raw = self.guide()
        self.agents.write_bytes(raw)
        plan = self.cli("migrate", "--part", "guidance")
        self.assertIn("+| Clear new goal or matching open delivery", plan["diff"])
        self.assertIn("-## Project-Specific Hard Constraints", plan["diff"])
        self.assertEqual(self.agents.read_bytes(), raw)
        self.cli("migrate", "--part", "guidance", "--apply", plan["digest"])
        new = self.agents.read_bytes()
        self.assertTrue(new.startswith("# 本项目\r\n保留项目说明。\r\n".encode()))
        self.assertTrue(new.endswith("## Own rules\r\n不可发布。\r\n".encode()))
        self.assertNotIn(b"\n", new.replace(b"\r\n", b""))
        self.assertEqual(self.cli("check")["guidance"]["status"], "detected")
        self.assertEqual(self.cli("migrate", "--part", "guidance")["status"], "unchanged")
        rollback = self.cli("migrate", "--part", "restore")
        self.cli("migrate", "--part", "restore", "--apply", rollback["digest"])
        self.assertEqual(self.agents.read_bytes(), raw)

    def test_local_changes_overrides_and_active_owners_are_preserved(self):
        original = self.guide()
        self.agents.write_bytes(original)
        plan = self.cli("migrate", "--part", "guidance")
        self.agents.write_bytes(original + b"New local content\n")
        self.cli("migrate", "--part", "guidance", "--apply", plan["digest"], error=True)
        for text in (b"My own file\n", original.replace(b"## Bootstrap Protocol", b"## Custom rule")):
            self.agents.write_bytes(text)
            self.cli("migrate", "--part", "guidance", error=True)
            self.assertEqual(self.agents.read_bytes(), text)
        self.agents.write_bytes(original)
        override = self.root / "AGENTS.override.md"
        override.write_text("# Personal", encoding="utf-8")
        self.cli("migrate", "--part", "guidance", error=True)
        override.unlink()
        self.project.write_text("## Current Work\nActive Feature: agent-loop/features/list/\n", encoding="utf-8")
        for part in ("history", "guidance"):
            self.cli("migrate", "--part", part, error=True)
        self.assertEqual(self.agents.read_bytes(), original)

    def test_an_adr_can_be_found_before_migration_but_never_becomes_a_grant(self):
        before = self.contents()
        lookup = self.cli("check", "--memory", "排序")
        self.assertEqual(lookup["knowledge"], [])
        self.assertEqual(lookup["legacyKnowledge"][0]["state"], "review")
        self.assertEqual(self.contents(), before)

    def test_unsafe_or_unrecognized_inputs_never_become_an_index(self):
        preview = self.cli("migrate")
        target = Path(preview["path"])
        target.parent.mkdir()
        target.write_bytes(b"personal")
        self.cli("migrate", "--apply", preview["digest"], error=True)
        self.assertEqual(target.read_bytes(), b"personal")
        self.assertEqual(self.cli("check")["migration"]["status"], "invalid")
        (self.root / ".agent-loop").mkdir()
        self.cli("migrate", "--part", "guidance", error=True)
        self.assertFalse(self.agents.exists())

    def test_history_application_updates_an_existing_snapshot_only(self):
        page = Path(self.cli("board")["board"])
        before = page.read_bytes()
        proposal = self.cli("migrate")
        self.assertEqual(page.read_bytes(), before)
        response = self.cli("migrate", "--apply", proposal["digest"])
        self.assertEqual(response.get("board"), str(page))
        self.assertNotEqual(page.read_bytes(), before)
        self.assertIn(b'"migration":{"status":"current"', page.read_bytes())

    def test_restore_preserves_later_local_edits_and_fresh_adoption_writes_only_the_guide(self):
        self.agents.write_bytes(self.guide())
        plan = self.cli("migrate", "--part", "guidance")
        self.cli("migrate", "--part", "guidance", "--apply", plan["digest"])
        self.agents.write_bytes(self.agents.read_bytes() + b"# New rules\n")
        self.cli("migrate", "--part", "restore", error=True)
        self.assertTrue(self.agents.read_bytes().endswith(b"# New rules\n"))
        self.root = self.root.parent / "new"
        self.root.mkdir()
        plan = self.cli("migrate", "--part", "guidance")
        self.assertEqual(self.contents(), {})
        self.cli("migrate", "--part", "guidance", "--apply", plan["digest"])
        self.assertEqual(list(self.contents()), ["AGENTS.md"])
