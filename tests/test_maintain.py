"""Black-box checks of the project receipt. No scheduler, account or live project."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "skills/agent-loop/scripts"
HOST_ID = "test-native-783"
KEY = "apps/星 空"
INDEX = "# 工作室\n## 管理子项目\n- 管理子项目 [产品](../../apps/星%20空/AGENTS.md)\n"


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data.encode())
    return path


def snapshot(folder):
    return {p.relative_to(folder): (p.read_bytes(), p.stat().st_mtime_ns)
            for p in folder.rglob("*") if p.is_file() and not p.is_symlink()}


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "工作室"
        self.notes = self.root / ".agent-loop"
        self.index = put(self.notes / "memory/projects.md", INDEX)
        self.child = self.root / KEY
        put(self.child / "AGENTS.md", "# 产品\n")
        self.goal = put(self.child / "agent-loop/goals/order.md", "# 订单\n## 清除筛选\n待核对\n")
        self.note = put(self.notes / "memory/layout.md", "# 排版\n间距 8px\n")
        self.goal_rel = self.goal.relative_to(self.root).as_posix()
        self.folder = self.notes / ".local/maintain"

    def invoke(self, *args, host="codex", root=None, data="", ok=True, tool="maintain"):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / (tool + ".py")), *args,
             "--root", str(root or self.root), "--host", host],
            cwd=self.root, env=dict(os.environ, PYTHONIOENCODING="cp1252"),
            input=data.encode(), capture_output=True, timeout=15)
        self.assertEqual(result.returncode == 0, ok, (args, result.stdout, result.stderr))
        obj = json.loads((result.stdout if ok else result.stderr).decode())
        if not ok:
            self.assertTrue(obj["error"])
        return obj

    def confirm(self, claim, state="active", task_id=HOST_ID, **opts):
        return self.invoke("confirm", "--ticket", claim["ticket"], "--id", task_id, "--state", state,
                           "--time", claim["time"], **opts)

    def enable(self, *opts, **kwargs):
        claim = self.invoke("prepare", "on", *opts, **kwargs)
        self.assertEqual(claim["action"], "create")
        self.confirm(claim, **kwargs)
        return claim["key"]

    def test_status_and_off_without_a_schedule_create_nothing(self):
        before = snapshot(self.root)
        for host in ["dsh", "codex"]:
            self.assertEqual(self.invoke("status", host=host)["state"], "unconfigured")
            self.assertEqual(self.invoke("prepare", "off", host=host)["action"], "none")
            self.invoke("prepare", "on", "--time", "24:60", host=host, ok=False)
        self.assertFalse(self.folder.parent.exists())
        self.assertEqual(before, snapshot(self.root))
        self.folder.mkdir(parents=True)
        self.assertEqual(self.invoke("prepare", "off")["action"], "none")
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_reuse_pause_resume_reschedule_and_uncertain_host_result(self):
        claim = self.invoke("prepare", "on")
        self.assertEqual(claim["time"], "6h")
        pending = snapshot(self.root)
        self.assertEqual(self.invoke("status")["state"], "pending")
        for host in ("codex", "dsh"):
            self.assertNotEqual(self.invoke("prepare", "on", host=host)["action"], "create")
            self.invoke("begin", "--key", claim["key"], host=host, ok=False)
        self.confirm(claim, host="dsh", ok=False)
        self.confirm(claim, state="paused", ok=False)
        self.confirm(dict(claim, ticket="stale"), ok=False)
        self.confirm(dict(claim, time="05:00"), ok=False)
        self.assertEqual(snapshot(self.root), pending)
        self.confirm(claim)
        self.confirm(claim, ok=False)
        before = snapshot(self.root)
        self.assertEqual(self.invoke("prepare", "on")["action"], "reuse")
        for action in ("on", "off"):
            self.assertEqual(self.invoke("prepare", action, host="dsh")["action"], "other-host")
        self.assertEqual(before, snapshot(self.root))
        adjust = self.invoke("prepare", "on", "--time", "08:10")
        self.assertEqual(adjust["action"], "update")
        self.confirm(adjust, task_id="another-schedule", ok=False)
        self.confirm(adjust)
        pause = self.invoke("prepare", "off")
        self.assertEqual(pause["action"], "pause")
        self.confirm(pause, "paused")
        self.assertEqual(self.invoke("prepare", "off")["action"], "reuse")
        resume = self.invoke("prepare", "on")
        self.assertEqual((resume["action"], resume["id"], resume["time"]), ("resume", HOST_ID, "08:10"))
        self.confirm(resume)
        self.assertEqual(self.invoke("status")["state"], "active")

    def test_only_a_verified_activation_or_resume_offers_one_immediate_tidy(self):
        claim = self.invoke("prepare", "on", "--include", KEY)
        self.assertNotIn("initial", claim)
        self.invoke("begin", "--initial", claim["ticket"], ok=False)
        self.confirm(dict(claim, time="06:00"), ok=False)
        self.assertEqual(self.invoke("status")["state"], "pending")
        confirmed = self.confirm(claim)
        initial = confirmed["initial"]
        self.assertNotIn("lastRun", confirmed)
        self.assertNotIn(initial, json.dumps(self.invoke("status")))
        self.assertNotIn(initial, Path(self.invoke("board", tool="loop")["board"]).read_text(encoding="utf-8"))
        self.assertNotIn("initial", self.invoke("prepare", "on"))
        self.invoke("begin", "--initial", initial, host="dsh", ok=False)
        self.invoke("begin", "--initial", initial, "--key", claim["key"], ok=False)
        self.invoke("begin", "--initial", claim["ticket"], ok=False)
        result = self.invoke("begin", "--initial", initial)
        self.assertEqual(set(result["projects"]), {".", KEY})
        self.assertTrue(result["initial"])
        self.assertEqual(self.invoke("begin", "--key", claim["key"])["action"], "busy")
        opts = ("--run", result["run"], "--file", self.goal_rel)
        digest = self.invoke("snapshot", *opts)["digest"]
        self.invoke("replace", *opts, "--expected", digest, data="# 订单\n样张已签收\n")
        done = self.invoke("finish", "--run", result["run"], "--checked", ".", "--checked", KEY)
        self.assertTrue(done["lastRun"]["initial"])
        self.assertEqual(done["lastRun"]["updated"], 1)
        self.invoke("begin", "--initial", initial, ok=False)
        self.assertNotIn("initial", self.invoke("prepare", "on", "--time", "6h"))
        self.assertNotIn("initial", self.confirm(self.invoke("prepare", "on", "--time", "4h")))
        self.assertNotIn("initial", self.confirm(self.invoke("prepare", "off"), "paused"))
        resumed = self.confirm(self.invoke("prepare", "on"))
        self.assertEqual(resumed["time"], "4h")
        self.assertNotEqual(resumed["initial"], initial)
        self.invoke("begin", "--initial", initial, ok=False)
        first = self.invoke("begin", "--initial", resumed["initial"])
        self.assertTrue(first["initial"])
        pause = self.invoke("prepare", "off")
        self.assertEqual(self.confirm(pause, "paused")["lastRun"]["interrupted"], True)
        self.invoke("finish", "--run", first["run"], ok=False)

    def test_first_scheduled_pass_or_a_new_choice_invalidates_an_unused_initial(self):
        claim = self.invoke("prepare", "on")
        initial = self.confirm(claim)["initial"]
        scheduled = self.invoke("begin", "--key", claim["key"])
        done = self.invoke("finish", "--run", scheduled["run"], "--checked", ".")
        self.assertNotIn("initial", done["lastRun"])
        self.invoke("begin", "--initial", initial, ok=False)
        self.confirm(self.invoke("prepare", "off"), "paused")
        initial = self.confirm(self.invoke("prepare", "on"))["initial"]
        self.confirm(self.invoke("prepare", "on", "--time", "12h"))
        self.invoke("begin", "--initial", initial, ok=False)
        self.invoke("status", "--initial", initial, ok=False)

    def test_overlapping_activation_claims_have_a_single_winner(self):
        confirmed = self.confirm(self.invoke("prepare", "on"))
        initial = confirmed["initial"]
        self.assertNotIn("initialDigest", self.invoke("status"))
        def attempt(_):
            result = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / "maintain.py"), "begin", "--initial", initial,
                 "--root", str(self.root), "--host", "codex"], capture_output=True, timeout=15)
            if result.returncode:
                self.assertIn("No unused activation pass", json.loads(result.stderr)["error"])
                return "used"
            return json.loads(result.stdout)["action"]
        with ThreadPoolExecutor(max_workers=8) as pool:
            outcomes = list(pool.map(attempt, range(8)))
        self.assertEqual(outcomes.count("inspect"), 1)
        self.assertEqual(outcomes.count("used") + outcomes.count("busy"), 7)
        run = self.invoke("status")["run"]
        self.assertTrue(run["initial"])
        self.invoke("finish", "--run", run["run"], "--checked", ".")
        self.invoke("begin", "--initial", initial, ok=False)

    def test_intervals_and_existing_daily_jobs_are_distinct_and_reuse_one_id(self):
        for item in ("06h", "0h", "5h", "24h", "1.5h", "6H", "6h ", "6:00", "６h", "6h\n"):
            self.invoke("prepare", "on", "--time", item, ok=False)
        self.assertFalse(self.folder.exists())
        call = lambda *a: self.invoke(*a, host="dsh")
        original = call("prepare", "on", "--time", "09:00")
        self.confirm(original, host="dsh")
        self.assertEqual(call("prepare", "on")["time"], "09:00")
        for when in ("4h", "6h", "12h", "06:00", "08:30"):
            change = call("prepare", "on", "--time", when)
            self.assertEqual((change["action"], change["id"]), ("update", HOST_ID))
            self.assertNotIn("initial", self.confirm(change, host="dsh"))
            self.assertEqual(call("status")["time"], when)
            self.assertEqual(call("prepare", "on")["action"], "reuse")
            self.assertEqual(call("prepare", "on")["time"], when)

    def test_cross_host_races_allow_one_creator_and_one_runner(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            hosts = ["codex", "dsh"] * 4
            answers = list(pool.map(lambda host: self.invoke("prepare", "on", host=host), hosts))
            winner, = (a for a in answers if a["action"] == "create")
            host = winner["host"]
            self.confirm(winner, host=host)
            runs = list(pool.map(lambda n: self.invoke("begin", "--key", winner["key"], host=host), range(8)))
            active, = (a for a in runs if a["action"] == "inspect")
            self.assertTrue(active["run"])
            self.assertEqual(sum(a["action"] == "busy" for a in runs), 7)

    def test_real_snapshot_filters_receipt_and_never_advertises_a_tentative_success(self):
        def board():
            path = Path(self.invoke("board", tool="loop")["board"])
            html = path.read_text(encoding="utf-8")
            model = json.loads(re.search(r'id="board-data" type="application/json">(.*?)</script>', html)[1])
            for value in (HOST_ID, claim["key"], claim["ticket"], KEY, "星%20空"):
                self.assertNotIn(value, html)
            return model["maintenance"]
        claim = self.invoke("prepare", "on", "--include", KEY, host="dsh")
        self.assertEqual(board()["state"], "pending")
        self.confirm(claim, host="dsh")
        model = board()
        self.assertEqual((model["host"], model["state"], model["managedCount"]), ("dsh", "active", 1))
        before = snapshot(self.root)
        self.assertFalse(self.invoke("board", tool="loop")["refreshed"])
        self.assertEqual(before, snapshot(self.root))

    def test_protected_update_and_no_duplicate_history_or_overwrite(self):
        key = self.enable("--include", KEY)
        run = self.invoke("begin", "--key", key)["run"]
        opts = ("--run", run, "--file", self.goal_rel)
        digest = self.invoke("snapshot", *opts)["digest"]
        self.assertEqual(digest, self.invoke("snapshot", *opts)["digest"])
        body = self.goal.read_text(encoding="utf-8")
        put(self.goal, body + "人工追加\n")
        self.invoke("replace", *opts, "--expected", digest, data="过期提议", ok=False)
        current = self.invoke("snapshot", *opts)["digest"]
        edited = self.goal.read_text(encoding="utf-8") + "补充证据\n"
        answer = self.invoke("replace", *opts, "--expected", current, data=edited)
        self.assertTrue(answer["written"])
        self.assertEqual(self.goal.read_bytes(), edited.encode())
        again = snapshot(self.root)
        self.assertFalse(self.invoke("replace", *opts, "--expected", answer["digest"],
                                     data=edited)["written"])
        self.assertEqual(again, snapshot(self.root))
        self.invoke("finish", "--run", run, "--checked", ".", "--checked", KEY)
        self.invoke("replace", *opts, "--expected", current, data="旧会话", ok=False)
        stats = self.invoke("status")["lastRun"]
        self.assertEqual([stats[k] for k in ("inspected", "updated", "skipped")], [2, 1, 0])
        self.assertEqual(self.index.read_bytes(), INDEX.encode())

    def test_one_way_scope_is_fixed_and_revocation_takes_effect_between_read_and_write(self):
        key = self.enable("--include", KEY)
        put(self.index, INDEX + "- 管理子项目 [新产品](../../new/AGENTS.md)\n")
        put(self.root / "new/AGENTS.md", "新人")
        put(self.root / "new/.agent-loop/memory/test.md", "# 新人")
        self.invoke("begin", "--key", "not-the-schedule", ok=False)
        self.invoke("begin", "--key", key, host="dsh", ok=False)
        start = self.invoke("begin", "--key", key)
        self.assertEqual(set(start["projects"]), {".", KEY})
        run = start["run"]
        for name in ("new/.agent-loop/memory/test.md", "AGENTS.md", "../escape.md",
                     self.goal.as_posix(), ".agent-loop/memory/projects.md", ".agent-loop/.local/maintain/receipt.json"):
            self.invoke("snapshot", "--run", run, "--file", name, ok=False)
        digest = self.invoke("snapshot", "--run", run, "--file", self.goal_rel)["digest"]
        put(self.index, "# 工作室\n")
        before = snapshot(self.child)
        self.invoke("replace", "--run", run, "--file", self.goal_rel, "--expected", digest, data="wrong", ok=False)
        self.assertEqual(before, snapshot(self.child))
        self.invoke("finish", "--run", run, "--checked", ".")
        self.assertEqual(self.invoke("status")["lastRun"]["skipped"], 1)

    def test_pause_fences_running_writes_and_preserves_originals(self):
        key = self.enable()
        run = self.invoke("begin", "--key", key)["run"]
        expected = self.invoke("snapshot", "--run", run, "--file", ".agent-loop/memory/layout.md")["digest"]
        pause = self.invoke("prepare", "off")
        self.confirm(pause, state="paused")
        before = snapshot(self.root)
        self.invoke("replace", "--run", run, "--file", ".agent-loop/memory/layout.md",
                    "--expected", expected, data="wrong", ok=False)
        self.invoke("begin", "--key", key, ok=False)
        self.assertEqual(before, snapshot(self.root))

    def test_pause_keeps_interrupted_writes_out_of_completed_coverage(self):
        key = self.enable("--include", KEY)
        run = self.invoke("begin", "--key", key)["run"]
        self.invoke("finish", "--run", run, "--checked", ".")
        run = self.invoke("begin", "--key", key)["run"]
        opts = ("--run", run, "--file", self.goal_rel)
        digest = self.invoke("snapshot", *opts)["digest"]
        self.invoke("replace", *opts, "--expected", digest, data="# 已改\n")
        pause = self.invoke("prepare", "off")
        for result in (self.invoke("status"), self.confirm(pause, "paused"), self.invoke("status")):
            self.assertTrue(result["lastRun"]["interrupted"])
            self.assertEqual(result["lastRun"]["updated"], 1)
            self.assertNotIn("inspected", result["lastRun"])
        self.invoke("snapshot", *opts, ok=False)
        self.assertEqual(self.goal.read_bytes(), "# 已改\n".encode())

    def test_restrict_never_resumes_or_regrants_a_paused_job(self):
        self.enable("--include", KEY)
        self.confirm(self.invoke("prepare", "off"), "paused")
        self.invoke("prepare", "restrict", ok=False)
        reduced = self.invoke("prepare", "restrict", "--project-only")
        self.assertEqual((reduced["action"], reduced["state"], reduced["managedCount"]), ("restricted", "paused", 0))
        self.assertNotIn("ticket", reduced)
        self.invoke("prepare", "restrict", "--include", KEY)
        self.assertEqual(self.invoke("status")["managedCount"], 0)
        self.assertEqual(self.invoke("status")["state"], "paused")
        resume = self.invoke("prepare", "on")
        self.confirm(resume)
        self.assertEqual(self.invoke("begin", "--key", resume["key"])["projects"], ["."])

    def test_restrict_while_pending_only_revokes_the_specified_grant(self):
        request = self.invoke("prepare", "on", "--include", KEY)
        before = snapshot(self.root)
        self.invoke("prepare", "restrict", "--include", "unknown", ok=False)
        self.invoke("prepare", "restrict", "--project-only", "--time", "08:00", ok=False)
        foreign = self.invoke("prepare", "restrict", "--project-only", host="dsh")
        self.assertEqual(foreign["action"], "other-host")
        self.assertEqual(snapshot(self.root), before)
        result = self.invoke("prepare", "restrict", "--project-only")
        self.assertEqual((result["state"], result["managedCount"]), ("pending", 0))
        self.assertEqual(self.confirm(request)["managedCount"], 0)
        self.assertEqual(self.invoke("begin", "--key", request["key"])["projects"], ["."])

    def test_missing_retained_project_cannot_delay_withdrawal(self):
        keep = self.root / "other"
        put(keep / "AGENTS.md", "# 乙")
        put(keep / ".agent-loop/goals/one.md", "# 乙")
        put(self.index, INDEX + "- 管理子项目 [乙](../../other/AGENTS.md)\n")
        key = self.enable("--include", KEY, "--include", "other")
        run = self.invoke("begin", "--key", key)["run"]
        opts = ("--run", run, "--file", self.goal_rel)
        digest = self.invoke("snapshot", *opts)["digest"]
        keep.rename(self.root / "offline")
        self.invoke("prepare", "on", "--include", "other", ok=False)
        self.invoke("replace", *opts, "--expected", digest, data="withdrawn", ok=False)
        self.assertIn(KEY, self.invoke("status")["suspended"])
        self.assertEqual(self.invoke("prepare", "restrict", "--include", "other")["action"], "restricted")
        self.assertEqual(self.goal.read_bytes(), "# 订单\n## 清除筛选\n待核对\n".encode())

    def test_off_during_earlier_activation_stays_blocked_until_reconciled(self):
        old = self.invoke("prepare", "on")
        self.assertEqual(self.invoke("prepare", "off")["action"], "pending")
        late = self.confirm(old)
        self.assertNotIn("initial", late)
        self.assertEqual(late["state"], "pending")
        self.invoke("begin", "--key", old["key"], ok=False)
        pause = self.invoke("prepare", "off")
        self.assertEqual((pause["action"], pause["id"]), ("pause", HOST_ID))
        self.invoke("cancel", "--ticket", pause["ticket"])
        self.invoke("begin", "--key", old["key"], ok=False)
        final = self.invoke("prepare", "off")
        self.assertEqual(self.confirm(final, "paused")["state"], "paused")
        resume = self.invoke("prepare", "on")
        self.assertNotEqual(resume["key"], old["key"])
        self.confirm(resume)
        self.invoke("begin", "--key", old["key"], ok=False)
        self.assertEqual(self.invoke("begin", "--key", resume["key"])["action"], "inspect")

    def test_review_order_uses_actual_instants_across_local_time_changes(self):
        key = self.enable("--include", KEY)
        receipt = self.folder / "receipt.json"
        row = json.loads(receipt.read_text(encoding="utf-8"))
        row["reviewed"] = {".": "2026-12-30T14:00:00+14:00", KEY: "2026-12-29T15:00:00-10:00"}
        put(receipt, json.dumps(row))
        self.assertEqual(self.invoke("begin", "--key", key)["projects"], [".", KEY])

    def test_invalid_records_copies_and_replaced_owners_are_not_reused(self):
        key = self.enable("--include", KEY)
        self.child.rename(self.root / "retired")
        put(self.child / "AGENTS.md", "# 另一项目")
        put(self.child / "agent-loop/goals/order.md", "新内容")
        claim = self.invoke("begin", "--key", key)
        self.assertEqual(claim["projects"], ["."])
        copy = self.root.parent / "copy"
        file = self.folder / "receipt.json"
        copy_file = copy / ".agent-loop/.local/maintain/receipt.json"
        put(copy_file, file.read_text(encoding="utf-8"))
        self.invoke("begin", "--key", key, root=copy, ok=False)
        put(file, '{"state":"active","id":"pretend"}')
        before = snapshot(self.root)
        self.invoke("prepare", "on", ok=False)
        self.assertEqual(before, snapshot(self.root))
        board = self.invoke("board", tool="loop")
        self.assertIn('"maintenance":{"state":"unknown"}', Path(board["board"]).read_text(encoding="utf-8"))

    def test_invalid_approval_and_linked_notes_are_not_followed(self):
        before = snapshot(self.root)
        self.invoke("prepare", "on", "--include", "apps", ok=False)
        self.invoke("prepare", "on", "--include", "../other", ok=False)
        self.assertEqual(snapshot(self.root), before)
        victim = put(self.root / "private.md", "原件")
        os.link(victim, self.notes / "memory/linked.md")
        run = self.invoke("begin", "--key", self.enable())["run"]
        self.invoke("snapshot", "--run", run, "--file", ".agent-loop/memory/linked.md", ok=False)
        self.assertEqual(victim.read_bytes(), "原件".encode())

    def test_no_setup_and_no_new_grant_from_a_restored_link(self):
        bare = self.root.parent / "bare"
        bare.mkdir()
        self.invoke("prepare", "on", root=bare, ok=False)
        self.assertEqual(list(bare.iterdir()), [])
        key = self.enable("--include", KEY)
        put(self.index, "# 临时解除\n")
        first = self.invoke("begin", "--key", key)
        self.assertEqual(first["projects"], ["."])
        self.invoke("finish", "--run", first["run"], "--checked", ".")
        put(self.index, INDEX)
        later = self.invoke("begin", "--key", key)
        self.assertEqual(later["projects"], ["."])
        self.invoke("finish", "--run", later["run"], "--checked", ".")
        renewed = self.invoke("prepare", "on", "--include", KEY)
        self.assertEqual(renewed["action"], "update")
        self.confirm(renewed)
        fresh = self.invoke("begin", "--key", renewed["key"])
        self.assertIn(KEY, fresh["projects"])
        (self.child / "AGENTS.md").unlink()
        self.invoke("snapshot", "--run", fresh["run"], "--file", self.goal_rel, ok=False)
        put(self.child / "AGENTS.md", "# 新团队\n")
        self.invoke("snapshot", "--run", fresh["run"], "--file", self.goal_rel, ok=False)

    def test_private_receipts_and_invalid_inputs(self):
        for args in [("prepare", "off", "--include", KEY), ("prepare", "on", "--time", ""),
                     ("prepare", "on", "--time", "29:00", "--time", "10:30"),
                     ("prepare", "on", "--state", "paused"), ("begin",), ("status", "--id", "test")]:
            self.invoke(*args, ok=False)
        self.assertFalse(self.folder.exists())
        ignore = put(self.folder / ".gitignore", "!receipt.json\n")
        self.invoke("prepare", "on", ok=False)
        self.assertFalse((self.folder / "receipt.json").exists())
        put(ignore, " *\n")
        self.invoke("prepare", "on", ok=False)
        self.assertEqual(ignore.read_bytes(), b" *\n")
        ignore.unlink()
        claim = self.invoke("prepare", "on")
        self.invoke("cancel", "--ticket", claim["ticket"])
        self.assertEqual(self.invoke("status")["state"], "unconfigured")
        self.confirm(claim, ok=False)
        key = self.enable()
        ignore.unlink()
        self.invoke("begin", "--key", key)
        self.assertEqual(ignore.read_bytes().rstrip(b"\r\n"), b"*")

    @unittest.skipUnless(sys.platform == "darwin", "macOS metadata")
    def test_preserve_extended_note_metadata_by_declining_replacement(self):
        opts = ("--run", self.invoke("begin", "--key", self.enable())["run"],
                "--file", ".agent-loop/memory/layout.md")
        digest = self.invoke("snapshot", *opts)["digest"]
        before = self.note.read_bytes()
        subprocess.run(["/usr/bin/xattr", "-w", "org.example.loop", "preserve", self.note], check=True)
        self.invoke("replace", *opts, "--expected", digest, data="wrong", ok=False)
        self.assertEqual(self.note.read_bytes(), before)
        self.assertEqual(subprocess.check_output(["/usr/bin/xattr", "-p", "org.example.loop", self.note]).strip(),
                         b"preserve")

    def test_paused_child_keeps_independent_ownership_and_cold_project_rotates(self):
        key = self.enable("--include", KEY)
        run = self.invoke("begin", "--key", key)["run"]
        self.invoke("finish", "--run", run, "--checked", ".", "--checked", KEY, "--reviewed", ".")
        second = self.invoke("begin", "--key", key)
        self.assertEqual(second["projects"], [KEY, "."])
        self.enable(root=self.child, host="dsh")
        args = ("snapshot", "--run", second["run"], "--file", self.goal_rel)
        self.invoke(*args, ok=False)
        request = self.invoke("prepare", "off", root=self.child, host="dsh")
        self.confirm(request, state="paused", root=self.child, host="dsh")
        self.invoke(*args, ok=False)
        self.invoke("finish", "--run", second["run"], "--checked", ".")
        self.assertEqual(self.invoke("begin", "--key", key)["projects"], ["."])

    def test_scope_can_be_reauthorized_without_a_second_schedule(self):
        old = self.enable()
        request = self.invoke("prepare", "on", "--include", KEY)
        self.assertEqual((request["action"], request["id"]), ("update", HOST_ID))
        self.assertNotEqual(old, request["key"])
        self.invoke("begin", "--key", old, ok=False)
        self.invoke("cancel", "--ticket", request["ticket"])
        self.assertEqual(self.invoke("status")["key"], old)
        updated = self.invoke("prepare", "on", "--include", KEY)
        self.confirm(updated)
        self.invoke("begin", "--key", old, ok=False)
        self.assertEqual(self.invoke("prepare", "on")["action"], "reuse")
        self.assertEqual(self.invoke("status")["managedCount"], 1)
        revoke = self.invoke("prepare", "on", "--project-only")
        self.confirm(revoke)
        self.assertEqual(self.invoke("status")["managedCount"], 0)
        self.assertEqual(self.invoke("status")["id"], HOST_ID)

    def test_narrowing_a_live_scope_stops_the_child_without_interrupting_the_parent(self):
        key = self.enable("--include", KEY)
        run = self.invoke("begin", "--key", key)["run"]
        opts = ("--run", run, "--file", self.goal_rel)
        expected = self.invoke("snapshot", *opts)["digest"]
        result = self.invoke("prepare", "on", "--project-only")
        before = snapshot(self.child)
        self.invoke("replace", *opts, "--expected", expected, data="stale grant", ok=False)
        self.assertEqual(before, snapshot(self.child))
        self.assertEqual((result["action"], result["suspendedCount"]), ("busy", 1))
        self.assertEqual(self.invoke("status")["managedCount"], 0)
        self.invoke("snapshot", "--run", run, "--file", ".agent-loop/memory/layout.md")
        self.invoke("finish", "--run", run, "--checked", ".")
        self.assertEqual(self.invoke("prepare", "on")["action"], "reuse")
        self.assertEqual(self.invoke("begin", "--key", key)["projects"], ["."])

    def test_old_confirmation_or_cancellation_cannot_reverse_a_newer_withdrawal(self):
        create = self.invoke("prepare", "on", "--include", KEY)
        self.assertEqual(self.invoke("prepare", "on", "--project-only")["action"], "pending")
        self.confirm(create)
        self.assertEqual(self.invoke("status")["managedCount"], 0)
        for action in ("cancel", "confirm"):
            restore = self.invoke("prepare", "on", "--include", KEY)
            self.assertEqual(restore["action"], "update")
            self.invoke("prepare", "on", "--project-only")
            if action == "cancel":
                self.invoke("cancel", "--ticket", restore["ticket"])
            else:
                self.confirm(restore)
            self.assertEqual(self.invoke("status")["managedCount"], 0)
        approved = self.invoke("prepare", "on", "--include", KEY)
        self.confirm(approved)
        self.assertEqual(self.invoke("status")["managedCount"], 1)
        retime = self.invoke("prepare", "on", "--time", "10:10")
        self.invoke("prepare", "on", "--project-only")
        self.invoke("cancel", "--ticket", retime["ticket"])
        self.assertEqual(self.invoke("status")["managedCount"], 0)
        self.invoke("begin", "--key", create["key"], ok=False)
        self.assertEqual(self.invoke("begin", "--key", approved["key"])["projects"], ["."])

    def test_removing_a_child_cannot_erase_actual_writes_or_force_new_access(self):
        key = self.enable("--include", KEY)
        run = self.invoke("begin", "--key", key)["run"]
        opts = ("--run", run, "--file", self.goal_rel)
        digest = self.invoke("snapshot", *opts)["digest"]
        self.invoke("replace", *opts, "--expected", digest, data="# 订单\n已补充记录\n")
        self.invoke("prepare", "on", "--project-only")
        self.child.rename(self.root / "unavailable")
        summary = self.invoke("finish", "--run", run, "--checked", ".", "--checked", KEY, "--reviewed", ".")
        self.assertEqual((summary["managedCount"], summary["lastRun"]["updated"]), (0, 1))
        self.assertNotIn(KEY, self.invoke("status")["reviewed"])

    def test_corrupt_scope_and_coverage_never_authorize_new_projects(self):
        key = self.enable()
        receipt = self.folder / "receipt.json"
        original = json.loads(receipt.read_text(encoding="utf-8"))
        for change in ({"children": {KEY: "bogus"}}, {"children": []}, {"run": {"run": "bad"}},
                       {"pending": {"ticket": "0" * 32, "time": "06:00"}},
                       {"lastRun": {"at": "bogus", "updated": -1}}):
            put(receipt, json.dumps({**original, **change}))
            self.invoke("begin", "--key", key, ok=False)
            self.invoke("status", ok=False)

    def test_writes_preserve_permissions_and_require_valid_source(self):
        run = self.invoke("begin", "--key", self.enable())["run"]
        opts = ("--run", run, "--file", ".agent-loop/memory/layout.md")
        self.note.write_bytes(b"\xff\xfe")
        self.invoke("snapshot", *opts, ok=False)
        self.note.write_bytes(b"# Layout\r\n")
        expected = self.invoke("snapshot", *opts)["digest"]
        if os.name != "nt":
            self.note.chmod(0o444)
            self.invoke("replace", *opts, "--expected", expected, data="changed", ok=False)
            self.note.chmod(0o640)
        self.invoke("replace", *opts, "--expected", expected, data="# Layout\n8px\n")
        self.assertEqual(self.note.read_bytes(), b"# Layout\r\n8px\r\n")
        if os.name != "nt":
            self.assertEqual(self.note.stat().st_mode & 0o777, 0o640)
        self.invoke("finish", "--run", run, ok=False)
        self.invoke("finish", "--run", run, "--checked", ".")

    def test_identical_content_cannot_transfer_a_snapshot_between_projects_or_passes(self):
        key = self.enable("--include", KEY)
        self.goal.write_bytes(self.note.read_bytes())
        run = self.invoke("begin", "--key", key)["run"]
        note = ".agent-loop/memory/layout.md"
        approval = self.invoke("snapshot", "--run", run, "--file", note)["digest"]
        before = snapshot(self.root)
        self.invoke("replace", "--run", run, "--file", self.goal_rel, "--expected", approval,
                    data="wrong owner", ok=False)
        self.assertEqual(snapshot(self.root), before)
        self.assertEqual(self.invoke("prepare", "on", "--time", "09:15")["action"], "busy")
        self.invoke("finish", "--run", run)
        later = self.invoke("begin", "--key", key)["run"]
        self.invoke("replace", "--run", later, "--file", note, "--expected", approval, data="old pass", ok=False)
        for filename in ("AGENTS.override.md", "agents.MD", "CLAUDE.md", "SKILL.md", "index.md"):
            rel = ".agent-loop/memory/" + filename
            put(self.root / rel, "# Guide\n")
            self.invoke("snapshot", "--run", later, "--file", rel, ok=False)

    def test_only_nearest_owner_can_review_a_shared_leaf(self):
        key = self.enable("--include", KEY)
        middle = self.root / "apps"
        put(middle / ".agent-loop/memory/projects.md", INDEX.replace("../../apps/", "../../"))
        inner = self.enable("--include", "星 空", root=middle, host="dsh")
        self.assertEqual(self.invoke("begin", "--key", key)["projects"], ["."])
        self.assertIn("星 空", self.invoke("begin", "--key", inner, root=middle, host="dsh")["projects"])

    def test_root_alias_cannot_redirect_schedule(self):
        alias = self.root.parent / "redirect"
        try:
            alias.symlink_to(self.root, target_is_directory=True)
        except OSError:
            self.skipTest("Symlinks unavailable")
        self.invoke("prepare", "on", root=alias, ok=False)
        self.assertFalse(self.folder.exists())

    def test_linked_state_directory_does_not_break_ordinary_commands(self):
        outside = self.root.parent / "outside"
        outside.mkdir()
        try:
            self.folder.parent.symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest("Symlinks unavailable")
        self.invoke("prepare", "on", ok=False)
        for command in ("start", "check", "tidy"):
            self.invoke(command, tool="loop")
        self.assertEqual(list(outside.iterdir()), [])
