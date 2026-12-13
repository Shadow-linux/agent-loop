"""The prior Feature can finish under Strict Mode without a new Auto-Loop grant."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from tests.delivery_project_support import make_project
from tests.test_delivery_loop import GRANT, Controller, replace, result

from board_project import build_project, summarize
from feature_archive_support import ArchiveEntry, render_archive_index
from work import update
from work_store import Workspace


CLOSE = """
### proof-t001
T001 verified replay and recovery, accepted after review.

## Final Review

- Final Reviewer: subagent:reviewer
- Reviewed Inputs: current implementation, tests, rollback
- Final Review Findings: none
- Finding Dispositions: none
- Post-Repair Freshness: current

## Feature Completion Check

- Result: recommend-close
- Evidence: replay and recovery checked, see notes.md#proof-t001

## Close Record

Closed At: 2026-12-13
Human Decision: confirmed

## Archive Readiness

Closed At: 2026-12-13
Delivered Summary: Recharge replay safety and recovery
Verification: complete
Final Review: complete
Drift: resolved
Project Memory Impact: complete
Open Follow-up: none
"""


class HandoffCase(unittest.TestCase):
    map_second_criterion = True

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        subprocess.run(["git", "init", "-q", "--template="], cwd=self.root, env=env, check=True)
        self.feature = make_project(self.root)
        self.project = self.root / ".agent-loop/project.md"
        self.notes = self.feature / "notes.md"
        self.tasks = self.feature / "tasks.md"
        if self.map_second_criterion:
            replace(self.tasks, "Acceptance: AC1", "Acceptance: AC1, AC2")
        self.controller = Controller(self.root)
        self.controller.start(GRANT)

    def close(self, *, retire=False, prior="todo"):
        replace(self.project, "Gate Mode: Feature Auto-Loop", "Gate Mode: Strict Mode")
        if retire:
            self.controller.resume(GRANT, "worker exited and original ticket effects reviewed",
                                   ticket=retire, retire_ticket=True)
        replace(self.project, "Active Feature: `.agent-loop/features/" + self.feature.name + "/`",
                "Active Feature: none")
        replace(self.project, "Gate Mode Scope: " + self.feature.name, "Gate Mode Scope: none")
        replace(self.feature / "spec.md", "Status: accepted", "Status: closed")
        replace(self.notes, "Status: active", "Status: closed")
        with self.notes.open("a", encoding="utf-8") as output:
            output.write(CLOSE)
        replace(self.tasks, "[ ] T001", "[x] T001")
        replace(self.tasks, "Status: " + prior, "Status: done")
        replace(self.tasks, "Evidence: none", "Evidence: notes.md#proof-t001")
        replace(self.tasks, "Review: pending", "Review: notes.md#proof-t001")
        replace(self.tasks, "Currentness: stale", "Currentness: current")

    def archive(self):
        key = self.feature.name
        destination = self.feature.parent / key[:7] / key
        destination.parent.mkdir()
        self.feature.rename(destination)
        entry = ArchiveEntry(key, key[:7], f"features/{key[:7]}/{key}", "archived", "2026-12-13",
                             "Recharge replay safety and recovery", "none", "none", "2026-12-13")
        (self.feature.parent / "archive.md").write_text(render_archive_index([entry]), encoding="utf-8")
        return destination

    def assert_released(self):
        original = self.controller.store.read()
        self.assertNotIn("memory", original)
        with self.subTest(view="preflight"):
            self.assertFalse(build_project(self.root, self.controller)["delivery"])
        work = update(Workspace(self.root), {"goal": "new local output"})["work"]
        for command in ("start", "check"):
            view = summarize(build_project(self.root, self.controller), command)
            self.assertEqual(view["work"], work)
            self.assertNotIn("conflictingWork", view)
        self.assertEqual(self.controller.store.read(), original)
        self.assertIsNone(self.controller.claim(GRANT))

    def assert_blocked(self):
        self.assertTrue(build_project(self.root, self.controller)["delivery"])
        with self.assertRaises((ValueError, OSError)):
            update(Workspace(self.root), {"goal": "must not start"})
        self.assertFalse((self.project.parent / "work").exists())


class UnmappedOutcomeTests(HandoffCase):
    map_second_criterion = False

    def test_only_approved_removal_can_release_a_blocked_unmapped_outcome(self):
        item = self.controller.claim(GRANT)
        self.assertEqual((item["action"], item["task"], item["outcome"]), ("replan", None, "AC2"))
        self.controller.finish(result(item, result="blocked", route="ask", summary="AC2 scope pending"))
        self.close()
        self.assert_blocked()
        self.assertEqual(self.controller.store.read()["stop_subject"]["outcome"], "AC2")
        replace(self.feature / "spec.md", "- [AC2] [US1] 未知状态可查询恢复\n", "")
        replace(self.feature / "tests.md", "- AC2 查询未知状态，仍可恢复该笔交易。\n", "")
        self.assert_blocked()
        replace(self.notes, "### proof-t001", "### drop-ac2\nHuman removed recovery at reapproval\n"
                "- Removed Acceptance: AC2\n- Scope Removal: human-approved\n\n### proof-t001")
        self.assert_blocked()  # no link from this completion
        replace(self.notes, "- Result: recommend-close", "- Result: recommend-close\n"
                "- Scope Removal: notes.md#drop-ac2")
        approved = self.notes.read_text(encoding="utf-8")
        for case in (
            approved.replace("human-approved", "proposed"),
            approved.replace("Removed Acceptance: AC2", "Removed Acceptance: AC20"),
            approved.replace("Removed Acceptance: AC2", "AC2 was discussed"),
            approved.replace("Gate 1 Decision: accepted", "Gate 1 Decision: pending"),
            approved.replace("Gate 2 Decision: approve-and-start", "Gate 2 Decision: pending"),
            approved + "\n### drop-ac2\nSecond decision\n",
            approved.replace("human-approved", "human-approved\n- Scope Removal: withdrawn"),
        ):
            with self.subTest(case=case[-170:]):
                self.notes.write_text(case, encoding="utf-8")
                self.assert_blocked()
        self.notes.write_text(approved, encoding="utf-8")
        self.assert_released()


class ManualHandoffTests(HandoffCase):
    def test_strict_handoff_after_retirement_releases_the_original_feature(self):
        item = self.controller.claim(GRANT)
        candidate = self.controller.store.candidate(item["ticket"])
        candidate.write_bytes(b"{}")
        self.close(retire=item["ticket"])
        self.assert_released()
        self.assertEqual(candidate.read_bytes(), b"{}")

    def test_clean_stage_boundary_then_strict_close_and_monthly_archive(self):
        self.controller.finish(result(self.controller.claim(GRANT)))
        self.close()
        self.archive()
        self.assert_released()

    def follow_up_notes(self):
        self.close()
        base = self.notes.read_text(encoding="utf-8").removesuffix(CLOSE)
        first = CLOSE.replace("2026-12-13", "2026-11-02").replace("proof-t001", "first-t001")
        intake = ("\n## Follow-up Intake\n- Date: 2026-12-10\n- Flow-back Decision: flow-back\n"
                  "- Human Decision: confirmed-by-human\n")
        return base + first, intake

    def test_reopen_preserves_previous_close_but_requires_new_strict_evidence(self):
        history, intake = self.follow_up_notes()
        for name, boundary, current in (
            ("missing-intake", "", CLOSE),
            ("example", "\n~~~\n" + intake + "~~~\n", CLOSE),
            ("unconfirmed", intake.replace("confirmed-by-human", "pending"), CLOSE),
            ("declined", intake.replace(": flow-back", ": declined-reopen"), CLOSE),
            ("intake-before-first-close", intake.replace("2026-12-10", "2026-10-01"), CLOSE),
            ("no-current-close", intake, ""),
            ("old-date", intake, CLOSE.replace("2026-12-13", "2026-11-02")),
            ("no-current-review", intake, CLOSE.replace("## Final Review", "## Review Draft")),
            ("no-completion", intake, CLOSE.replace("## Feature Completion Check", "## Draft")),
            ("pending-close", intake, CLOSE.replace("Human Decision: confirmed", "Human Decision: pending")),
            ("extra-close", intake, CLOSE + "\n## Close Record\nClosed At: 2026-12-13\n"),
            ("extra-review", intake, CLOSE + "\n## Final Review\n- Post-Repair Freshness: stale\n"),
            ("ambiguous-anchor", intake, CLOSE + "\n### proof-t001\nT001 duplicate\n"),
        ):
            with self.subTest(name=name):
                self.notes.write_text(history + boundary + current, encoding="utf-8")
                self.assert_blocked()
        self.notes.write_text(history + intake + CLOSE, encoding="utf-8")
        saved = self.notes.read_bytes()
        self.assert_released()
        self.assertEqual(self.notes.read_bytes(), saved)

    def test_follow_up_archive_and_rehydrate_keep_the_current_close_date(self):
        from datetime import date
        from feature_archive_support import apply_archive_plan, build_archive_plan, parse_archive_index

        history, intake = self.follow_up_notes()
        self.notes.write_text(history + intake + CLOSE, encoding="utf-8")
        saved = self.notes.read_bytes()
        with (self.feature / "spec.md").open("a", encoding="utf-8") as file:
            file.write("\n## Applicable Decisions\n- `.agent-loop/decisions/0002-retry.md`\n")
        key = self.feature.name
        for operation, months, features in (("archive", [key[:7]], []), ("rehydrate", [], [key])):
            plan = build_archive_plan(self.root, operation=operation, selected_months=months,
                                      selected_feature_ids=features, as_of=date(2026, 12, 14))
            self.assertEqual([move.feature_id for move in plan.moves], [key])
            apply_archive_plan(self.root, plan, expected_plan_sha256=plan.computed_sha256())
            entry, = parse_archive_index(self.project.parent)
            self.assertEqual(entry.closed_at, "2026-12-13")
            self.assertIn(".agent-loop/requirements/2026-07-25-example/README.md", entry.source_requirements)
            self.assertIn(".agent-loop/requirements/2026-07-25-example/product.md", entry.source_requirements)
            self.assertEqual(entry.applicable_decisions,
                             ".agent-loop/decisions/0001-example.md, .agent-loop/decisions/0002-retry.md")
            self.assertEqual((self.root / plan.moves[0].target / "notes.md").read_bytes(), saved)
            self.assertFalse(build_project(self.root, self.controller)["delivery"])
        self.assert_released()

    def test_an_earlier_automatic_handoff_cannot_certify_a_later_reopening(self):
        history, intake = self.follow_up_notes()
        workspace = Workspace(self.root)
        prior = dict(self.controller.store.read(), memory={"fingerprint": "old-round"})
        project = self.project.read_text(encoding="utf-8")
        for label, notes in (("missing", history + intake),
                             ("stale", history + intake + CLOSE.replace("current", "stale")),
                             ("duplicate", history + CLOSE)):
            self.notes.write_text(notes, encoding="utf-8")
            with self.subTest(case=label):
                self.assertFalse(workspace._managed_finished(prior, project))
        self.notes.write_text(history + intake + CLOSE, encoding="utf-8")
        self.assertTrue(workspace._managed_finished(prior, project))

    def test_deferred_task_finished_in_strict_mode_no_longer_owns_the_project(self):
        self.controller.finish(result(self.controller.claim(GRANT), result="deferred",
                                      summary="local fixture missing"))
        self.assert_blocked()
        self.close()
        self.assert_released()

    def test_strict_close_accepts_only_an_independently_approved_scope_removal(self):
        self.check_approved_removal(whole_story=False)

    def test_strict_close_accepts_approved_removal_of_the_entire_original_story(self):
        self.check_approved_removal(whole_story=True)

    def check_approved_removal(self, *, whole_story):
        self.controller.finish(result(self.controller.claim(GRANT), result="deferred",
                                      summary="local fixture missing"))
        self.close()
        # Strict review dropped AC1. Keep its original ID and decision, and
        # prove the entire remaining scope under T002.
        replace(self.feature / "spec.md", "- [AC1] [US1] 充值成功后只入账一次\n", "")
        replace(self.feature / "tests.md", "- AC1 重放同一笔成功通知，余额只增加一次。\n", "")
        replace(self.feature / "plan.md", "Included Tasks: T001", "Included Tasks: T002")
        replace(self.notes, "Gate 2 Agent-ready Tasks: T001", "Gate 2 Agent-ready Tasks: T002")
        replace(self.notes, "T001 verified", "T002 verified")
        replace(self.notes, "### proof-t001", "### drop-t001\nT001 · Human removed AC1 at reapproval\n"
                                          "- Scope Removal: human-approved\n\n### proof-t002")
        replace(self.notes, "notes.md#proof-t001", "notes.md#proof-t002")
        original = self.tasks.read_text(encoding="utf-8")
        header, _, row = original.partition("- [x] T001")
        dropped = ("- [x] T001 [US1] 充值成功后只入账一次\n  - Status: skipped\n  - Mode: Agent-ready\n"
                   "  - Covers Stories: US1\n  - Acceptance: none\n  - Scope Removal: notes.md#drop-t001\n\n")
        current = ("- [x] T002" + row.replace("充值成功后只入账一次", "查询恢复")
                   .replace("AC1, AC2", "AC2").replace("proof-t001", "proof-t002"))
        if whole_story:
            # Gate 1 and Gate 2 retained recovery under US2. Never rewrite T001 as US2.
            replace(self.notes, "T001 · Human removed AC1", "T001 · Human removed US1 and AC1")
            replace(self.notes, "Gate 2 Accepted Stories: US1", "Gate 2 Accepted Stories: US2")
            replace(self.notes, "Active Plan Scope: US1", "Active Plan Scope: US2")
            replace(self.feature / "spec.md", "### US1: 充值", "### US2: 查询恢复")
            replace(self.feature / "spec.md", "[AC2] [US1]", "[AC2] [US2]")
            replace(self.feature / "plan.md", "ID: US1", "ID: US2")
            replace(self.feature / "plan.md", "验证 US1", "验证 US2")
            current = current.replace("US1", "US2")
        self.tasks.write_text(header + dropped + current, encoding="utf-8")
        for path, old, new in (
            (self.notes, "Scope Removal: human-approved", "Scope Removal: proposed"),
            (self.notes, "T001 · Human", "T0010 · Human"),
            (self.tasks, "Depends on: none", "Depends on: T001"),
            (self.tasks, "Acceptance: none", "Acceptance: AC2"),
        ):
            saved = path.read_bytes()
            replace(path, old, new)
            with self.subTest(change=new):
                self.assert_blocked()
            path.write_bytes(saved)
        self.assert_released()

    def test_strict_close_after_diagnosing_a_reported_stop_preserves_the_history(self):
        self.controller.finish(result(self.controller.claim(GRANT), result="blocked",
                                      route="diagnose", summary="local module missing"))
        self.assert_blocked()
        self.close()
        self.archive()
        self.assert_released()

    def test_closed_task_can_supersede_a_reported_nonterminal_interruption(self):
        self.controller.finish(result(self.controller.claim(GRANT)))
        item = self.controller.claim(GRANT)
        blocked = "Status: blocked\n  - Prior Status: in-progress\n  - Blocked By: module missing"
        replace(self.tasks, "Status: todo", blocked)
        self.controller.finish(result(item, result="blocked", route="diagnose", prior_status="in-progress",
                                      summary="module missing", evidence="module import failed"))
        self.assert_blocked()
        replace(self.tasks, blocked, "Status: in-progress")
        self.close(prior="in-progress")
        self.assert_released()

    def test_strict_close_cannot_hide_an_incomplete_or_missing_deferred_task(self):
        self.controller.finish(result(self.controller.claim(GRANT), result="deferred",
                                      summary="local fixture missing"))
        self.close()
        original = self.tasks.read_bytes()
        replace(self.tasks, "Currentness: current", "Currentness: stale")
        self.assert_blocked()
        self.tasks.write_bytes(original)
        replace(self.tasks, "T001", "T002")
        replace(self.notes, "T001 verified", "T002 verified")
        replace(self.notes, "Gate 2 Agent-ready Tasks: T001", "Gate 2 Agent-ready Tasks: T002")
        self.assert_blocked()

    def test_missing_or_conflicting_authority_does_not_release_the_checkpoint(self):
        self.close(retire=self.controller.claim(GRANT)["ticket"])
        for path, old, new in (
            (self.project, "Active Feature: none", ""),
            (self.project, "Paused Features: none", "Paused Features:\n- " + self.feature.name),
            (self.feature / "spec.md", "Status: closed", "Status: paused"),
            (self.notes, "Status: closed", "Status: active"),
            (self.notes, "Human Decision: confirmed", "Human Decision: pending"),
            (self.notes, "Human Decision: confirmed", "```\nHuman Decision: confirmed\n```"),
            (self.notes, "Closed At: 2026-12-13", "Closed At: 2026-10-11"),
            (self.notes, "Verification: complete", "Verification: failed"),
            (self.notes, "Post-Repair Freshness: current", "Post-Repair Freshness: stale"),
            (self.notes, "## Feature Completion Check", "## Final Review\n\n## Feature Completion Check"),
            (self.notes, "### proof-t001", "### obsolete-proof"),
            (self.notes, "T001 verified", "T002 verified"),
            (self.notes, "Result: recommend-close", "Result: blocked"),
            (self.tasks, "Status: done", "Status: review"),
            (self.tasks, "Currentness: current", "Currentness: stale"),
            (self.tasks, "Acceptance: AC1, AC2", "Acceptance: AC1"),
        ):
            original = path.read_bytes()
            replace(path, old, new)
            with self.subTest(old=old, new=new):
                self.assert_blocked()
            path.write_bytes(original)
        moved = self.archive()
        index = self.feature.parent / "archive.md"
        original = index.read_bytes()
        replace(index, "| 2026-12-13 |", "| 2026-11-11 |")
        self.assert_blocked()
        index.write_bytes(original)
        shutil.copytree(moved, self.feature)
        self.assert_blocked()
        shutil.rmtree(self.feature)
        (moved / "notes.md").unlink()
        self.assert_blocked()

    def test_a_second_owner_or_open_transaction_still_blocks_the_closed_feature(self):
        self.close()
        owner = self.feature.parent / "2026-07-26-other"
        owner.mkdir()
        (owner / "spec.md").write_text("Status: active\n", encoding="utf-8")
        self.assert_blocked()
        shutil.rmtree(owner)
        (self.feature.parent / ".archive-txn/unfinished").mkdir(parents=True)
        self.assert_blocked()

    def test_close_text_cannot_discharge_an_unreported_assignment(self):
        self.controller.claim(GRANT)
        self.close()
        self.assert_blocked()

    def test_close_text_cannot_suppress_an_outstanding_recheck(self):
        self.controller.finish(result(self.controller.claim(GRANT)))
        job = self.controller.claim(GRANT)
        (self.root / "app.py").write_bytes(b"credit = 1\n")
        replace(self.tasks, "Status: todo", "Status: in-progress")
        self.controller.finish(result(job))
        self.controller.finish(result(self.controller.claim(GRANT), result="fail", evidence="replay failed"))
        replace(self.tasks, "Status: in-progress", "Status: todo")
        self.close()
        self.assert_blocked()
