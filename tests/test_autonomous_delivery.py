"""Exercise the public experiment from outside the skill, without an AI service."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

DEMO = Path(__file__).resolve().parents[1] / "examples/autonomous_delivery.py"


class ExperimentTests(unittest.TestCase):
    def test_plan_rotation_for_dependent_work_preserves_implementation(self):
        from examples.autonomous_delivery import Controller, Experiment, GRANT, edit

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            host = Experiment(root)
            controller = Controller(root)
            controller.start(GRANT, max_steps=24)
            scope = "US1"

            def per_task(item):
                nonlocal scope
                key = item["task"]
                if item["action"] == "prepare" and scope != key:
                    edit(host.notes, "Active Plan Scope: " + scope, "Active Plan Scope: " + key)
                    plan = host.feature / "plan.md"
                    if scope == "US1":
                        edit(plan, "- Type: story", "- Type: task")
                    edit(plan, "- ID: " + scope, "- ID: " + key)
                    edit(plan, "Included Tasks: " + ("T001, T002" if scope == "US1" else scope),
                         "Included Tasks: " + key)
                    scope = key
                return host.perform(item)

            failure = controller.drive(GRANT, per_task)
            self.assertTrue(failure["failure_review"])
            self.assertEqual(failure["budget"]["repairs"], 0)
            view = controller.drive(GRANT, per_task)
            self.assertEqual(view["status"], "ready-for-review")
            self.assertEqual([e["task"] for e in view["events"] if e["action"] == "implement"],
                             ["T001", "T002"])

    def run_demo(self, *options):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        out = Path(folder.name) / "snapshot.html"
        run = subprocess.run([sys.executable, "-B", str(DEMO), "--html", str(out), *options],
                             cwd=folder.name, capture_output=True, encoding="utf-8", timeout=120)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(list(Path(folder.name).iterdir()), [out])
        return json.loads(run.stdout), out.read_text(encoding="utf-8")

    def test_coverage_repair_restart_freshness_and_handoff(self):
        view, html = self.run_demo()
        self.assertEqual(view["status"], "ready-for-review")
        self.assertEqual(view["next"]["action"], "handoff")
        self.assertEqual([x["state"] for x in view["outcomes"]], ["verified", "verified"])
        events = view["events"]
        self.assertEqual(events[0]["action"], "replan")
        self.assertEqual(events[0]["outcome"], "AC2")
        failure = next(i for i, event in enumerate(events) if event["result"] == "fail")
        self.assertIn("2 != 1", events[failure]["evidence"])
        self.assertEqual([e["action"] for e in events[failure:failure+3]], ["verify", "repair", "verify"])
        self.assertEqual(view["budget"]["repairs"], 1)
        self.assertEqual([e["action"] for e in events[-3:]], ["verify-feature", "final-review", "memory"])
        self.assertGreaterEqual(sum(e["task"] == "T001" and e["action"] == "review" for e in events), 2)
        self.assertIn("等待验收", html)
        self.assertIn("2 != 1", html)
        self.assertIn("隔离实验", html)
        self.assertNotIn("<script", html.lower())

    def test_failed_attempt_does_not_bypass_zero_repair_budget(self):
        view, html = self.run_demo("--max-repairs", "0")
        self.assertEqual(view["status"], "exhausted")
        self.assertEqual(view["events"][-1]["result"], "fail")
        self.assertFalse(any(e["action"] == "repair" for e in view["events"]))
        self.assertIn("预算已用尽", html)

    def test_project_board_uses_recorded_experiment_including_memory_and_history(self):
        with tempfile.TemporaryDirectory() as folder:
            board = Path(folder) / "project board.html"
            command = [sys.executable, "-B", str(DEMO), "--board", str(board)]
            result = subprocess.run(command, cwd=folder, capture_output=True, encoding="utf-8", timeout=120)
            self.assertEqual(result.returncode, 0, result.stderr)
            html = board.read_text(encoding="utf-8")
            payload = html.split('<script id="board-data" type="application/json">')[1].split("</script>")[0]
            model = json.loads(payload)
            self.assertEqual(model["delivery"]["status"], "ready-for-review")
            self.assertEqual(len(model["events"]), len(json.loads(result.stdout)["events"]))
            self.assertTrue(any("2 != 1" in e["evidence"] for e in model["events"]))
            self.assertTrue(any(t["archived"] for t in model["tasks"]))
            feature, = [f for f in model["features"] if not f["archived"]]
            self.assertEqual(feature["title"], "充值入账")
            self.assertEqual(feature["decisions"][0]["placement"], "feature-local")
            recovery, = [t for t in model["tasks"] if t["ref"] == "T002"]
            self.assertEqual(recovery["featureId"], feature["id"])
            self.assertEqual(recovery["depends"], ["T001"])
            self.assertIn("未知状态", recovery["verification"])
            current = [t["id"] for t in model["tasks"] if not t["archived"]]
            decision = next(m for m in model["memory"] if m["ref"] == "ADR-0001")
            self.assertEqual(feature["decisionIds"], [decision["id"]])
            self.assertCountEqual(decision["uses"], current)
            self.assertEqual(len(current), 2)
            self.assertEqual(list(Path(folder).iterdir()), [board])
