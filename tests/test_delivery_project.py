from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.checker_test_support import ROOT
from tests.delivery_project_support import make_project

sys.path.insert(0, str(ROOT / "scripts"))
from delivery_project import read_project


def replace(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    if old not in text:
        raise AssertionError(old)
    path.write_text(text.replace(old, new), encoding="utf-8")


class DeliveryProjectTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.feature = make_project(self.root)
        self.project = self.root / ".agent-loop/project.md"
        self.spec = self.feature / "spec.md"
        self.notes = self.feature / "notes.md"
        self.tasks = self.feature / "tasks.md"
        self.plan = self.feature / "plan.md"

    def read(self):
        def snapshot():
            return {p: p.read_bytes() if p.is_file() else None for p in self.root.rglob("*")}

        before = snapshot()
        result = read_project(self.root)
        self.assertEqual(before, snapshot())
        self.assertEqual(result, json.loads(json.dumps(result)))
        self.assertEqual(set(result), {
            "feature", "directory", "goal", "outcomes", "tasks", "issues",
            "accepted_stories", "active_plan", "plan_tasks", "trace", "boundary", "context",
            "notes_digest", "project_digest", "plan_digest", "non_notes_digest", "binding", "escalations",
        })
        return result

    def test_current_does_not_require_full_coverage_or_invent_a_task(self):
        result = self.read()
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["context"], "CURRENT")
        self.assertEqual(result["feature"], self.feature.name)
        self.assertEqual(result["directory"], self.feature.relative_to(self.root).as_posix())
        self.assertEqual(result["accepted_stories"], ["US1"])
        self.assertEqual(result["active_plan"], "US1")
        self.assertEqual(result["plan_tasks"], ["T001"])
        self.assertRegex(result["trace"], r"^[0-9a-f]{64}$")
        self.assertIn("Implement the accepted recharge", result["goal"])
        self.assertEqual(result["outcomes"], [
            {"id": "AC1", "story": "US1", "title": "充值成功后只入账一次"},
            {"id": "AC2", "story": "US1", "title": "未知状态可查询恢复"},
        ])
        self.assertEqual(result["tasks"], [{
            "id": "T001", "title": "充值成功后只入账一次", "status": "todo",
            "mode": "Agent-ready", "depends_on": [], "outcomes": ["AC1"],
            "stories": ["US1"], "evidence": "none", "review": "pending",
            "drift": "none", "current": False,
        }])

    def test_legacy_root_and_original_approve_and_start_without_later_fields(self):
        for field in ("Decision", "Authorized At", "Evidence"):
            replace(self.notes, f"Later Start {field}: none\n", "")
        for path in (self.project, self.spec):
            replace(path, ".agent-loop/", "agent-loop/")
        self.project.parent.rename(self.root / "agent-loop")
        result = self.read()
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["directory"], "agent-loop/features/2026-07-25-example")

    def test_package_only_needs_complete_later_start_transition(self):
        replace(self.notes, "approve-and-start", "package-only")
        replace(self.notes, "Feature Auto-Loop: enabled", "Feature Auto-Loop: disabled")
        self.assertTrue(self.read()["issues"])
        replace(self.notes, "Later Start Decision: none", "Later Start Decision: approved")
        replace(self.notes, "Later Start Evidence: none", "Later Start Evidence: 用户明确启动 US1")
        for stamp in ("2026-07-25T14:00:00", "2026-07-25T12:30:00+08:00"):
            replace(self.notes, "Authorized At: none", f"Authorized At: {stamp}")
            self.assertTrue(self.read()["issues"])
            replace(self.notes, f"Authorized At: {stamp}", "Authorized At: none")
        replace(self.notes, "Authorized At: none", "Authorized At: 2026-07-25T14:00:00+08:00")
        self.assertEqual(self.read()["issues"], [])

    def test_history_examples_and_ambiguous_records_cannot_supply_current_fields(self):
        for path, old, new in (
            (self.project, "## Current Work", "## History"),
            (self.project, "## Current Work", "## Current Work\nGate Mode: Strict Mode\n## Current Work"),
            (self.project, "Gate Mode:", "Gate Mode: Strict Mode\nGate Mode:"),
            (self.project, "Gate Mode:", "  Gate Mode: Strict Mode\nGate Mode:"),
            (self.project, "Paused Features: none", "Paused Features:\n- 2026-07-25-example"),
            (self.project, "Gate Mode: Feature Auto-Loop", "Gate Mode: Strict Mode"),
            (self.project, "Gate Mode Scope: 2026-07-25-example", "Gate Mode Scope: other"),
            (self.notes, "Status: active", "Status: paused"),
            (self.notes, "Gate 1 Decision: accepted", "Gate 1 Decision: revise"),
            (self.notes, "Implementation Readiness: accepted", "Implementation Readiness: preparing"),
            (self.notes, "Gate 2 Reviewed At: 2026-07-25T13:00:00+08:00", "Gate 2 Reviewed At: pending"),
            (self.notes, "Feature Auto-Loop: enabled", "Feature Auto-Loop: disabled"),
            (self.notes, "Gate 2 Decision: approve-and-start", "~~~md\nGate 2 Decision: approve-and-start\n~~~"),
            (self.notes, "Gate 2 Decision:", "Gate 2 Decision: pause\nGate 2 Decision:"),
            (self.notes, "Gate 2 Accepted Stories: US1", "## History\nGate 2 Accepted Stories: US1"),
            (self.notes, "Gate 2 Accepted Stories: US1", "Gate 2 Accepted Stories: US2"),
            (self.notes, "Gate 2 Agent-ready Tasks: T001", "Gate 2 Agent-ready Tasks: pending"),
            (self.notes, "Active Plan Scope: US1", "Active Plan Scope: T999"),
            (self.plan, "- ID: US1", "- ID: US2"),
            (self.plan, "- Included Tasks: T001", "- Included Tasks: T999"),
            (self.plan, "Plan Scope:", "Old Scope:"),
            (self.plan, "Plan Scope:", "Plan Scope:\n\nPlan History:"),
            (self.notes, "tests.md, plan.md", "plan.md"),
            (self.notes, "tests.md, plan.md", "tests.md, plan.md, ../unsafe.md"),
            (self.spec, "Status: accepted", "Status: closed"),
            (self.spec, "### US1:", "### US2:"),
            (self.spec, "## Product Requirement Source", "~~~\n## Product Requirement Source"),
        ):
            with self.subTest(old=old, new=new):
                original = path.read_bytes()
                replace(path, old, new)
                self.assertTrue(self.read()["issues"])
                path.write_bytes(original)

    def test_legacy_and_mixed_acceptance_formats_get_repair_guidance(self):
        for change in ("- text only", "- [AC1] [US1] duplicate", "- [AC3] [US2] new"):
            with self.subTest(change=change):
                original = self.spec.read_bytes()
                with self.spec.open("a", encoding="utf-8") as stream:
                    stream.write(change + "\n")
                self.assertTrue(self.read()["issues"])
                self.spec.write_bytes(original)
        replace(self.spec, "[AC1] [US1]", "AC1")
        self.assertIn("[AC1] [US1]", " ".join(self.read()["issues"]))

    def test_human_gated_dependencies_multi_coverage_and_currentness(self):
        replace(self.tasks, "[ ] T001", "[x] T001")
        replace(self.tasks, "Status: todo", "Status: done")
        self.assertFalse(self.read()["tasks"][0]["current"])
        replace(self.tasks, "Currentness: stale", "Currentness: current")
        self.assertFalse(self.read()["tasks"][0]["current"])
        replace(self.tasks, "Review: pending", "Review: notes.md#review")
        replace(self.tasks, "Evidence: none", "Evidence: notes.md#evidence")
        with self.tasks.open("a", encoding="utf-8") as stream:
            stream.write("""
- [ ] T002 [US1] 核对状态
  - Status: blocked
  - Mode: Human-gated
  - Depends on: T001
  - Covers Stories: US1
  - Acceptance: AC1, AC2

## History

- [x] T002 [US1] 旧记录
  - Status: done
  - Mode: Agent-ready
""")
        result = self.read()
        self.assertEqual(result["issues"], [])
        first, second = result["tasks"]
        self.assertTrue(first["current"])
        self.assertEqual(first["review"], "notes.md#review")
        self.assertEqual(second["mode"], "Human-gated")
        self.assertEqual(second["depends_on"], ["T001"])
        self.assertEqual(second["outcomes"], ["AC1", "AC2"])

    def test_unknown_or_contradictory_task_fields_cannot_imply_permission(self):
        for old, new in (
            ("Mode: Agent-ready", "Mode: maybe"),
            ("Mode: Agent-ready", "Mode: Human-gated\n  - Mode: Agent-ready"),
            ("Drift: none", "Drift: none\n   - Mode: Human-gated"),
            ("Mode: Agent-ready", "## History\n  - Mode: Agent-ready"),
            ("Status: todo", "Status: complete"),
            ("Covers Stories: US1", "Covers Stories: US2"),
            ("Acceptance: AC1", "Acceptance: AC12"),
            ("Depends on: none", "Depends on: manually check"),
            ("[ ] T001", "[x] T001"),
            ("[ ] T001", "[ ] T002\n- [ ] T001"),
            ("Drift: none", "Drift: none\n## Other Tasks\n- [ ] T002 [US1] overlooked"),
            ("Drift: none", "Drift: none\n## Stage 2: Later\n  - Human Gate: required"),
        ):
            with self.subTest(old=old, new=new):
                original = self.tasks.read_bytes()
                replace(self.tasks, old, new)
                self.assertTrue(self.read()["issues"])
                self.tasks.write_bytes(original)

    def test_stage_barriers_are_not_silently_lost_in_compact_dispatch(self):
        original = self.tasks.read_text(encoding="utf-8")
        for marker in ("- Verification: contract tests", "* Human confirmation: approved by owner?",
                       "+ hUMAN CONFIRMATION: stop", "- Verification: check earlier stage"):
            with self.subTest(marker=marker):
                self.tasks.write_text(original + "\nBarrier:\n" + marker + "\n## Stage 2: Next\n",
                                      encoding="utf-8")
                self.assertIn("阶段", " ".join(self.read()["issues"]))
        self.tasks.write_text(original + "  - Verification: API check\n\nBarrier:\n- Verification:\n"
                              "- Human confirmation: none\n", encoding="utf-8")
        self.assertFalse(self.read()["issues"])

    def test_stage_subheadings_do_not_end_barriers_or_activate_history(self):
        original = self.tasks.read_text(encoding="utf-8")
        following = "\n## Stage 2: Next\n" + original.split("## Stage 1: Recharge\n")[1].replace(
            "T001", "T002").replace("AC1", "AC2")
        for marker in ("### Barrier\n- Human confirmation: owner review",
                       "#### Notes\nBarrier:\n  - Verification: integration",
                       "### Barrier:\n  - Verification: integration",
                       "### Notes\nBarrier:\nHuman confirmation: owner review"):
            with self.subTest(marker=marker):
                self.tasks.write_text(original + "\n" + marker + following, encoding="utf-8")
                self.assertIn("阶段", " ".join(self.read()["issues"]))
        self.tasks.write_text(original + "  - Verification: API check\n"
                              "\n## Task History\n### Barrier\n- Human confirmation: old\n"
                              "- [x] T001 [US1] old\n", encoding="utf-8")
        self.assertFalse(self.read()["issues"])
        self.tasks.write_text(original + "\n### Barrier\n  - Verification: none\n  - Human confirmation: n/a\n"
                              + following, encoding="utf-8")
        self.assertFalse(self.read()["issues"])

    def test_nested_historical_rows_cannot_become_live_tasks(self):
        replace(self.tasks, "## Stage 1: Recharge", "## Stage 1: Recharge\n### History")
        self.assertTrue(self.read()["issues"])

    def test_linked_detail_cannot_hide_a_gate_or_point_to_another_task(self):
        detail = self.feature / "tasks/US1/T001.md"
        detail.parent.mkdir(parents=True)
        replace(self.tasks, "Mode: Agent-ready", "Mode: Agent-ready\n  - Detail: ./tasks/US1/T001.md")
        with self.subTest(fields="missing"):
            self.assertTrue(self.read()["issues"])
        replace(self.notes, "tasks.md, tests.md", "tasks.md, tasks/US1/T001.md, tests.md")
        for fields in ("Task ID: T002", "Task ID: T001\nMode: Human-gated",
                       "Task ID: T001\nHuman Gate: approve changes", "Task ID: T001\nStatus: blocked",
                       "Task ID: T001\nBlocked By: pending decision", "Task ID: T001\nStatus: skipped",
                       "Task ID: T001\n- Human Gate: none\n- Human Gate: verify first",
                       "Task ID: T001\n  - human gate: verify first"):
            with self.subTest(fields=fields):
                detail.write_text("# Task Detail\n" + fields + "\n## Goal\nCheck", encoding="utf-8")
                self.assertTrue(self.read()["issues"])
        detail.write_text("# Task Detail\nTask ID: T001\nMode: Agent-ready\nStatus: todo\n"
                          "Human Gate: none\n## Goal\nCheck\n~~~\nMode: Human-gated\n~~~\n", encoding="utf-8")
        self.assertFalse(self.read()["issues"])
        replace(self.tasks, "Status: todo", "Status: in-progress")
        self.assertFalse(self.read()["issues"])

    def test_skips_need_the_exact_human_scope_removal_record_for_this_task(self):
        replace(self.tasks, "Status: todo", "Status: skipped\n  - Scope Removal: notes.md#accepted-removal")
        replace(self.tasks, "Acceptance: AC1", "Acceptance: none")
        self.assertNotIn("removal", self.read()["tasks"][0])
        with self.notes.open("a", encoding="utf-8") as file:
            file.write("\n### accepted-removal\nT0010 · Human removed the duplicate\n"
                       "- Scope Removal: human-approved\n")
        self.assertNotIn("removal", self.read()["tasks"][0])
        replace(self.notes, "T0010 ·", "T001 ·")
        self.assertEqual(self.read()["tasks"][0]["removal"], "notes.md#accepted-removal")
        replace(self.notes, "human-approved", "under-review")
        self.assertNotIn("removal", self.read()["tasks"][0])

    def test_only_removed_rows_can_retain_prior_story_and_derivation(self):
        with self.notes.open("a", encoding="utf-8") as file:
            file.write("\n### retire\nHuman approved removal of T009 and its story US9\n"
                       "- Scope Removal: human-approved\n")
        active = self.tasks.read_text(encoding="utf-8")
        retired = ("\n- [x] T009 [US9] 旧任务\n  - Status: skipped\n  - Mode: Agent-ready\n"
                   "  - Covers Stories: US9\n  - Acceptance: none\n  - Derived From: T008\n"
                   "  - Scope Removal: notes.md#retire\n")
        self.tasks.write_text(active + retired, encoding="utf-8")
        project = self.read()
        self.assertEqual(project["issues"], [])
        self.assertEqual(project["accepted_stories"], ["US1"])
        self.assertEqual(project["tasks"][1]["stories"], ["US9"])
        for change in (
            retired.replace("skipped", "done"),
            retired.replace("US9", "US1").replace("skipped", "done"),
            retired.replace("T008", "T001").replace("skipped", "done"),
            retired.replace("Covers Stories: US9", "Covers Stories: US1"),
            retired.replace("#retire", "#absent"),
            retired.replace("Acceptance: none", "Acceptance: AC1"),
        ):
            with self.subTest(change=change):
                self.tasks.write_text(active + change, encoding="utf-8")
                self.assertTrue(self.read()["issues"])
        self.tasks.write_text(retired.join(active.split("## Stage 1: Recharge")) if False else
                              active.replace("Depends on: none", "Depends on: T009") + retired, encoding="utf-8")
        self.assertTrue(self.read()["issues"])

    def test_digests_distinguish_raw_progress_inputs(self):
        baseline = self.read()
        for path in (self.project, self.notes):
            self.assertEqual(baseline[f"{path.stem}_digest"], hashlib.sha256(path.read_bytes()).hexdigest())
        for path in (self.tasks, self.notes, self.plan, self.project):
            original = path.read_bytes()
            if b"\r\n" in original:
                path.write_bytes(original.replace(b"\r\n", b"\n"))
            else:
                path.write_bytes(original.replace(b"\n", b"\r\n"))
            updated = self.read()
            self.assertEqual(updated["issues"], [])
            self.assertNotEqual(updated["trace"], baseline["trace"])
            for name in ("notes", "plan", "project"):
                key = f"{name}_digest"
                self.assertEqual(updated[key] != baseline[key], path.stem == name)
            path.write_bytes(original)

    def test_task_detail_links_and_fenced_examples_are_not_current_rows(self):
        with self.tasks.open("a", encoding="utf-8") as stream:
            stream.write("""
## Task Details

- [T001](tasks/US1/T001.md)

~~~md
## Stage 2: Old
- [ ] T002 [US1] obsolete
  - Mode: Human-gated
~~~
""")
        result = self.read()
        self.assertEqual(result["issues"], [])
        self.assertEqual([t["id"] for t in result["tasks"]], ["T001"])

    def test_context_authority_must_not_come_only_from_fenced_examples(self):
        replace(self.spec, "## Product Requirement Source", "~~~md\n## Product Requirement Source")
        replace(self.spec, "## Problem / Goal", "~~~\n## Problem / Goal")
        self.assertTrue(self.read()["issues"])

    def test_project_bullet_fields_are_not_all_paused_features(self):
        replace(self.project, "Paused Features: none", "- Paused Features: none")
        replace(self.project, "Gate Mode", "- Gate Mode")
        self.assertEqual(self.read()["issues"], [])

    def test_paused_features_match_whole_ids_in_markdown_lists(self):
        original = self.project.read_text(encoding="utf-8")
        for heading, bullet in (("Paused Features:", "-"), ("* Paused Features:", "*"), ("+ Paused Features:\n", "+")):
            for suffix in ("-ui", ""):
                with self.subTest(bullet=bullet, suffix=suffix):
                    paused = (f"{heading}\n  {bullet} 2026-07-24-other\n"
                              f"  {bullet} `.agent-loop/features/{self.feature.name}{suffix}/`")
                    self.project.write_text(original.replace("Paused Features: none", paused), encoding="utf-8")
                    self.assertEqual(bool(self.read()["issues"]), not suffix)

    def test_managed_dispatch_honors_another_flat_spec_and_pending_memory_transaction(self):
        from delivery_loop import Controller
        subprocess.run(["git", "init", "-q", "--template="], cwd=self.root, check=True)
        controller = Controller(self.root)
        grant = "notes.md#human-decisions · 2026-07-25 US1"
        controller.start(grant)
        sibling = self.feature.parent / "2026-07-26-other"
        sibling.mkdir()
        spec = sibling / "spec.md"
        spec.write_text("Status: active\n", encoding="utf-8")
        self.assertIsNone(controller.claim(grant))
        spec.write_text("Status: closed\n", encoding="utf-8")
        pending = self.project.parent / "memory-merges/MM-0123456789ab/.memory-reconciliation-txn/pending"
        pending.mkdir(parents=True)
        self.assertIsNone(controller.claim(grant))
        self.assertNotIn("pending", controller.inspect())
        pending.rmdir()
        self.assertIsNotNone(controller.claim(grant))

    def test_boundary_allows_plan_rotation_and_evidence_but_tracks_acceptance(self):
        baseline = self.read()
        boundary = baseline["boundary"]
        self.assertTrue(boundary)
        replace(self.project, "Paused Features: none", "Paused Features: none\nNext Suggested Action: test")
        replace(self.tasks, "Status: todo", "Status: in-progress")
        replace(self.notes, "## Verification Evidence", "## Verification Evidence\nFresh proof.")
        replace(self.notes, "Active Plan Scope: US1", "Active Plan Scope: T001")
        replace(self.plan, "Type: story", "Type: task")
        replace(self.plan, "ID: US1", "ID: T001")
        rotated = self.read()
        self.assertEqual(rotated["issues"], [])
        self.assertEqual(rotated["boundary"], boundary)
        self.assertNotEqual(rotated["trace"], baseline["trace"])
        for path, old in ((self.spec, "只入账一次"), (self.feature / "tests.md", "余额"),
                          (self.notes, "13:00:00")):
            original = path.read_bytes()
            replace(path, old, "13:01:00" if path == self.notes else "修改")
            self.assertNotEqual(self.read()["boundary"], boundary)
            path.write_bytes(original)
        replace(self.notes, "Verification Profile: high-assurance", "Verification Profile: focused")
        self.assertNotEqual(self.read()["boundary"], boundary)

    def test_no_plan_needs_specific_matching_task_decision(self):
        self.plan.unlink()
        replace(self.notes, "tests.md, plan.md", "tests.md")
        replace(self.notes, "Active Plan Scope: US1", "Active Plan Scope: T001")
        replace(self.notes, "Gate 2 Plan Evidence: plan.md", "Gate 2 Plan Evidence: no-plan:T001")
        replace(self.notes, "No-Plan Decision: none", "No-Plan Decision: T001")
        self.assertTrue(self.read()["issues"])
        replace(self.tasks, "Drift: none", "Drift: none\n  - No-Plan Decision: accepted")
        result = self.read()
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["plan_tasks"], ["T001"])

    def test_unlisted_detail_and_contract_change_are_not_silently_ignored(self):
        contract = self.feature / "contracts/recharge.md"
        contract.parent.mkdir()
        contract.write_text("# Recharge\n", encoding="utf-8")
        self.assertTrue(self.read()["issues"])
        replace(self.notes, "tests.md, plan.md", "tests.md, plan.md, contracts/recharge.md")
        result = self.read()
        self.assertEqual(result["issues"], [])
        replace(contract, "Recharge", "New behavior")
        self.assertNotEqual(result["boundary"], self.read()["boundary"])

    def test_context_changed_and_blocked_do_not_fall_through(self):
        product = self.root / ".agent-loop/requirements/2026-07-25-example/product.md"
        with product.open("a", encoding="utf-8") as stream:
            stream.write("\nUpdated\n")
        result = self.read()
        self.assertEqual(result["context"], "CHANGED")
        self.assertTrue(result["issues"])
        product.unlink()
        result = self.read()
        self.assertEqual(result["context"], "BLOCKED")
        self.assertTrue(result["issues"])

    def test_ambiguous_missing_unsafe_and_archived_roots_fail_closed(self):
        self.assertTrue(read_project(self.root / "missing")["issues"])
        (self.root / "agent-loop").mkdir()
        self.assertTrue(self.read()["issues"])
        (self.root / "agent-loop").rmdir()
        for prefix in ("../.agent-loop/features/", ".agent-loop/features/2026-07/", "/tmp/"):
            original = self.project.read_bytes()
            replace(self.project, ".agent-loop/features/", prefix)
            self.assertTrue(self.read()["issues"])
            self.project.write_bytes(original)
        (self.feature.parent / "2026-07" / self.feature.name).mkdir(parents=True)
        self.assertTrue(self.read()["issues"])

    def test_symlinked_input_and_missing_materials_are_not_followed_or_repaired(self):
        for path in (self.project, self.spec, self.feature / "tests.md", self.tasks, self.plan):
            with self.subTest(path=path.name):
                target = self.root / "outside.md"
                path.rename(target)
                self.assertTrue(self.read()["issues"])
                try:
                    path.symlink_to(target)
                except OSError as error:
                    if getattr(error, "winerror", None) == 1314:
                        self.skipTest("Windows symlink privilege is unavailable")
                    raise
                self.assertTrue(self.read()["issues"])
                path.unlink()
                target.rename(path)
