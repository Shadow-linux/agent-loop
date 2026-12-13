"""A real temporary git worktree, independent invocations and conflicting evidence."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.delivery_project_support import make_project

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from delivery_loop import Controller, DeliveryError

GRANT = "notes.md#human-decisions · 2026-07-25 US1"


def replace(path, before, after):
    original = path.read_text(encoding="utf-8")
    assert before in original, path
    path.write_text(original.replace(before, after, 1), encoding="utf-8")


def result(item, **updates):
    data = dict(ticket=item["ticket"], result="pass", scope="within-approved-boundary",
                summary="已在授权内核对", evidence="task verification")
    data.update(updates)
    return data


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        self.feature = make_project(self.root)
        self.tasks = self.feature / "tasks.md"
        self.notes = self.feature / "notes.md"
        self.controller = Controller(self.root)

    def cover(self):
        replace(self.tasks, "Acceptance: AC1", "Acceptance: AC1, AC2")

    def begin(self):
        self.cover()
        self.controller.start(GRANT)
        first = self.controller.claim(GRANT)
        self.assertEqual(first["action"], "prepare")
        self.controller.finish(result(first))
        second = self.controller.claim(GRANT)
        self.assertEqual(second["action"], "implement")
        return second

    def implement(self):
        item = self.begin()
        (self.root / "app.py").write_text("a = 1\n")
        replace(self.tasks, "Status: todo", "Status: in-progress")
        self.controller.finish(result(item))
        check = self.controller.claim(GRANT)
        self.assertEqual(check["action"], "verify")
        return check

    def test_preview_is_read_only_and_does_not_grant(self):
        self.assertEqual(self.controller.inspect()["status"], "idle")
        self.assertEqual(self.controller.inspect()["next"]["action"], "start")
        self.assertFalse((self.root / ".git/agent-loop").exists())
        with self.assertRaises(DeliveryError):
            self.controller.start("pending")
        with self.assertRaises(DeliveryError):
            self.controller.claim(GRANT)

    def test_pending_effects_cannot_be_replaced_by_a_fresh_round(self):
        item = self.begin()
        revision = self.controller.inspect()["revision"]
        for name in ("app.py", "tasks.md"):
            path = self.root / name if name == "app.py" else self.tasks
            previous = path.read_bytes() if path.exists() else None
            path.write_bytes((previous or b"") + b"\n# New work\n")
            with self.subTest(name=name), self.assertRaises(DeliveryError):
                self.controller.start(GRANT, replace=revision, ticket=item["ticket"], evidence="检查现场")
            self.assertEqual(self.controller.inspect()["pending"]["ticket"], item["ticket"])
            if previous is None:
                path.unlink()
            else:
                path.write_bytes(previous)

    def test_managed_start_checks_real_entry_not_just_the_gate_mode(self):
        project = self.root / ".agent-loop/project.md"
        original = project.read_bytes()
        for row in ("Current Memory Merge Status: 待人类决定", "Current Memory Merge Blocker: 未核对原始记录",
                    "## Remote Entry\nMode: remote-entry", "   ## Remote Entry\nMode: local-shadow"):
            project.write_bytes(original + ("\n"+row+"\n").replace("\n", "\r\n").encode())
            with self.subTest(row=row), self.assertRaises(DeliveryError):
                self.controller.start(GRANT)
            self.assertIsNone(self.controller.store.read())

    def test_in_progress_task_cannot_rewrite_its_checks_or_detail(self):
        detail = self.feature / "tasks/T001.md"
        detail.parent.mkdir()
        detail.write_text("Original test", encoding="utf-8")
        replace(self.notes, "tasks.md, tests.md", "tasks.md, tasks/T001.md, tests.md")
        replace(self.tasks, "  - Status: todo",
                "  - Verification: integration test\n  - Design Slices: DS1\n  - Status: todo")
        item = self.implement()
        for path, before, after in ((self.tasks, "integration test", "smoke only"),
                                    (self.tasks, "DS1", "DS2"), (detail, "Original test", "Skip integration")):
            original = path.read_bytes()
            replace(path, before, after)
            with self.subTest(before=before), self.assertRaises(DeliveryError):
                self.controller.finish(result(item))
            path.write_bytes(original)
        self.assertEqual(self.controller.finish(result(item))["next"]["action"], "review")

    def test_verification_cannot_add_requirements_mid_check(self):
        check = self.implement()
        replace(self.tasks, "Status: in-progress", "Status: in-progress\n  - Verification: integration")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(check))

    def test_verification_cannot_drop_requirements_mid_check(self):
        replace(self.tasks, "Status: todo", "Status: todo\n  - Verification: integration")
        check = self.implement()
        replace(self.tasks, "Status: in-progress\n  - Verification: integration", "Status: in-progress")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(check))

    def test_saved_failure_must_be_reconciled_before_resuming(self):
        check = self.implement()
        failure = result(check, result="fail", evidence="unexpected empty result")
        candidate = self.controller.store.candidate(check["ticket"])
        candidate.write_text(json.dumps(failure), encoding="utf-8")
        view = self.controller.inspect()
        with self.assertRaises(DeliveryError):
            self.controller.start(GRANT, replace=view["revision"], ticket=check["ticket"], evidence="new round")
        with self.assertRaises(DeliveryError):
            self.controller.resume(GRANT, "interrupted", ticket=check["ticket"])
        self.assertEqual(self.controller.inspect()["pending"]["ticket"], check["ticket"])
        self.assertEqual(self.controller.finish(failure)["next"]["action"], "repair")
        self.assertFalse(candidate.exists())

    def test_second_flat_owner_blocks_start_dispatch_and_result(self):
        self.cover()
        sibling = self.feature.parent / "2026-07-26-other"
        sibling.mkdir()
        notes = sibling / "notes.md"
        notes.write_bytes(self.notes.read_bytes())
        with self.assertRaises(DeliveryError):
            self.controller.start(GRANT)
        notes.unlink()
        self.controller.start(GRANT)
        notes.write_bytes(self.notes.read_bytes())
        self.assertIsNone(self.controller.claim(GRANT))
        self.assertNotIn("pending", self.controller.inspect())
        notes.unlink()
        item = self.controller.claim(GRANT)
        notes.write_bytes(self.notes.read_bytes())
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(item))
        self.assertEqual(self.controller.inspect()["pending"]["ticket"], item["ticket"])
        replace(notes, "Status: active", "Status: closed")
        self.assertEqual(self.controller.finish(result(item))["next"]["action"], "implement")

    def test_managed_and_local_owners_do_not_dispatch_over_each_other(self):
        from work_store import Workspace
        from work import update
        memory = self.root / ".agent-loop"
        saved = self.root / "managed"
        memory.rename(saved)
        opened = update(Workspace(self.root), {"goal": "新交付"})["work"]
        (memory / "work").rename(saved / "work")
        memory.rmdir()
        saved.rename(memory)
        with self.assertRaises(DeliveryError):
            self.controller.start(GRANT)
        (memory / "work").rename(self.root / "saved-work")
        self.controller.start(GRANT)
        (self.root / "saved-work").rename(memory / "work")
        self.assertIsNone(self.controller.claim(GRANT))
        self.assertNotIn("pending", self.controller.inspect())
        self.assertEqual(Workspace(self.root).records()[0]["id"], opened["id"])

    def test_closed_managed_handoff_does_not_hide_a_new_local_goal(self):
        from board_project import build_project, summarize
        from examples.autonomous_delivery import Experiment
        from work_store import Workspace
        from work import update
        with tempfile.TemporaryDirectory() as tmp:
            host = Experiment(Path(tmp).resolve())
            controller = Controller(host.root)
            controller.start(GRANT)
            self.assertTrue(controller.drive(GRANT, host.perform)["failure_review"])
            self.assertEqual(controller.drive(GRANT, host.perform)["status"], "ready-for-review")
            project = host.root / ".agent-loop/project.md"
            spec = host.feature / "spec.md"
            replace(project, "Active Feature: `.agent-loop/features/" +
                    host.feature.name + "/`", "Active Feature: none")
            original = project.read_bytes()
            replace(project, "Gate Mode: Feature Auto-Loop", "Gate Mode: Strict Mode")
            replace(project, "Paused Features: none", "Paused Features:\n- " + host.feature.name)
            replace(host.notes, "Status: active", "Status: paused")
            replace(spec, "Status: accepted", "Status: paused")
            checkpoint = controller.store.read()
            self.assertTrue(checkpoint.get("memory"))
            for stage in ("paused", "stale-pointer", "paused-spec"):
                if stage == "stale-pointer":
                    replace(host.notes, "Status: paused", "Status: closed")
                    replace(spec, "Status: paused", "Status: accepted")
                if stage == "paused-spec":
                    project.write_bytes(original)
                    replace(spec, "Status: accepted", "Status: paused")
                with self.subTest(stage=stage):
                    self.assertTrue(build_project(host.root, controller)["delivery"])
                    with self.assertRaises(ValueError):
                        update(Workspace(host.root), {"goal": "不能从暂停推定已关闭"})
                self.assertEqual(controller.store.read(), checkpoint)
            replace(spec, "Status: paused", "Status: accepted")
            ongoing = update(Workspace(host.root), {"goal": "新目标"})["work"]
            for field in ("Active Feature: none", "  - Active Feature: `none`", ""):
                (host.root / ".agent-loop/project.md").write_text(
                    "Status: active\n## Current Work\n" + field + "\n", encoding="utf-8")
                for command in ("start", "check"):
                    with self.subTest(field=field, command=command):
                        model = build_project(host.root, Controller(host.root))
                        self.assertEqual(summarize(model, command).get("work"), ongoing)
                        self.assertFalse(any("两份活动交付" in warning for warning in model["warnings"]))

    def test_gate_and_current_mode_survive_no_implicit_resume(self):
        self.controller.start(GRANT)
        with self.assertRaises(DeliveryError):
            self.controller.claim("different-host")
        self.assertEqual(self.controller.inspect()["next"]["outcome"], "AC2")
        replace(self.notes, "Status: active", "Status: paused")
        self.assertIsNone(self.controller.claim(GRANT))
        self.assertEqual(self.controller.inspect()["status"], "needs-human")

    def test_claim_survives_interruption_and_one_ticket_applies_once(self):
        item = self.begin()
        restarted = Controller(self.root)
        self.assertEqual(restarted.inspect()["status"], "in-flight")
        self.assertIsNone(restarted.claim(GRANT))
        with self.assertRaises(DeliveryError):
            restarted.finish(result(item, ticket="wrong"))
        with self.assertRaises(DeliveryError):
            restarted.resume(GRANT, "checked checkout")
        restarted.resume(GRANT, "worker exited before the write, rechecked", ticket=item["ticket"])
        self.assertEqual(restarted.inspect()["next"]["action"], "prepare")
        with self.assertRaises(DeliveryError):
            restarted.finish(result(item))
        self.assertEqual(restarted.inspect()["budget"]["steps"], 2)

    def test_replanning_must_close_the_observed_gap(self):
        self.controller.start(GRANT)
        item = self.controller.claim(GRANT)
        self.assertEqual(item["action"], "replan")
        with self.assertRaisesRegex(DeliveryError, "AC2"):
            self.controller.finish(result(item))
        self.cover()
        with self.assertRaisesRegex(DeliveryError, "notes.md"):
            self.controller.finish(result(item))
        with self.notes.open("a", encoding="utf-8") as file:
            file.write("\n## Gate Drift Assessments\nAC2 · within-approved-boundary · existing story US1\n")
        self.controller.finish(result(item))
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(item))
        self.assertEqual(self.controller.inspect()["next"]["action"], "prepare")

    def test_replan_keeps_human_approved_skips_out_of_the_mapping(self):
        with self.tasks.open("a", encoding="utf-8") as file:
            file.write("\n- [x] T002 [US1] removed option\n  - Status: skipped\n  - Mode: Human-gated\n"
                       "  - Covers Stories: US1\n  - Acceptance: none\n  - Scope Removal: notes.md#drop-t002\n")
        self.assertTrue(self.controller.inspect()["risks"] or self.controller.inspect()["status"] == "blocked")
        with self.notes.open("a", encoding="utf-8") as file:
            file.write("\n### drop-t002\nT002\n- Scope Removal: human-approved\n")
        self.controller.start(GRANT)
        item = self.controller.claim(GRANT)
        self.assertEqual(item["action"], "replan")
        with self.notes.open("a", encoding="utf-8") as f:
            f.write("\n## Gate Drift Assessments\nAC2 within-approved-boundary\n")
        replace(self.tasks, "Acceptance: none", "Acceptance: AC2")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(item))
        replace(self.tasks, "Acceptance: AC2", "Acceptance: none")
        self.cover()
        self.assertEqual(self.controller.finish(result(item))["next"]["action"], "prepare")

    def test_mixed_case_dependency_is_not_a_parallel_task(self):
        row = self.tasks.read_text(encoding="utf-8").split("- [ ] ", 1)[1]
        with self.tasks.open("a", encoding="utf-8") as f:
            f.write("\n- [ ] " + row.replace("T001", "T002").replace("AC1", "AC2")
                    .replace("Depends on: none", "Depends On: T001"))
        self.controller.start(GRANT)
        item = self.controller.claim(GRANT)
        view = self.controller.finish(result(item, result="deferred"))
        self.assertEqual(view["status"], "blocked")
        self.assertIsNone(self.controller.claim(GRANT))
        replace(self.tasks, "Depends on: none", "DEPENDS ON: T002")
        self.assertEqual(self.controller.resume(GRANT, "reviewed current graph")["status"], "blocked")

    def test_a_replan_cannot_remove_a_task(self):
        self.controller.start(GRANT)
        item = self.controller.claim(GRANT)
        self.cover()
        replace(self.tasks, "T001", "T002")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(item))

    def test_a_replan_cannot_repurpose_an_existing_task(self):
        self.controller.start(GRANT)
        item = self.controller.claim(GRANT)
        self.cover()
        replace(self.tasks, "[US1] 充值成功后只入账一次", "[US1] Change the public API")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(item))

    def test_unattested_pass_and_unconfirmed_drift_do_not_advance(self):
        item = self.implement()
        for update in (dict(evidence="none"), dict(scope="unresolved"), dict(result="done")):
            with self.assertRaises(DeliveryError):
                self.controller.finish(result(item, **update))
        self.assertEqual(self.controller.inspect()["status"], "in-flight")

    def test_failed_check_then_repair_then_original_check(self):
        item = self.implement()
        self.controller.finish(result(item, result="fail", evidence="expected 2, got 1"))
        repair = self.controller.claim(GRANT)
        self.assertEqual(repair["action"], "repair")
        self.assertEqual(repair["previous"]["evidence"], "expected 2, got 1")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(repair))
        (self.root / "app.py").write_text("a = 2\n")
        self.controller.finish(result(repair))
        self.assertEqual(self.controller.inspect()["next"]["action"], "verify")
        retry = self.controller.claim(GRANT)
        self.assertEqual(retry["recheck"]["evidence"], "expected 2, got 1")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(retry, evidence="lint only"))
        self.controller.finish(result(retry, evidence="a == 2", recheck=item["step"]))
        self.assertEqual(self.controller.inspect()["next"]["action"], "review")

    def test_blocked_repair_preserves_the_patch_for_owner_adoption_and_original_recheck(self):
        check = self.implement()
        self.controller.finish(result(check, result="fail", evidence="expected 2, got 1"))
        repair = self.controller.claim(GRANT)
        app = self.root / "app.py"
        app.write_text("a = 2\n")
        stopped = self.controller.finish(result(repair, result="blocked", scope="unresolved", route="ask",
                                                summary="confirm diff ownership", evidence="app.py now sets a = 2"))
        self.assertEqual(stopped["budget"]["repairs"], 1)
        controller = Controller(self.root)
        self.assertIsNone(controller.claim(GRANT))
        resumed = controller.resume(GRANT, "owner confirmed the existing patch and unchanged scope")
        self.assertEqual(stopped["budget"], resumed["budget"])
        if resumed["next"]["action"] == "prepare":
            controller.finish(result(controller.claim(GRANT)))
        adopt = controller.claim(GRANT)
        self.assertEqual(adopt["action"], "repair")
        self.assertEqual(adopt["proof"].get("repair_candidate"), controller.store.fingerprint())
        self.assertEqual(adopt["proof"]["evidence"], "expected 2, got 1")
        with self.assertRaises(DeliveryError):
            controller.finish(result(adopt))
        app.write_text("a = 3\n")
        with self.assertRaises(DeliveryError):
            controller.finish(result(adopt, result="present"))
        app.write_text("a = 2\n")
        view = controller.finish(result(adopt, result="present", evidence="reviewed app.py: a = 2"))
        self.assertEqual(view["budget"]["repairs"], 2)
        retry = controller.claim(GRANT)
        self.assertEqual((retry["action"], retry["recheck"]["step"]), ("verify", check["step"]))
        with self.assertRaises(DeliveryError):
            controller.finish(result(retry))
        view = controller.finish(result(retry, recheck=check["step"], evidence="a == 2"))
        self.assertEqual(view["next"]["action"], "review")

    def test_abandoned_repair_reverted_to_the_failed_code_is_not_a_candidate(self):
        check = self.implement()
        self.controller.finish(result(check, result="fail", evidence="expected 2, got 1"))
        repair = self.controller.claim(GRANT)
        app = self.root / "app.py"
        app.write_text("a = 2\n")
        self.controller.finish(result(repair, result="blocked", route="ask"))
        app.write_text("a = 1\n")
        self.controller.resume(GRANT, "reviewed reverted diff")
        self.controller.finish(result(self.controller.claim(GRANT)))
        retry = self.controller.claim(GRANT)
        self.assertEqual(retry["action"], "repair")
        self.assertFalse(retry["proof"].get("repair_candidate"))
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(retry, result="present"))

    def recheck_done_task(self, *, max_repairs=0, linked=False):
        row = self.tasks.read_text(encoding="utf-8").split("## Stage 1: Recharge\n", 1)[1]
        with self.tasks.open("a", encoding="utf-8") as f:
            f.write(row.replace("T001", "T002").replace("AC1", "AC2").replace("Depends on: none", "Depends on: T001"))
        replace(self.notes, "Gate 2 Agent-ready Tasks: T001", "Gate 2 Agent-ready Tasks: T001, T002")
        replace(self.tasks, "[ ] T001", "[x] T001")
        replace(self.tasks, "Status: todo", "Status: done\n  - Verification: integration")
        replace(self.tasks, "Evidence: none", "Evidence: notes.md#original")
        replace(self.tasks, "Review: pending", "Review: notes.md#original")
        replace(self.tasks, "Currentness: stale", "Currentness: current")
        if linked:
            detail = self.feature / "tasks/T001.md"
            detail.parent.mkdir()
            detail.write_text("# Task Detail\nTask ID: T001\nMode: Agent-ready\nStatus: done\n"
                              "## Task Done Gate\nEvidence: notes.md#original\n"
                              "Task Completion Review: notes.md#original\n"
                              "Task Completion Review Currentness: current\nDrift: none\n", encoding="utf-8")
            replace(self.tasks, "Mode: Agent-ready", "Mode: Agent-ready\n  - Detail: tasks/T001.md")
            replace(self.notes, "tasks.md, tests.md", "tasks.md, tasks/T001.md, tests.md")
        with self.notes.open("a", encoding="utf-8") as f:
            f.write("\n### original\nT001 passed integration before the recent change\n")
        self.controller.start(GRANT, max_repairs=max_repairs)
        self.controller.finish(result(self.controller.claim(GRANT)))
        check = self.controller.claim(GRANT)
        self.assertEqual((check["action"], check["task"]), ("verify", "T001"))
        return check

    def withdraw_proof(self):
        replace(self.tasks, "[x] T001", "[ ] T001")
        replace(self.tasks, "Status: done", "Status: review")
        replace(self.tasks, "Currentness: current", "Currentness: stale")

    def refresh_first_review(self, old):
        item = self.controller.claim(GRANT)
        self.assertEqual((item["action"], item["task"]), ("review", "T001"))
        proof = f"proof-{item['step']}"
        if item["tasks"][0]["status"] == "review":
            replace(self.tasks, "[ ] T001", "[x] T001")
            replace(self.tasks, "Status: review", "Status: done")
            replace(self.tasks, "Currentness: stale", "Currentness: current")
        for field in ("Evidence", "Task Completion Review"):
            replace(self.tasks, f"{field}: notes.md#{old}", f"{field}: notes.md#{proof}")
        with self.notes.open("a", encoding="utf-8") as f:
            f.write(f"\n### {proof}\nT001 · {item['proof']['evidence']} · checked rollback\n")
        self.controller.finish(result(item, evidence=f"notes.md#{proof}"))
        return proof

    def test_frozen_detail_allows_retraction_and_fresh_review_on_the_live_row(self):
        check = self.recheck_done_task(max_repairs=1, linked=True)
        detail = self.feature / "tasks/T001.md"
        frozen = detail.read_bytes()
        self.withdraw_proof()
        report = result(check, result="fail", evidence="integration failed")
        replace(detail, "Status: done", "Status: review")
        with self.assertRaises(DeliveryError):
            self.controller.finish(report)
        detail.write_bytes(frozen)
        self.controller.finish(report)
        repair = self.controller.claim(GRANT)
        (self.root / "app.py").write_text("fixed = True\n")
        self.controller.finish(result(repair))
        retry = self.controller.claim(GRANT)
        self.assertEqual(retry["recheck"]["step"], check["step"])
        self.controller.finish(result(retry, recheck=check["step"]))
        proof = self.refresh_first_review("original")
        task = self.controller.inspect()["tasks"][0]
        self.assertEqual((task["proof_state"], task["review"]), ("verified", f"notes.md#{proof}"))
        self.assertEqual(detail.read_bytes(), frozen)

    def test_failed_reassessment_retires_currentness_after_verify_entered_review(self):
        check = self.recheck_done_task()
        replace(self.tasks, "[x] T001", "[ ] T001")
        replace(self.tasks, "Status: done", "Status: review")
        self.controller.finish(result(check))
        review = self.controller.claim(GRANT)
        replace(self.tasks, "Currentness: current", "Currentness: stale")
        report = result(review, result="fail", evidence="rollback no longer works")
        original = self.tasks.read_bytes()
        for old, new in (("Evidence: notes.md#original", "Evidence: none"),
                         ("Review: notes.md#original", "Review: notes.md#other"),
                         ("Verification: integration", "Verification: smoke"),
                         ("Status: todo", "Status: in-progress")):
            replace(self.tasks, old, new)
            with self.subTest(old=old), self.assertRaises(DeliveryError):
                self.controller.finish(report)
            self.tasks.write_bytes(original)
        view = self.controller.finish(report)
        self.assertEqual(view["status"], "exhausted")
        self.assertFalse(view["tasks"][0]["current"])
        self.assertEqual(self.controller.store.read()["rechecks"]["review/T001"]["step"], review["step"])

    def test_blocked_reassessment_can_resume_without_restoring_the_old_completion(self):
        check = self.recheck_done_task(linked=True)
        replace(self.tasks, "[x] T001", "[ ] T001")
        replace(self.tasks, "Status: done", "Status: review")
        self.controller.finish(result(check))
        review = self.controller.claim(GRANT)
        replace(self.tasks, "Currentness: current", "Currentness: stale")
        stopped = self.controller.finish(result(review, result="blocked", route="scan"))
        self.assertEqual(stopped["status"], "blocked")
        self.controller.resume(GRANT, "verified rollback owner")
        self.refresh_first_review("original")

    def test_verify_can_retire_a_previous_review_before_reassessment(self):
        check = self.recheck_done_task()
        self.withdraw_proof()
        view = self.controller.finish(result(check))
        self.assertFalse(view["tasks"][0]["current"])
        self.assertEqual(view["next"]["action"], "review")

    def test_intervening_dependency_repair_needs_owner_reassessment_of_landed_patch(self):
        self.shared_repair(landed_patch=True)

    def test_dependency_repair_can_first_correct_a_failed_dependent_after_rebind(self):
        self.shared_repair(landed_patch=False)

    def shared_repair(self, *, landed_patch):
        if not landed_patch:
            replace(self.notes, "Verification Profile: high-assurance", "Verification Profile: focused")
            replace(self.notes, "Profile Floor: data", "Profile Floor: none")
        app = self.root / "app.py"
        app.write_text("credits = 1\nstatus = 'unknown'\n")
        replace(self.feature / "plan.md", "Included Tasks: T001", "Included Tasks: T001, T002")
        controller = self.controller

        def claim(action, task):
            item = controller.claim(GRANT)
            self.assertEqual((item["action"], item["task"]), (action, task))
            return item

        controller.finish(result(self.recheck_done_task(max_repairs=3)))
        first = self.refresh_first_review("original")
        controller.finish(result(claim("prepare", "T002")))
        item = claim("implement", "T002")
        replace(self.tasks, "Status: todo", "Status: in-progress")
        controller.finish(result(item, result="present", evidence="status lookup exists"))
        failed = claim("verify", "T002")
        controller.finish(result(failed, result="fail", evidence="recovery returns unknown"))
        if landed_patch:
            repair = claim("repair", "T002")
            app.write_text("credits = 2\nstatus = 'confirmed'\n")
            controller.finish(result(repair, result="blocked", route="scan"))
            controller.resume(GRANT, "checked the landed status change")
        else:
            replace(self.notes, "Verification Profile: focused", "Verification Profile: high-assurance")
            self.record_escalation("focused", "high-assurance")
            controller.resume(GRANT, "existing obligations retained", rebind_profile="notes.md#strengthened")
            self.assertFalse(controller.store.read()["work"]["T002"].get("repair_candidate"))
        controller.finish(result(claim("prepare", "T001")))
        dependency = claim("verify", "T001")
        self.withdraw_proof()
        controller.finish(result(dependency, result="fail", evidence="credits duplicated"))
        repair = claim("repair", "T001")
        app.write_text("credits = 1\nstatus = 'confirmed'\n")
        controller.finish(result(repair))
        controller.resume(GRANT, "resumed T001 verification after interruption")
        controller.finish(result(claim("verify", "T001"), recheck=dependency["step"]))
        self.refresh_first_review(first)
        controller.finish(result(claim("prepare", "T002")))
        view = controller.inspect()
        with self.subTest(stage="before owner reassessment"):
            self.assertEqual((view["next"]["action"], view["next"]["task"]), ("reconcile", "T002"))
            self.assertIsNone(controller.claim(GRANT))
        self.assertEqual(view["budget"]["repairs"], 2 if landed_patch else 1)
        controller.resume(GRANT, "owner confirmed status fix still present after the credits correction")
        adopt = claim("repair", "T002")
        with self.subTest(stage="after owner reassessment"):
            self.assertEqual(adopt["proof"]["repair_candidate"], controller.store.fingerprint())
        controller.finish(result(adopt, result="present", evidence="status now confirmed"))
        retry = claim("verify", "T002")
        self.assertEqual(retry["recheck"]["step"], failed["step"])
        with self.assertRaisesRegex(DeliveryError, "recheck"):
            controller.finish(result(retry))
        view = controller.finish(result(retry, recheck=failed["step"]))
        self.assertEqual(view["budget"]["repairs"], 3 if landed_patch else 2)
        self.assertEqual(view["next"]["action"], "review")

    def test_failed_reverification_can_retract_only_the_affected_completion(self):
        check = self.recheck_done_task()
        self.withdraw_proof()
        report = result(check, result="fail", evidence="integration failed on the latest input")
        original = self.tasks.read_bytes()
        for old, new in (("Verification: integration", "Verification: smoke"),
                         ("Evidence: notes.md#original", "Evidence: none"),
                         ("Review: notes.md#original", "Review: none"),
                         ("Currentness: stale", "Currentness: current"),
                         ("Status: todo", "Status: in-progress")):
            replace(self.tasks, old, new)
            with self.subTest(old=old), self.assertRaises(DeliveryError):
                self.controller.finish(report)
            self.tasks.write_bytes(original)
        view = self.controller.finish(report)
        self.assertTrue(view["failure_review"])
        self.assertEqual(view["status"], "exhausted")
        self.assertEqual(view["budget"]["repairs"], 0)
        self.assertIsNone(self.controller.claim(GRANT))
        task, dependent = view["tasks"]
        self.assertEqual((task["status"], task["current"], task["review"]), ("review", False, "notes.md#original"))
        self.assertEqual(dependent["status"], "todo")
        self.assertEqual(view["outcomes"][0]["state"], "failed")
        self.assertEqual(self.controller.store.read()["rechecks"]["verify/T001"]["step"], check["step"])

    def test_reassessment_failure_preserves_the_old_pointer_and_rechecks_the_review(self):
        check = self.recheck_done_task(max_repairs=1)
        self.controller.finish(result(check))
        review = self.controller.claim(GRANT)
        self.assertEqual(review["action"], "review")
        self.withdraw_proof()
        self.controller.finish(result(review, result="fail", evidence="rollback case not handled"))
        repair = self.controller.claim(GRANT)
        self.assertEqual(repair["action"], "repair")
        (self.root / "app.py").write_text("rollback = True\n")
        self.controller.finish(result(repair))
        verify = self.controller.claim(GRANT)
        self.assertEqual(verify["action"], "verify")
        self.controller.finish(result(verify))
        retry = self.controller.claim(GRANT)
        self.assertEqual((retry["action"], retry["recheck"]["step"]), ("review", review["step"]))
        self.assertEqual(retry["tasks"][0]["review"], "notes.md#original")
        with self.assertRaisesRegex(DeliveryError, "recheck"):
            self.controller.finish(result(retry))

    def test_blocked_reverification_can_withdraw_stale_completion_but_not_claim_success(self):
        check = self.recheck_done_task(linked=True)
        self.withdraw_proof()
        view = self.controller.finish(result(check, result="blocked", route="verify", evidence="fixture unavailable"))
        self.assertEqual(view["status"], "blocked")
        self.assertFalse(view["tasks"][0]["current"])
        resumed = self.controller.resume(GRANT, "restored required fixture")
        self.assertEqual(resumed["next"]["action"], "verify")
        self.assertEqual(resumed["next"]["task"], "T001")

    def test_verified_takeover_does_not_force_an_artificial_code_change(self):
        app = self.root / "app.py"
        app.write_text("a = 2\n")
        item = self.begin()
        replace(self.tasks, "Status: todo", "Status: in-progress")
        view = self.controller.finish(result(item, result="present", evidence="app.py L1 already has a = 2"))
        self.assertEqual(view["next"]["action"], "verify")
        self.assertTrue(all(o["state"] != "verified" for o in view["outcomes"]))
        self.assertEqual(app.read_text(), "a = 2\n")
        check = self.controller.claim(GRANT)
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(check, result="present"))
        self.assertEqual(self.controller.finish(result(check))["next"]["action"], "review")

    def test_touching_unrelated_notes_does_not_refresh_old_review(self):
        with self.notes.open("a", encoding="utf-8") as stream:
            stream.write("\n### previous\nT001 check-app = 0\n")
        check = self.implement()
        self.controller.finish(result(check, evidence="check-app = 0"))
        review = self.controller.claim(GRANT)
        replace(self.tasks, "- [ ]", "- [x]")
        replace(self.tasks, "Status: in-progress", "Status: done")
        replace(self.tasks, "Evidence: none", "Evidence: notes.md#previous")
        replace(self.tasks, "Review: pending", "Review: notes.md#previous")
        replace(self.tasks, "Currentness: stale", "Currentness: current")
        with self.notes.open("a", encoding="utf-8") as stream:
            stream.write("\n### unrelated\nunrelated note\n")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(review, evidence="notes.md#previous"))

    def test_repeated_failure_stops_automatic_repairs_even_with_budget_left(self):
        item = self.implement()
        self.controller.finish(result(item, result="fail", evidence="expected 2"))
        repair = self.controller.claim(GRANT)
        (self.root / "app.py").write_text("a = 3\n")
        self.controller.finish(result(repair))
        retry = self.controller.claim(GRANT)
        self.controller.finish(result(retry, result="fail", evidence="expected 2", recheck=item["step"]))
        self.assertIsNone(self.controller.claim(GRANT))
        self.assertEqual(self.controller.inspect()["status"], "blocked")
        self.assertEqual(self.controller.inspect()["next"]["action"], "diagnose")
        with self.assertRaises(DeliveryError):
            self.controller.resume(GRANT, "retry without addressing the profile")

    def record_escalation(self, old, new):
        with self.notes.open("a", encoding="utf-8") as f:
            f.write("\n## Profile Escalation Log\n"
                    "| Trigger | Old Tier | New Tier | Evidence | Recorded At |\n"
                    "|---|---|---|---|---|\n"
                    f"| weak Test Oracle | {old} | {new} | notes.md#strengthened | 2026-12-13T10:30:00+08:00 |\n"
                    "\n### strengthened\nwithin-approved-boundary\nTest Design and Plan updated\n"
                    "Analyze Consistency passed\nexisting obligations retained\n")
        with (self.feature / "tests.md").open("a", encoding="utf-8") as f:
            f.write("\n- Assert exact balance and rollback.\n")
        with (self.feature / "plan.md").open("a", encoding="utf-8") as f:
            f.write("\n## Verification and rollback\nRepeat exact balance check, revert local fixture.\n")

    def test_python_drive_yields_before_reserving_repairs(self):
        self.cover()
        self.controller.start(GRANT, max_repairs=1)
        self.controller.finish(result(self.controller.claim(GRANT)))
        implementation = self.controller.claim(GRANT)
        (self.root / "app.py").write_text("a = 1\n")
        replace(self.tasks, "Status: todo", "Status: in-progress")
        self.controller.finish(result(implementation))

        def verify(item):
            self.assertEqual(item["action"], "verify")
            return result(item, result="fail", evidence="weak Test Oracle")

        failure = self.controller.drive(GRANT, verify)
        self.assertTrue(failure["failure_review"])
        self.assertTrue(failure["owner_required"])
        self.assertEqual(failure["budget"]["repairs"], 0)
        self.assertNotIn("pending", self.controller.inspect())
        self.record_escalation("high-assurance", "high-assurance")
        self.controller.resume(GRANT, "existing obligations retained", rebind_profile="notes.md#strengthened")
        self.controller.finish(result(self.controller.claim(GRANT)))
        repair = self.controller.claim(GRANT)
        self.assertEqual(repair["action"], "repair")
        (self.root / "app.py").write_text("a = 2\n")
        self.controller.finish(result(repair))
        self.assertEqual(self.controller.claim(GRANT)["recheck"]["step"], failure["events"][-1]["step"])

    def test_environment_recovery_preserves_original_recheck_and_budget(self):
        check = self.implement()
        self.controller.finish(result(check, result="fail", evidence="local mock timed out"))
        item = self.controller.claim(GRANT)
        self.assertEqual(item["action"], "repair")
        report = result(item, result="restored", summary="mock reset and probe successful",
                        evidence="notes.md#mock-recovery")
        with self.assertRaises(DeliveryError):
            self.controller.finish(report)
        with self.notes.open("a", encoding="utf-8") as f:
            f.write("\n### mock-recovery\nT001\nenvironment-restored\nlocal mock timed out\n"
                    "mock reset and probe successful\n")
        view = self.controller.finish(report)
        self.assertEqual(view["next"]["action"], "verify")
        self.assertEqual(view["budget"]["repairs"], 1)
        from board_project import build_project
        self.assertIn("环境已恢复", build_project(self.root, self.controller)["events"][0]["label"])
        retry = self.controller.claim(GRANT)
        self.assertEqual(retry["recheck"]["step"], check["step"])
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(retry))
        view = self.controller.finish(result(retry, result="fail", recheck=check["step"]))
        self.assertEqual(view["next"]["action"], "diagnose")
        self.assertIsNone(self.controller.claim(GRANT))

    def test_stricter_verification_rebind_preserves_the_failure_and_consumed_budget(self):
        replace(self.notes, "Verification Profile: high-assurance", "Verification Profile: focused")
        replace(self.notes, "Profile Floor: data", "Profile Floor: none")
        job = self.implement()
        failed = self.controller.finish(result(job, result="fail", evidence="weak Test Oracle"))
        replace(self.notes, "Verification Profile: focused", "Verification Profile: high-assurance")
        design = self.feature / "tests.md"
        old_design = design.read_bytes()
        self.record_escalation("focused", "high-assurance")
        with self.assertRaises(DeliveryError):
            self.controller.resume(GRANT, "normal resume")
        with self.assertRaises(DeliveryError):
            self.controller.resume(GRANT, "nonexistent", rebind_profile="notes.md#invalid")
        current_design = design.read_bytes()
        design.write_bytes(old_design)
        with self.assertRaises(DeliveryError):
            self.controller.resume(GRANT, "existing obligations retained", rebind_profile="notes.md#strengthened")
        design.write_bytes(current_design)
        view = self.controller.resume(GRANT, "existing obligations retained", rebind_profile="notes.md#strengthened")
        self.assertEqual(view["budget"], failed["budget"])
        self.assertEqual(view["next"]["action"], "prepare")
        self.controller.finish(result(self.controller.claim(GRANT)))
        repair = self.controller.claim(GRANT)
        self.assertEqual(repair["action"], "repair")
        (self.root / "app.py").write_text("a = 2\n")
        self.controller.finish(result(repair))
        self.assertEqual(self.controller.claim(GRANT)["recheck"]["step"], job["step"])

    def test_rebind_cannot_downgrade_or_change_acceptance_or_adopt_an_unresolved_ticket(self):
        pending = self.implement()
        with self.assertRaises(DeliveryError):
            self.controller.resume(GRANT, "existing obligations retained", ticket=pending["ticket"],
                                   rebind_profile="notes.md#strengthened")
        self.controller.finish(result(pending, result="blocked", summary="need stronger testing"))
        replace(self.notes, "Verification Profile: high-assurance", "Verification Profile: focused")
        self.record_escalation("high-assurance", "focused")
        with self.assertRaises(DeliveryError):
            self.controller.resume(GRANT, "existing obligations retained", rebind_profile="notes.md#strengthened")
        replace(self.notes, "Verification Profile: focused", "Verification Profile: high-assurance")
        replace(self.notes, "| high-assurance | focused |", "| high-assurance | high-assurance |")
        replace(self.feature / "spec.md", "充值成功", "确认成功")
        with self.assertRaises(DeliveryError):
            self.controller.resume(GRANT, "existing obligations retained", rebind_profile="notes.md#strengthened")

    def test_older_missing_profile_is_bound_as_full_for_evidenced_escalation(self):
        replace(self.notes, "Verification Profile: high-assurance\n", "")
        self.controller.start(GRANT)
        replace(self.notes, "Status: active", "Status: active\nVerification Profile: high-assurance")
        self.record_escalation("full", "high-assurance")
        view = self.controller.resume(GRANT, "existing obligations retained", rebind_profile="notes.md#strengthened")
        self.assertEqual(view["next"]["action"], "replan")

    def test_transition_reports_current_context_and_verification_to_the_owner(self):
        item = self.implement()
        self.assertEqual(item["context"], "CURRENT")
        self.assertEqual(item["plan"], "US1")

    def test_verify_may_enter_review_with_evidence_but_may_not_finish_the_task(self):
        check = self.implement()
        replace(self.tasks, "Status: in-progress", "Status: done")
        replace(self.tasks, "- [ ]", "- [x]")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(check))
        replace(self.tasks, "Status: done", "Status: review")
        replace(self.tasks, "- [x]", "- [ ]")
        replace(self.tasks, "Evidence: none", "Evidence: notes.md#verify-t001")
        with self.notes.open("a", encoding="utf-8") as file:
            file.write("\n### verify-t001\nT001 test-app exit 0\n")
        view = self.controller.finish(result(check, evidence="test-app exit 0"))
        self.assertEqual(view["next"]["action"], "review")

    def test_verifier_cannot_change_code_or_move_head(self):
        item = self.implement()
        (self.root / "app.py").write_text("a = 2\n")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(item))
        subprocess.run(["git", "add", "app.py"], cwd=self.root, check=True)
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(item, result="blocked"))

    def test_indexed_enterprise_details_cannot_be_changed_by_a_verifier_or_pending_resume(self):
        project = self.root / ".agent-loop/project.md"
        replace(project, "Status: active", "Status: active\nMemory Mode: enterprise\n\n"
                "## Project Memory Index\n- Testing: .agent-loop/project/testing.md")
        folder = project.parent / "project"
        folder.mkdir(exist_ok=True)
        detail = folder / "testing.md"
        detail.write_text("# Testing\nRequired protocol\n", encoding="utf-8")
        claim = self.implement()
        (folder / "unrelated.md").write_text("unrelated", encoding="utf-8")
        detail.write_text("# Testing\nWeakened protocol\n", encoding="utf-8")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(claim))
        with self.assertRaises(DeliveryError):
            self.controller.resume(GRANT, "no changes", ticket=claim["ticket"])
        detail.unlink()
        self.assertEqual(self.controller.inspect()["status"], "needs-human")
        detail.write_text("# Testing\nRequired protocol\n", encoding="utf-8")
        self.assertEqual(self.controller.finish(result(claim))["next"]["action"], "review")

    def test_only_the_target_can_report_an_interrupted_implementation_and_return_to_its_prior_state(self):
        job = self.begin()
        (self.root / "app.py").write_text("partial = True\n")
        replace(self.tasks, "Status: todo", "Status: blocked\n  - Prior Status: in-progress\n"
                "  - Blocked By: missing local module")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(job, result="blocked", route="diagnose", prior_status="todo"))
        view = self.controller.finish(result(job, result="blocked", route="diagnose", prior_status="in-progress",
                                             summary="missing local module", evidence="app.py partially updated"))
        self.assertEqual(view["next"]["action"], "diagnose")
        self.assertEqual(view["status"], "blocked")
        self.assertIsNone(self.controller.claim(GRANT))
        with self.assertRaises(DeliveryError):
            self.controller.resume(GRANT, "not resolved")
        replace(self.tasks, "Status: blocked\n  - Prior Status: in-progress\n"
                "  - Blocked By: missing local module", "Status: in-progress")
        fresh = self.controller.resume(GRANT, "module restored, ownership and diff checked")
        self.assertEqual(fresh["budget"], view["budget"])
        self.assertEqual(fresh["next"]["action"], "prepare")
        self.assertEqual((self.root / "app.py").read_text(), "partial = True\n")

    def test_in_flight_notes_change_suspends_old_proof_before_reconciliation(self):
        check = self.implement()
        self.controller.finish(result(check, evidence="check-app = 0"))
        review = self.controller.claim(GRANT)
        replace(self.tasks, "- [ ]", "- [x]")
        replace(self.tasks, "Status: in-progress", "Status: done")
        replace(self.tasks, "Evidence: none", "Evidence: notes.md#tested")
        replace(self.tasks, "Review: pending", "Review: notes.md#tested")
        replace(self.tasks, "Currentness: stale", "Currentness: current")
        with self.notes.open("a", encoding="utf-8") as stream:
            stream.write("\n### tested\nT001 · check-app = 0\n")
        self.controller.finish(result(review, evidence="notes.md#tested"))
        pending = self.controller.claim(GRANT)
        self.assertEqual(pending["action"], "verify-feature")
        replace(self.notes, "check-app = 0", "verification withdrawn")
        live = self.controller.inspect()
        self.assertEqual(live["status"], "in-flight")
        self.assertTrue(all(row["state"] == "stale" for row in live["outcomes"]))
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(pending))

    def test_partial_implementation_can_stop_without_replaying_or_blessing_the_change(self):
        job = self.begin()
        replace(self.tasks, "Status: todo", "Status: in-progress")
        (self.root / "app.py").write_text("partial = True\n")
        view = self.controller.finish(result(job, result="blocked", route="ask", scope="unresolved",
                                             summary="needs a decision", evidence="uncommitted partial work"))
        self.assertEqual(view["status"], "needs-human")
        self.assertNotIn("pending", view)
        self.assertFalse(any(ac["state"] == "verified" for ac in view["outcomes"]))
        self.assertIsNone(self.controller.claim(GRANT))

    def test_only_helper_logging_can_accompany_a_side_effect_free_deferral(self):
        original = self.tasks.read_text(encoding="utf-8")
        duplicate = original.split("## Stage 1: Recharge\n", 1)[1].replace("T001", "T002").replace("AC1", "AC2")
        self.tasks.write_text(original + duplicate, encoding="utf-8")
        replace(self.notes, "Gate 2 Agent-ready Tasks: T001", "Gate 2 Agent-ready Tasks: T001, T002")
        replace(self.feature / "plan.md", "Included Tasks: T001", "Included Tasks: T001, T002")
        self.controller.start(GRANT)
        item = self.controller.claim(GRANT)
        self.assertEqual(item["task"], "T001")
        original = self.notes.read_bytes()
        log = (b"\n## Stage Helper Resolutions\n\n### 2026-12-13 - Plan\n"
               b"- Requested Helper: writing-plans\n- Execution Unit: T001\n"
               b"- Resolution Status: loaded\n- Evidence: local file read\n")
        report = result(item, result="deferred", evidence="local fixture missing")
        self.notes.write_bytes(original + log + b"\n## Human Decisions\naccepted\n")
        with self.assertRaises(DeliveryError):
            self.controller.finish(report)
        self.notes.write_bytes(original + log)
        self.tasks.write_bytes(self.tasks.read_bytes() + b"\n")
        with self.assertRaises(DeliveryError):
            self.controller.finish(report)
        self.tasks.write_text(self.tasks.read_text(encoding="utf-8")[:-1], encoding="utf-8")
        self.assertEqual(self.controller.finish(report)["next"]["task"], "T002")

    def test_verification_cannot_rewrite_current_plan_or_project(self):
        item = self.implement()
        for document in (self.feature / "plan.md", self.root / ".agent-loop/project.md"):
            original = document.read_bytes()
            document.write_bytes(original + b"\n## Silently changed\n")
            with self.subTest(document=document), self.assertRaises(DeliveryError):
                self.controller.finish(result(item))
            document.write_bytes(original)

    def test_fake_proof_in_examples_or_for_another_task_does_not_count(self):
        check = self.implement()
        self.controller.finish(result(check, evidence="check-app = 0"))
        review = self.controller.claim(GRANT)
        replace(self.tasks, "- [ ]", "- [x]")
        replace(self.tasks, "Status: in-progress", "Status: done")
        replace(self.tasks, "Evidence: none", "Evidence: notes.md#current")
        replace(self.tasks, "Review: pending", "Review: notes.md#current")
        replace(self.tasks, "Currentness: stale", "Currentness: current")
        body = self.notes.read_bytes()
        for fake in ("~~~\n### current\nT001 check-app = 0\n~~~",
                     "### current\nT0012 check-app = 0",
                     "### current\nT001 check-app = 01",
                     "### current\nT001 <!-- check-app = 0 -->"):
            self.notes.write_bytes(body + b"\n" + fake.encode())
            with self.subTest(fake=fake), self.assertRaises(DeliveryError):
                self.controller.finish(result(review, evidence="notes.md#current"))

    def test_review_needs_live_pointer_and_matching_proof_in_notes(self):
        check = self.implement()
        self.controller.finish(result(check, evidence="run-tests exit 0"))
        review = self.controller.claim(GRANT)
        report = result(review, evidence="notes.md#proof-1")
        with self.assertRaises(DeliveryError):
            self.controller.finish(report)
        replace(self.tasks, "- [ ]", "- [x]")
        replace(self.tasks, "Status: in-progress", "Status: done")
        replace(self.tasks, "Evidence: none", "Evidence: notes.md#proof-1")
        replace(self.tasks, "Review: pending", "Review: notes.md#proof-1")
        replace(self.tasks, "Currentness: stale", "Currentness: current")
        with self.assertRaises(DeliveryError):
            self.controller.finish(report)
        with self.notes.open("a", encoding="utf-8") as stream:
            stream.write("\n### proof-1\nT001 run-tests exit 0 · no drift\n")
        for drift in ("unresolved: ADR-7", "failed", "<pending>", "not resolved", "pending"):
            replace(self.tasks, "Drift: none", "Drift: " + drift)
            with self.subTest(drift=drift), self.assertRaises(DeliveryError):
                self.controller.finish(report)
            replace(self.tasks, "Drift: " + drift, "Drift: none")
        self.controller.finish(report)
        self.assertEqual(self.controller.inspect()["next"]["action"], "verify-feature")
        feature_item = self.controller.claim(GRANT)
        replace(self.notes, "run-tests exit 0", "deleted previous evidence")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(feature_item))
        replace(self.notes, "deleted previous evidence", "run-tests exit 0")
        self.controller.finish(result(feature_item))
        (self.root / "untracked.py").write_text("changed = True\n")
        stale = self.controller.inspect()
        self.assertEqual(stale["status"], "blocked")
        self.assertNotIn("verified", [o["state"] for o in stale["outcomes"]])
        self.controller.resume(GRANT, "reviewed independent untracked change")
        self.assertEqual(self.controller.inspect()["next"]["action"], "prepare")

    def test_step_and_repair_limits_are_persistent(self):
        self.cover()
        self.controller.start(GRANT, max_steps=1, max_repairs=0)
        self.controller.finish(result(self.controller.claim(GRANT)))
        fresh = Controller(self.root)
        self.assertEqual(fresh.inspect()["status"], "exhausted")

    def test_resume_keeps_implemented_work_and_binds_the_original_grant(self):
        item = self.begin()
        (self.root / "app.py").write_text("a = 1\n")
        replace(self.tasks, "Status: todo", "Status: in-progress")
        with self.assertRaises(DeliveryError):
            self.controller.resume(GRANT, "unsafe replay after write", ticket=item["ticket"])
        self.controller.finish(result(item), grant_ref=GRANT)
        with self.assertRaises(DeliveryError):
            self.controller.resume("someone else", "unrelated start")
        fresh = self.controller.resume(GRANT, "checked unchanged checkout")
        self.assertEqual(fresh["next"]["action"], "verify")

    def test_resume_does_not_convert_failure_to_fresh_implementation(self):
        self.cover()
        self.controller.start(GRANT, max_repairs=0)
        self.controller.finish(result(self.controller.claim(GRANT)))
        item = self.controller.claim(GRANT)
        (self.root / "app.py").write_text("a = 1\n")
        replace(self.tasks, "Status: todo", "Status: in-progress")
        self.controller.finish(result(item))
        self.controller.finish(result(self.controller.claim(GRANT), result="fail", evidence="a != 2"))
        self.assertEqual(self.controller.inspect()["status"], "exhausted")
        self.controller.resume(GRANT, "no relevant change")
        self.assertEqual(self.controller.inspect()["status"], "exhausted")
        self.assertIsNone(self.controller.claim(GRANT))

    def test_external_repair_can_be_adopted_only_after_change_and_still_requires_recheck(self):
        check = self.implement()
        self.controller.finish(result(check, result="fail", evidence="a != 2"))
        original = self.controller.claim(GRANT)
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(original, result="present"))
        self.controller.resume(GRANT, "original worker exited without changes", ticket=original["ticket"])
        (self.root / "app.py").write_text("a = 2\n")
        self.controller.resume(GRANT, "verified external change to a = 2")
        plan = self.controller.claim(GRANT)
        self.assertEqual(plan["action"], "prepare")
        self.controller.finish(result(plan))
        repair = self.controller.claim(GRANT)
        self.assertEqual(repair["action"], "repair")
        self.assertTrue(repair["proof"]["repair_candidate"])
        self.controller.finish(result(repair, result="present", evidence="reviewed fix to a = 2"))
        recheck = self.controller.claim(GRANT)
        self.assertEqual(recheck["action"], "verify")
        self.assertEqual(recheck["recheck"]["step"], check["step"])
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(recheck))
        view = self.controller.finish(result(recheck, recheck=check["step"]))
        self.assertEqual(view["budget"]["repairs"], 2)
        self.assertEqual(view["next"]["action"], "review")

    def test_original_budget_stays_consumed_after_resume(self):
        self.cover()
        self.controller.start(GRANT, max_steps=1)
        self.controller.finish(result(self.controller.claim(GRANT)))
        fresh = Controller(self.root)
        self.assertIsNone(fresh.claim(GRANT))
        fresh.resume(GRANT, "still accepted")
        self.assertEqual(fresh.inspect()["status"], "exhausted")

    def test_changed_acceptance_invalidates_result_and_resume(self):
        item = self.begin()
        replace(self.feature / "spec.md", "充值成功", "确认成功")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(item))
        with self.assertRaises(DeliveryError):
            self.controller.resume(GRANT, "changed scope", ticket=item["ticket"])

    def test_blocking_report_keeps_its_subject_and_recovery_action(self):
        from board_project import build_project, summarize
        item = self.begin()
        self.controller.finish(result(item, result="blocked", route="diagnose", summary="缺少本地模块"))
        fresh = Controller(self.root)
        decision = fresh.inspect()["next"]
        self.assertEqual(decision["task"], "T001")
        self.assertIn("诊断", decision["reason"])
        self.assertIn("缺少本地模块", decision["reason"])
        view = summarize(build_project(self.root, fresh), "check")
        self.assertEqual(view["focus"]["task"], "T001")
        self.assertIn("T001", view["next"])
        self.assertIn("诊断", view["next"])
        self.assertIsNone(fresh.claim(GRANT))
        self.assertEqual(fresh.resume(GRANT, "restored local module")["next"]["action"], "implement")

    def test_worker_block_is_persisted_across_invocations(self):
        item = self.begin()
        self.controller.finish(result(item, result="blocked", scope="unresolved",
                                      summary="接口变更需要确认"))
        self.assertIsNone(self.controller.claim(GRANT))
        self.assertIn("接口变更", Controller(self.root).inspect()["next"]["reason"])

    def test_blocked_report_cannot_launder_an_unreviewed_task_edit(self):
        item = self.implement()
        replace(self.tasks, "Review: pending", "Review: notes.md#missing")
        with self.assertRaises(DeliveryError):
            self.controller.finish(result(item, result="blocked", summary="unclear"))
        self.assertEqual(self.controller.inspect()["pending"]["ticket"], item["ticket"])

    def test_resume_cannot_lose_an_unresolved_renumbered_failure(self):
        item = self.implement()
        self.controller.finish(result(item, result="fail", evidence="expected 2"))
        replace(self.tasks, "T001", "T002")
        replace(self.feature / "plan.md", "Included Tasks: T001", "Included Tasks: T002")
        with self.assertRaisesRegex(DeliveryError, "T001"):
            self.controller.resume(GRANT, "reviewed the new task list")

    def failed_final_review(self):
        return self.failed_feature_check("final-review")

    def failed_feature_check(self, action):
        from examples.autonomous_delivery import Experiment
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        host = Experiment(Path(temp.name))
        controller = Controller(host.root)
        controller.start(GRANT)
        while (item := controller.claim(GRANT))["action"] != action:
            controller.finish(host.perform(item))
        controller.finish(result(item, result="fail", evidence="empty history crashes on lookup"))
        return controller, host, item

    def repair_after_assessment(self, host, original, failed):
        controller = Controller(host.root)
        while (item := controller.claim(GRANT))["action"] != "assess":
            controller.finish(host.perform(item))
        self.assertEqual(item["finding"]["step"], original["step"])
        self.assertNotIn(failed, json.dumps(item["finding"]))
        with host.notes.open("a", encoding="utf-8") as stream:
            stream.write("\n### finding\nempty history crashes on lookup\n")
        controller.finish(result(item, target="T002", evidence="checked empty history against the current app"))
        while (repair := controller.claim(GRANT))["action"] != "repair":
            controller.finish(host.perform(repair))
        self.assertEqual(repair["task"], "T002")
        self.assertNotIn(failed, json.dumps(controller.inspect()))
        return controller, repair

    def test_feature_fix_landed_before_assessment_still_requires_original_recheck(self):
        for action in ("verify-feature", "final-review"):
            with self.subTest(action=action):
                controller, host, original = self.failed_feature_check(action)
                failed = controller.store.fingerprint()
                spent = controller.inspect()["budget"]["repairs"]
                old = host.app.read_bytes()
                replace(host.app, "return events[-1]", "return events[-1] if events else 'unknown'")
                patch = host.app.read_bytes()
                controller.resume(GRANT, "reviewed user fix for empty history before assessment")
                controller, repair = self.repair_after_assessment(host, original, failed)
                self.assertEqual(repair["proof"].get("repair_candidate"), controller.store.fingerprint())
                adoption = result(repair, result="present", evidence="app.py now handles empty history")
                host.app.write_bytes(old)
                with self.assertRaises(DeliveryError):
                    controller.finish(adoption)
                host.app.write_bytes(patch)
                self.assertEqual(controller.finish(adoption)["budget"]["repairs"], spent + 1)
                expected = "verify-feature" if action == "verify-feature" else "review-freshness"
                while (retry := controller.claim(GRANT))["action"] != expected:
                    controller.finish(host.perform(retry))
                self.assertEqual(retry["recheck"]["step"], original["step"])
                self.assertNotIn(failed, json.dumps(retry["recheck"]))
                subprocess.run([sys.executable, "-B", "-c", "import app; assert app.status([]) == 'unknown'"],
                               cwd=host.root, check=True)
                if expected == "verify-feature":
                    report = host.perform(retry)
                    report["evidence"] += " + empty history recovered"
                else:
                    with host.notes.open("a", encoding="utf-8") as stream:
                        stream.write("\n### checked\nempty history crashes on lookup\nfixed-and-verified\n"
                                     "current\nempty lookup verified\n" + retry["verification"]["evidence"] + "\n")
                    report = result(retry, freshness="current", summary="empty lookup verified",
                                    evidence="notes.md#checked", recheck=original["step"])
                with self.assertRaises(DeliveryError):
                    controller.finish({**report, "recheck": 0})
                controller.finish(report)
                self.assertEqual(controller.drive(GRANT, host.perform)["status"], "ready-for-review")

    def test_feature_assessment_rejects_present_on_the_original_failed_tree(self):
        for action in ("verify-feature", "final-review"):
            with self.subTest(action=action):
                controller, host, original = self.failed_feature_check(action)
                failed = controller.store.fingerprint()
                old = host.app.read_bytes()
                replace(host.app, "return events[-1]", "return events[-1] if events else 'unknown'")
                controller.resume(GRANT, "reviewed user change")
                host.app.write_bytes(old)
                controller.resume(GRANT, "the change was withdrawn")
                controller, repair = self.repair_after_assessment(host, original, failed)
                self.assertFalse(repair["proof"].get("repair_candidate"))
                with self.assertRaises(DeliveryError):
                    controller.finish(result(repair, result="present"))

    def test_owner_can_reject_with_evidence_but_not_waive_a_blocker(self):
        for kind, disposition in (("unsupported", "rejected-as-unsupported"),
                                  ("non-blocking", "deferred-improvement"),
                                  ("non-blocking", "accepted-residual")):
            with self.subTest(disposition=disposition):
                controller, host, original = self.failed_final_review()
                item = controller.claim(GRANT)
                report = result(item, finding_type=kind, disposition=disposition,
                                summary="owner verified the accepted domain", evidence="notes.md#checked")
                with self.assertRaises(DeliveryError):
                    controller.finish(report)
                with host.notes.open("a", encoding="utf-8") as file:
                    file.write("\n### checked\nempty history crashes on lookup\n" + disposition +
                               "\nowner verified the accepted domain\n")
                with self.assertRaises(DeliveryError):
                    controller.finish({**report, "finding_type": "blocking"})
                view = controller.finish(report)
                self.assertEqual(view["next"]["action"], "memory")
                self.assertEqual(controller.drive(GRANT, host.perform)["status"], "ready-for-review")
                self.assertEqual(sum(e["action"] == "final-review" for e in controller.inspect()["events"]), 1)

    def test_handoff_requires_the_original_owner_disposition(self):
        controller, host, _ = self.failed_final_review()
        item = controller.claim(GRANT)
        entry = "\n### checked\nempty history crashes on lookup\nrejected-as-unsupported\nverified domain\n"
        with host.notes.open("a", encoding="utf-8") as file:
            file.write(entry)
        controller.finish(result(item, finding_type="unsupported", disposition="rejected-as-unsupported",
                                 summary="verified domain", evidence="notes.md#checked"))
        job = controller.claim(GRANT)
        report = host.perform(job)
        original = host.notes.read_bytes()
        for replacement in ("\n", entry + entry, entry + "correction: domain not verified\n"):
            replace(host.notes, entry, replacement)
            with self.subTest(replacement=replacement), self.assertRaises(DeliveryError):
                controller.finish(report)
            host.notes.write_bytes(original)
        self.assertEqual(controller.finish(report)["status"], "ready-for-review")

    def test_handoff_requires_next_action_and_preserves_verification_inputs(self):
        from examples.autonomous_delivery import Experiment
        (self.root / "enterprise").mkdir()
        host = Experiment(self.root / "enterprise")
        controller = Controller(host.root)
        project = host.root / ".agent-loop/project.md"
        replace(project, "Status: active", "Status: active\nMemory Mode: enterprise\n"
                "\n## Project Memory Index\n- Testing: .agent-loop/project/testing.md")
        testing = project.parent / "project/testing.md"
        testing.parent.mkdir(exist_ok=True)
        testing.write_text("# Testing\nRequired protocol\n", encoding="utf-8")
        controller.start(GRANT)
        while (item := controller.claim(GRANT))["action"] != "memory":
            controller.finish(host.perform(item))
        old = project.read_bytes()
        report = host.perform(item)
        current = project.read_bytes()
        initial = testing.read_bytes()
        for revision, edited in ((old, True), (current, True), (old + b"\nUpdated: today\n", False),
                                 (current.replace(b"Human review of US1", b"TBD"), False)):
            project.write_bytes(revision)
            testing.write_bytes(initial + (b"New required tests\n" if edited else b""))
            with self.subTest(edited=edited, revision=revision[-30:]), self.assertRaises(DeliveryError):
                controller.finish(report)
        project.write_bytes(current)
        testing.write_bytes(initial)
        self.assertEqual(controller.finish(report)["status"], "ready-for-review")

    def test_blocked_handoff_cannot_absorb_changed_rules(self):
        from examples.autonomous_delivery import Experiment
        with tempfile.TemporaryDirectory() as temp:
            host = Experiment(Path(temp))
            project = host.root / ".agent-loop/project.md"
            replace(project, "Status: active", "Status: active\nMemory Mode: enterprise\n"
                    "\n## Project Memory Index\n- Testing: .agent-loop/project/testing.md")
            testing = project.parent / "project/testing.md"
            testing.parent.mkdir(exist_ok=True)
            testing.write_text("# Testing\nOld policy\n", encoding="utf-8")
            controller = Controller(host.root)
            controller.start(GRANT)
            while (item := controller.claim(GRANT))["action"] != "memory":
                controller.finish(host.perform(item))
            testing.write_text("# Testing\nNew policy\n", encoding="utf-8")
            view = controller.finish(result(item, result="blocked", route="verify"))
            self.assertFalse(any(t["proof_state"] == "verified" for t in view["tasks"]))
            view = controller.resume(GRANT, "assessed new requirement")
            self.assertNotEqual(view["next"]["action"], "memory")
            finished = controller.drive(GRANT, host.perform)
            self.assertEqual(finished["status"], "ready-for-review")
            for action in ("verify-feature", "final-review"):
                self.assertEqual(sum(e["action"] == action for e in finished["events"]), 2)

    def test_reconcile_before_assessment_keeps_original_finding(self):
        controller, host, original = self.failed_final_review()
        with host.notes.open("a", encoding="utf-8") as file:
            file.write("\n## Coordination update\nCurrent coverage checked again.\n")
        view = controller.resume(GRANT, "reviewed interrupted assessment")
        self.assertNotEqual(view["next"]["action"], "assess")
        while (item := controller.claim(GRANT))["action"] != "assess":
            self.assertNotIn(item["action"], ("review-freshness", "final-review", "memory"))
            controller.finish(host.perform(item))
        self.assertEqual(item["finding"]["step"], original["step"])
        self.assertTrue(item["verification"])
        with host.notes.open("a", encoding="utf-8") as file:
            file.write("\n### checked\nempty history crashes on lookup\nrejected-as-unsupported\nverified domain\n")
        controller.finish(result(item, finding_type="unsupported", disposition="rejected-as-unsupported",
                                 summary="verified domain", evidence="notes.md#checked"))
        self.assertEqual(controller.drive(GRANT, host.perform)["status"], "ready-for-review")

    def test_review_freshness_requires_original_recheck_and_owner_disposition(self):
        controller, host, original = self.failed_final_review()
        item = controller.claim(GRANT)
        with host.notes.open("a", encoding="utf-8") as file:
            file.write("\n## Original Review\nempty history crashes on lookup\n")
        controller.finish(result(item, target="T002", evidence="recover empty history"))
        repair = controller.claim(GRANT)
        replace(host.app, "return events[-1]", "return events[-1] if events else 'unknown'")
        controller.finish(result(repair))
        while (another := controller.claim(GRANT))["action"] not in {"review-freshness", "final-review"}:
            controller.finish(host.perform(another))
        self.assertEqual(another["action"], "review-freshness")
        subprocess.run([sys.executable, "-B", "-c", "import app; assert app.status([]) == 'unknown'"],
                       cwd=host.root, check=True)
        report = result(another, summary="empty history passed, coverage unchanged", freshness="current",
                        evidence="notes.md#repair-check", recheck=original["step"])
        with self.assertRaises(DeliveryError):
            controller.finish(report)
        with host.notes.open("a", encoding="utf-8") as file:
            file.write("\n### repair-check\nempty history crashes on lookup\nfixed-and-verified\ncurrent\n" +
                       report["summary"] + "\n" + another["verification"]["evidence"] + "\n")
        with self.assertRaises(DeliveryError):
            controller.finish({**report, "recheck": 0})
        view = controller.finish(report)
        self.assertEqual(view["next"]["action"], "memory")
        handoff = host.perform(controller.claim(GRANT))
        saved = host.notes.read_bytes()
        replace(host.notes, "### repair-check", "### missing-check")
        with self.assertRaises(DeliveryError):
            controller.finish(handoff)
        host.notes.write_bytes(saved)
        self.assertEqual(controller.finish(handoff)["status"], "ready-for-review")

    def test_stopped_assessment_returns_the_original_finding_and_rechecks_it(self):
        from examples.autonomous_delivery import Experiment

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            host = Experiment(root)
            controller = Controller(root)
            controller.start(GRANT)
            while (item := controller.claim(GRANT))["action"] != "final-review":
                controller.finish(host.perform(item))
            controller.finish(result(item, result="fail", evidence="empty history crashes on lookup"))
            assess = controller.claim(GRANT)
            self.assertEqual(assess["action"], "assess")
            controller.resume(GRANT, "assessor stopped before work", ticket=assess["ticket"])
            assessed = controller.claim(GRANT)
            self.assertEqual(assessed["finding"]["evidence"], "empty history crashes on lookup")
            with self.assertRaisesRegex(DeliveryError, "notes.md"):
                controller.finish(result(assessed, target="T002", evidence="guard empty history"))
            with host.notes.open("a", encoding="utf-8") as file:
                file.write("\n## Final Review\nempty history crashes on lookup\n")
            controller.finish(result(assessed, target="T002", evidence="guard empty history"))
            repair = controller.claim(GRANT)
            self.assertEqual((repair["action"], repair["task"]), ("repair", "T002"))
            replace(host.app, "return events[-1]", "return events[-1] if events else 'unknown'")
            controller.finish(result(repair))
            while (another := controller.claim(GRANT))["action"] not in {"review-freshness", "final-review"}:
                controller.finish(host.perform(another))
            self.assertEqual(another["action"], "review-freshness")
            with host.notes.open("a", encoding="utf-8") as file:
                file.write("\n### repaired\nempty history crashes on lookup\nfixed-and-verified\n"
                           "fresh-review-required\nempty check passed, integration coverage changed\n" +
                           another["verification"]["evidence"] + "\n")
            subprocess.run([sys.executable, "-B", "-c", "import app; assert app.status([]) == 'unknown'"],
                           cwd=root, check=True)
            controller.finish(result(another, freshness="fresh-review-required", recheck=item["step"],
                                     evidence="notes.md#repaired", summary="empty check passed, integration coverage changed"))
            another = controller.claim(GRANT)
            self.assertEqual(another["action"], "final-review")
            self.assertEqual(another["recheck"]["step"], item["step"])
            proof = host.perform(another)
            subprocess.run([sys.executable, "-B", "-c", "import app; assert app.status([]) == 'unknown'"],
                           cwd=root, check=True)
            proof["evidence"] += " + empty history recovered"
            controller.finish(proof)
            self.assertEqual(controller.drive(GRANT, host.perform)["status"], "ready-for-review")

    def test_old_history_is_not_presented_as_a_different_feature(self):
        item = self.begin()
        self.controller.finish(result(item, result="blocked", summary="old feature only"))
        current = self.root / ".agent-loop/project.md"
        name = "2026-12-13-another"
        self.feature.rename(self.feature.parent / name)
        current.write_text(current.read_text(encoding="utf-8").replace(self.feature.name, name),
                           encoding="utf-8")
        view = self.controller.inspect()
        self.assertFalse(view["events"])
        self.assertEqual(view["status"], "needs-human")
        self.assertEqual(view["feature"], name)

    def test_worker_exception_leaves_pending_and_does_not_retry(self):
        self.cover()
        self.controller.start(GRANT)
        def crash(_):
            raise RuntimeError("lost host")
        with self.assertRaises(RuntimeError):
            self.controller.drive(GRANT, crash)
        self.assertEqual(self.controller.drive(GRANT, crash)["status"], "in-flight")
