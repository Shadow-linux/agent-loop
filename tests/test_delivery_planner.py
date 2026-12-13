"""Decision tests use work facts, never an executable or a live project."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from delivery_planner import snapshot


def row(task, ac, status="todo", dependencies=()):
    return {"id": task, "title": "task " + task, "mode": "Agent-ready",
            "outcomes": [ac], "stories": ["US1"], "status": status,
            "depends_on": list(dependencies), "current": status == "done",
            "review": "notes.md#record", "drift": "no drift", "evidence": "notes.md#record"}


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.project = {
            "feature": "goal", "goal": "Every acceptance item needs proof",
            "outcomes": [{"id": a, "title": a, "story": "US1"} for a in ("AC1", "AC2")],
            "tasks": [row("T1", "AC1"), row("T2", "AC2")], "issues": [],
            "accepted_stories": ["US1"], "active_plan": "US1", "plan_tasks": ["T1", "T2"],
        }
        self.tasks = self.project["tasks"]
        self.state = {"steps": 0, "max_steps": 32, "repairs": 0, "max_repairs": 2,
                      "events": [], "revision": 1, "updated_at": "2026-01-01T00:00:00Z",
                      "work": {}, "deferred": {}}

    def plan(self, *issues):
        return snapshot(self.project, self.state, "head", list(issues))

    def test_no_tasks_left_is_not_the_goal(self):
        self.tasks[:] = [row("T1", "AC1", "done")]
        self.assertEqual(self.plan()["next"]["action"], "replan")
        self.assertEqual(self.plan()["next"]["outcome"], "AC2")
        self.assertEqual([a["state"] for a in self.plan()["outcomes"]], ["stale", "missing"])

    def test_neither_a_story_nor_a_task_can_be_invisible_to_coverage(self):
        self.project["accepted_stories"].append("US2")
        self.assertEqual(self.plan()["status"], "needs-human")
        self.project["accepted_stories"].remove("US2")
        self.tasks.append(row("T3", "AC1"))
        self.tasks[-1]["outcomes"] = []
        self.assertEqual(self.plan()["status"], "blocked")

    def test_distinguish_declared_and_live_proof_after_changes(self):
        self.tasks[0] = row("T1", "AC1", "done")
        self.tasks[1]["depends_on"] = ["T1"]
        self.state["work"]["T1"] = {"stage": "proved", "fingerprint": "old",
                                    "evidence": "notes.md#proof"}
        self.assertIn("复验", self.plan()["next"]["reason"])
        self.assertEqual(self.plan()["tasks"][0]["proof_state"], "stale")

    def test_dependency_order_even_when_input_reversed(self):
        self.tasks[0]["depends_on"] = ["T2"]
        self.assertEqual(self.plan()["next"]["task"], "T2")
        self.assertEqual(self.plan()["next"]["action"], "prepare")

    def test_dangling_dependency_and_cycle_are_not_a_choice_of_first_task(self):
        self.tasks[0]["depends_on"] = ["T99"]
        self.assertEqual(self.plan()["status"], "blocked")
        self.tasks[0]["depends_on"] = ["T2"]
        self.tasks[1]["depends_on"] = ["T1"]
        self.assertEqual(self.plan()["status"], "blocked")

    def test_new_story_and_human_work_cannot_become_repair_or_replan(self):
        self.tasks[0]["mode"] = "Human-gated"
        self.assertEqual(self.plan()["status"], "needs-human")
        self.tasks.pop(0)
        self.project["outcomes"][0]["story"] = "US2"
        self.assertEqual(self.plan()["status"], "needs-human")

    def test_blocked_work_preserves_the_owner_route_without_automatic_execution(self):
        self.tasks[0].update(status="blocked", blocked_by="fixture missing", route="diagnose")
        view = self.plan()
        self.assertEqual(view["status"], "blocked")
        self.assertEqual(view["next"]["action"], "diagnose")
        self.assertIn("fixture missing", view["next"]["reason"])
        self.tasks[0]["route"] = "verify"
        self.assertEqual(self.plan()["next"]["action"], "verify")
        self.tasks[0]["route"] = "ask"
        self.assertEqual(self.plan()["status"], "needs-human")

    def test_excluded_task_needs_scope_evidence_and_must_be_unmapped_and_unused(self):
        removed = row("T3", "AC1", "skipped")
        self.tasks.append(removed)
        self.assertNotEqual(self.plan()["status"], "running")
        removed.update(removal="notes.md#decision")
        self.assertNotEqual(self.plan()["status"], "running")
        removed["outcomes"] = []
        self.tasks[0]["depends_on"] = ["T3"]
        self.assertNotEqual(self.plan()["status"], "running")
        self.tasks[0]["depends_on"] = []
        self.assertEqual(self.plan()["next"]["task"], "T1")
        self.state["deferred"]["T3"] = "original task deferred"
        self.assertEqual(self.plan()["next"]["action"], "reconcile")
        self.assertIn("--resolve-deferred T3", self.plan()["next"]["reason"])

    def test_one_stalled_task_does_not_hide_independent_work(self):
        self.state["deferred"]["T1"] = "missing local fixture"
        self.assertEqual(self.plan()["next"]["task"], "T2")
        self.tasks[1]["depends_on"] = ["T1"]
        self.assertEqual(self.plan()["status"], "blocked")
        self.assertIn("--resolve-deferred", self.plan()["next"]["reason"])

    def test_a_review_finding_must_return_to_its_own_plan(self):
        self.state["work"]["T2"] = {"stage": "failed", "needs_plan": True}
        self.assertEqual(self.plan()["next"]["task"], "T2")
        self.assertEqual(self.plan()["next"]["action"], "prepare")

    def test_stale_task_cannot_move_to_review_when_only_some_proof_is_fresh(self):
        self.state["work"]["T1"] = {"stage": "tested", "fingerprint": "old"}
        self.assertNotEqual(self.plan()["next"]["action"], "review")

    def test_one_verified_task_cannot_cover_unverified_coowners(self):
        self.tasks[1]["outcomes"].append("AC1")
        self.tasks[0] = row("T1", "AC1", "done")
        self.state["work"]["T1"] = {"stage": "proved", "fingerprint": "head",
                                    "evidence": "notes.md#record"}
        self.assertNotEqual(self.plan()["outcomes"][0]["state"], "verified")
        self.assertEqual(self.plan()["next"]["task"], "T2")

    def test_proof_is_bound_to_inputs_and_pointer(self):
        self.tasks[:] = [row("T1", "AC1", "done"), row("T2", "AC2", "done")]
        for task in self.tasks:
            self.state["work"][task["id"]] = {"stage": "proved", "fingerprint": "head",
                                              "evidence": "notes.md#record"}
        self.assertEqual(self.plan()["next"]["action"], "verify-feature")
        self.assertEqual(self.plan()["outcomes"][0]["state"], "verified")
        self.state["work"]["T1"]["verified_by"] = "test_credit exit 0"
        self.assertIn("test_credit exit 0", self.plan()["outcomes"][0]["evidence"])
        self.tasks[0]["current"] = False
        self.assertEqual(self.plan()["outcomes"][0]["state"], "stale")
        self.tasks[0]["current"] = True
        self.state["work"]["T1"]["fingerprint"] = "old"
        self.assertEqual(self.plan()["outcomes"][0]["state"], "stale")
        self.assertNotEqual(self.plan()["next"]["action"], "verify-feature")

    def test_no_dispatch_on_invalid_authority_or_running_lease(self):
        self.state["pending"] = {"action": "implement", "task": "T1", "ticket": "one"}
        self.assertEqual(self.plan()["status"], "in-flight")
        self.assertEqual(self.plan()["next"]["action"], "reconcile")
        self.project["issues"] = ["Gate 2 仅接受包"]
        self.assertEqual(self.plan()["status"], "needs-human")
        self.assertEqual(self.plan()["next"]["action"], "stop")

    def test_no_silent_retry_after_budget_or_dirty_change(self):
        self.state["steps"] = self.state["max_steps"]
        self.assertEqual(self.plan()["status"], "exhausted")
        self.state["steps"] = 0
        self.assertEqual(self.plan("checkout changed")["next"]["action"], "reconcile")

    def test_no_feature_handoff_without_current_memory_and_final_review(self):
        self.tasks[:] = [row("T1", "AC1", "done"), row("T2", "AC2", "done")]
        for task in self.tasks:
            self.state["work"][task["id"]] = {"stage": "proved", "fingerprint": "head",
                                              "evidence": "notes.md#record"}
        for key, action in [("verify-feature", "final-review"), ("final-review", "memory"),
                            ("memory", "handoff")]:
            self.state[key] = {"fingerprint": "head", "evidence": key}
            self.assertEqual(self.plan()["next"]["action"], action)
        self.assertEqual(self.plan()["status"], "ready-for-review")
        self.state["steps"] = self.state["max_steps"]
        self.assertEqual(self.plan()["status"], "ready-for-review")
        self.assertNotEqual(snapshot(self.project, self.state, "new", [])["status"], "ready-for-review")
        self.tasks[0]["review"] = "notes.md#missing"
        self.assertNotEqual(self.plan()["status"], "ready-for-review")
        self.tasks[0]["review"] = self.tasks[0]["evidence"]
        self.state["rechecks"] = {"verify/T991": {"task": "T991", "step": 4}}
        self.assertNotEqual(self.plan()["status"], "ready-for-review")
