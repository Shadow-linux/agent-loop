"""The board reads an isolated, already-visible Markdown snapshot."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/agent-loop"))
from scripts.board_inventory import inventory, task_rows


README = """# Requirement Set: 对账
Requirement ID: REQ-对账
Archived: 2026-08-03
Status: proposed

## Effective Product Definition
Source: 2026-08-07-product-follow-up-copy.md
Product Review: confirmed

## Design Readiness
Status: completed
"""
SPEC = """# Feature Spec: 对账
Status: active

## Product Requirement Source
- Requirement Set: `agent-loop/requirements/report/README.md`

## Feature Context Snapshot
Requirement Set: .agent-loop/requirements/stale/README.md
"""
DONE = """- [x] T001 [US1] 核对总额
  - Status: done
  - Acceptance: AC1, AC2
  - Evidence: notes.md#proof-1
  - Task Completion Review: notes.md#proof-1
  - Task Completion Review Currentness: current
  - Drift: no drift
"""


class BoardInventoryTest(unittest.TestCase):
    def test_feature_projection_keeps_explicit_story_acceptance_and_task_context(self):
        spec = SPEC + """
## Problem / Goal
让财务核对总额。
## Scope
- 按日汇总
- 不跨账期
## Stories
### US1: 查看日结
### US2: 对账
## Acceptance Criteria
- [AC1] [US1] 订单不重复
- [AC2] [US2] 汇总一致
## Design Decisions
- Decision: 金额显示到分
  - Reason: 保持精度
  - Applies To: 本页
  - Placement: feature-local
- Decision: 考虑多币种
  - Placement: Decision & Design candidate
## Open Questions
不应进入决策
"""
        result = inventory({
            "requirements/report/README.md": README, "features/f/spec.md": spec,
            "features/f/tasks.md": DONE + """- [ ] T002 [US2] 查看明细
  - Status: todo
  - Mode: Agent-ready
  - Depends on: T001
  - Derived From: T001
  - Covers Stories: US1, US2
  - Verification: 检查舍入
  - Acceptance: AC2
  - Detail: tasks/2.md
""",
            "features/f/tasks/2.md": "Task ID: T002\n## Goal\n逐笔查看\n## Code Context\n私密正文",
        })
        feature, = result["features"]
        first, second = result["tasks"]
        self.assertEqual(feature["id"], first["featureId"])
        self.assertEqual(feature["req"], result["needs"][0]["id"])
        self.assertEqual((feature["ref"], feature["title"]), ("f", "对账"))
        self.assertEqual(feature["goal"], "让财务核对总额。")
        self.assertIn("不跨账期", feature["scope"])
        self.assertEqual(feature["stories"][1], {"ref": "US2", "title": "对账"})
        self.assertEqual(feature["criteria"][1], {"ref": "AC2", "story": "US2", "title": "汇总一致"})
        self.assertEqual(feature["decisions"][0]["reason"], "保持精度")
        self.assertEqual(feature["decisions"][1]["placement"], "Decision & Design candidate")
        self.assertNotIn("不应进入决策", str(feature))
        self.assertEqual(first["stories"], ["US1"])
        self.assertEqual(second["stories"], ["US1", "US2"])
        self.assertEqual(second["depends"], ["T001"])
        self.assertEqual(second["derived"], ["T001"])
        self.assertEqual(second["mode"], "Agent-ready")
        self.assertEqual((second["verification"], second["proof"]), ("检查舍入", ""))
        self.assertEqual(second["goal"], "逐笔查看")
        self.assertNotIn("私密正文", str(second))

    def test_unstarted_archive_conflicts_and_unscoped_tasks_do_not_merge(self):
        result = inventory({
            "features/draft/spec.md": "# Feature Spec: 草稿\nStatus: draft\n",
            "features/a/spec.md": SPEC,
            "features/a/tasks.md": DONE,
            "features/2026-01/a/spec.md": "Status: closed",
            "features/2026-01/a/tasks.md": DONE,
            "tasks.md": "- [ ] T001 [US1] 旧任务\n  - Status: todo",
        })
        self.assertEqual(len(result["features"]), 3)
        self.assertEqual(len({f["id"] for f in result["features"]}), 3)
        self.assertEqual(len({t["featureId"] for t in result["tasks"]}), 3)
        self.assertEqual([t["featureId"] for t in result["tasks"] if not t["feature"]], [""])
        self.assertTrue(all(not f["req"] for f in result["features"]))

    def test_legacy_prerequisites_are_text_and_missing_references_are_not_invented(self):
        result = inventory({
            "features/auth/spec.md": "# Feature Spec: 登录\n## Acceptance Criteria\n- 能登录\n- 能退出\n",
            "features/auth/tasks.md": """- [ ] T02 [US1, US2] 校验成员
  - Status: todo
  - Slice Type: horizontal-foundation
  - Depends on: 既有成员系统，参见外部流程 T001
  - Proved By Future Slices: T03 账号登录
  - Verification: 人工测试
  - Detail: tasks/verify.md
""",
            "features/auth/tasks/verify.md": "Task ID: T02\n## Acceptance\n- 角色校验通过\n"
                                             "## Code Context\n不要展示\n## Related Tests\n- TC100: 成员登录",
        })
        feature, = result["features"]
        task, = result["tasks"]
        self.assertEqual([c["ref"] for c in feature["criteria"]], ["", ""])
        self.assertEqual(task["stories"], ["US1", "US2"])
        self.assertEqual(task["depends"], [])
        self.assertIn("既有成员系统", task["prerequisite"])
        self.assertEqual((task["sliceType"], task["provedBy"]), ("horizontal-foundation", "T03 账号登录"))
        self.assertEqual(task["acceptance"], ["角色校验通过"])
        self.assertIn("TC100", task["relatedTests"])
        self.assertNotIn("不要展示", str(task))

    def test_mismatched_detail_and_unsafe_values_are_not_projected(self):
        result = inventory({
            "features/a/spec.md": "# Feature Spec: A\n## Scope\nAPI_KEY=private-string\n"
                                  "## Design Decisions\n- Decision: 有效决定\n  - Reason: password=private-string",
            "features/a/tasks.md": "- [ ] T001 [US2] 核对\n  - Status: todo\n  - Detail: tasks/1.md\n"
                                   "  - Depends on: T002\n  - Depends on: T003\n",
            "features/a/tasks/1.md": "Task ID: T002\n## Goal\nprivate-string",
        })
        self.assertNotIn("private-string", str(result))
        self.assertEqual(result["tasks"][0]["depends"], [])
        self.assertEqual(result["tasks"][0]["state"], "待核对")

    def test_verification_summary_cannot_reenter_cards_as_a_raw_next_step(self):
        result = inventory({
            "features/a/spec.md": "## Acceptance Criteria\n保留旧验收原文\n",
            "features/a/tasks.md": "- [ ] T001 检查\n  - Status: todo\n"
                                   "  - Verification: API_KEY=private-string pytest\n",
        })
        self.assertNotIn("private-string", str(result))
        self.assertEqual(result["features"][0]["criteria"][0]["title"], "保留旧验收原文")
        self.assertEqual(result["tasks"][0]["proof"], "")
        self.assertEqual(result["tasks"][0]["state"], "待执行")

    def test_unresolved_source_cannot_promote_product_or_override_requirement_lifecycle(self):
        header = "# Requirement Set: 原始需求\nStatus: implemented\n"
        pointer = "## Effective Product Definition\nSource: product.md\n"
        for block, original in [
            ("", False),
            ("", True),
            (pointer + "## Effective Concept Foundation\nEffective Source: requirement.md", True),
            (pointer + pointer, True),
            (pointer + "Source: requirement.md", True),
            ("## Effective Product Definition\nSource: none", True),
            ("## Effective Product Definition\nSource: ../other/product.md", True),
        ]:
            with self.subTest(block=block, original=original):
                docs = {
                    "requirements/r/README.md": header + block,
                    "requirements/r/product.md": "# Product Requirement: 新草稿\nRequirement ID: DRAFT\n"
                                                 "## Goal\n未经核对\n## Acceptance Direction\n草稿验收点",
                }
                if original:
                    docs["requirements/r/requirement.md"] = "# Requirement: 原文\n不应任意采用"
                result = inventory(docs)
                need, = result["needs"]
                self.assertEqual((need["title"], need["state"], need["ref"]), ("原始需求", "已交付", "r"))
                self.assertEqual((need["source"], need["goal"], need["rule"]), ("", "", ""))
                self.assertTrue(any(item["kind"] == "需求来源" and "待核对" in item["issue"]
                                    and item["id"] == need["id"] for item in result["changes"]))

    def test_nested_effective_source_uses_only_the_declared_requirement_file(self):
        for heading, field, source, body in (
            ("Effective Product Definition", "Source", "design-package/product.md",
             "## Goal / Expected Product Outcome\n核对明细\n## Acceptance Direction\n- 逐行匹配"),
            ("Effective Product Definition", "Source", "definitions/v2/2026-08-07-product-follow-up-copy.md",
             "## Goal\n核对明细\n## Acceptance Criteria\n- 逐行匹配"),
            ("Effective Concept Foundation", "Effective Source", "archive/requirement.md",
             "# Requirement: 明细\n核对明细\nAcceptance:\n- 逐行匹配"),
        ):
            with self.subTest(source=source):
                docs = {
                    "requirements/r/README.md": f"# Requirement Set: 对账\nStatus: accepted\n## {heading}\n"
                                                f"{field}: ./{source}\n",
                    "requirements/r/" + source: body,
                    "requirements/r/product.md": "## Goal\n旧版本",
                    "requirements/r/sources/product.md": "## Goal\n原始材料",
                    "requirements/r/other/README.md": "# Requirement Set: 无关附件\nStatus: accepted",
                }
                result = inventory(docs)
                need, = result["needs"]
                self.assertEqual((need["source"], need["goal"], need["rule"]),
                                 ("requirements/r/" + source, "核对明细", "逐行匹配"))
                self.assertEqual(result["changes"], [])

    def test_nested_sources_cannot_escape_or_repair_an_ambiguous_pointer(self):
        header = "# Requirement Set: 对账\nStatus: accepted\nRequirement ID: R1\n"
        pointer = "## Effective Product Definition\nSource: pack/product.md\n"
        for block in (
            "", pointer + pointer, pointer + "Source: pack/product.md",
            pointer + "## Effective Concept Foundation\nEffective Source: pack/requirement.md",
            *(pointer.replace("pack/product.md", value) for value in (
                "missing/product.md", "../other/pack/product.md", "pack/../../other/pack/product.md",
                "/pack/product.md", r"C:\pack\product.md", "pack/mismatch.md", "pack/empty.md",
                "sources/product.md", "pack/README.md",
            )),
        ):
            with self.subTest(block=block):
                result = inventory({
                    "requirements/r/README.md": header + block,
                    "requirements/r/pack/product.md": "## Goal\n未确认",
                    "requirements/r/pack/requirement.md": "## Goal\n早期草稿",
                    "requirements/r/pack/mismatch.md": "Requirement ID: R2\n## Goal\n不同需求",
                    "requirements/r/pack/empty.md": " \n",
                    "requirements/r/pack/README.md": "## Goal\n附件说明",
                    "requirements/r/sources/product.md": "## Goal\n原始材料",
                    "requirements/other/pack/product.md": "## Goal\n其他需求",
                })
                need, = result["needs"]
                self.assertEqual((need["source"], need["goal"], need["rule"]), ("", "", ""))
                self.assertTrue(any(c["kind"] in {"需求来源", "需求编号"} for c in result["changes"]))

    def test_standalone_product_remains_a_historical_record_without_a_resolved_source(self):
        path = "requirements/draft/product.md"
        result = inventory({path: "# Product Requirement: 历史草稿\n## Goal\n旧目标"})
        need, = result["needs"]
        self.assertEqual((need["path"], need["title"]), (path, "历史草稿"))
        self.assertEqual((need["source"], need["state"]), ("", "待核对"))
        self.assertTrue(any(item["kind"] == "需求来源" for item in result["changes"]))

    def test_original_only_history_can_be_read_without_promoting_it_to_a_product_pointer(self):
        result = inventory({
            "requirements/r/README.md": "# Requirement Set: 历史需求\nStatus: accepted",
            "requirements/r/requirement.md": "# Requirement: 旧文档\n## Goal\n保留历史\n"
                                             "## Acceptance Criteria\n- 可追溯",
        })
        need, = result["needs"]
        self.assertEqual((need["goal"], need["rule"], need["source"]), ("保留历史", "可追溯", ""))
        self.assertTrue(any(item["kind"] == "需求来源" for item in result["changes"]))

    def test_effective_source_lifecycle_and_explicit_links_are_independent(self):
        docs = {
            "requirements/report/README.md": README,
            "requirements/report/product.md": "## Goal\n过期目标",
            "requirements/report/2026-08-07-product-follow-up-copy.md":
                "# Product Requirement: 账单\n## Goal / Expected Product Outcome\n可对账\n"
                "## Acceptance Direction\n- 总额一致",
            "features/check/spec.md": SPEC,
            "features/check/tasks.md": "# Tasks\nUpdated: 2026-09-02\n## Stage 1\n" + DONE,
            "features/check/notes.md": "### proof-1\nT001 核对成功，单测通过",
            "requirements/INDEX.md": "# Human Requirements Index\nStatus: active",
        }
        result = inventory(docs)
        self.assertEqual(result, inventory(dict(reversed(list(docs.items())))))
        need, = result["needs"]
        task, = result["tasks"]
        self.assertEqual((need["ref"], need["title"], need["state"]), ("REQ-对账", "对账", "待确认"))
        self.assertEqual((need["goal"], need["rule"], need["date"]), ("可对账", "总额一致", "2026-08-03"))
        self.assertEqual(need["features"], ["check"])
        self.assertEqual((task["feature"], task["ref"], task["req"]), ("check", "T001", need["id"]))
        self.assertEqual((task["title"], task["state"], task["date"]), ("核对总额", "已完成", "2026-09-02"))
        self.assertEqual((task["proof"], task["acceptance"]), ("notes.md#proof-1", ["AC1", "AC2"]))
        self.assertFalse(task["archived"])
        self.assertEqual(result["changes"], [])

    def test_local_task_ids_and_archive_identity_do_not_collide(self):
        task = "- [ ] T001 [US1] 调整\n  - Status: in-progress\n"
        docs = {
            "project.md": "## Current Work\nActive Feature: features/a/\nPaused Features:\n- .agent-loop/features/b/",
            "features/a/spec.md": "Status: active",
            "features/b/spec.md": "Status: paused",
            "features/2026-05/c/spec.md": "Status: closed",
            "features/d/spec.md": "Status: closed",
            "features/archive.md": "| c | 2026-05 | .agent-loop/features/2026-05/c/ | archived |",
            **{f"features/{name}/tasks.md": task for name in ("a", "b", "2026-05/c", "d")},
        }
        result = inventory(docs)
        rows = {row["feature"]: row for row in result["tasks"]}
        self.assertEqual(len({row["id"] for row in rows.values()}), 4)
        self.assertEqual(rows["a"]["state"], "执行中")
        self.assertEqual(rows["b"]["state"], "受阻")
        self.assertIn("暂停", rows["b"]["next"])
        for feature in ("c", "d"):
            self.assertTrue(rows[feature]["archived"])
            self.assertEqual(rows[feature]["state"], "已归档")
        for row in rows.values():
            self.assertRegex(row["id"], r"^T[A-Za-z0-9_-]+$")
            self.assertEqual((row["date"], row["req"]), ("", ""))
        moved = inventory({"features/c/tasks.md": task, "features/c/spec.md": "Status: closed"})
        self.assertEqual(rows["c"]["id"], moved["tasks"][0]["id"])

    def test_legacy_sources_and_stale_completion_are_visible_without_inferred_approval(self):
        for row, notes in [
            ("- [x] T001 旧任务", ""),
            (DONE, ""),
            (DONE, "### proof-1\nT0010 通过"),
            (DONE, "### proof-1\nT001"),
            (DONE, "### proof-1\nT001 failed"),
            (DONE, "### proof-1\nT001 unittest exit 1"),
            (DONE.replace("no drift", "<drift>"), "### proof-1\nT001 通过"),
            (DONE, "### proof-1\nT001 通过\n### proof-1\nT001 通过"),
            (DONE.replace(": current", ": stale"), "### proof-1\nT001 通过"),
            (DONE.replace("no drift", "unresolved"), "### proof-1\nT001 通过"),
            (DONE + "  - Status: todo", "### proof-1\nT001 通过"),
        ]:
            with self.subTest(row=row, notes=notes):
                result = inventory({
                    "requirements/old.md": "# Requirement: 保留旧入口",
                    "features/old/tasks.md": row + "\n## Task History\n- [ ] T002 已被替代",
                    "features/old/notes.md": notes,
                })
                need, = result["needs"]
                task, = result["tasks"]
                self.assertEqual((need["path"], need["features"]), ("requirements/old.md", []))
                self.assertEqual(need["source"], need["path"])
                self.assertEqual(task["req"], "")
                self.assertIn(task["state"], ("待核对", "待复核"))
                self.assertTrue(any(item["id"] == task["id"] for item in result["changes"]))

    def test_legacy_effective_pointer_and_duplicate_human_numbers(self):
        result = inventory({
            "requirements/a/README.md": "# Requirement Set: 甲\nRequirement ID: R5\nStatus: accepted\n"
                                        "## Effective Concept Foundation\nEffective Source: requirement.md",
            "requirements/a/requirement.md": "# Requirement: 甲\n旧材料仍有效",
            "requirements/a/product.md": "## Goal\n未采用的补充材料",
            "requirements/b/README.md": "# Requirement Set: 乙\nRequirement ID: R5\nStatus: deferred",
            "requirements/assets/prototype.md": "# Prototype: 草稿",
            "features/a/spec.md": "## Product Requirement Source\nRequirement Set: R5",
            "features/a/tasks.md": "- [ ] T1 检查\n  - Status: todo",
        })
        first, second = result["needs"]
        self.assertEqual(first["goal"], "旧材料仍有效")
        self.assertNotEqual(first["id"], second["id"])
        self.assertEqual(result["tasks"][0]["req"], "")
        self.assertTrue(any("编号" in row["issue"] for row in result["changes"]))

    def test_explicit_human_number_and_direct_paths_only(self):
        for field, linked in [
            ("REQ-对账", True),
            ("[来源](.agent-loop/requirements/report/README.md#summary)", True),
            ("https://example.org/requirements/report/README.md", False),
            ("[requirements/report/README.md](https://example.org)", False),
            ("requirements/report/../other/README.md", False),
            ("report", False),
        ]:
            with self.subTest(field=field):
                result = inventory({
                    "requirements/report/README.md": README,
                    "features/report/spec.md": f"## Product Requirement Source\nRequirement Set: {field}",
                    "features/report/tasks.md": "- [ ] T1 检查\n  - Status: todo",
                })
                self.assertEqual(bool(result["tasks"][0]["req"]), linked)

    def test_literal_titles_survive_projection_while_template_titles_are_omitted(self):
        title = '</script><img src=x> & <tag>'
        result = inventory({
            "requirements/r/README.md": f"# Requirement Set: {title}\nStatus: deferred",
            "features/a/tasks.md": f"- [ ] T1 {title}\n- [ ] T2 <Task title>\n- [ ] T3 Pending",
        })
        self.assertEqual(result["needs"][0]["title"], title)
        self.assertEqual([row["title"] for row in result["tasks"]], [title, "T2", "Pending"])

    def test_nested_fields_and_unrelated_authority_cannot_assign_a_requirement_or_status(self):
        tasks = "- [ ] T2 [US1] 申请\n  - Memory:\n    - `decisions/x.md`\n    - Status: in-progress"
        _, _, _, lines = task_rows(tasks)[0]
        self.assertIn("    - `decisions/x.md`", lines)
        result = inventory({
            "requirements/r/README.md": README + "\n## Status History\n- Owner Feature: features/f",
            "features/f/spec.md": "## Feature Authority\nAuthority Type: Human\nPrimary Authority Reference: REQ-对账",
            "features/f/tasks.md": tasks,
        })
        item, = result["tasks"]
        self.assertEqual((item["state"], item["req"]), ("待核对", ""))

    def test_unresolved_drift_cannot_look_like_completed_history(self):
        for drift in ("unresolved: ADR-7", "failed", "<pending>", "not resolved"):
            task, = inventory({
                "features/a/spec.md": "Status: closed",
                "features/a/tasks.md": DONE.replace("no drift", drift),
                "features/a/notes.md": "### proof-1\nT001 tests exit 0",
            })["tasks"]
            self.assertEqual(task["state"], "待复核")

    def test_unresolved_blocker_overrides_done_and_manual_gate_is_visible(self):
        result = inventory({
            "features/a/spec.md": "Status: active",
            "features/a/tasks.md": DONE + "  - Blocked By: 数据未核对\n"
                                         "- [ ] T2 开始\n  - Status: todo\n  - Human Gate: 人工决定",
            "features/a/notes.md": "### proof-1\nT001 tests exit 0",
        })
        done, pending = result["tasks"]
        self.assertEqual((done["state"], done["next"]), ("受阻", "数据未核对"))
        self.assertEqual((pending["state"], pending["next"]), ("受阻", "人工决定"))
        self.assertTrue(any(item["id"] == done["id"] for item in result["changes"]))

    def test_legacy_paused_list_and_active_blocked_feature(self):
        result = inventory({
            "features/p/tasks.md": "# Tasks\nStatus: paused\n- [ ] T1 继续\n  - Status: in-progress",
            "features/f/spec.md": "Status: blocked",
            "features/f/tasks.md": "- [ ] T2 继续\n  - Status: blocked\n  - Blocked By: 未定稿",
            "project.md": "## Current Work\nActive Feature: features/f/",
        })
        self.assertTrue(all(t["state"] == "受阻" for t in result["tasks"]))
        self.assertEqual({f["ref"]: f["state"] for f in result["features"]}, {"p": "已暂停", "f": "受阻"})
        self.assertFalse(any(c["kind"] == "当前工作" for c in result["changes"]))

    def test_stage_checks_hold_following_work_without_using_task_verification_as_a_gate(self):
        for markers, expected in (
            ("- Verification: 合同测试", ["合同测试"]),
            ("* HUMAN CONFIRMATION: 主管确认", ["主管确认"]),
            ("  - Verification: 合同测试\n  + Human confirmation: 主管确认", ["合同测试", "主管确认"]),
            ("- Verification:\n- Human confirmation: `none`", []),
        ):
            with self.subTest(markers=markers):
                text = ("## Stage 1: 初步\n- [ ] T1 初步\n  - Status: in-progress\n  - Verification: 单测\n"
                        "- [ ] T2 同阶段\n  - Status: todo\n\nBarrier:\n" + markers +
                        "\n## Stage 2: 后续\n- [ ] T3 后续\n  - Status: in-progress\n  - Verification: 单项测试")
                one, two, three = inventory({"features/f/tasks.md": text})["tasks"]
                self.assertEqual((one["state"], two["state"]), ("执行中", "待执行"))
                self.assertEqual(three["recordedState"], "in-progress")
                self.assertEqual(three["state"], "受阻" if expected else "执行中")
                for marker in expected:
                    self.assertIn(marker, three["next"])

    def test_legend_and_history_verification_do_not_hold_live_tasks(self):
        docs = {"features/f/tasks.md": (
            "## Task Mode Legend\n- Verification: 样例说明\n"
            "## Task History\nBarrier:\n- Human confirmation: 旧任务确认\n"
            "## Stage 1\n- [ ] T1 进行中\n  - Status: in-progress"
        )}
        row, = inventory(docs)["tasks"]
        self.assertEqual((row["state"], row["next"]), ("执行中", ""))

    def test_subheading_barrier_and_detail_stop_survive_index_defaults(self):
        for gate in ("### Barrier:\n  - Verification: 主管复验",
                     "### Notes\nBarrier:\nHuman confirmation: 主管复验"):
            with self.subTest(gate=gate):
                first, second = inventory({"features/f/tasks.md":
                    "## Stage 1\n- [ ] T1 先做\n  - Status: todo\n  - Verification: 单测\n"
                    + gate + "\n## Stage 2\n- [ ] T2 再做\n  - Status: todo\n"})["tasks"]
                self.assertEqual(first["state"], "待执行")
                self.assertEqual(second["state"], "受阻")
                self.assertIn("主管复验", second["next"])
        for gate in ("Mode: Human-gated", "Human Gate: 需审批", "Blocked By: 缺少授权"):
            with self.subTest(gate=gate):
                row, = inventory({
                    "features/f/tasks.md": "- [ ] T1 做事\n  - Status: todo\n  - Mode: Agent-ready\n"
                                           "  - Human Gate: none\n  - Blocked By: none\n  - Detail: tasks/T1.md",
                    "features/f/tasks/T1.md": "Task ID: T1\n" + gate,
                })["tasks"]
                self.assertIn(row["state"], {"受阻", "待核对"})

    def test_frozen_completion_cannot_override_a_withdrawn_or_refreshed_live_review(self):
        live = "## Stage 1\n" + DONE + "  - Mode: Agent-ready\n  - Detail: tasks/T001.md\n"
        detail = ("Task ID: T001\nStatus: done\nMode: Agent-ready\n## Task Done Gate\n"
                  "Evidence: notes.md#proof-1\nTask Completion Review: notes.md#proof-1\n"
                  "Task Completion Review Currentness: current\nDrift: no drift\n")
        withdrawn = live.replace("[x]", "[ ]").replace("Status: done", "Status: review").replace(
            "Currentness: current", "Currentness: stale")
        for tasks, expected, pointer in ((withdrawn, "待复核", "proof-1"),
                                         (live.replace("proof-1", "proof-2"), "已完成", "proof-2"),
                                         (live.replace("  - Evidence: notes.md#proof-1\n", ""), "待复核", "")):
            with self.subTest(tasks=tasks):
                row, = inventory({"features/f/tasks.md": tasks, "features/f/tasks/T001.md": detail,
                                  "features/f/notes.md": "### proof-1\nT001 old\n### proof-2\nT001 refreshed"})["tasks"]
                self.assertEqual(row["state"], expected)
                self.assertEqual(row["proof"], "notes.md#" + pointer if pointer else "")
                self.assertTrue(row["detail"])

    def test_legacy_owner_and_linked_detail_supply_context_without_duplicate_rows(self):
        docs = {
            "requirements/r/README.md": "# Requirement Set: 旧登录\nStatus: accepted\n"
                                        "Used By:\n- .agent-loop/features/login/spec.md",
            "requirements/r/requirement.md": "# Requirement: 登录\n\n现有用户登录。\n\nAcceptance:\n- 能退出",
            "features/login/spec.md": "Status: active",
            "features/login/tasks.md": "- [ ] T01 登录\n  - Detail: tasks/US1/T01.md\n"
                                       "Barrier:\n- Evidence: 不能越界\n"
                                       "- [ ] T02 退出\n  - Status: todo\n  - Mode: Human-gated\n"
                                       "  - Human Gate: 确定交互\n",
            "features/login/tasks/US1/T01.md": "# Task Detail: T01 登录\nTask ID: T01\n"
                                                "Status: blocked\nBlocked By: 接口缺失\n",
        }
        result = inventory(docs)
        need, = result["needs"]
        self.assertEqual((need["goal"], need["rule"]), ("现有用户登录。", "能退出"))
        first, second = result["tasks"]
        self.assertEqual(first["detail"], "features/login/tasks/US1/T01.md")
        self.assertEqual((first["req"], first["proof"]), (need["id"], ""))
        self.assertEqual([first["state"], second["state"]], ["受阻", "受阻"])
        self.assertIn("接口缺失", first["next"])
        self.assertIn("确定交互", second["next"])

    def test_ambiguity_is_a_suggestion_not_an_implicit_join_or_merge(self):
        docs = {
            "requirements/report/README.md": README,
            "requirements/other/README.md": "# Requirement Set: 异名\nStatus: accepted\n"
                                             "## Lifecycle\nOwner Feature: features/check",
            "features/check/spec.md": SPEC,
            "features/check/tasks.md": "- [ ] T001 新增\n  - Status: todo\n- [ ] T001 重复\n  - Status: review",
        }
        result = inventory(docs)
        self.assertEqual(len(result["needs"]), 2)
        self.assertEqual(len(result["tasks"]), 2)
        ids = {item["id"] for item in result["needs"] + result["tasks"]}
        self.assertEqual(len(ids), 4)
        self.assertTrue(all(item["id"] in ids | {""} for item in result["changes"]))
        self.assertTrue(all(not row["req"] and row["state"] == "待核对" for row in result["tasks"]))
        self.assertTrue(all(not need["features"] for need in result["needs"]))
        self.assertGreaterEqual(len(result["changes"]), 3)

    def test_flat_and_month_collision_and_unknown_source_do_not_choose_a_winner(self):
        docs = {
            "requirements/report/README.md": README,
            "requirements/report/product.md": "## Goal\n旧定义",
            **{f"features/{name}/spec.md": SPEC for name in ("check", "2026-05/check")},
            **{f"features/{name}/tasks.md": "- [ ] T1 任务\n  - Status: in-progress"
               for name in ("check", "2026-05/check")},
        }
        result = inventory(docs)
        self.assertEqual(result["needs"][0]["goal"], "")
        self.assertEqual(len({row["id"] for row in result["tasks"]}), 2)
        self.assertTrue(all(row["req"] == "" and row["state"] != "执行中" for row in result["tasks"]))
        self.assertTrue(result["changes"])

    def test_bad_archive_locator_and_missing_current_pointer_are_reported(self):
        result = inventory({
            "features/archive.md": "| x | 2026-09 | features/2026-09/xy | archived |",
            "features/2026-09/x/spec.md": "Status: closed",
            "features/2026-09/x/tasks.md": "- [ ] T1 旧任务\n  - Status: todo",
            "project.md": "## Current Work\nActive Feature: features/missing/",
        })
        self.assertTrue(result["tasks"][0]["archived"])
        self.assertEqual({item["kind"] for item in result["changes"]}, {"历史目录", "当前工作"})

    def test_change_is_one_task_not_a_plan_checklist_or_requirement(self):
        docs = {"changes/2026-08/2026-08-09-copy.md":
                "# Lightweight Change: 调整文案\nStatus: in-progress\nUpdated At: 2026-08-10\n"
                "## Plan\n- [x] 读取\n- [ ] 修改\n## Current Progress\n已确认范围",
                "project.md": "## TODO\n- [x] T9 无关"}
        result = inventory(docs)
        self.assertEqual(result["needs"], [])
        task, = result["tasks"]
        self.assertEqual((task["title"], task["state"], task["date"]), ("调整文案", "执行中", "2026-08-10"))
        self.assertEqual((task["req"], task["feature"]), ("", ""))
        self.assertEqual(inventory({}), dict(needs=[], features=[], tasks=[], changes=[]))

    def test_completed_change_retains_result_while_memory_awaits_a_human(self):
        for result in ("human-review", "synced", "none"):
            with self.subTest(result=result):
                card = ("# Lightweight Change: 调整文案\nStatus: completed\nCompleted At: 2026-08-10\n"
                        "## Verification\n文本检查通过\n## Memory\nMemory Review: complete\n"
                        f"Memory Result: {result}\nMemory Target: project.md\n"
                        "## History\nMemory Result: human-review")
                view = inventory({"changes/2026-08/2026-08-09-copy.md": card})
                task, = view["tasks"]
                self.assertEqual((task["state"], task["recordedState"]), ("已完成", "completed"))
                self.assertEqual(task["proof"], "文本检查通过")
                if result == "human-review":
                    suggestion, = view["changes"]
                    self.assertEqual(suggestion["id"], task["id"])
                    self.assertIn("待核对", suggestion["issue"])
                    self.assertIn("人工", suggestion["suggestion"])
                else:
                    self.assertEqual(view["changes"], [])


if __name__ == "__main__":
    unittest.main()
