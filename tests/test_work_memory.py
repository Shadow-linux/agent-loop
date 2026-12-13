"""Trace decisions back to their source without rewriting past uses or implying authority."""
import json
from pathlib import Path
import re
import subprocess
import unittest

from tests import test_work


class KnowledgeTests(unittest.TestCase):
    setUp = test_work.WorkTests.setUp
    cli = test_work.WorkTests.cli
    proof = test_work.WorkTests.proof
    report = test_work.WorkTests.report
    final = test_work.WorkTests.final

    def remember(self, data):
        return self.cli("remember", payload=data)["entry"]["id"]

    def test_late_citation_forces_dependent_rechecks_and_never_changes_history(self):
        rule = dict(key="role", kind="rule", authority="human", text="默认只读", evidence="产品规范第 2 条")
        original = self.remember(rule)
        self.cli("start", "--plan", "-", payload=dict(goal="导出名单", tasks=[
            dict(check="保留角色", uses=[original]), dict(check="渲染角色", after=["T001"])]))
        self.app.write_bytes(b"result")
        self.report(**self.proof())
        self.report(**self.proof("T002"))
        source = self.root / "order.txt"
        source.write_bytes(b"stable")
        fact = dict(key="order", kind="fact", text="顺序稳定", evidence="核对排序测试", files=["order.txt"])
        added = self.remember(fact)
        citation = dict(result="reconcile", task="T001", add_uses=[added], evidence="渲染时发现需沿用名单顺序")
        self.report(**citation)
        work = self.cli("start")["work"]
        self.assertEqual(work["tasks"][0]["uses"], [original, added])
        self.assertEqual([t["status"] for t in work["tasks"]], ["stale", "stale"])
        self.assertEqual(work["next"]["action"], "reverify")
        self.report(**self.final(), error=True)
        self.report(**self.proof("T002"), error=True)
        self.report(**self.proof())
        self.assertEqual(self.current["next"]["task"], "T002")
        self.report(**self.proof("T002"))
        source.write_bytes(b"updated")
        self.assertEqual(self.cli("check")["work"]["next"]["action"], "reconcile")
        self.report(**self.final(), error=True)
        newer = self.remember(dict(fact, replaces=[added]))
        self.report(result="reconcile", task="T001", uses=[newer], evidence="未保留原规则", error=True)
        self.report(result="reconcile", task="T001", uses=[original, newer], evidence="核对新版本排序与角色")
        self.report(**self.proof())
        self.report(**self.proof("T002"))
        self.report(**self.final())
        record = next((self.memory / "work").glob("*.json"))
        frozen = record.read_bytes()
        last = self.remember(dict(rule, key="encoding", text="采用 UTF-8"))
        self.report(**dict(citation, add_uses=[last]), error=True)
        self.assertEqual(frozen, record.read_bytes())
        self.assertIn(added, frozen.decode())

    def test_late_citations_do_not_reset_failures_blocks_or_retirements(self):
        rule = dict(key="header", kind="rule", authority="human", text="保留表头", evidence="核对表头要求")
        old = self.remember(rule)
        self.cli("start", "--plan", "-", payload=dict(goal="导出", tasks=[dict(check="列顺序", uses=[old])]))
        retirement = self.remember(dict(rule, retire=True, replaces=[old], evidence="用户取消表头要求"))
        self.report(result="reconcile", task="T001", uses=[], retired=[retirement], evidence="核对表头已取消")
        self.app.write_bytes(b"content")
        self.report(result="fail", task="T001", evidence="列顺序与模板不同")
        cite = dict(result="reconcile", task="T001", evidence="核对模板约束")
        first = self.remember(dict(rule, key="column", text="保留首列"))
        self.report(**cite, add_uses=[first])
        self.assertEqual(self.current["next"]["action"], "repair")
        self.assertEqual(self.current["tasks"][0]["attempts"], 1)
        self.report(**self.proof(), error=True)
        self.report(result="blocked", task="T001", evidence="负责人正在核对列标题")
        second = self.remember(dict(rule, key="sort", text="按列名排序"))
        self.report(**cite, add_uses=[second])
        self.assertEqual(self.current["next"]["action"], "resolve")
        self.assertEqual(self.current["tasks"][0]["retired"], [retirement])
        self.assertEqual(self.current["tasks"][0]["uses"], [first, second])
        self.report(**self.proof(recheck="列顺序已恢复"), error=True)
        self.report(result="resolve", task="T001", evidence="负责人已确认列标题")
        self.assertEqual(self.current["next"]["action"], "repair")
        self.report(**self.proof(), error=True)
        self.report(**self.proof(recheck="列顺序已恢复"))
        self.remember(dict(rule, replaces=[retirement], evidence="用户恢复表头要求"))
        self.assertEqual(self.cli("check")["work"]["next"]["action"], "reconcile")

    def test_late_citation_is_an_atomic_active_only_delta(self):
        self.cli("start", "--goal", "导出")
        rule = dict(key="team", kind="rule", authority="human", text="默认只读", evidence="负责人明确邀请权限")
        first = self.remember(rule)
        second = self.remember(dict(rule, replaces=[first], text="允许编辑"))
        pending = self.remember(dict(rule, key="idea", kind="observation"))
        cite = dict(result="reconcile", task="T001", add_uses=[second], evidence="核对邀请记录")
        for extra in (dict(add_uses=[]), dict(add_uses=second), dict(add_uses=[second, second]),
                      dict(add_uses=[second, first]), dict(add_uses=[pending]), dict(add_uses=["unknown"]),
                      dict(uses=[]), dict(retired=[]), dict(evidence="ok")):
            self.report(**{**cite, **extra}, error=True)
        self.assertEqual(self.cli("check")["work"]["revision"], 1)
        self.report(**cite)
        self.assertEqual(self.current["next"]["action"], "implement")
        self.report(**cite, error=True)
        self.assertEqual(self.cli("check")["work"]["tasks"][0]["uses"], [second])
        self.remember(dict(rule, text="允许下载"))
        self.assertEqual(self.cli("check")["work"]["next"]["action"], "reconcile")
        self.report(**cite, error=True)
        self.report(result="cancel", authority="human", evidence="用户明确撤销本次导出")
        added = self.remember(dict(rule, key="encoding"))
        self.report(**dict(cite, add_uses=[added]), error=True)

    def graph(self):
        page = Path(self.cli("board", "--view", "memory")["board"])
        data = re.search(r'<script id="board-data" type="application/json">(.*?)</script>',
                         page.read_text(encoding="utf-8"), re.S)
        return page, json.loads(data[1])

    def test_changed_file_requires_recheck_and_explicit_replacement(self):
        source = self.root / "project.txt"
        source.write_text("UTF-8", encoding="utf-8")
        fact = dict(key="csv.charset", scope="orders", kind="fact", text="导出使用 UTF-8",
                    evidence="已对照 project.txt 的导出约定", files=["project.txt"])
        first = self.remember(fact)
        self.assertEqual(self.cli("remember", payload=fact)["status"], "unchanged")
        plan = dict(goal="CSV 导出", tasks=[dict(check="文件可以在工作表中正常打开", uses=[first])])
        self.cli("start", "--plan", "-", payload=plan)
        self.app.write_text("utf8", encoding="utf-8")
        self.report(**self.proof())
        source.write_text("GB18030", encoding="utf-8")
        self.assertEqual(self.cli("check")["knowledge"][0]["state"], "review")
        self.assertEqual(self.current["next"]["action"], "reconcile")
        self.report(**self.final(), error=True)
        second = self.remember({**fact, "text": "需要 GB18030", "replaces": [first]})
        self.assertEqual(self.cli("check")["work"]["next"]["action"], "reconcile")
        self.report(result="reconcile", task="T001", uses=[], evidence="skip source", error=True)
        self.report(result="reconcile", task="T001", uses=[second], evidence="重新核对用户指定的输出规范")
        self.assertEqual(self.current["next"]["action"], "implement")
        rows = self.cli("check", "--memory", "charset")["knowledge"]
        self.assertEqual([r["state"] for r in rows], ["active", "superseded"])
        self.assertEqual(rows[1]["successor"], second)
        self.assertEqual(self.cli("check", "--memory", "other unrelated topic")["knowledge"], [])

    def test_rules_need_human_evidence_conflicts_are_visible_and_retirement_is_traceable(self):
        rule = dict(key="invite.role", scope="team", kind="rule",
                    text="默认只读", evidence="产品负责人同意邀请规格第 4 条")
        self.cli("remember", payload=rule, error=True)
        rule.update(authority="human")
        first = self.remember(rule)
        other = self.remember({**rule, "text": "默认允许编辑", "evidence": "新版本邀请范围说明第 2 条"})
        preview = self.cli("tidy")
        self.assertEqual(preview["written"], 0)
        self.assertEqual({m["state"] for m in preview["knowledge"]}, {"review"})
        self.assertEqual(len([c for c in preview["changes"] if c["kind"] == "记忆核对"]), 2)
        self.cli("remember", payload={**rule, "replaces": [first]}, error=True)
        self.cli("remember", payload={**rule, "replaces": [first, other], "kind": "observation"}, error=True)
        final = self.remember({**rule, "replaces": [first, other], "evidence": "负责人明确新成员一律只读"})
        self.assertEqual(self.cli("check")["knowledge"][0]["state"], "active")
        self.cli("remember", payload={**rule, "authority": "observed", "retire": True,
                                      "replaces": [final]}, error=True)
        self.remember({**rule, "retire": True, "replaces": [final], "evidence": "负责人已取消邀请功能"})
        self.assertEqual(self.cli("check")["knowledge"][0]["state"], "retired")
        self.assertEqual(len(list((self.memory / "knowledge").glob("*.json"))), 4)

    def test_undecided_observation_and_raw_secrets_are_never_usable(self):
        info = dict(key="draft", text="可能要延长有效期", kind="observation", evidence="只有一次延迟")
        self.cli("remember", payload={**info, "text": "password=DO_NOT_SAVE"}, error=True)
        self.cli("remember", payload={**info, "kind": "lesson"}, error=True)
        mid = self.remember(info)
        self.cli("start", "--plan", "-", payload=dict(goal="更新邀请", tasks=[dict(check="修改", uses=[mid])]),
                 error=True)
        self.assertFalse((self.memory / "work").exists())
        self.assertEqual(self.cli("check")["knowledge"][0]["state"], "review")
        self.assertNotIn("DO_NOT_SAVE", self.graph()[0].read_text(encoding="utf-8"))

    def test_graph_keeps_historical_uses_and_fresh_handoff_after_rollover(self):
        subprocess.run(["git", "init", "-q", "--template="], cwd=self.root, check=True)
        rule = dict(key="filter.empty", scope="orders", kind="preference", authority="human",
                    text="保留原顺序", evidence="产品评审记录第 3 条")
        first = self.remember(rule)
        self.cli("start", "--plan", "-", payload=dict(goal="按名称筛选", tasks=[dict(check="空查询", uses=[first])]))
        delivered_id = self.current["id"]
        page, before = self.graph()
        self.assertTrue(page.is_relative_to(self.root / ".git"))
        self.assertEqual(before["memory"][0]["uses"], [before["tasks"][0]["id"]])
        self.app.write_text("result", encoding="utf-8")
        self.report(**self.proof())
        self.report(**{**self.final(), "memory": []})
        second = self.remember({**rule, "text": "默认倒序", "replaces": [first]})
        self.cli("start", "--goal", "更新后续展示")
        self.assertIn(second, page.read_text(encoding="utf-8"))
        _, after = self.graph()
        current, old = after["memory"]
        self.assertEqual((current["state"], old["state"]), ("生效中", "已替代"))
        self.assertEqual(current["uses"], [])
        self.assertEqual(old["uses"], [before["tasks"][0]["id"]])
        self.assertIn(first, current["origin"])
        self.assertEqual(len(after["needs"]), 2)
        self.assertEqual(self.cli("check", "--task", "T001", "--work", delivered_id)["matches"][0]["state"],
                         "已完成")
        self.assertTrue(self.cli("check", "--task", "T001")["ambiguous"])

    def test_automatic_refresh_never_overwrites_a_stranger_or_loses_progress(self):
        self.cli("start", "--goal", "local export")
        page, _ = self.graph()
        page.write_bytes(b"personal")
        self.app.write_bytes(b"sample")
        ack = self.report(**self.proof())
        self.assertIn("board_warning", ack)
        self.assertEqual(page.read_bytes(), b"personal")
        self.assertEqual(self.cli("check")["work"]["next"]["action"], "deliver")

    def test_retirement_needs_an_explicit_acknowledgement_and_new_proof(self):
        rule = dict(key="export.header", kind="preference", authority="human",
                    text="首行显示标题", evidence="用户说明保留表头")
        first = self.remember(rule)
        self.cli("start", "--plan", "-", payload=dict(goal="导出表格", tasks=[dict(check="检查表头", uses=[first])]))
        self.app.write_bytes(b"title")
        self.report(**self.proof())
        last = self.remember({**rule, "retire": True, "replaces": [first], "evidence": "用户取消首行格式要求"})
        self.assertEqual(self.cli("check")["work"]["next"]["action"], "reconcile")
        args = dict(result="reconcile", task="T001", uses=[], evidence="核对首行不再有偏好约束")
        self.report(**args, error=True)
        self.report(**args, retired=[last])
        self.assertEqual(self.current["next"]["action"], "implement")
        self.report(**self.final(), error=True)
        self.report(**self.proof())
        self.report(**self.final())
        self.assertEqual(self.current["status"], "delivered")

    def test_handoff_cannot_invalidate_a_used_source_or_conflict_with_its_own_facts(self):
        self.app.write_text("UTF-8", encoding="utf-8")
        fact = dict(key="format", kind="fact", text="UTF-8", files=["source.py"], evidence="已核对导出约定")
        first = self.remember(fact)
        self.cli("start", "--plan", "-", payload=dict(goal="导出表格", tasks=[dict(check="编码", uses=[first])]))
        self.report(**self.proof())
        conflict = {**fact, "text": "UTF-16"}
        self.report(**{**self.final(), "memory": [conflict]}, error=True)
        self.assertEqual(len(self.cli("check")["knowledge"]), 1)
        self.report(**{**self.final(), "memory": [{**f, "key": "other"} for f in (fact, conflict)]}, error=True)
        self.report(**{**self.final(), "memory": [fact]})
        self.assertEqual(len(self.cli("check")["knowledge"]), 1)

    def test_invalid_entry_has_no_side_effect_and_summary_includes_sources(self):
        self.cli("remember", payload=dict(key="unsupported"), error=True)
        self.assertFalse(self.memory.exists())
        self.app.write_bytes(b"content")
        fact = dict(key="format", kind="fact", text="UTF-8", files=["source.py"], evidence="已检查实际编码")
        self.remember(fact)
        entry = self.cli("check", "--memory", "source.py")["knowledge"][0]
        self.assertEqual(entry["files"], ["source.py"])
        self.assertEqual(entry["authority"], "observed")

    def test_retirement_remains_a_dependency_until_handoff(self):
        rule = dict(key="heading", kind="rule", authority="human", text="需要标题", evidence="产品决定保留标题")
        first = self.remember(rule)
        self.cli("start", "--plan", "-", payload=dict(goal="导出", tasks=[dict(check="标题", uses=[first])]))
        source = self.root / "decision.md"
        source.write_bytes(b"removed")
        last = self.remember(dict(rule, retire=True, replaces=[first], files=["decision.md"], evidence="取消标题"))
        self.report(result="reconcile", task="T001", uses=[], retired=[last], evidence="核对取消决定")
        self.app.write_bytes(b"ready")
        self.report(**self.proof())
        source.write_bytes(b"restored")
        self.report(**self.final(), error=True)
        self.assertEqual(self.cli("start")["work"]["next"]["action"], "reconcile")
        source.write_bytes(b"removed")
        restored = self.remember(dict(rule, replaces=[last], evidence="用户明确要求恢复标题"))
        self.assertEqual(self.cli("check")["work"]["next"]["action"], "reconcile")
        self.report(**self.final(), error=True)
        self.report(result="reconcile", task="T001", uses=[restored], evidence="复核恢复决定")
        self.report(**self.final(), error=True)
        self.report(**self.proof())
        self.report(**self.final())

    def test_failure_survives_memory_reconciliation(self):
        self.app.write_bytes(b"original")
        fact = dict(key="import", kind="fact", text="导入顺序稳定", evidence="核对排序", files=["source.py"])
        first = self.remember(fact)
        self.cli("start", "--plan", "-", payload=dict(goal="导出", tasks=[dict(check="行顺序", uses=[first])]))
        self.app.write_bytes(b"updated")
        self.report(result="fail", task="T001", evidence="测试发现内容顺序错误")
        self.assertEqual(self.current["next"]["action"], "reconcile")
        second = self.remember(dict(fact, replaces=[first]))
        self.report(result="reconcile", task="T001", uses=[second], evidence="重新核实变更")
        self.assertEqual(self.current["next"]["action"], "repair")
        self.report(**self.proof(), error=True)
        self.report(**self.proof(recheck="顺序测试重新通过"))

    def test_parallel_replacements_remain_searchable_and_can_be_reconciled(self):
        rule = dict(key="role", kind="rule", authority="human", text="旧规则", evidence="负责人旧决定")
        first = self.remember(rule)
        second = self.remember(dict(rule, replaces=[first], text="分支 A"))
        path = self.memory / "knowledge" / (second + ".json")
        saved = path.read_bytes()
        path.unlink()  # the second branch still has just the common parent
        third = self.remember(dict(rule, replaces=[first], text="分支 B"))
        path.write_bytes(saved)
        entries = self.cli("check")["knowledge"]
        self.assertEqual({m["id"] for m in entries if m["state"] == "review"}, {second, third})
        self.cli("remember", payload=dict(rule, replaces=[third]), error=True)
        merged = self.remember(dict(rule, replaces=[second, third], text="已裁决", evidence="负责人裁决冲突"))
        self.assertEqual([m["id"] for m in self.cli("check")["knowledge"] if m["state"] == "active"], [merged])
        _, model = self.graph()
        self.assertEqual(len(model["memory"]), 4)

    def test_memory_versions_follow_references_even_when_clocks_disagree(self):
        import sys
        from unittest.mock import patch
        with patch.object(sys, "path", [str(test_work.ROOT / "scripts"), *sys.path]):
            from work_memory import project_memory
        common = dict(kind="rule", key="k", scope="s", files={}, authority="human")
        first = dict(common, id="first", replaces=[], created="2026-12-13")
        second = dict(common, id="second", replaces=["first"], created="2026-12-12")
        states = {m["id"]: m["state"] for m in project_memory(self.root, [second, first])}
        self.assertEqual(states, {"first": "superseded", "second": "active"})
        for wrong in (dict(first, replaces=["second"]), dict(first, key="unknown"), dict(first, id="missing")):
            with self.assertRaises(ValueError):
                project_memory(self.root, [second, wrong])
