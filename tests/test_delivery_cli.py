"""The public CLI exchanges data, not a shell command stored in project files."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.delivery_project_support import make_project

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/deliver.py"
GRANT = ["--grant-ref", "US1 Gate 2 · 2026-07-25"]


class CLITests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.root = self.base / "demo 项目"
        self.root.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(PYTHONUTF8="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        subprocess.run(["git", "init", "-q"], cwd=self.root, env=self.env, check=True)
        self.feature = make_project(self.root)

    def cli(self, *args, expected=0, report=None):
        proc = subprocess.run([sys.executable, "-B", str(SCRIPT), *args, "--root", str(self.root)],
                              cwd=self.base, env=self.env, input=json.dumps(report) if report else None,
                              encoding="utf-8", capture_output=True, timeout=30)
        self.assertEqual(proc.returncode, expected, proc.stderr + proc.stdout)
        return json.loads(proc.stdout)

    def test_status_no_writes_and_console_only_in_per_worktree_git_dir(self):
        view = self.cli("status")
        self.assertEqual(view["status"], "idle")
        self.assertFalse((self.root / ".git/agent-loop").exists())
        rendered = self.cli("status", "--html")
        path = Path(rendered["console"])
        self.assertEqual(path, self.root / ".git/agent-loop/delivery.html")
        self.assertIn("充值成功后只入账一次", path.read_text(encoding="utf-8"))
        self.assertIn("等待接手", path.read_text(encoding="utf-8"))
        self.assertNotIn("需要你确认", path.read_text(encoding="utf-8"))
        self.assertFalse((path.parent / "delivery.json").exists())

    def test_process_restart_report_replay_and_reconciliation(self):
        first = self.cli("step", *GRANT, "--html", "--max-steps", "4")
        self.assertEqual(first["status"], "dispatched")
        job = first["assignment"]
        self.assertEqual(job["action"], "replan")
        self.assertIn("instruction", job)
        duplicate = self.cli("step", *GRANT, expected=3)
        self.assertEqual(duplicate["pending"]["ticket"], job["ticket"])
        report = dict(ticket=job["ticket"], scope="within-approved-boundary",
                      result="pass", summary="补齐第二条验收", evidence="T001 covers AC2")
        tasks = self.feature / "tasks.md"
        tasks.write_text(tasks.read_text(encoding="utf-8").replace("Acceptance: AC1", "Acceptance: AC1, AC2"),
                         encoding="utf-8")
        with (self.feature / "notes.md").open("a", encoding="utf-8") as file:
            file.write("\n## Gate Drift Assessments\nAC2 within-approved-boundary\n")
        self.cli("step", "--grant-ref", "another grant", "--report", "-", expected=1, report=report)
        fresh = self.cli("step", *GRANT, "--report", "-", report=report)
        self.assertEqual(fresh["assignment"]["action"], "prepare")
        self.cli("step", *GRANT, "--report", "-", expected=1, report=report)
        saved = self.cli("resume", *GRANT, "--ticket", fresh["assignment"]["ticket"],
                         "--evidence", "操作方已退出，现场未修改")
        self.assertEqual(saved["budget"]["steps"], 2)
        self.assertEqual(saved["next"]["action"], "prepare")
        self.assertIsNone(saved.get("pending"))

    def test_only_an_unchanged_abandoned_ticket_can_clear_a_local_owner_deadlock(self):
        from tests.test_delivery_loop import Controller, DeliveryError, result
        from work import update
        from work_store import Workspace
        ctl = Controller(self.root)
        ctl.start(GRANT[1])
        item = ctl.claim(GRANT[1])
        twin = self.base / "other"
        twin.mkdir()
        old = update(Workspace(twin), {"goal": "保留导出历史"})["work"]
        shutil.copytree(twin / ".agent-loop/work", self.root / ".agent-loop/work")
        ws = Workspace(self.root)

        def withdraw():
            return update(ws, dict(result="cancel", authority="human", evidence="用户明确撤回旧导出目标"),
                          work_id=old["id"], revision=old["revision"])

        def release():
            return ctl.resume(GRANT[1], "已核实执行者退出，未写入且无候选回报", ticket=item["ticket"])

        with self.assertRaises(ValueError):
            withdraw()
        with self.assertRaises(DeliveryError):
            ctl.finish(result(item))
        candidate = ctl.store.candidate(item["ticket"])
        candidate.write_text("{}", encoding="utf-8")
        with self.assertRaises(DeliveryError):
            release()
        candidate.unlink()
        temporary = self.root / "changed.py"
        temporary.write_bytes(b"changed")
        with self.assertRaises(DeliveryError):
            release()
        temporary.unlink()
        blocked = release()
        self.assertNotIn("pending", blocked)
        self.assertEqual(blocked["status"], "needs-human")
        self.assertIsNone(ctl.claim(GRANT[1]))
        self.assertEqual(withdraw()["status"], "cancelled")
        new = ctl.claim(GRANT[1])
        self.assertEqual(new["action"], item["action"])
        self.assertNotEqual(new["ticket"], item["ticket"])
        self.assertEqual(new["step"], 2)

    def test_managed_start_distinguishes_a_restored_audit_from_a_verified_resolution(self):
        from tests.test_delivery_loop import Controller, DeliveryError
        for status, blocker, clear in (("已恢复", "none", False), ("待确认", "none", False),
                                       ("已解决", "待人工核对", False), ("已解决", "none", True),
                                       ("已完成", "none", True)):
            with self.subTest(status=status, blocker=blocker), tempfile.TemporaryDirectory() as temp:
                root = Path(temp).resolve()
                subprocess.run(["git", "init", "-q"], cwd=root, env=self.env, check=True)
                make_project(root)
                with (root / ".agent-loop/project.md").open("a", encoding="utf-8") as project:
                    project.write(f"Current Memory Merge Status: {status}\nCurrent Memory Merge Blocker: {blocker}\n")
                ctl = Controller(root)
                if clear:
                    ctl.start(GRANT[1])
                    self.assertIsNotNone(ctl.store.read())
                else:
                    with self.assertRaises(DeliveryError):
                        ctl.start(GRANT[1])
                    self.assertIsNone(ctl.store.read())

    def defer_first_task(self):
        from tests.test_delivery_loop import Controller, replace, result
        tasks = self.feature / "tasks.md"
        initial = tasks.read_text(encoding="utf-8")
        second = initial.split("## Stage 1: Recharge\n", 1)[1].replace("T001", "T002").replace("AC1", "AC2")
        tasks.write_text(initial + second, encoding="utf-8")
        replace(self.feature / "notes.md", "Gate 2 Agent-ready Tasks: T001", "Gate 2 Agent-ready Tasks: T001, T002")
        replace(self.feature / "plan.md", "Included Tasks: T001", "Included Tasks: T001, T002")
        ctl = Controller(self.root)
        ctl.start(GRANT[1])
        first = ctl.claim(GRANT[1])
        self.assertEqual(first["task"], "T001")
        ctl.finish(result(first, result="deferred", summary="local fixture missing"))
        return ctl

    def test_releasing_an_independent_ticket_preserves_other_deferrals(self):
        from tests.test_delivery_loop import result
        ctl = self.defer_first_task()
        other = ctl.claim(GRANT[1])
        self.assertEqual(other["task"], "T002")
        view = self.cli("resume", *GRANT, "--ticket", other["ticket"], "--evidence", "T002 已退出，无写入")
        self.assertEqual(view["next"]["task"], "T002")
        self.assertEqual(ctl.store.read()["deferred"], {"T001": "local fixture missing"})
        self.assertEqual(view["budget"]["steps"], 2)
        retried = ctl.claim(GRANT[1])
        self.assertEqual(retried["task"], "T002")
        view = ctl.finish(result(retried, result="blocked", summary="T002 missing font"))
        self.assertNotIn("pending", view)
        self.assertEqual(ctl.resume(GRANT[1], "T002 font restored")["next"]["task"], "T002")
        self.assertIn("T001", ctl.store.read()["deferred"])
        self.assertEqual(ctl.resume(GRANT[1], "T001 fixture restored")["next"]["task"], "T001")
        self.assertEqual(ctl.store.read()["deferred"], {})

    def test_replaced_deferred_task_needs_reconciliation_by_original_id(self):
        from tests.test_delivery_loop import replace
        ctl = self.defer_first_task()
        tasks = self.feature / "tasks.md"
        replace(tasks, "T001 [US1]", "T003 [US1]")
        replace(tasks, "Depends on: none", "Derived From: T001\n  - Depends on: none")
        replace(self.feature / "plan.md", "Included Tasks: T001", "Included Tasks: T003")
        with (self.feature / "notes.md").open("a", encoding="utf-8") as log:
            log.write("\n## Gate Drift Assessments\nT003 replaces T001 · within-approved-boundary · AC1\n")
        view = self.cli("resume", *GRANT, "--evidence", "checked the replacement plan")
        self.assertIn("T001", ctl.store.read()["deferred"])
        self.assertEqual((view["status"], view["next"]["action"]), ("blocked", "reconcile"))
        self.assertIn("--resolve-deferred T001", view["next"]["reason"])
        self.assertIsNone(ctl.claim(GRANT[1]))
        for args in ([], ["--resolve-deferred", "T003"]):
            self.cli("resume", *GRANT, "--evidence", "reviewed plan", *args, expected=1)
            self.assertIn("T001", ctl.store.read()["deferred"])
        view = self.cli("resume", *GRANT, "--evidence", "T001 fixture available for its replacement",
                        "--resolve-deferred", "T001")
        self.assertFalse(ctl.store.read()["deferred"])
        self.assertEqual(view["budget"]["steps"], 1)
        self.assertEqual(ctl.claim(GRANT[1])["task"], "T003")

    def test_only_the_resolved_local_deferral_is_released(self):
        from tests.test_delivery_loop import result
        ctl = self.defer_first_task()
        other = ctl.claim(GRANT[1])
        ctl.finish(result(other, result="deferred", summary="font missing"))
        before = ctl.store.read()
        self.assertEqual(set(before["deferred"]), {"T001", "T002"})
        for args in ([], ["--resolve-deferred", "T099"],
                     ["--resolve-deferred", "T002", "--replace", str(before["revision"])]):
            self.cli("resume", *GRANT, "--evidence", "only the font was restored", *args, expected=1)
            self.assertEqual(ctl.store.read(), before)
        (self.root / "font.txt").write_bytes(b"font restored")
        self.cli("resume", *GRANT, "--evidence", "workspace updated, no tasks released")
        self.assertEqual(ctl.store.read()["deferred"], before["deferred"])
        view = self.cli("resume", *GRANT, "--evidence", "only the font was restored", "--resolve-deferred", "T002")
        self.assertEqual(ctl.store.read()["deferred"], {"T001": "local fixture missing"})
        self.assertEqual(view["next"]["task"], "T002")
        self.assertEqual(view["budget"]["steps"], 2)
        self.assertIn("T002", view["events"][-1]["summary"])

    def test_revoking_execution_allows_retirement_but_never_a_restart(self):
        from tests.test_delivery_loop import Controller, DeliveryError, replace
        for strict in (True, False):
            with self.subTest(strict=strict), tempfile.TemporaryDirectory() as temp:
                root = Path(temp).resolve()
                subprocess.run(["git", "init", "-q"], cwd=root, env=self.env, check=True)
                folder = make_project(root)
                ctl = Controller(root)
                ctl.start(GRANT[1])
                item = ctl.claim(GRANT[1])
                if strict:
                    replace(root / ".agent-loop/project.md", "Gate Mode: Feature Auto-Loop", "Gate Mode: Strict Mode")
                else:
                    replace(folder / "notes.md", "approve-and-start", "package-only")
                    replace(folder / "notes.md", "Feature Auto-Loop: enabled", "Feature Auto-Loop: disabled")
                with self.assertRaises(DeliveryError):
                    ctl.resume(GRANT[1], "未得到当前执行决定", ticket=item["ticket"])
                stopped = ctl.resume(GRANT[1], "已核实执行者退出，未采纳旧回报，用户已撤回执行授权",
                                     ticket=item["ticket"], retire_ticket=True)
                self.assertNotIn("pending", stopped)
                self.assertEqual(stopped["status"], "needs-human")
                self.assertEqual(stopped["events"][-1]["result"], "blocked")
                self.assertIsNone(ctl.claim(GRANT[1]))
                with self.assertRaises(DeliveryError):
                    ctl.start(GRANT[1], replace=stopped["revision"], evidence="未取得新授权")

    def test_changed_boundary_can_retire_only_the_original_unaccepted_ticket(self):
        from tests.test_delivery_loop import Controller, replace, result
        tasks = self.feature / "tasks.md"
        replace(tasks, "Acceptance: AC1", "Acceptance: AC1, AC2")
        controller = Controller(self.root)
        controller.start(GRANT[1])
        controller.finish(result(controller.claim(GRANT[1])))
        job = controller.claim(GRANT[1])
        (self.root / "app.py").write_text("a = 1\n")
        replace(tasks, "Status: todo", "Status: in-progress")
        controller.finish(result(job))
        check = controller.claim(GRANT[1])
        original = controller.inspect()
        args = ["--retire-ticket", "--ticket", check["ticket"], "--evidence", "worker exited, reviewed all effects"]
        self.cli("resume", *GRANT, *args, expected=1)
        replace(self.feature / "spec.md", "充值成功", "确认成功")
        candidate = controller.store.candidate(check["ticket"])
        candidate.write_text(json.dumps(result(check)), encoding="utf-8")
        self.cli("resume", *GRANT, "--retire-ticket", "--evidence", "unknown", expected=1)
        self.cli("resume", *GRANT, "--retire-ticket", "--ticket", "f"*32, "--evidence", "unknown", expected=1)
        self.cli("resume", "--grant-ref", "wrong", *args, expected=1)
        self.cli("resume", *GRANT, *args, "--replace", str(original["revision"]), expected=1)
        retired = self.cli("resume", *GRANT, *args)
        self.assertEqual(retired["status"], "needs-human")
        self.assertNotIn("pending", retired)
        self.assertIn("旧动作", retired["next"]["reason"])
        self.assertTrue(candidate.exists())
        self.assertEqual(retired["events"][-1]["result"], "blocked")
        self.assertEqual(retired["budget"], original["budget"])
        self.cli("step", *GRANT, "--report", "-", report=result(check), expected=1)
        self.assertIsNone(controller.claim(GRANT[1]))
        replace(self.feature / "spec.md", "确认成功", "充值成功")
        self.cli("resume", *GRANT, "--evidence", "restored old definition", expected=1)
        self.assertIsNone(controller.claim(GRANT[1]))
        replacement = self.cli("resume", "--grant-ref", "new accepted package", "--replace",
                               str(retired["revision"]), "--evidence", "fresh approved review after scope change")
        self.assertEqual(replacement["next"]["action"], "prepare")
        self.assertTrue(candidate.exists())

    def test_gate_drift_does_not_issue_assignment(self):
        first = self.cli("step", *GRANT)
        self.assertIn("assignment", first)
        notes = self.feature / "notes.md"
        notes.write_text(notes.read_text(encoding="utf-8").replace("Status: active", "Status: paused"),
                         encoding="utf-8")
        view = self.cli("step", *GRANT, expected=2)
        self.assertNotIn("assignment", view)
        self.assertEqual(view["status"], "needs-human")

    def test_exhaustion_and_explicit_new_round_keep_previous_evidence(self):
        job = self.cli("step", *GRANT, "--max-steps", "1")["assignment"]
        view = self.cli("step", *GRANT, "--report", "-", report={
            "ticket": job["ticket"], "result": "blocked", "scope": "unresolved",
            "summary": "需要确认验证范围", "evidence": "tests.md",
        }, expected=2)
        self.cli("step", *GRANT, "--max-steps", "77", expected=1)
        self.cli("resume", *GRANT, "--replace", "888", "--evidence", "verified decision", expected=1)
        after = self.cli("resume", *GRANT, "--replace", str(view["revision"]),
                         "--evidence", "new verified human authorization")
        self.assertEqual(after["budget"]["steps"], 0)
        archives = list((self.root / ".git/agent-loop").glob("delivery-*.json"))
        self.assertEqual(len(archives), 1)
        self.assertIn("需要确认验证范围", archives[0].read_text(encoding="utf-8"))

    @unittest.skipIf(os.name == "nt", "test stand-in uses a POSIX executable")
    def test_headless_worker_requires_explicit_host_and_stops_on_blocker(self):
        stub = self.base / "codex"
        stub.write_text("#!/usr/bin/env python3\n" + """
import json, pathlib, sys
args = sys.argv[1:]
assert 'exec' in args and '--ephemeral' in args
assert args[args.index('--sandbox') + 1] == 'workspace-write'
assert not any('bypass' in key for key in args)
schema = json.loads(pathlib.Path(args[args.index('--output-schema')+1]).read_text())
assert set(schema['required']) == set(schema['properties'])
prompt = sys.stdin.read()
assert 'replan' in prompt and 'AC2' in prompt and 'US1 Gate 2' in prompt
target = pathlib.Path(args[args.index('--output-last-message')+1])
target.write_text(json.dumps(dict(result='blocked', target='', scope='unresolved',
                      summary='need scope clarification', evidence='US1')))
""", encoding="utf-8")
        stub.chmod(0o700)
        self.env["PATH"] = str(self.base) + os.pathsep + self.env["PATH"]
        view = self.cli("run", *GRANT, "--codex", "--html", expected=2)
        self.assertEqual(view["budget"]["steps"], 1)
        self.assertEqual(view["status"], "needs-human")
        self.assertEqual(view["next"]["action"], "ask")
        self.assertEqual(view["next"]["outcome"], "AC2")
        self.assertEqual(view["next"]["reason"],
                         "需要人工决定或取得权限后才能继续。 need scope clarification")
        self.assertTrue(Path(view["console"]).exists())

    def test_no_implicit_worker_selection_or_override_from_repository(self):
        self.env["PATH"] = str(self.root) + os.pathsep + self.env["PATH"]
        fake = self.root / ("codex.exe" if os.name == "nt" else "codex")
        fake.write_text("#!/bin/sh\nexit 1\n")
        fake.chmod(0o700)
        refused = self.cli("run", *GRANT, "--codex", expected=1)
        self.assertIn("Codex", refused["error"])
        self.assertFalse((self.root / ".git/agent-loop/delivery.json").exists())

    @unittest.skipIf(os.name == "nt", "test stand-in uses a POSIX executable")
    def test_interrupted_worker_result_remains_available_for_manual_reconciliation(self):
        stub = self.base / "codex"
        stub.write_text("#!/usr/bin/env python3\n" + """
import json, pathlib, sys
tasks = next(pathlib.Path('.agent-loop/features').glob('*/tasks.md'))
tasks.write_text(tasks.read_text().replace('Acceptance: AC1', 'Acceptance: AC1, AC2'))
with tasks.with_name('notes.md').open('a') as file:
    file.write('\\n## Gate Drift Assessments\\nAC2 within-approved-boundary\\n')
out = pathlib.Path(sys.argv[sys.argv.index('--output-last-message')+1])
out.write_text(json.dumps(dict(result='pass', target='', scope='within-approved-boundary',
                               summary='covered', evidence='record-12345', recheck=0)))
sys.exit(7)
""", encoding="utf-8")
        stub.chmod(0o700)
        self.env["PATH"] = str(self.base) + os.pathsep + self.env["PATH"]
        self.cli("run", *GRANT, "--codex", expected=1)
        view = self.cli("status")
        self.assertEqual(view["status"], "in-flight")
        path = Path(view["pending"]["candidate"])
        self.assertEqual(path.parent, self.root / ".git/agent-loop")
        report = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(report["evidence"], "record-12345")
        self.cli("run", *GRANT, "--codex", expected=3)
        report["ticket"] = view["pending"]["ticket"]
        next_view = self.cli("step", *GRANT, "--report", "-", report=report)
        self.assertEqual(next_view["assignment"]["action"], "prepare")
        self.assertFalse(path.exists())

    @unittest.skipIf(os.name == "nt", "test stand-in uses a POSIX executable")
    def test_final_review_always_gets_a_read_only_process(self):
        from unittest.mock import patch
        sys.path.insert(0, str(SCRIPT.parent))
        from delivery_host import codex_worker
        from delivery_loop import Controller
        controller = Controller(self.root)
        controller.start(GRANT[-1])
        job = controller.claim(GRANT[-1])
        job.update(action="final-review")
        output = dict(scope="within-approved-boundary", result="pass",
                      summary="ok", evidence="independent", target="", recheck=0)

        def run(command, prompt, root, timeout):
            self.assertEqual(command[command.index("--sandbox") + 1], "read-only")
            Path(command[command.index("--output-last-message") + 1]).write_text(json.dumps(output))

        with patch("delivery_host.shutil.which", return_value="/opt/trusted/codex"), \
             patch("delivery_host._invoke", side_effect=run):
            self.assertEqual(codex_worker(self.root, GRANT[-1], 5)(job)["ticket"], job["ticket"])

    def test_failed_check_returns_control_before_reserving_repair_budget(self):
        from tests.test_delivery_loop import Controller, replace, result
        tasks = self.feature / "tasks.md"
        replace(tasks, "Acceptance: AC1", "Acceptance: AC1, AC2")
        controller = Controller(self.root)
        controller.start(GRANT[1], max_repairs=1)
        controller.finish(result(controller.claim(GRANT[1])))
        implement = controller.claim(GRANT[1])
        (self.root / "app.py").write_text("a = 1\n")
        replace(tasks, "Status: todo", "Status: in-progress")
        controller.finish(result(implement))
        verify = controller.claim(GRANT[1])
        view = self.cli("step", *GRANT, "--report", "-",
                        report=result(verify, result="fail", evidence="unexpected value"))
        self.assertTrue(view.get("owner_required"))
        self.assertNotIn("assignment", view)
        self.assertNotIn("pending", controller.inspect())
        self.assertEqual(view["budget"]["repairs"], 0)
        self.assertEqual(view["next"]["action"], "repair")
        self.assertEqual(self.cli("step", *GRANT)["assignment"]["action"], "repair")
        self.assertEqual(controller.inspect()["budget"]["repairs"], 1)

    def test_codex_hands_owner_only_actions_back_with_the_original_ticket(self):
        from unittest.mock import patch
        sys.path.insert(0, str(SCRIPT.parent))
        import deliver
        from delivery_loop import Controller
        from examples.autonomous_delivery import Experiment

        sandbox = self.base / "sandbox"
        sandbox.mkdir()
        host = Experiment(sandbox)
        controller = Controller(sandbox)
        args = deliver.arguments(["run", "--codex", *GRANT])
        seen = []
        def worker(job):
            self.assertNotIn(job["action"], ("verify", "review", "assess", "review-freshness", "memory", "verify-feature"))
            return host.perform(job)
        with patch("deliver.codex_worker", return_value=worker):
            for _ in range(20):
                view = deliver.operate(args, controller)
                if view["status"] == "ready-for-review":
                    break
                self.assertEqual(view["status"], "dispatched")
                self.assertTrue(view["owner_required"])
                item = view["assignment"]
                self.assertEqual(controller.inspect()["pending"]["ticket"], item["ticket"])
                self.assertEqual(deliver.operate(args, controller)["status"], "in-flight")
                seen.append(item["action"])
                controller.finish(host.perform(item))
        self.assertIn("verify", seen)
        self.assertIn("review", seen)
        self.assertEqual(seen[-2:], ["verify-feature", "memory"])
        self.assertEqual(view["status"], "ready-for-review")

    def test_legacy_example_previews_real_text_without_conversion_or_grant(self):
        self.root = self.base / "legacy"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=self.root, env=self.env, check=True)
        memory = self.root / ".agent-loop"
        shutil.copytree(SCRIPT.parents[1] / "examples/complex-saas-project", memory)

        def history():
            return {p: p.read_bytes() for p in memory.rglob("*") if p.is_file()}

        baseline = history()
        view = self.cli("status", "--html")
        self.assertTrue(view["preview"])
        self.assertIn("Project managers", view["goal"])
        self.assertEqual([t["id"] for t in view["tasks"]], [f"T{i:03d}" for i in range(1, 8)])
        self.assertEqual(len(view["outcomes"]), 5)
        self.assertTrue(all(a["tasks"] == [] and a["state"] == "unmapped" for a in view["outcomes"]))
        self.assertIn("manager-only", view["outcomes"][0]["title"])
        page = Path(view["console"]).read_text(encoding="utf-8")
        for label in ("原文预览", "待映射", "已记录完成 · 需复验"):
            self.assertIn(label, page)
        self.cli("step", *GRANT, expected=1)
        self.assertFalse((self.root / ".git/agent-loop/delivery.json").exists())
        self.assertEqual(history(), baseline)

    def test_two_memory_roots_never_trigger_legacy_guessing(self):
        (self.root / "agent-loop").mkdir()
        view = self.cli("status")
        self.assertFalse(view.get("preview"))
        self.assertFalse(view["tasks"])
