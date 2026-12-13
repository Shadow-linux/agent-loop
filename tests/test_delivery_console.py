from __future__ import annotations

import sys
import unittest
from copy import deepcopy
from html.parser import HTMLParser
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from delivery_console import render  # noqa: E402


def snapshot() -> dict:
    return {
        "schema": 1,
        "feature": "report-export",
        "goal": "让财务可以按月导出对账单",
        "status": "needs-human",
        "next": {"action": "stop", "task": "T2", "outcome": "AC2",
                 "reason": "请确认跨月退款的归属月份。"},
        "outcomes": [
            {"id": "AC1", "title": "支持按自然月筛选", "state": "verified",
             "tasks": ["T1"], "evidence": "pytest -k month\n1 passed"},
            {"id": "AC2", "title": "跨月退款不重复计入", "state": "failed",
             "tasks": ["T2"], "evidence": "refunded = 2"},
        ],
        "tasks": [
            {"id": "T1", "title": "添加月份选择器", "status": "done", "depends_on": [],
             "mode": "Agent-ready", "outcomes": ["AC1"]},
            {"id": "T2", "title": "调整退款规则", "status": "blocked", "depends_on": ["T1"],
             "mode": "Human-gated", "outcomes": ["AC2"]},
        ],
        "budget": {"steps": 2, "max_steps": 15, "repairs": 1, "max_repairs": 3},
        "events": [
            {"step": 1, "at": "2026-07-03T01:02:03Z", "action": "verify", "task": "T2",
             "outcome": "AC2", "result": "fail", "summary": "发现重复扣款", "evidence": "diff.log"},
            {"step": 2, "at": "2026-07-03T02:03:04Z", "action": "repair", "task": "T2",
             "outcome": "AC2", "result": "blocked", "summary": "修复需要确认", "evidence": ""},
        ],
        "risks": ["尚未确认财务规则"],
        "updated_at": "2026-07-03T10:03:04+08:00",
        "revision": 17,
        "unrelated": "PRIVATE_EXTRA",
    }


class Document(HTMLParser):
    def __init__(self, page: str):
        super().__init__()
        self.elements = []
        self.content = []
        self.feed(page)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.content.append(data)

    def attrs(self, name):
        return [attrs for tag, attrs in self.elements if tag == name]


class DeliveryConsoleTests(unittest.TestCase):
    def test_snapshot_explains_the_goal_decision_and_trace(self):
        data = snapshot()
        original = deepcopy(data)
        page = render(data)
        self.assertEqual(data, original)
        self.assertEqual(render(data), page)
        self.assertEqual(len(Document(page).attrs("header")), 1)
        for text in ("Agent Loop", "只读快照", data["feature"], data["goal"], data["updated_at"],
                     "需要你确认", data["next"]["reason"], "支持按自然月筛选", "跨月退款不重复计入",
                     "pytest -k month\n1 passed", "refunded = 2", "添加月份选择器", "调整退款规则",
                     "依赖 T1", "需人工确认", "AC2", "T2", "尚未确认财务规则",
                     "1 / 2", "2 / 15", "1 / 3", "diff.log", "修复需要确认", "发现重复扣款"):
            with self.subTest(text=text):
                self.assertIn(text, page)
        self.assertLess(page.index("修复需要确认"), page.index("发现重复扣款"))
        self.assertNotIn("PRIVATE_EXTRA", page)

    def test_independent_filters_and_native_evidence_disclosure(self):
        doc = Document(render(snapshot()))
        controls = doc.attrs("input")
        self.assertEqual({control["type"] for control in controls}, {"radio"})
        self.assertEqual({control["name"] for control in controls}, {"outcomes", "events"})
        self.assertEqual(sum("checked" in control for control in controls), 2)
        self.assertEqual({control["id"] for control in controls},
                         {label["for"] for label in doc.attrs("label")})
        self.assertGreaterEqual(len(doc.attrs("details")), 3)
        self.assertEqual(len(doc.attrs("details")), len(doc.attrs("summary")))
        self.assertIn("失败与阻塞", doc.content)
        self.assertIn("修复", doc.content)

    def test_untrusted_text_is_inert_and_cannot_insert_controls_or_make_requests(self):
        attack = """</title><script>alert(1)</script>" onfocus='x'><img src=//evil>&$goal"""
        data = snapshot()
        for row in (data, data["next"], *data["tasks"], *data["outcomes"], *data["events"]):
            for key, value in row.items():
                if isinstance(value, str):
                    row[key] = attack
                elif isinstance(value, list) and (not value or isinstance(value[0], str)):
                    row[key] = [attack]
        page = render(data)
        doc = Document(page)
        self.assertIn(attack, doc.content)
        self.assertIn("default-src 'none'", page)
        self.assertIn("form-action 'none'", page)
        self.assertNotIn(attack, page)
        for tag, attrs in doc.elements:
            self.assertNotIn(tag, {"script", "iframe", "link", "img", "object", "form", "base"})
            self.assertFalse(any(name.startswith("on") or name == "src" for name in attrs))
            if "href" in attrs:
                self.assertTrue(attrs["href"].startswith("#"))

    def test_missing_data_and_zero_budget_do_not_imply_success(self):
        page = render({"budget": {"steps": 0, "max_steps": 0, "repairs": 0, "max_repairs": 0}})
        doc = Document(page)
        for text in ("暂无验收项", "暂无执行记录", "暂无任务", "0 / 0", "已用 / 上限", "下一步未记录"):
            self.assertIn(text, doc.content)
        self.assertNotIn("已全部通过", page)
        self.assertNotIn("None", page)
        self.assertFalse(doc.attrs("input"))
        self.assertFalse(doc.attrs("progress"))

    def test_waiting_for_report_and_skipped_task_are_not_running_or_completed(self):
        data = snapshot()
        data["status"] = "in-flight"
        data["next"].update(action="reconcile", reason="上一步尚未回报。")
        data["tasks"][0]["status"] = "skipped"
        doc = Document(render(data))
        self.assertIn("等待执行回报", doc.content)
        self.assertIn("已跳过", doc.content)
        self.assertIn("核对执行结果", "".join(doc.content))

    def test_live_actions_and_recorded_completion_are_distinct(self):
        data = snapshot()
        data["status"] = "in-flight"
        data["pending"] = {"action": "verify", "task": data["tasks"][0]["id"], "ticket": "private-token"}
        data["tasks"][0].update(status="done", proof_state="stale")
        data["events"][0]["result"] = "present"
        page = render(data)
        for label in ("当前动作 · 验证任务", "已记录完成 · 需复验", "已有实现"):
            self.assertIn(label, page)
        self.assertNotIn("private-token", page)

    def test_disabled_filters_and_deferred_work(self):
        data = snapshot()
        data["events"] = [{**data["events"][0], "result": "deferred"}]
        doc = Document(render(data))
        self.assertEqual({c["id"] for c in doc.attrs("input") if "disabled" in c},
                         {"events-errors", "events-repair"})
        self.assertIn("暂缓", doc.content)

    def test_show_the_chain_from_failure_to_recheck_without_inventing_a_repair(self):
        data = snapshot()
        data["events"] = [
            dict(step=1, action="replan", result="pass", outcome="AC2", summary="补一项"),
            dict(step=2, action="verify", result="fail", task="T2", summary="重复条目",
                 evidence="before = 2 <error>"),
            dict(step=3, action="repair", result="pass", task="T2", summary="保持原有次序"),
            dict(step=4, action="verify", result="pass", task="T2", summary="去重通过",
                 recheck=2, evidence="after = 1"),
        ]
        page = render(data)
        highlights = page.partition("自主处理记录")[2].partition("</section>")[0]
        for label in ("补齐验收项", "AC2", "重复条目", "保持原有次序", "#2 → #3 → #4",
                      "before = 2 &lt;error&gt;", "after = 1", "复验通过"):
            self.assertIn(label, highlights)
        data["events"].pop()
        self.assertNotIn("复验通过", render(data))

    def test_preview_has_no_allocated_execution_budget(self):
        data = snapshot()
        data["preview"] = True
        page = render(data)
        self.assertNotIn("2 / 15", page)
        self.assertNotIn("1 / 3", page)
        self.assertIn("未启动", page)

    def test_only_verified_outcomes_count_and_missing_evidence_is_explicit(self):
        data = snapshot()
        data["status"] = "ready-for-review"
        for state in ("missing", "pending", "stale", "blocked"):
            data["outcomes"].append({"id": state, "title": state, "state": state,
                                     "tasks": [], "evidence": ""})
        page = render(data)
        for text in ("等待验收", "1 / 6", "未覆盖", "待验证", "已验证", "未通过", "需复验",
                     "受阻", "暂无证据"):
            self.assertIn(text, page)


if __name__ == "__main__":
    unittest.main()
