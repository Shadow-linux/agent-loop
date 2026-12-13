"""User-facing project queries, offline rendering and checkpoint refresh."""
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.delivery_project_support import make_project

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class LocalAdviceTests(unittest.TestCase):
    def test_local_proof_waits_for_ownership_recovery_but_history_stays_intact(self):
        from tests.test_work import WorkTests
        case = WorkTests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        case.cli("start", "--goal", "交付清单")
        case.app.write_bytes(b"ready")
        case.report(**case.proof())
        wid = case.current["id"]
        record = case.memory / "work" / f"{wid}.json"
        saved = record.read_bytes()
        pointer = case.memory / "project.md"
        pointer.write_text("Status: remote-entry\n", encoding="utf-8")
        for recovery in (True, False):
            if not recovery:
                pointer.unlink()
            query = case.cli("check", "--work", wid)
            exported = case.cli("board")
            html = Path(exported["board"]).read_text(encoding="utf-8")
            data = json.loads(re.search(r'<script id="board-data" type="application/json">(.*?)</script>', html, re.S)[1])
            self.assertEqual(query["focus"]["action"], "recover" if recovery else "deliver")
            for task in (query["matches"][0], data["tasks"][0]):
                self.assertEqual(task["proofState"], "stale" if recovery else "verified")
                self.assertEqual(task["proof"], case.proof()["verification"])
            for view in (query, data["delivery"]):
                self.assertEqual(view["outcomes"][0]["state"], "stale" if recovery else "verified")
            self.assertEqual(query["work"]["tasks"][0]["status"], "stale" if recovery else "passed")
            self.assertEqual(record.read_bytes(), saved)

    def test_project_stops_take_priority_over_terminal_history(self):
        from tests.test_work import WorkTests
        for terminal in ("delivered", "cancelled"):
            with self.subTest(terminal=terminal):
                case = WorkTests()
                case.setUp()
                self.addCleanup(case.doCleanups)
                case.cli("start", "--goal", "旧记录")
                if terminal == "delivered":
                    case.app.write_bytes(b"ready")
                    case.report(**case.proof())
                    case.report(**case.final())
                else:
                    case.report(result="cancel", authority="human", evidence="撤销这个旧目标")
                for text in ("Status: remote-entry\n", "## Current Work\nCurrent Memory Merge Status: 待人类决定\n"):
                    (case.memory / "project.md").write_text(text, encoding="utf-8")
                    for command in ("start", "check", "board"):
                        with self.subTest(text=text, command=command):
                            view = case.cli(command)
                            self.assertEqual(view["status"], "blocked")
                            self.assertEqual(view["focus"]["action"], "recover")
                            self.assertRegex(view["next"], "远程|归并")
                            if command != "board":
                                self.assertEqual(view["work"]["status"], terminal)

    def test_history_warning_does_not_supersede_repair_or_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            def cli(*args, data=None):
                run = subprocess.run([sys.executable, "-B", str(SCRIPTS / "loop.py"), *args, "--root", tmp],
                                     input=json.dumps(data), text=True, encoding="utf-8", capture_output=True,
                                     timeout=15, check=True)
                return json.loads(run.stdout)

            work = cli("start", "--goal", "核对金额")["work"]
            cli("report", "--work", work["id"], "--revision", "1",
                data=dict(result="fail", task="T001", evidence="汇总金额不符"))
            memory = Path(tmp) / ".agent-loop"
            (memory / "decisions").mkdir()
            (memory / "decisions/legacy.md").write_bytes(b"\xff")
            for command in ("start", "check", "board"):
                view = cli(command)
                self.assertTrue(any("legacy.md" in w for w in view["warnings"]))
                self.assertEqual(view["focus"]["action"], "repair")
                self.assertEqual(view["next"], view["work"]["next"]["reason"])
            (memory / "project.md").write_text("Status: remote-entry\n", encoding="utf-8")
            view = cli("check")
            self.assertEqual(view["focus"]["action"], "recover")
            self.assertIn("远程", view["next"])


class BoardTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "示例 空间 #1"
        self.root.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(PYTHONUTF8="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        subprocess.run(["git", "init", "-q", "--template="], cwd=self.root, env=self.env, check=True)
        self.feature = make_project(self.root)
        self.private = self.root / ".git/agent-loop"
        self.page = self.private / "dashboard.html"
        self.memory = self.root / ".agent-loop"

    def cli(self, *args, script="loop.py", expected=0):
        proc = subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *args, "--root", str(self.root)],
                              env=self.env, encoding="utf-8", cwd=self.root.parent,
                              capture_output=True, timeout=30)
        self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def model(self):
        html = self.page.read_text(encoding="utf-8")
        return json.loads(re.search(r'<script id="board-data" type="application/json">(.*?)</script>', html, re.S)[1])

    def contents(self):
        return {p: p.read_bytes() for p in self.memory.rglob("*") if p.is_file()}

    def test_queries_do_not_create_a_checkpoint_or_claim_a_task(self):
        before = self.contents()
        for name in ("start", "check", "tidy"):
            preview = self.cli(name)
            self.assertEqual(preview["command"], name)
            self.assertEqual(preview["counts"]["tasks"], 1)
            self.assertNotIn("assignment", preview)
        self.assertIn("AC2", json.dumps(self.cli("check")["gaps"]))
        self.assertTrue(self.cli("tidy")["changes"])
        self.assertFalse(self.cli("board", "--if-present")["refreshed"])
        self.assertEqual(before, self.contents())
        self.assertFalse(self.private.exists())

    def test_project_board_uses_one_offline_template_and_proper_file_uri(self):
        before = self.contents()
        result = self.cli("board", "--view", "memory")
        self.assertEqual(result["url"], self.page.as_uri() + "#memory")
        self.assertEqual(Path(result["board"]), self.page)
        self.assertEqual(before, self.contents())
        self.assertFalse((self.private / "delivery.json").exists())
        html = self.page.read_text(encoding="utf-8")
        self.assertNotIn("Orbit", html)
        self.assertNotIn("外部协作者邀请", html)
        self.assertIn("prefers-reduced-motion", html)
        self.assertIn("prefers-color-scheme", html)
        self.assertIn("default-src 'none'", html)
        self.assertNotRegex(html, r'<script[^>]*\ssrc=')
        script = re.findall(r"<script>(.*?)</script>", html, re.S)
        self.assertEqual(len(script), 1)
        digest = base64.b64encode(hashlib.sha256(script[0].encode()).digest()).decode()
        self.assertIn("'sha256-" + digest + "'", html)
        model = self.model()
        self.assertEqual(model["schema"], 1)
        self.assertEqual(model["tasks"][0]["ref"], "T001")
        feature, = model["features"]
        self.assertEqual(feature["id"], model["tasks"][0]["featureId"])
        self.assertEqual(feature["criteria"][1]["ref"], "AC2")
        decision, = [m for m in model["memory"] if m["ref"] == "ADR-0001"]
        self.assertEqual(feature["decisionIds"], [decision["id"]])
        self.assertEqual(decision["uses"], [])
        self.assertIn(model["tasks"][0]["req"], [r["id"] for r in model["needs"]])
        self.assertTrue(model["memory"])
        self.assertEqual(model["delivery"]["status"], "idle")
        self.assertEqual(model["delivery"]["outcomes"][1]["state"], "missing")
        self.assertTrue(self.cli("board", "--if-present")["refreshed"])
        self.assertEqual(html, self.page.read_text(encoding="utf-8"))

    def test_private_export_cannot_execute_markup_or_include_unrelated_files(self):
        attack = '</script><img src=x onerror="alert(1)"> & ‘test’'
        task = self.feature / "tasks.md"
        task.write_text(task.read_text(encoding="utf-8").replace("充值成功后只入账一次", attack), encoding="utf-8")
        (self.memory / "private.md").write_text("private-unrelated-value", encoding="utf-8")
        self.cli("board")
        html = self.page.read_text(encoding="utf-8")
        self.assertNotIn("private-unrelated-value", html)
        self.assertNotIn(attack, html)
        self.assertIn(attack, self.model()["tasks"][0]["title"])

    def test_start_handles_new_project_and_tidy_reports_ambiguous_roots(self):
        self.memory.rename(self.root / "agent-loop")
        self.cli("board")
        self.assertEqual(self.model()["tasks"][0]["ref"], "T001")
        self.memory.mkdir()
        old = self.page.read_bytes()
        self.assertEqual(self.cli("board", expected=1)["status"], "error")
        self.assertEqual(old, self.page.read_bytes())
        self.memory.rmdir()
        (self.root / "agent-loop").rename(self.root / "unrelated-data")
        self.assertEqual(self.cli("start")["status"], "new")
        self.cli("board")
        self.assertEqual(self.model()["tasks"], [])
        self.assertEqual(self.model()["memory"], [])
        self.assertFalse(self.memory.exists())

    def test_board_refresh_follows_dispatched_and_reconciled_work_only_when_enabled(self):
        self.cli("board")
        grant = ("--grant-ref", "US1 explicitly authorized")
        job = self.cli("step", *grant, script="deliver.py")["assignment"]
        model = self.model()
        self.assertEqual(model["delivery"]["status"], "in-flight")
        self.assertNotIn(job["ticket"], self.page.read_text(encoding="utf-8"))
        self.assertNotIn(grant[1], self.page.read_text(encoding="utf-8"))
        before = self.page.stat().st_mtime_ns
        self.cli("status", script="deliver.py")
        self.assertEqual(before, self.page.stat().st_mtime_ns)
        self.cli("resume", *grant, "--ticket", job["ticket"], "--evidence", "no side effects",
                 script="deliver.py")
        self.assertEqual(self.model()["delivery"]["status"], "running")
        self.assertTrue(self.model()["events"])

    def test_pending_action_outranks_an_unrelated_history_warning(self):
        self.cli("step", "--grant-ref", "owner started", script="deliver.py")
        document = self.memory / "decisions/legacy.md"
        document.parent.mkdir(exist_ok=True)
        document.write_bytes(b"\xff")
        view = self.cli("start")
        self.assertIn("未回报", view["next"])
        self.assertTrue(any("legacy.md" in warning for warning in view["warnings"]))
        self.cli("board")
        self.assertIn("未回报", self.model()["delivery"]["next"])

    def test_pending_is_visible_after_permission_and_feature_changes_without_leaking_a_ticket(self):
        grant = ("--grant-ref", "real-owner-approval-example")
        job = self.cli("step", *grant, script="deliver.py")["assignment"]
        project = self.memory / "project.md"
        original = project.read_text(encoding="utf-8")
        old = self.feature.name
        new = "2026-12-13-another"
        project.write_text(original.replace("Feature Auto-Loop", "Strict"), encoding="utf-8")
        (self.root / "AGENTS.override.md").write_text("Local instructions", encoding="utf-8")
        for command in ("start", "check", "tidy", "board"):
            view = self.cli(command)
            self.assertIn("未回报", view["next"])
            if command != "board":
                self.assertEqual(view["guidance"]["status"], "shadowed")
            self.assertNotIn(job["ticket"], json.dumps(view))
        self.feature.rename(self.feature.parent / new)
        project.write_text(original.replace(old, new), encoding="utf-8")
        self.cli("board")
        data = self.model()
        self.assertIn(old, data["warnings"][0])
        self.assertIn("未回报", data["warnings"][0])
        self.assertNotIn(job["ticket"], self.page.read_text(encoding="utf-8"))
        self.assertFalse(data["delivery"].get("budget"))
        self.assertFalse(data["delivery"]["task"])
        self.assertFalse(data["events"])
        status = self.cli("status", script="deliver.py")
        self.assertEqual(status["pending"]["ticket"], job["ticket"])

    def test_check_includes_the_single_action_and_its_target(self):
        self.cli("step", "--grant-ref", "AC2 approved", script="deliver.py")
        self.assertEqual(self.cli("check")["focus"]["outcome"], "AC2")
        self.cli("board")
        self.assertIn("AC2", self.model()["delivery"]["next"])

    def test_remote_entry_and_changes_only_root_do_not_suggest_writing_project_memory(self):
        from tests.lightweight_change_test_support import ChangeWorkspace
        self.memory.rename(self.root / "unrelated")
        self.memory.mkdir()
        project = self.memory / "project.md"
        project.write_text("# Example\nStatus: remote-entry\n", encoding="utf-8")
        (self.memory / "remote.md").write_text("PRIVATE_REMOTE", encoding="utf-8")
        self.assertIn("远程", self.cli("start")["next"])
        self.cli("board")
        self.assertNotIn("PRIVATE_REMOTE", self.page.read_text(encoding="utf-8"))
        project.write_bytes(b"Status: active\r\n  ## Remote Entry\r\nMode: local-shadow\r\n")
        self.assertIn("远程", self.cli("start")["next"])
        project.write_bytes(b"Status: active\n## Current Work\nCurrent Memory Merge Blocker: unresolved\n")
        self.assertIn("归并", self.cli("check")["next"])
        project.unlink()
        (self.memory / "remote.md").unlink()
        changes = ChangeWorkspace(self.root)
        changes.change("2026-01-01", "old-item")
        changes.change("2026-01-03", "bad-item").write_text("# Broken", encoding="utf-8")
        before = self.contents()
        view = self.cli("tidy")
        self.assertEqual(view["changeScan"]["validation_result"], "CHANGED")
        self.assertEqual(view["changeScan"]["result"], "triggered")
        self.assertFalse(any(row["title"] == "project.md" for row in view["changes"]))
        self.assertIn("轻量变更", view["next"])
        self.assertEqual(before, self.contents())

    def test_no_duplicate_dispatch_when_dashboard_cannot_refresh(self):
        self.private.mkdir()
        self.page.mkdir()
        job = self.cli("step", "--grant-ref", "approved", script="deliver.py")
        self.assertEqual(job["status"], "dispatched")
        self.assertTrue(job["board_warning"])
        self.assertTrue(self.page.is_dir())
        state = self.cli("status", script="deliver.py")
        self.assertEqual(job["assignment"]["ticket"], state["pending"]["ticket"])

    @unittest.skipIf(os.name == "nt", "symlink creation needs Windows privileges")
    def test_refuse_output_link_and_avoid_linked_input(self):
        secret = self.root.parent / "outside.md"
        secret.write_text("# ADR-0002: OUTSIDE_SECRET\nStatus: accepted\n", encoding="utf-8")
        (self.memory / "decisions/0002-secret.md").symlink_to(secret)
        self.cli("board")
        self.assertNotIn("OUTSIDE_SECRET", self.page.read_text(encoding="utf-8"))
        self.assertTrue(self.model()["warnings"])
        self.page.unlink()
        self.page.symlink_to(secret)
        self.assertEqual(self.cli("board", expected=1)["status"], "error")
        self.assertIn("OUTSIDE_SECRET", secret.read_text(encoding="utf-8"))

    def test_legacy_project_reports_its_barrier_and_real_memory_root(self):
        self.memory.rename(self.root / "unused")
        source = SCRIPTS.parent / "examples/complex-saas-project"
        shutil.copytree(source, self.root / "agent-loop")
        check = self.cli("check")
        gate = next(t for t in check["attention"] if t["ref"] == "T003")
        self.assertEqual(gate["state"], "受阻")
        self.assertEqual(gate["recordedState"], "in-progress")
        self.assertIn("required before API work", gate["next"])
        self.assertTrue(any(".agent-loop/features" in w and "实际目录" in w for w in check["warnings"]))
        tidy = self.cli("tidy")
        self.assertTrue(any(x["path"] == "project.md" for x in tidy["changes"]))
        status = next(x for x in tidy["changes"] if x["kind"] == "需求状态")
        self.assertIn("active", status["issue"])
        self.assertTrue(status["path"].endswith("/README.md"))
        self.assertFalse(self.private.exists())
        self.cli("board")
        row = next(t for t in self.model()["tasks"] if t["ref"] == "T002")
        self.assertEqual(row["acceptance"], ["pending invite stores project, email, role, inviter"])
        self.assertEqual(self.model()["delivery"]["status"], "needs-human")

    def test_stale_evidence_after_a_code_change_is_not_a_current_pass(self):
        tasks = self.feature / "tasks.md"
        text = tasks.read_text(encoding="utf-8").replace("[ ]", "[x]").replace("Status: todo", "Status: done")
        text = text.replace("Evidence: none", "Evidence: notes.md#proof").replace("Review: pending", "Review: notes.md#proof")
        tasks.write_text(text.replace("Currentness: stale", "Currentness: current"), encoding="utf-8")
        with (self.feature / "notes.md").open("a", encoding="utf-8") as notes:
            notes.write("\n### proof\nT001 · 旧证据与评审通过。\n")
        (self.root / "app.py").write_text("changed = True\n", encoding="utf-8")
        self.cli("board")
        model = self.model()
        self.assertEqual(model["tasks"][0]["state"], "待核对")
        self.assertEqual(model["delivery"]["outcomes"][0]["state"], "stale")

    def test_live_verified_task_with_a_red_baseline_does_not_need_another_review(self):
        from tests.test_delivery_loop import Controller, GRANT, replace, result

        tasks = self.feature / "tasks.md"
        notes = self.feature / "notes.md"
        replace(tasks, "Acceptance: AC1", "Acceptance: AC1, AC2")
        controller = Controller(self.root)
        controller.start(GRANT)
        controller.finish(result(controller.claim(GRANT)))  # prepare
        implementation = controller.claim(GRANT)
        app = self.root / "app.py"
        app.write_text("credits = 2\n", encoding="utf-8")
        replace(tasks, "Status: todo", "Status: in-progress")
        controller.finish(result(implementation, evidence="RED unittest exit 1"))
        failed = controller.claim(GRANT)
        controller.finish(result(failed, result="fail", evidence="unittest exit 1, duplicate credit"))
        check = self.cli("check", "--task", "T001")
        self.assertEqual(check["outcomes"][0]["state"], "failed")
        self.assertNotEqual(check["matches"][0]["state"], "已完成")
        self.assertTrue(check["attention"])

        repair = controller.claim(GRANT)
        app.write_text("credits = 1\n", encoding="utf-8")
        controller.finish(result(repair, evidence="deduplicate callback"))
        controller.finish(result(controller.claim(GRANT), evidence="GREEN unittest exit 0", recheck=failed["step"]))
        review = controller.claim(GRANT)
        replace(tasks, "[ ] T001", "[x] T001")
        replace(tasks, "Status: in-progress", "Status: done")
        replace(tasks, "Evidence: none", "Evidence: notes.md#proof")
        replace(tasks, "Review: pending", "Review: notes.md#proof")
        replace(tasks, "Currentness: stale", "Currentness: current")
        with notes.open("a", encoding="utf-8") as stream:
            stream.write("\n### proof\nT001 · RED unittest exit 1 before fix\nGREEN unittest exit 0 · reviewed\n")
        live = controller.finish(result(review, evidence="notes.md#proof"))
        self.assertEqual(live["tasks"][0]["proof_state"], "verified")

        # The same task ID and pointer in another Feature still have only a failed run.
        old = self.memory / "features/2026-06-23-older"
        old.mkdir()
        (old / "spec.md").write_text("# History\nStatus: closed\n", encoding="utf-8")
        shutil.copyfile(tasks, old / "tasks.md")
        (old / "notes.md").write_text("### proof\nT001 unittest exit 1\n", encoding="utf-8")
        check = self.cli("check", "--task", "T001")
        self.assertEqual(check["outcomes"][0]["state"], "verified")
        self.cli("board")
        model = self.model()
        for rows in (check["matches"], model["tasks"]):
            current = next(t for t in rows if t["feature"] == self.feature.name)
            history = next(t for t in rows if t["feature"] == old.name)
            self.assertEqual((current["proofState"], current["state"], current["next"]), ("verified", "已完成", ""))
            self.assertEqual(history["state"], "待复核")
        self.assertFalse(check["attention"])
        for changes in (self.cli("tidy")["changes"], model["changes"]):
            self.assertEqual([c["path"] for c in changes if c["kind"] == "任务记录"], [f"features/{old.name}/tasks.md"])

        with notes.open("a", encoding="utf-8") as stream:
            stream.write("\n### proof\nT001 duplicate heading\n")
        stale = self.cli("check", "--task", "T001", "--feature", self.feature.name)
        self.assertEqual(stale["matches"][0]["proofState"], "stale")
        self.assertEqual(stale["matches"][0]["state"], "待核对")
        self.assertTrue(stale["attention"])

    def test_check_can_explain_one_task_without_guessing_its_owner(self):
        old = self.memory / "features/2026-06-23-older"
        old.mkdir()
        (old / "spec.md").write_text("# History\nStatus: closed\n", encoding="utf-8")
        (old / "tasks.md").write_text("- [ ] T001 古早任务\n  - Status: todo\n", encoding="utf-8")
        check = self.cli("check", "--task", "T001")
        self.assertEqual({item["feature"] for item in check["matches"]}, {old.name, self.feature.name})
        self.assertTrue(check["ambiguous"])
        focused = self.cli("check", "--task", "T001", "--feature", self.feature.name)
        self.assertEqual([item["ref"] for item in focused["matches"]], ["T001"])
        self.assertEqual(focused["matches"][0]["acceptance"], ["AC1"])
        self.assertFalse(focused["ambiguous"])
        self.assertEqual(self.cli("check", "--task", "T404")["matches"], [])
        self.assertFalse(self.private.exists())
