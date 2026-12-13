"""A goal, a directory and an owning Codex session. No fabricated Product or Feature approvals."""
from __future__ import annotations

import json
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LOOP = ROOT / "scripts/loop.py"


class WorkTests(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.root = Path(home.name).resolve() / "素材 workspace"
        self.root.mkdir()
        self.memory = self.root / ".agent-loop"
        self.app = self.root / "source.py"
        self.current = {}

    def cli(self, *args, payload=None, error=False):
        proc = subprocess.run([sys.executable, "-B", str(LOOP), *map(str, args), "--root", str(self.root)],
                              input=json.dumps(payload, ensure_ascii=False) if payload is not None else "",
                              capture_output=True, cwd=self.root.parent, timeout=20, encoding="utf-8")
        self.assertEqual(proc.returncode != 0, error, (proc.stderr + proc.stdout)[:800])
        result = json.loads(proc.stdout)
        if error:
            self.assertEqual(result["status"], "error")
        elif "work" in result and result["work"]:
            self.current = result["work"]
        return result

    def report(self, *, error=False, revision=None, **data):
        rev = self.current["revision"] if revision is None else revision
        return self.cli("report", "--work", self.current["id"], "--revision", rev,
                        payload=data, error=error)

    def proof(self, task="T001", **extra):
        return dict(task=task, result="pass", files=["source.py"], before="test_filter failed on empty query",
                    verification="python -m unittest test_filter · 2 passed",
                    review="checked empty and non-ASCII results", drift="none", **extra)

    def final(self):
        return dict(result="deliver", summary="筛选功能和用例已就绪", verification="2 tests passed on current files",
                    review="复核筛选与初始值，无其他改动", drift="none", artifacts=["source.py"],
                    memory=[dict(key="empty-query", kind="fact", text="空查询保留原顺序",
                                 evidence="test_filter 在空查询下通过")])

    def test_human_revision_rechecks_only_the_changed_outcome_and_dependents(self):
        self.cli("start", "--plan", "-", payload=dict(goal="交付两版预览", tasks=[
            dict(check="横版正片"), dict(title="第二版", check="竖版预告", after=["T001"]),
            dict(check="两版时长一致", after=["T002"]), dict(check="独立字幕")]))
        self.app.write_bytes(b"preview")
        for task in self.current["tasks"]:
            self.report(**self.proof(task["id"]))
        change = dict(result="revise", task="T002", check="方形预告", title="方形版本",
                      authority="human", evidence="用户明确将同一目标的竖版替换为方形")
        self.report(**change)
        work = self.cli("check")["work"]
        self.assertEqual(work["next"]["action"], "reverify")
        self.assertEqual([t["status"] for t in work["tasks"]], ["passed", "stale", "stale", "passed"])
        task = work["tasks"][1]
        self.assertEqual((task["id"], task["title"], task["check"], task["after"]),
                         ("T002", "方形版本", "方形预告", ["T001"]))
        path = self.memory / "work" / (work["id"] + ".json")
        event = json.loads(path.read_text(encoding="utf-8"))["data"]["events"][-1]
        self.assertEqual((event["previous_check"], event["previous_title"]), ("竖版预告", "第二版"))
        self.assertEqual({k: event[k] for k in change}, change)
        self.report(**self.final(), error=True)
        self.report(**self.proof("T003"), error=True)
        self.report(**self.proof("T002"))
        self.assertEqual(self.current["next"]["task"], "T003")
        self.report(**self.proof("T003"))
        self.report(**self.final())
        saved = path.read_bytes()
        self.report(**dict(change, check="改为小样"), error=True)
        self.assertEqual(path.read_bytes(), saved)

    def test_revision_keeps_original_repair_proof_and_the_new_recheck(self):
        work = self.cli("start", "--goal", "导出", "--accept", "按日期顺序")["work"]
        path = self.memory / "work" / (work["id"] + ".json")
        self.app.write_bytes(b"sorted by date")
        self.report(result="fail", task="T001", evidence="原始清单少一行")
        self.report(**dict(self.proof(recheck="原日期清单两行均已导出"), review="检查过日期排序"))
        original = json.loads(path.read_text(encoding="utf-8"))["data"]["tasks"][0]["proof"]
        self.report(result="revise", task="T001", check="按名称顺序", authority="human",
                    evidence="用户改为按名称排序")
        self.app.write_bytes(b"sorted by name")
        self.report(**dict(self.proof(recheck="新清单按名称排序且未丢行"), review="检查过名称排序"))
        saved = json.loads(path.read_text(encoding="utf-8"))["data"]
        current = self.cli("check")["work"]["tasks"][0]
        with self.subTest(proof="current"):
            self.assertEqual(current["recheck"], "新清单按名称排序且未丢行")
            self.assertEqual(current["review"], "检查过名称排序")
        with self.subTest(proof="history"):
            self.assertEqual(saved["events"][-1].get("previous_proof"), original)
            self.assertNotEqual(saved["tasks"][0]["proof"]["files"], original["files"])
            self.assertNotIn("previous_proof", current)

    def test_revision_requires_a_specific_decision_and_keeps_failures_and_blocks(self):
        self.cli("start", "--goal", "导出", "--accept", "按日期顺序", "--accept", "带表头")
        change = dict(result="revise", task="T001", check="按名称顺序", authority="human",
                      evidence="用户明确改用名称排序")
        for extra in (dict(authority="agent"), dict(evidence="ok"), dict(check="按日期顺序"),
                      dict(check="带表头"), dict(task="T003"), dict(after=["T002"]), dict(uses=[])):
            self.report(**{**change, **extra}, error=True)
        for key in ("authority", "evidence", "task", "check"):
            self.report(**{k: v for k, v in change.items() if k != key}, error=True)
        self.assertEqual(self.cli("start")["work"]["revision"], 1)
        self.app.write_bytes(b"content")
        self.report(result="fail", task="T001", evidence="导出丢失第二行")
        self.report(**change)
        self.assertEqual(self.current["tasks"][0]["title"], "按名称顺序")
        self.assertEqual(self.current["tasks"][0]["attempts"], 1)
        self.assertEqual(self.current["next"]["action"], "repair")
        self.report(**change, error=True)
        self.report(result="blocked", task="T001", evidence="缺少来源文件")
        self.report(**dict(change, check="按名称倒序", evidence="用户确认降序"))
        self.assertEqual(self.current["tasks"][0]["status"], "blocked")
        self.report(**self.proof(), error=True)
        self.report(result="resolve", task="T001", evidence="来源已恢复")
        self.report(**self.proof(), error=True)
        self.report(**self.proof(recheck="两行均导出且按名称降序"))
        self.report(result="cancel", authority="human", evidence="用户明确撤销本次导出")
        self.report(**change, error=True)

    def test_colliding_local_goals_can_only_be_withdrawn_individually(self):
        first = self.cli("start", "--goal", "保留原目标")["work"]
        original = self.memory / "work" / (first["id"] + ".json")
        other = self.root.parent / "other-branch"
        self.memory.rename(other)
        second = self.cli("start", "--goal", "撤销重复目标")["work"]
        shutil.copyfile(other / "work" / original.name, original)
        expected = [{k: w[k] for k in ("id", "revision", "goal")} for w in (first, second)]
        saved = {p: p.read_bytes() for p in (self.memory / "work").glob("*.json")}
        for action in ("start", "check", "tidy"):
            conflict = self.cli(action)
            self.assertEqual(conflict["status"], "blocked")
            self.assertEqual(conflict["focus"]["action"], "recover")
            self.assertCountEqual(conflict["conflictingWork"], expected)
            self.assertNotIn("work", conflict)
        self.cli("start", "--goal", "不能另开", error=True)
        self.report(result="blocked", task="T001", evidence="不能推进", error=True)
        self.report(result="revise", task="T001", check="另一版", authority="human",
                    evidence="用户调整验收", error=True)
        cancel = dict(result="cancel", authority="human", evidence="用户明确撤销第二个目标")
        self.report(**dict(cancel, authority="agent"), error=True)
        self.report(**dict(cancel, evidence="ok"), error=True)
        self.report(**cancel, revision=99, error=True)
        self.cli("report", "--work", "W0000000000000000", "--revision", 1, payload=cancel, error=True)
        self.assertEqual(saved, {p: p.read_bytes() for p in saved})
        self.report(**cancel)
        self.assertEqual((self.current["id"], self.current["status"]), (second["id"], "cancelled"))
        self.assertEqual(original.read_bytes(), saved[original])
        self.report(**cancel, error=True)
        self.cli("start", "--goal", "仍不能另开", error=True)
        self.assertEqual(self.cli("start")["work"], first)

    def test_managed_owner_permits_only_explicit_local_withdrawal_after_global_stops_clear(self):
        work = self.cli("start", "--goal", "撤销旧导出")["work"]
        project = self.memory / "project.md"
        active = "## Current Work\nActive Feature: features/2026-12-12-filter\n"
        notes = self.memory / "features/2026-12-12-filter/notes.md"
        notes.parent.mkdir(parents=True)
        notes.write_text("# Feature\nStatus: active\n", encoding="utf-8")
        cancel = dict(result="cancel", authority="human", evidence="用户保留功能，明确撤销旧导出")
        for state in ("Status: remote-entry\n" + active, active + "Current Memory Merge Status: 待人类决定\n"):
            project.write_text(state, encoding="utf-8")
            self.report(**cancel, error=True)
        project.write_text(active, encoding="utf-8")
        conflict = self.cli("check")
        self.assertEqual(conflict["status"], "blocked")
        self.assertEqual(conflict["conflictingWork"], [{k: work[k] for k in ("id", "revision", "goal")}])
        saved = (notes.read_bytes(), project.read_bytes())
        self.report(result="fail", task="T001", evidence="不能推进", error=True)
        self.report(**cancel)
        self.assertEqual(self.current["status"], "cancelled")
        self.cli("start", "--goal", "不能新增", error=True)
        self.assertEqual((notes.read_bytes(), project.read_bytes()), saved)

    def test_withdrawal_cannot_discard_a_pending_managed_ticket(self):
        from unittest.mock import Mock
        sys.path.insert(0, str(ROOT / "scripts"))
        self.addCleanup(sys.path.remove, str(ROOT / "scripts"))
        from work_store import Workspace
        from work import update
        work = self.cli("start", "--goal", "暂存工作")["work"]
        ws = Workspace(self.root)
        ws.git = Mock()
        ws.git.read.return_value = {"pending": {"ticket": "unresolved"}}
        with self.assertRaisesRegex(ValueError, "待回报"):
            update(ws, dict(result="cancel", authority="human", evidence="用户明确撤销暂存工作"),
                   work_id=work["id"], revision=work["revision"])
        self.assertEqual(self.cli("check")["work"], work)

    def test_fresh_directory_to_verified_handoff_without_a_feature(self):
        self.assertEqual(self.cli("start")["status"], "new")
        self.assertFalse(self.memory.exists())
        self.cli("start", "--goal", "筛选订单", "--accept", "空查询保留原顺序", "--kind", "code")
        self.assertEqual(self.current["next"]["action"], "implement")
        self.assertFalse((self.memory / "project.md").exists())
        self.assertFalse((self.memory / "features").exists())
        self.assertFalse((self.root / ".git").exists())
        self.assertFalse((self.root / "AGENTS.md").exists())
        self.report(error=True, **self.final())
        self.report(error=True, **self.proof())  # no implementation
        self.app.write_text("def rows(xs): return xs\n", encoding="utf-8")
        for field in ("verification", "review", "drift", "before", "files"):
            data = self.proof()
            del data[field]
            self.report(error=True, **data)
        self.report(error=True, **{**self.proof(), "drift": "unresolved"})
        self.report(**self.proof())
        self.assertEqual(self.current["next"]["action"], "deliver")
        self.report(error=True, **{**self.final(), "artifacts": ["absent.txt"]})
        self.report(**self.final())
        self.assertEqual(self.current["status"], "delivered")
        self.assertEqual(self.current["next"]["action"], "done")
        self.report(error=True, **self.final())
        self.assertEqual(len(list((self.memory / "work").glob("*.json"))), 1)
        check = self.cli("check")
        self.assertEqual(check["status"], "delivered")
        self.assertEqual(check["counts"]["tasks"], 1)
        self.assertEqual(check["counts"]["memory"], 1)
        self.assertIn("空查询保留原顺序", json.dumps(check, ensure_ascii=False))

    def test_dependencies_repair_and_recovery_after_a_restart(self):
        plan = dict(goal="构建索引并筛选", kind="code", tasks=[
            dict(title="构建索引", check="重复索引不重复入库"),
            dict(title="按名称筛选", check="筛选结果稳定", after=["T001"])])
        self.cli("start", "--plan", "-", payload=plan)
        self.assertEqual(self.current["next"]["task"], "T001")
        self.app.write_text("before", encoding="utf-8")
        self.report(error=True, **self.proof("T002"))
        self.report(result="fail", task="T001", evidence="python -m unittest test_filter: 2 != 1")
        self.assertEqual(self.current["next"]["action"], "repair")
        active = self.current.copy()
        self.cli("start", "--goal", "a conflicting goal", error=True)
        for cmd in ("start", "check", "tidy"):
            self.assertEqual(self.cli(cmd)["work"], active)
        self.report(error=True, revision=1, **self.proof())
        self.app.write_text("fixed", encoding="utf-8")
        self.report(error=True, **self.proof())
        self.report(**self.proof(recheck="test_filter now yields 1"))
        self.assertEqual(self.current["next"]["task"], "T002")
        self.report(**self.proof("T002"))
        self.app.write_text("outside edit", encoding="utf-8")
        self.report(error=True, **self.final())
        self.cli("check")
        self.assertEqual(self.current["next"]["action"], "reverify")
        self.report(**self.proof())
        self.assertNotEqual(self.current["next"]["action"], "deliver")
        self.report(**self.proof("T002"))
        self.report(**self.final())
        self.assertEqual(self.current["status"], "delivered")

    def test_independent_work_continues_while_a_decision_is_missing(self):
        self.cli("start", "--goal", "剪两段视频", "--kind", "media", "--accept", "横版正片", "--accept", "竖版预告")
        self.report(result="blocked", task="T001", evidence="两套片尾文案互相冲突")
        self.assertEqual(self.current["next"]["task"], "T002")
        self.app.write_bytes(b"test-stand-in")
        self.report(**self.proof("T002"))
        self.assertEqual(self.current["next"]["action"], "resolve")
        self.report(error=True, **self.proof())
        self.report(result="resolve", task="T001", evidence="用户选定第一版文案")
        self.assertEqual(self.current["next"]["task"], "T001")

    def test_malformed_plans_create_nothing(self):
        for plan in [None, {}, dict(goal="  "), dict(goal="test", tasks=[]),
                     dict(goal="test", tasks=[dict(title="cyclic", check="check", after=["T001"])]),
                     dict(goal="test", tasks=[dict(title="missing", check="check", after=["T009"])]),
                     dict(goal="task", approve=True)]:
            self.cli("start", "--plan", "-", payload=plan, error=True)
            self.assertFalse(self.memory.exists())

    def test_existing_feature_and_remote_entry_keep_their_authority(self):
        self.memory.mkdir()
        for body in ("Status: remote-entry\n", "## Current Work\n\nActive Feature: .agent-loop/features/current/\n"):
            (self.memory / "project.md").write_text(body, encoding="utf-8")
            self.cli("start", "--goal", "must not replace it", error=True)
            self.assertFalse((self.memory / "work").exists())
        (self.root / "agent-loop").mkdir()
        self.cli("start", "--goal", "no duplicate memory", error=True)

    def test_links_unsafe_paths_and_corrupted_history_cannot_be_evidence(self):
        self.cli("start", "--goal", "new output file")
        self.app.write_text("real", encoding="utf-8")
        secret = self.root.parent / "secret"
        secret.write_text("private details", encoding="utf-8")
        paths = ["../secret", str(secret), ".agent-loop/project.md", ".git/config", "source.py/../source.py"]
        try:
            (self.root / "shortcut").symlink_to(secret)
            paths.append("shortcut")
        except OSError:
            pass
        for name in paths:
            self.report(error=True, **{**self.proof(), "files":[name]})
        record = next((self.memory / "work").glob("*.json"))
        original = record.read_bytes()
        record.write_bytes(original.replace(b"new output file", b"new unsafe goal"))
        self.report(error=True, **self.proof())
        self.cli("start", "--goal", "do not override", error=True)
        self.assertEqual(secret.read_text(encoding="utf-8"), "private details")

    def test_failures_stop_until_diagnosed_and_can_be_safely_resumed(self):
        self.cli("start", "--goal", "创建报表")
        self.app.write_bytes(b"initial")
        self.report(result="add", item={"check": "对照核算结果", "after": ["T001"]}, evidence="用户还要求检查合计")
        for num in range(3):
            self.report(result="fail", task="T001", evidence=f"第 {num + 1} 次报表合计不匹配")
        self.assertEqual(self.current["next"]["action"], "resolve")
        self.report(**self.proof(), error=True)
        self.report(result="resolve", task="T001", evidence="发现重复累加并去掉重复项")
        self.report(**self.proof(), error=True)
        self.report(**self.proof(recheck="独立重算合计一致"))
        self.assertEqual(self.current["next"]["task"], "T002")
        self.report(**self.proof("T002"))
        self.report(**self.final())

    def test_placeholders_and_ambiguous_json_never_pass(self):
        raw = b'{"goal":"A","goal":"B"}'
        result = subprocess.run([sys.executable, "-B", str(LOOP), "start", "--plan", "-", "--root", str(self.root)],
                                input=raw, capture_output=True, timeout=20)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.memory.exists())
        self.cli("start", "--goal", "导出数据")
        self.app.write_bytes(b"data")
        for field, value in (("verification", "PASS"), ("review", "ok"), ("review", "已检查")):
            self.report(**{**self.proof(), field: value}, error=True)
        self.report(**self.proof())
        self.report(**{**self.final(), "verification": "通过"}, error=True)

    def test_a_downstream_failure_can_be_logged_while_its_shared_test_file_is_stale(self):
        self.cli("start", "--plan", "-", payload=dict(goal="清单", tasks=[
            dict(check="去重"), dict(check="中文导出", after=["T001"])]))
        self.app.write_bytes(b"initial")
        issue = dict(result="fail", task="T002", evidence="导出接口尚未实现")
        self.report(**issue, error=True)
        self.report(**self.proof())
        self.app.write_bytes(b"more tests")
        self.report(**issue)
        self.assertEqual(self.current["next"]["action"], "reverify")
        self.report(**self.proof("T002"), error=True)
        self.report(**self.proof())
        self.assertEqual(self.current["next"]["action"], "repair")
        self.report(**self.proof("T002", recheck="导出接口已可正常导入"))
        self.assertEqual(self.current["next"]["action"], "deliver")

    def test_malformed_record_with_matching_checksum_is_not_a_valid_handoff(self):
        self.cli("start", "--goal", "导出")
        record = next((self.memory / "work").glob("*.json"))
        envelope = json.loads(record.read_text(encoding="utf-8"))
        envelope["data"]["handoff"] = {"summary": "unverified manual edit"}
        raw = json.dumps(envelope["data"], sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        envelope["sha256"] = hashlib.sha256(raw.encode()).hexdigest()
        record.write_text(json.dumps(envelope), encoding="utf-8")
        for action in ("start", "check", "tidy", "board"):
            self.cli(action, error=True)
        self.cli("start", "--goal", "不能绕过", error=True)

    def test_only_current_pointers_own_work_and_unresolved_memory_conflicts_block_writes(self):
        self.memory.mkdir()
        project = self.memory / "project.md"
        for body in ("Status: paused\n", "## Current Work\nCurrent Memory Merge Status: 待人类决定\n",
                     "## Remote Entry\nMode: remote-entry\n", "Status: archived\n"):
            project.write_text(body, encoding="utf-8")
            self.cli("start", "--goal", "先核对归属", error=True)
        project.write_text("Status: active\n## Current Work\nActive Feature: none\n"
                           "## Old status\nActive Feature: features/2019-old\n", encoding="utf-8")
        self.cli("start", "--goal", "新目标")
        self.assertEqual(self.current["next"]["action"], "implement")

    def test_a_restored_audit_blocks_local_goals_until_the_conflict_is_resolved(self):
        self.memory.mkdir()
        project = self.memory / "project.md"
        for status, blocker in (("待确认", "none"), ("已解决", "待核实上游"), ("已恢复", "none")):
            with self.subTest(status=status, blocker=blocker):
                project.write_text("Status: active\n## Current Work\nActive Feature: none\n"
                                   f"Current Memory Merge Status: {status}\n"
                                   f"Current Memory Merge Blocker: {blocker}\n", encoding="utf-8")
                self.cli("start", "--goal", "等待记忆核对", error=True)
                self.assertIn("未完成的项目记忆归并", self.cli("check")["next"])
                self.assertFalse((self.memory / "work").exists())
        project.write_text("Status: active\n## Current Work\nActive Feature: none\n"
                           "Current Memory Merge Status: 已解决\nCurrent Memory Merge Blocker: none\n",
                           encoding="utf-8")
        self.cli("start", "--goal", "目标已完成冲突核对")
        self.assertEqual(self.current["next"]["action"], "implement")
        project.write_text(project.read_text(encoding="utf-8").replace("已解决", "已恢复"), encoding="utf-8")
        self.assertEqual(self.cli("check")["focus"]["action"], "recover")
        self.report(result="blocked", task="T001", evidence="不可在恢复中修改任务", error=True)

    def test_incomplete_legacy_project_cannot_hide_an_active_feature(self):
        folder = self.memory / "features" / "active"
        folder.mkdir(parents=True)
        (folder / "notes.md").write_text("# Feature\nStatus: active\n", encoding="utf-8")
        self.cli("start", "--goal", "先核对旧记录", error=True)
        self.assertFalse((self.memory / "work").exists())

    def test_crlf_and_bom_never_hide_project_ownership(self):
        self.memory.mkdir()
        project = self.memory / "project.md"
        for body in ("## Current Work\nCurrent Memory Merge Status: 待人类决定\n",
                     "## Current Work\nActive Feature: features/active\n",
                     "## Remote Entry\nMode: local-shadow\n",
                     "  ## Remote Entry\nMode: remote-entry\n"):
            raw = ("Status: active\n" + body).replace("\n", "\r\n").encode("utf-8-sig")
            project.write_bytes(raw)
            self.cli("start", "--goal", "不应写入", error=True)
            self.assertFalse((self.memory / "work").exists())
            self.assertEqual(project.read_bytes(), raw)

    def test_recheck_after_rename_tracks_absence_and_never_drops_existing_proof(self):
        self.cli("start", "--goal", "更新模块名", "--kind", "code")
        self.app.write_bytes(b"old")
        self.report(**self.proof())
        moved = self.root / "new.py"
        moved.write_bytes(b"new")
        change = {"source.py": "模块已改名为 new.py，核对所有引用并重跑导入用例"}
        proof = {**self.proof(), "files": ["new.py"], "removed": change}
        self.app.write_bytes(b"modified")
        self.report(**proof, error=True)
        self.app.unlink()
        self.report(**{**proof, "removed": {}}, error=True)
        self.report(**{**proof, "removed": {"source.py": "ok"}}, error=True)
        self.report(**{**proof, "removed": {"another.py": "never tracked"}}, error=True)
        self.report(**proof)
        self.assertEqual(self.cli("start")["work"]["next"]["action"], "deliver")
        self.app.write_bytes(b"old")
        finish = {**self.final(), "artifacts": ["new.py"]}
        self.report(**finish, error=True)
        self.assertEqual(self.cli("check")["work"]["next"]["action"], "reverify")
        self.report(**proof, error=True)
        self.report(**{**self.proof(), "files": ["new.py", "source.py"]})
        self.report(**finish)
        self.assertIn(hashlib.sha256(b"old").hexdigest(),
                      next((self.memory / "work").glob("*.json")).read_text(encoding="utf-8"))

    @unittest.skipIf(os.name == "nt", "POSIX executable bits")
    def test_loss_of_execute_permission_invalidates_the_proof(self):
        self.cli("start", "--goal", "安装本地启动脚本")
        self.app.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        self.app.chmod(0o755)
        self.report(**self.proof())
        self.assertEqual(self.cli("check")["work"]["next"]["action"], "deliver")
        self.app.chmod(0o644)
        self.assertEqual(self.cli("check")["work"]["next"]["action"], "reverify")
        self.report(**self.final(), error=True)

    def test_ownership_change_blocks_current_advice_and_all_writes(self):
        self.cli("start", "--goal", "先核对项目")
        project = self.memory / "project.md"
        for blocker in ("## Current Work\nCurrent Memory Merge Status: 待人类决定\n",
                        "## Remote Entry\nMode: remote-entry\n"):
            project.write_text("Status: active\n" + blocker, encoding="utf-8")
            for action in ("start", "check"):
                view = self.cli(action)
                self.assertEqual(view["status"], "blocked")
                self.assertEqual(view["work"]["next"]["action"], "recover")
            self.report(result="blocked", task="T001", evidence="核对项目", error=True)
        project.unlink()
        self.assertEqual(self.cli("start")["work"]["next"]["action"], "implement")

    def test_withdrawal_after_revision_never_relabels_the_old_proof_as_a_pass(self):
        self.cli("start", "--goal", "交付预告", "--accept", "竖版成片")
        self.app.write_bytes(b"vertical")
        self.report(**self.proof())
        self.report(result="revise", task="T001", check="方形成片",
                    authority="human", evidence="用户明确要求改为方形")
        self.assertEqual(self.current["tasks"][0]["status"], "stale")
        stop = self.report(result="cancel", authority="human", evidence="用户决定撤销这次预告")
        check = self.cli("check", "--work", self.current["id"])
        for data in (stop, self.cli("start"), check):
            task = data["work"]["tasks"][0]
            self.assertEqual(task["status"], "cancelled")
            self.assertEqual(task["verification"], self.proof()["verification"])
        self.assertEqual(check["matches"][0]["state"], "已撤销")
        self.assertEqual(check["matches"][0]["proofState"], "historical")
        self.assertEqual(check["outcomes"][0]["state"], "cancelled")

    def test_cancelled_proof_is_history_even_after_a_new_goal_starts(self):
        self.cli("start", "--plan", "-", payload=dict(goal="交付预告", tasks=[
            dict(check="清单可用"), dict(check="核对配音")]))
        self.app.write_bytes(b"preview")
        self.report(**self.proof())
        self.report(result="blocked", task="T002", evidence="还需确认配音")
        first = self.current["id"]
        self.report(result="cancel", authority="human", evidence="用户决定撤销整个目标")
        for other in (False, True):
            with self.subTest(new_goal=other):
                if other:
                    self.cli("start", "--goal", "交付新样片")
                checked = self.cli("check", "--work", first)
                self.assertEqual(checked["risks"], [])
                tasks = {t["ref"]: t for t in checked["matches"]}
                self.assertEqual(tasks["T001"]["proofState"], "historical")
                self.assertEqual(tasks["T001"]["proof"], self.proof()["verification"])
                self.assertEqual(tasks["T002"]["proofState"], "cancelled")
                self.assertEqual(tasks["T002"]["proof"], "")
                for task in tasks.values():
                    self.assertEqual((task["state"], task["archived"], task["next"]), ("已撤销", True, ""))
                self.assertFalse(any(row["state"] == "verified" for row in checked["outcomes"]))

    def test_withdrawal_is_explicit_keeps_history_and_does_not_count_as_delivery(self):
        self.cli("start", "--goal", "废弃方案")
        first = self.current["id"]
        self.report(result="blocked", task="T001", evidence="已暂停，等恢复")
        self.cli("start", "--goal", "新交付", error=True)
        self.report(result="cancel", evidence="用户要求停止旧方案", error=True)
        self.report(result="cancel", authority="human", evidence="用户在本次对话中明确撤销旧方案")
        self.assertEqual(self.current["status"], "cancelled")
        self.assertNotIn("handoff", self.current)
        check = self.cli("check", "--work", first)
        self.assertEqual(check["risks"], [])
        self.assertEqual(check["matches"][0]["next"], "")
        self.assertNotIn("reason", check["work"]["tasks"][0])
        saved = json.loads((self.memory / "work" / f"{first}.json").read_text(encoding="utf-8"))["data"]
        self.assertEqual(saved["tasks"][0]["reason"], "已暂停，等恢复")
        self.assertEqual(saved["events"][-2]["evidence"], "已暂停，等恢复")
        self.report(**self.final(), error=True)
        self.cli("start", "--goal", "新的独立交付")
        self.assertNotEqual(first, self.current["id"])
        old = self.cli("check", "--work", first)["matches"][0]
        self.assertTrue(old["archived"])
        self.assertEqual(old["next"], "")
        self.assertEqual(old["state"], "已撤销")
        self.assertEqual(self.cli("check")["work"]["status"], "running")

    def test_flat_spec_without_notes_keeps_ownership_until_reconciled(self):
        folder = self.memory / "features/2026-07-25-pay"
        folder.mkdir(parents=True)
        spec = folder / "spec.md"
        for status in ("active", "blocked", "in-progress"):
            spec.write_text(f"# Feature Spec: Pay\nStatus: {status}\n", encoding="utf-8-sig")
            self.cli("start", "--goal", "核对订单", error=True)
            self.assertFalse((self.memory / "work").exists())
        (folder / "notes.md").write_text("Status: closed\n", encoding="utf-8")
        self.cli("migrate", error=True)
        spec.write_text("Status: closed\n## History\nStatus: active\n", encoding="utf-8")
        (folder / "tasks.md").write_text("Status: active\n", encoding="utf-8")
        self.cli("start", "--goal", "核对订单")
        self.assertEqual(self.current["next"]["action"], "implement")

    def test_pending_memory_transactions_protect_work_and_knowledge(self):
        self.cli("start", "--goal", "核对订单")
        memory = dict(key="format", kind="rule", authority="human", text="导出 CSV", evidence="用户确认 CSV 格式")
        for root in ("memory-merges/MM-0123456789ab/.memory-reconciliation-txn", "features/.archive-txn"):
            with self.subTest(root=root):
                pending = self.memory / root / "unfinished"
                pending.mkdir(parents=True)
                self.assertEqual(self.cli("check")["work"]["next"]["action"], "recover")
                self.cli("remember", payload=memory, error=True)
                self.assertFalse((self.memory / "knowledge").exists())
                self.report(result="cancel", authority="human", evidence="用户撤销核对订单", error=True)
                pending.rmdir()
                self.assertEqual(self.cli("start")["work"]["next"]["action"], "implement")
        self.assertEqual(self.cli("remember", payload=memory)["status"], "recorded")
