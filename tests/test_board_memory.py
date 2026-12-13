"""Read-only dashboard relationships from visible Markdown in isolated snapshots."""
import json
import unittest
from copy import deepcopy
from pathlib import Path

from scripts.board_memory import project_memory


def adr(num, title, status="accepted", fields="", body=""):
    return f"# ADR-{num}: {title}\nStatus: {status}\n{fields}\n## Decision\n{title}。\n{body}"


def task(feature, ref, uid):
    return dict(id=uid, ref=ref, path=f"features/{feature}/tasks.md", feature=feature.split("/")[-1],
                req="", state="执行中", archived="/" in feature)


def indexed(result):
    return {row["ref"]: row for row in result["memory"]}


class BoardMemoryTests(unittest.TestCase):
    def test_current_fixture_references_are_not_task_usage_or_requirements_of_origin(self):
        root = Path(__file__).parent / "fixtures/feature-context/current/.agent-loop"
        docs = {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8") for p in root.rglob("*.md")}
        feature = "2026-07-25-example"
        need = dict(id="R1", ref="REQ-2026-07-25-EXAMPLE", features=[feature],
                    path=f"requirements/{feature}/README.md")
        item = task(feature, "T001", "T_one")
        docs[item["path"]] = "- [ ] T001 [US1] 实现\n  - Evidence: ADR-0001\n"
        args = docs, [need], [item]
        original = deepcopy(args)
        result = project_memory(*args)
        self.assertEqual(args, original)
        self.assertEqual(result, project_memory(dict(reversed(list(docs.items()))), [need], [item]))
        record, = result["memory"]
        self.assertEqual((record["ref"], record["state"], record["uses"]), ("ADR-0001", "生效中", []))
        self.assertEqual(record["useEvidence"], {})
        self.assertIn("exactly-once", record["desc"])
        self.assertEqual((record["date"], record["history"]), ("", []))
        self.assertNotIn("R1", record["origin"])
        edge, = result["relations"]
        self.assertEqual((edge["to"], edge["tag"]), (record["id"], "引用了"))
        self.assertEqual(result["sources"][edge["from"]][2], f"features/{feature}/spec.md")
        self.assertIn("Applicable Decisions", edge["reason"])
        self.assertTrue(any(fix["id"] == record["id"] for fix in result["changes"]))

    def test_explicit_slice_and_task_links_are_scoped_to_the_exact_feature_and_row(self):
        spec = """## Implements Decisions
| Decision | Design Slice ID | Responsibility | Verification | Coverage Status |
|---|---|---|---|---|
| [方案](.agent-loop/decisions/0001-a.md) | DS-01 | 摘要 | 检查 | planned |
"""
        rows = """- [ ] T001 [US1] 开发
  - Design Slices: DS-01
- [ ] T002 [US1] ADR-0001 放在标题不代表引用
  - Evidence: ADR-0001
Barrier:
- References: ADR-0001
## Task History
- [x] T002 旧项
  - Memory: ADR-0001
"""
        detail = "features/pay/tasks/US1/T003.md"
        docs = {
            "decisions/0001-a.md": adr("0001", "按日对账"),
            "decisions/old/0002-b.md": adr("0002", "每周归档"),
            "features/pay/spec.md": spec,
            "features/pay/tasks.md": rows + "## Stage 2\n- [ ] T003 [US1] 归档\n",
            detail: "# Task Detail: T003 归档\nTask ID: T003\nReferences: ADR-0002\n",
            "features/2026-06/old/tasks.md": "- [x] T001 旧任务\n  - Memory: agent-loop/decisions/old/0002-b.md",
            "features/other/tasks.md": rows,
        }
        tasks = [task("pay", "T001", "T_a"), task("pay", "T002", "T_b"),
                 task("pay", "T003", "T_c") | {"detail": detail},
                 task("2026-06/old", "T001", "T_d"), task("other", "T001", "T_e")]
        records = indexed(project_memory(docs, [], tasks))
        self.assertEqual(records["ADR-0001"]["uses"], ["T_a"])
        self.assertCountEqual(records["ADR-0002"]["uses"], ["T_c", "T_d"])
        first = records["ADR-0001"]["useEvidence"]
        self.assertEqual(set(first), {"T_a"})
        for text in ["features/pay/tasks.md", "T001", "Design Slices", "DS-01", "spec.md", "Implements Decisions"]:
            self.assertIn(text, first["T_a"])
        second = records["ADR-0002"]["useEvidence"]
        self.assertIn(detail, second["T_c"])
        self.assertIn("References", second["T_c"])
        self.assertIn("features/2026-06/old/tasks.md", second["T_d"])
        self.assertIn("Memory", second["T_d"])
        self.assertNotIn("T_b", second)
        docs["features/pay/spec.md"] += "| ADR-0002 | DS-01 | 异议 | 检查 | planned |\n"
        for row in project_memory(docs, [], tasks)["memory"]:
            self.assertNotIn("T_a", row["uses"])

    def test_triggers_and_supersession_distinguish_status_compatibility_and_dates(self):
        old = "decisions/0001-old.md"
        need = dict(id="R_old", ref="REQ-OLD", path="requirements/legacy.md", features=[])
        other = dict(id="R2", ref="REQ-02", path="requirements/now/README.md", features=[])
        docs = {
            need["path"]: "## Applicable Decisions\n- ADR-0002",
            other["path"]: "## Triggered Decisions\n| Decision | Why Triggered | Status |\n"
                           "|---|---|---|\n| ADR-0002 | 防重 | accepted |",
            old: adr("0001", "旧规则", "superseded", "Superseded By: ADR-0002"),
            "decisions/0002-now.md": adr("0002", "新规则", fields="""
Created: 2026-02-03
Updated: 2026-02-10
Source Requirements:
- Requirement README: agent-loop/requirements/legacy.md
## Effective Requirement Snapshot
Upstream Compatibility: current
Supersedes: `decisions/0001-old.md`
""", body="""
## Requirement And Decision Context
| Item | Description |
| --- | --- |
| Problem To Solve | 重试可能重复扣款 |
## Human Review Evidence
Decision: accepted
Confirmed At: 2026-02-09T10:00:00Z
Confirmed By: PRIVATE_REVIEWER
"""),
            "decisions/0003-review.md": adr("0003", "待复核", fields="Upstream Compatibility: review-required"),
            "decisions/0004-next.md": adr("0004", "候选", "proposed", "Supersedes: ADR-0002"),
            "decisions/0005-expired.md": adr("0005", "已废止", "deprecated"),
        }
        result = project_memory(docs, [need, other], [])
        records = indexed(result)
        previous, current = records["ADR-0001"], records["ADR-0002"]
        self.assertEqual((previous["state"], current["state"]), ("已替代", "生效中"))
        self.assertEqual(current["why"], "重试可能重复扣款")
        self.assertEqual(current["date"], "2026-02-10")
        self.assertEqual([day for day, label in current["history"]], ["2026-02-03", "2026-02-09", "2026-02-10"])
        self.assertEqual({key for key in current["origin"] if key.startswith("R")}, {"R_old", "R2"})
        self.assertNotIn("PRIVATE_REVIEWER", str(result))
        old_edge, = [edge for edge in result["relations"] if edge["style"] == "old"]
        self.assertEqual((old_edge["from"], old_edge["to"]), (previous["id"], current["id"]))
        self.assertTrue(any(e["from"] == "R_old" and e["to"] == current["id"] for e in result["relations"]))
        for ref in ["ADR-0003", "ADR-0004", "ADR-0005"]:
            self.assertEqual(records[ref]["state"], "待核实")
            self.assertIn(records[ref]["id"], {c["id"] for c in result["changes"]})

    def test_simple_and_enterprise_memory_hide_sensitive_or_transient_fields(self):
        docs = {
            "project.md": """# Project Memory
Status: active
Updated: 2026-11-30
## Project Principles
- 不重复扣款
- API_KEY=PRIVATE_KEY
## Testing Rules
- 关键路径要有回归测试
  - Command: PRIVATE_COMMAND
## Current Work
- PRIVATE_WORK
## Environment Map
Host: PRIVATE_HOST
## Long-Term Decisions
- 统一使用自然月
## Project Entry Uncertainties
- 客户时区待确认
  - Evidence: PRIVATE_EVIDENCE
""",
            "project/product-context.md": "# Product Context\nStatus: active\n## Durable Business Rules\n- 会员可退单",
            "project/domain-language.md": """Status: active
## Terms
- `自然月`:
  - Meaning: 以当地时间为准
  - Evidence: PRIVATE_DOMAIN
  - Confidence: high
""",
            "project/boundaries.md": "Status: active\n## Durable Boundaries\n- `payments`:\n"
                                     "  - Responsibility: 入账\n  - Confidence: low",
            "project/commands.md": "## Testing Rules\n- PRIVATE_COMMANDS",
            "project/environments.md": "## Known Constraints\n- PRIVATE_ENV",
            "project/testing.md": "## Test Systems\n- PRIVATE_AUTH\n## Testing Rules\n- 覆盖失败重试",
            "features/refund/notes.md": "## Long-Term Decisions\n- PRIVATE_NOTES",
            "project/architecture.md": "Status: active\n## Dependency Direction\n- 单向依赖",
            "project/capabilities.md": "Status: active\n## Capabilities\n- 退款:\n  - Status: partial",
        }
        result = project_memory(docs, [], [])
        visible = json.dumps(result, ensure_ascii=False)
        self.assertNotIn("PRIVATE", visible)
        for phrase in ["不重复扣款", "关键路径要有回归测试", "统一使用自然月", "会员可退单",
                       "以当地时间为准", "入账", "覆盖失败重试", "单向依赖", "退款"]:
            self.assertIn(phrase, visible)
        records = result["memory"]
        for name in ["客户时区待确认", "payments", "退款"]:
            self.assertTrue(any(name in row["name"] and row["state"] == "待核实" for row in records))
        first = next(r for r in records if "不重复扣款" in r["name"])
        self.assertEqual(first["date"], "2026-11-30")
        self.assertIn("文件", first["history"][0][1])
        docs["project.md"] = docs["project.md"].replace("不重复扣款", "新增原则\n- 不重复扣款")
        self.assertIn(first["id"], {r["id"] for r in project_memory(docs, [], [])["memory"]})

    def test_file_confidence_and_local_confidence_both_constrain_project_facts(self):
        path = "project/architecture.md"
        template = Path(__file__).parent.parent / "templates" / path
        architecture = template.read_text(encoding="utf-8").replace(
            "## System Shape", "## System Shape\n- 事件驱动\n- 单向依赖\n  - Confidence: high"
        ).replace("## Architecture Decisions", "## Architecture Decisions\n- 旧模块待核对\n  - Confidence: low")
        architecture = architecture.replace("- Evidence:", "- Evidence: PRIVATE_TRANSCRIPT")
        for confidence, expected in (("low", "待核实"), ("high\n- Confidence: low", "待核实"),
                                     ("medium", "生效中"), ("high", "生效中")):
            with self.subTest(confidence=confidence):
                docs = {path: architecture.replace("high | medium | low", confidence),
                        "project.md": "Status: active\n## Project Principles\n- 保留原始记录"}
                result = project_memory(docs, [], [])
                self.assertEqual({row["name"]: row["state"] for row in result["memory"]}, {
                    "事件驱动": expected, "单向依赖": expected, "旧模块待核对": "待核实", "保留原始记录": "生效中",
                })
                self.assertEqual({item["id"] for item in result["changes"]},
                                 {row["id"] for row in result["memory"] if row["state"] == "待核实"})
                self.assertNotIn("PRIVATE_TRANSCRIPT", str(result))

    def test_low_confidence_in_project_header_is_preserved(self):
        docs = {"project.md": "Status: active\nConfidence: low\n## Testing Rules\n- 观察到的测试约束"}
        row, = project_memory(docs, [], [])["memory"]
        self.assertEqual(row["state"], "待核实")

    def test_broken_or_ambiguous_links_do_not_create_edges_or_change_acceptance(self):
        docs = {
            "decisions/team/0001-a.md": adr("0001", "A"),
            "decisions/0001-b.md": adr("0001", "B"),
            "decisions/0002-c.md": adr("0002", "C", "superseded", "Superseded By: ADR-9999"),
            "decisions/0003-d.md": adr("0003", "D", fields="Status: proposed"),
            "features/a/tasks.md": "- [ ] T1 A\n  - Memory: ADR-0001, [ADR-0002](https://example.com)\n"
                                   "- [ ] T2 B\n  - References: decisions/team/0001-a.md",
        }
        result = project_memory(docs, [], [task("a", "T1", "T_a"), task("a", "T2", "T_b")])
        self.assertEqual(result["relations"], [])
        self.assertEqual(indexed(result)["ADR-0003"]["state"], "待核实")
        self.assertIn(indexed(result)["ADR-0002"]["id"], {fix["id"] for fix in result["changes"]})
        self.assertTrue(any("编号重复" in fix["issue"] for fix in result["changes"]))
        ids = set(result["sources"])
        for key in ids:
            self.assertRegex(key, r"^S[A-Za-z0-9_-]+$")
        for item in result["memory"]:
            self.assertRegex(item["id"], r"^M[A-Za-z0-9_-]+$")
            self.assertNotIn(item["id"], ids)
            ids.add(item["id"])
            self.assertEqual(item["uses"], ["T_b"] if item["name"] == "A" else [])
            self.assertTrue(item["origin"])
            self.assertTrue(set(item["origin"]) <= set(result["sources"]))
        self.assertTrue(all(c["id"] in ids | {"", "T_a", "T_b"} for c in result["changes"]))

    def test_empty_snapshot_has_no_placeholder_data(self):
        self.assertEqual(project_memory({}, [], []), dict(memory=[], sources={}, relations=[], changes=[]))
        self.assertEqual(project_memory({"project.md": "## Current Work\nActive Feature: none"}, [], [])["memory"], [])
        root = Path(__file__).parent.parent / "templates"
        docs = {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8")
                for p in [root / "project.md", *(root / "project").glob("*.md")]}
        docs["decisions/0000-new.md"] = (root / "decision.md").read_text(encoding="utf-8")
        self.assertEqual(project_memory(docs, [], [])["memory"], [])

    def test_project_citations_require_a_unique_fact_and_no_repeated_task(self):
        docs = {
            "project.md": "Status: active\n## Testing Rules\n- 业务测试\n## Project Principles\n- A\n- B",
            "tasks.md": "- [ ] T12 旧格式\n  - Memory: project.md#testing-rules, project.md#project-principles",
            "features/s/tasks.md": "- [ ] T1 原条目\n  - References: project.md#testing-rules\n- [ ] T1 重复条目",
        }
        legacy = task("", "T12", "T_legacy") | {"path": "tasks.md"}
        result = project_memory(docs, [], [legacy, task("s", "T1", "T_old"), task("s", "T1", "T_new")])
        self.assertEqual({r["name"]: r["uses"] for r in result["memory"]},
                         {"业务测试": ["T_legacy"], "A": [], "B": []})

    def test_supersession_claims_cannot_create_authority_from_stale_or_inconsistent_records(self):
        docs = {
            "decisions/0001.md": adr("0001", "原决定"),
            "decisions/0002.md": adr("0002", "新决定", fields="Supersedes: ADR-0001"),
            "decisions/0003.md": adr("0003", "已废止决定", "superseded", "Superseded By: ADR-0002"),
            "features/new/tasks.md": "- [ ] T1 新任务\n  - References: ADR-0003",
            "features/2026-10/archive/tasks.md": "- [x] T1 完成\n  - References: ADR-0003",
        }
        result = project_memory(docs, [], [task("new", "T1", "T_a"), task("2026-10/archive", "T1", "T_b")])
        self.assertEqual(indexed(result)["ADR-0001"]["state"], "待核实")
        self.assertEqual(indexed(result)["ADR-0002"]["state"], "生效中")
        self.assertEqual(indexed(result)["ADR-0003"]["state"], "已替代")
        self.assertTrue(any("new" in change["issue"] for change in result["changes"]))
        self.assertFalse(any("archive" in change["issue"] for change in result["changes"]))

    def test_only_explicit_local_references_and_safe_project_fields_are_visible(self):
        docs = {
            "project.md": "Status: active\n## Development Rules\n- 自然月只结算一次\n- Evidence: PRIVATE_EVIDENCE\n"
                          "- Environment: PRIVATE_ENV\n- Access: PRIVATE_USER\n- `git push PRIVATE_ORIGIN`\n"
                          "- ENV_VAR: PRIVATE_CONFIG\n- SECRET_KEY: PRIVATE_SECRET_VALUE\n- Passphrase: PRIVATE_VALUE",
            "decisions/choice.md": "# Decision: 规则\nStatus: accepted\n## Decision\n- 仅本人可见",
            "features/app/tasks.md": "- [ ] T1 关联\n  - References: a choice of test data",
        }
        result = project_memory(docs, [], [task("app", "T1", "T_a")])
        self.assertNotIn("PRIVATE", str(result))
        self.assertEqual(indexed(result)["choice"]["uses"], [])
        self.assertIn("自然月只结算一次", str(result))

    def test_rejected_examples_and_unrelated_decision_material_are_not_citations(self):
        docs = {
            "decisions/0001-a.md": adr("0001", "旧方式"),
            "decisions/appendix/notes.md": "# 别的资料\nPRIVATE_ATTACHMENT",
            "features/app/spec.md": "## Applicable Decisions\n- Excluded ADR-0001\n"
                                    "## Implements Decisions\n| ADR-0001 | DS-01 | 检查 | 用例 | verified |",
            "features/app/tasks.md": "- [ ] T1 排除\n  - References: not ADR-0001\n"
                                     "  - Design Slices: not DS-01\n- [ ] T2 启用",
            "features/app/tasks/test/T2.md": "# Task Detail: T2 引用\nTask ID: T2\n"
                                             "References: [旧方式](../../../../decisions/0001-a.md)",
        }
        tasks = [task("app", "T1", "T_a"), task("app", "T2", "T_b") | {"detail": "features/app/tasks/test/T2.md"}]
        result = project_memory(docs, [], tasks)
        record, = result["memory"]
        self.assertEqual(record["uses"], ["T_b"])
        self.assertEqual([r["tag"] for r in result["relations"]], ["映射了"])

    def test_an_unreviewed_modern_snapshot_does_not_promote_a_decision(self):
        docs = {"decisions/0001-a.md": adr("0001", "重试", fields="""
## Effective Requirement Snapshot
Upstream Compatibility: current
Last Compatibility Check: 2026-08-10
""")}
        row, = project_memory(docs, [], [])["memory"]
        self.assertEqual(row["state"], "待核实")
        self.assertIn("2026-08-10", [day for day, label in row["history"]])
        self.assertNotIn("接受", str(row["history"]))

    def test_misplaced_resume_fields_do_not_become_durable_facts(self):
        docs = {"project.md": """Status: active
## Open Uncertainties
- 时区归属
Next Suggested Action: Human review of US1
## Project Principles
- 按月归档
Paused Features:
- features/draft
Gate Mode: Feature Auto-Loop
## Known Constraints
- 只读
"""}
        result = project_memory(docs, [], [])
        self.assertEqual({r["name"] for r in result["memory"]}, {"时区归属", "按月归档", "只读"})

    def test_conflicting_supersession_chain_does_not_depend_on_hash_order(self):
        docs = {}
        for n in range(1, 9):
            docs[f"decisions/{n}.md"] = adr(str(n), f"决策{n}", fields=f"Supersedes: ADR-{n-1}" if n > 1 else "")
        result = project_memory(docs, [], [])
        self.assertEqual([row["ref"] for row in result["memory"] if row["state"] == "生效中"], ["ADR-8"])

    def test_explicit_requirement_folder_and_legacy_snapshot_resolve_without_title_matching(self):
        need = dict(id="R1", ref="REQ-01", path="requirements/example/README.md",
                    source="requirements/example/requirement.md", features=[])
        docs = {
            "decisions/0001-a.md": adr("0001", "展示", fields="Requirement Set: .agent-loop/requirements/example/"),
            "decisions/0002-b.md": adr("0002", "展示", fields="Effective Concept Source: agent-loop/requirements/example/requirement.md"),
            "decisions/0003-c.md": adr("0003", "展示"),
        }
        records = indexed(project_memory(docs, [need], []))
        self.assertEqual([key for key, value in records.items() if "R1" in value["origin"]], ["ADR-0001", "ADR-0002"])


if __name__ == "__main__":
    unittest.main()
