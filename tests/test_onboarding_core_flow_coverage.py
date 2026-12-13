from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.checker_test_support import ROOT, combined_output, run_checker


SCRIPT = "scripts/check-onboarding-core-flow-coverage.py"
EXAMPLE = ROOT / "examples/ai-meeting-minutes-backend/onboarding-db"
FIXTURES = ROOT / "tests/fixtures/onboarding-core-flow"


class OnboardingCoreFlowCoverageTests(unittest.TestCase):
    def test_deferred_fields_must_contain_real_values(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "onboarding-db"
            shutil.copytree(FIXTURES / "valid-deferred", root)
            graph = root / "evidence-graph.md"
            prefix = graph.read_text(encoding="utf-8").split("impact=")[0]
            for value in ("impact=; missing=; next=", "impact=TODO; missing=source; next=ask owner",
                          "impact=unknown; missing=<TODO>; next=..."):
                graph.write_text(prefix + value + " |\n", encoding="utf-8")
                self.assert_outcome(root, "CHANGED", "deferred flow missing")

    def assert_outcome(self, root: Path, outcome: str, expected: str = "") -> str:
        result = run_checker(SCRIPT, str(root))
        self.assertEqual(result.returncode, 0, combined_output(result))
        self.assertTrue(
            result.stdout.startswith(f"{outcome}:"),
            combined_output(result),
        )
        if expected:
            self.assertIn(expected, result.stdout)
        return result.stdout

    def assert_blocked(self, root: Path, expected: str) -> None:
        result = run_checker(SCRIPT, str(root))
        self.assertEqual(result.returncode, 1, combined_output(result))
        self.assertIn("BLOCKED:", combined_output(result))
        self.assertIn(expected, combined_output(result))

    @staticmethod
    def copy_example(root: Path) -> Path:
        copied = root / "onboarding-db"
        shutil.copytree(EXAMPLE, copied)
        return copied

    @staticmethod
    def add_visual_manifest(root: Path, **overrides: str) -> None:
        source_relative = "03-flows/durable.workflow.json"
        render_relative = "03-flows/durable.html"
        source = root / source_relative
        render = root / render_relative
        source.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "diagram_type": "workflow",
                    "meta": {"output": render.name},
                    "nodes": [],
                    "edges": [],
                },
                sort_keys=True,
            ),
            encoding="utf-8",
        )
        render.write_text("<!doctype html><title>durable</title>", encoding="utf-8")
        values = {
            "diagram_id": "D-DURABLE",
            "evidence": "`internal/order/handler.go#Create`",
            "source": source_relative,
            "render": render_relative,
            "type": "workflow",
            "source_digest": hashlib.sha256(source.read_bytes()).hexdigest(),
            "render_digest": hashlib.sha256(render.read_bytes()).hexdigest(),
            "generator": "archify@1.0.0",
            "validation": "validate=pass; check=pass",
            "status": "current",
        }
        values.update(overrides)
        manifest = """

## Diagram Artifact Manifest

Visual Manifest Contract: source-render-v1

| Diagram ID | Evidence References | Source Definition | Render | Type | Source SHA-256 | Render SHA-256 | Generator | Validation Evidence | Status |
|---|---|---|---|---|---|---|---|---|---|
| {diagram_id} | {evidence} | {source} | {render} | {type} | {source_digest} | {render_digest} | {generator} | {validation} | {status} |

Representation: archify-source-render
""".format(**values)
        flow = root / "03-flows/order-payment.md"
        flow.write_text(flow.read_text(encoding="utf-8") + manifest, encoding="utf-8")

    def test_planned_example_is_current(self) -> None:
        self.assert_outcome(EXAMPLE, "CURRENT", "1 planned, 0 deferred")

    def test_inventory_reads_selection_and_reason_in_the_full_template(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            graph = copied / "08-review/evidence-graph.md"
            original = graph.read_text(encoding="utf-8")
            deferred = Path(temp) / "deferred"
            shutil.copytree(FIXTURES / "valid-deferred", deferred)
            row = next(line for line in original.splitlines() if line.startswith("| CF-"))
            prefix = row.split("| planned |")[0]
            reason = "impact=缺少撤销说明；missing=渠道回调；next=核对测试记录"
            for selection, why, confidence, status, detail in (
                ("deferred", reason, "high", "CURRENT", "0 planned, 1 deferred"),
                ("deferred", "", reason, "CHANGED", "deferred flow missing impact"),
                ("", "planned", "high", "CHANGED", "core flow selection"),
                ("planned", "deferred", "high", "CURRENT", "1 planned, 0 deferred"),
            ):
                with self.subTest(selection=selection, reason=why):
                    replacement = f"{prefix}| {selection} | {why} | {confidence} |"
                    text = original.replace(row, replacement)
                    if selection == "deferred":
                        (deferred / "evidence-graph.md").write_text(
                            text.replace("CF-ORDER-PAYMENT", "CF-REFUND"), encoding="utf-8")
                        self.assert_outcome(deferred, status, detail)
                    else:
                        graph.write_text(text, encoding="utf-8")
                        self.assert_outcome(copied, status, detail)

    def test_slice_evidence_is_bound_to_the_named_columns_and_its_flow(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            flow = copied / "03-flows/order-payment.md"
            original = flow.read_text(encoding="utf-8")
            row = next(line for line in original.splitlines() if "/S07 | branch" in line)
            action = "conditional cancel competes with late webhook"
            for old, new, detail in (
                ("covered", "blocked", "slice is not covered"),
                ("`internal/order/cancel.go#Run`", "", "symbol/config evidence"),
                ("D-STATE, D-RECOVERY", "", "slice missing Diagram ID"),
                ("§9", "", "slice missing document section"),
                ("CF-ORDER-PAYMENT/S07", "", "missing required slice"),
                ("| CF-ORDER-PAYMENT |", "| CF-OTHER |", "missing required slice"),
            ):
                with self.subTest(field=old):
                    wrong = row.replace(old, new).replace(action, old.strip(" |"))
                    flow.write_text(original.replace(row, wrong), encoding="utf-8")
                    self.assert_outcome(copied, "CHANGED", detail)
            stray = row.replace("CF-ORDER-PAYMENT/S07", "CF-ORDER-PAYMENT/S08")
            for replacement, detail in (
                (row + "\n" + row.replace("covered", "blocked"), "duplicate"),
                (stray + "\n\n| Note | Detail |\n|---|---|\n" + row, "missing required slice"),
            ):
                with self.subTest(detail=detail):
                    flow.write_text(original.replace(row, replacement), encoding="utf-8")
                    self.assert_outcome(copied, "CHANGED", detail)

    def test_duplicate_inventory_and_ambiguous_columns_are_reviewable(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            graph = copied / "08-review/evidence-graph.md"
            text = graph.read_text(encoding="utf-8")
            row = next(line for line in text.splitlines() if line.startswith("| CF-"))
            graph.write_text(text.replace(row, row + "\n" + row), encoding="utf-8")
            self.assert_outcome(copied, "CHANGED", "duplicate")
            graph.write_text(text.replace("| Selection Reason |", "| Selection |"), encoding="utf-8")
            self.assert_outcome(copied, "CHANGED", "duplicate")
            graph.write_text(text.replace("订单支付闭环", r"订单\|支付闭环"), encoding="utf-8")
            self.assert_outcome(copied, "CURRENT")

    def test_full_and_compact_coverage_tables_share_the_same_contract(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            flow = copied / "03-flows/order-payment.md"
            original = flow.read_text(encoding="utf-8")
            old = original.split("## 2. Flow Slice Coverage\n\n")[1].split("\n\n")[0]
            header, _, *rows = old.splitlines()
            full = (ROOT / "templates/onboarding-db/flow.md").read_text(encoding="utf-8")
            compact = (FIXTURES / "invalid-missing-recovery/flow.md").read_text(encoding="utf-8")
            for source in (full, compact):
                target = next(line for line in source.splitlines() if "| Slice ID |" in line)
                columns = [name.strip() for name in target.strip("|").split("|")]
                revised = [target, "|" + "---|" * len(columns)]
                keys = [name.strip() for name in header.strip("|").split("|")]
                for row in rows:
                    values = dict(zip(keys, row.strip("|").split("|"), strict=True))
                    revised.append("|" + "|".join(values.get(name, "checked") for name in columns) + "|")
                flow.write_text(original.replace(old, "\n".join(revised)), encoding="utf-8")
                self.assert_outcome(copied, "CURRENT", "1 planned")

    def test_tasks_cannot_borrow_a_slice_from_notes_or_another_flow(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            tasks = copied / "onboarding-tasks.md"
            original = tasks.read_text(encoding="utf-8")
            key = "CF-ORDER-PAYMENT/S07"
            other = "| Flow ID | Required Slice IDs |\n|---|---|\n| CF-OTHER | " + key + " |"
            for stray in ("Note: " + key, other):
                with self.subTest(stray=stray):
                    tasks.write_text(original.replace(key, "") + "\n" + stray + "\n", encoding="utf-8")
                    self.assert_outcome(copied, "CHANGED", "missing " + key + " in onboarding-tasks.md")

    def test_required_slices_cannot_drift_in_either_direction_or_across_flows(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            self.add_second_flow(copied)
            for artifact, key in (("onboarding-tasks.md", "CF-ORDER-PAYMENT/S08"),
                                  ("onboarding-tasks.md", "CF-ORDER-PAYMENT-ALT/S01"),
                                  ("onboarding-spec.md", "CF-ORDER-PAYMENT-ALT/S01")):
                with self.subTest(artifact=artifact, key=key):
                    path = copied / artifact
                    original = path.read_text(encoding="utf-8")
                    path.write_text(original.replace("/S07 |", f"/S07, {key} |", 1), encoding="utf-8")
                    output = self.assert_outcome(copied, "CHANGED", key)
                    self.assertIn("CF-ORDER-PAYMENT | slice |", output)
                    path.write_text(original, encoding="utf-8")

    def test_declared_flow_documents_must_resolve_to_their_own_flow_after_split(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            self.add_second_flow(copied)
            self.split_flow(copied, "order-payment")
            current = "03-flows/order-payment/README.md"
            for artifact, column in (("onboarding-spec.md", "Planned Document"),
                                     ("onboarding-spec.md", "Planned Path"),
                                     ("onboarding-tasks.md", "Output"),
                                     ("coverage-matrix.md", "Doc Path")):
                path = copied / artifact
                original = path.read_text(encoding="utf-8")
                header, rows = original.split(f"| {column} |", 1)
                for target in ("03-flows/order-payment.md", "03-flows/alternate.md",
                               "03-flow/order-payment/README.md", "03-flows/order-payment/README.mdd",
                               "03-flows/order-payment/README"):
                    with self.subTest(artifact=artifact, column=column, target=target):
                        path.write_text(header + f"| {column} |" + rows.replace(current, target, 1),
                                        encoding="utf-8")
                        output = self.assert_outcome(copied, "CHANGED", target)
                        self.assertIn(f"CF-ORDER-PAYMENT | flow-path | {artifact}", output)
                path.write_text(header + f"| {column} |" + rows.replace(f"`{current}`", "", 1),
                                encoding="utf-8")
                self.assert_outcome(copied, "CURRENT")
                path.write_text(original, encoding="utf-8")

    def test_stale_flow_status_is_visible_even_if_the_last_review_passed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            self.add_second_flow(copied)
            matrix = copied / "coverage-matrix.md"
            original = matrix.read_text(encoding="utf-8")
            for status in ("stale", "needs-refresh"):
                with self.subTest(status=status):
                    matrix.write_text(original.replace("newcomer-ready", status, 1), encoding="utf-8")
                    output = self.assert_outcome(copied, "CHANGED", "CF-ORDER-PAYMENT | declared-status |")
                    self.assertIn(status, output)
                    self.assertNotIn("CF-ORDER-PAYMENT-ALT", output)
            compact = original.split("| Topic |")[0] + (
                "| Topic | Type | Status |\n|---|---|---|\n| CF-ORDER-PAYMENT | flow | stale |\n")
            matrix.write_text(compact, encoding="utf-8")
            self.assert_outcome(copied, "CHANGED", "flow status is stale")

    def test_compact_slices_without_path_columns_can_span_task_batches(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            (copied / "03-flows/order-payment.md").rename(copied / "flow.md")
            key = "CF-ORDER-PAYMENT"
            slices = [f"{key}/S{i:02d}" for i in range(1, 8)]

            def table(items):
                return ("| Required Slice IDs | Flow ID |\n|---|---|\n"
                        f"| {', '.join(items)} | `{key}` |\n")

            (copied / "onboarding-spec.md").write_text(table(slices), encoding="utf-8")
            (copied / "onboarding-tasks.md").write_text(
                "## Batch 1\n\n" + table(slices[:4]) + "\n## Batch 2\n\n" + table(slices[4:]), encoding="utf-8")
            matrix = copied / "coverage-matrix.md"
            matrix.write_text(matrix.read_text(encoding="utf-8").split("| Topic |")[0], encoding="utf-8")
            self.assert_outcome(copied, "CURRENT", "1 planned")

    def test_split_page_locators_and_stale_status_stay_scoped_to_the_flow(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            detail = self.split_flow(copied, "order-payment")
            matrix = copied / "coverage-matrix.md"
            text = matrix.read_text(encoding="utf-8").replace(
                "| CF-ORDER-PAYMENT | flow | `03-flows/order-payment/README.md` |",
                f"| 订单支付 | flow | {detail.relative_to(copied).as_posix()} |")
            text += "| 支付服务 | module | `02-modules/payments.md` | 3 | stale | logs | check logs |\n"
            matrix.write_text(text, encoding="utf-8")
            self.assert_outcome(copied, "CURRENT")
            matrix.write_text(text.replace("newcomer-ready", "stale"), encoding="utf-8")
            self.assert_outcome(copied, "CHANGED", "CF-ORDER-PAYMENT | declared-status |")

    def test_missing_flow_page_cannot_hide_behind_a_human_topic(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            self.add_second_flow(copied)
            self.split_flow(copied, "order-payment")
            matrix = copied / "coverage-matrix.md"
            text = matrix.read_text(encoding="utf-8").replace(
                "| CF-ORDER-PAYMENT | flow | `03-flows/order-payment/README.md` |",
                "| 订单支付 | flow | `03-flows/order-payment.md` |")
            for status in ("newcomer-ready", "stale", "needs-refresh"):
                with self.subTest(status=status):
                    matrix.write_text(text.replace("newcomer-ready", status, 1), encoding="utf-8")
                    output = self.assert_outcome(copied, "CHANGED", "03-flows/order-payment.md")
                    self.assertIn("订单支付", output)
                    self.assertNotIn("CF-ORDER-PAYMENT-ALT", output)
                    if status != "newcomer-ready":
                        self.assertIn(f"flow status is {status}", output)

    def test_misspelled_flow_directory_is_not_an_omitted_locator(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            matrix = copied / "coverage-matrix.md"
            original = matrix.read_text(encoding="utf-8")
            for wrong in ("03-flow/order-payment.md", "03-flows/order-payment.m d"):
                for topic in ("CF-ORDER-PAYMENT", "订单支付"):
                    matrix.write_text(original.replace(
                        "| CF-ORDER-PAYMENT | flow | `03-flows/order-payment.md` |",
                        f"| {topic} | flow | `{wrong}` |"), encoding="utf-8")
                    output = self.assert_outcome(copied, "CHANGED", wrong)
                    self.assertIn(f"{topic} | flow-path | coverage-matrix.md Doc Path", output)

    def test_supporting_pages_and_unwritten_plans_do_not_claim_core_coverage(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            (copied / "03-flows/help.md").write_text("# 帮助入口\n", encoding="utf-8")
            with (copied / "coverage-matrix.md").open("a", encoding="utf-8") as matrix:
                matrix.write("| 帮助入口 | flow | 03-flows/help.md | 4 | newcomer-ready | none | none |\n"
                             "| 对账 | flow | 03-flows/audit.md | | planned | 日志 | 补全 |\n"
                             "| 通知 | module | 02-modules/notify.md | | stale | 日志 | 复查 |\n")
            self.assert_outcome(copied, "CURRENT")

    def test_escaping_declared_flow_path_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            tasks = copied / "onboarding-tasks.md"
            tasks.write_text(tasks.read_text(encoding="utf-8").replace(
                "03-flows/order-payment.md", "../other/03-flows/order-payment.md"), encoding="utf-8")
            self.assert_blocked(copied, "escapes owning root")

    @staticmethod
    def split_flow(root: Path, name: str) -> Path:
        folder = root / "03-flows" / name
        folder.mkdir()
        old = folder.with_suffix(".md")
        index, diagrams = old.read_text(encoding="utf-8").split("## 3.", 1)
        (folder / "README.md").write_text(index, encoding="utf-8")
        detail = folder / "details.md"
        detail.write_text("## 3." + diagrams, encoding="utf-8")
        old.unlink()
        for doc in ("onboarding-spec.md", "onboarding-tasks.md", "coverage-matrix.md"):
            path = root / doc
            path.write_text(path.read_text(encoding="utf-8").replace(
                old.name, name + "/README.md"), encoding="utf-8")
        return detail

    def test_split_flows_with_matching_filenames_keep_local_diagram_and_section_owners(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            self.add_second_flow(copied)
            first = self.split_flow(copied, "order-payment")
            second = self.split_flow(copied, "alternate")
            self.assert_outcome(copied, "CURRENT", "2 planned")
            stale = first.with_name("old-diagram.md")
            stale.write_text("## 1. Old diagram\n- Diagram ID: D-RECOVERY\n", encoding="utf-8")
            self.assert_outcome(copied, "CHANGED", "duplicate diagram definition")
            stale.unlink()
            first.write_text(first.read_text(encoding="utf-8").replace(
                "Timeline — D-RECOVERY", "Timeline").replace("## 9.", "## 99."), encoding="utf-8")
            with second.open("a", encoding="utf-8") as handle:
                handle.write("\n## Also see CF-ORDER-PAYMENT and D-RECOVERY\n")
            output = self.assert_outcome(copied, "CHANGED", "missing diagram definition: D-RECOVERY")
            self.assertIn("missing document section: CF-ORDER-PAYMENT/S07 -> §9", output)

    def test_flat_companion_can_identify_its_owner_without_borrowing_example_data(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            flow = copied / "03-flows/order-payment.md"
            index, diagrams = flow.read_text(encoding="utf-8").split("## 3.", 1)
            flow.write_text(index, encoding="utf-8")
            detail = flow.with_name("payment-details.md")
            detail.write_text("# Flow: CF-ORDER-PAYMENT\n\n## 3." + diagrams, encoding="utf-8")
            self.assert_outcome(copied, "CURRENT")
            # A quoted example contains the full missing declaration but is not this flow's evidence.
            detail.write_text("Flow ID: CF-ORDER-PAYMENT\n\n~~~~md\n## 3." + diagrams + "\n~~~~\n",
                              encoding="utf-8")
            self.assert_outcome(copied, "CHANGED", "missing diagram definition")

    def test_nested_links_and_duplicate_slices_cannot_hide_behind_a_valid_flat_flow(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            folder = copied / "03-flows/nested/child"
            folder.mkdir(parents=True)
            flat = copied / "03-flows/order-payment.md"
            stale = folder / "README.md"
            shutil.copyfile(flat, stale)
            with self.subTest("duplicate"):
                self.assert_outcome(copied, "CHANGED", "duplicate")
            stale.unlink()
            for linked in (flat, Path(temp), folder / "missing"):
                with self.subTest(linked=linked):
                    try:
                        stale.symlink_to(linked, target_is_directory=linked.is_dir())
                    except OSError as error:
                        self.skipTest(f"host denies symlink creation: {error}")
                    try:
                        self.assert_blocked(copied, "unsafe local path is a symlink")
                    finally:
                        stale.unlink()

    @staticmethod
    def add_second_flow(root: Path) -> Path:
        def alternate(text: str) -> str:
            return (text.replace("CF-ORDER-PAYMENT", "CF-ORDER-PAYMENT-ALT")
                    .replace("order-payment.md", "alternate.md")
                    .replace("D-", "D-ALT-"))

        for name in ("08-review/evidence-graph.md", "onboarding-spec.md",
                     "onboarding-tasks.md", "coverage-matrix.md", "batch-review.md"):
            path = root / name
            lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
            path.write_text("".join(
                line + alternate(line) if line.startswith("|") and "CF-ORDER-PAYMENT" in line else line
                for line in lines
            ), encoding="utf-8")
        flow = root / "03-flows/order-payment.md"
        other = root / "03-flows/alternate.md"
        other.write_text(alternate(flow.read_text(encoding="utf-8")), encoding="utf-8")
        return other

    def test_two_flows_keep_their_own_diagram_requirements_and_findings(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            other = self.add_second_flow(copied)
            self.assert_outcome(copied, "CURRENT", "2 planned, 0 deferred")
            other.write_text(other.read_text(encoding="utf-8").replace(
                "Timeline — D-ALT-RECOVERY", "Timeline — D-ALT-RECOVERY-OLD"
            ), encoding="utf-8")
            self.add_visual_manifest(copied, diagram_id="D-ALT-RECOVERY")
            output = self.assert_outcome(copied, "CHANGED", "1 objective finding")
            self.assertIn("CF-ORDER-PAYMENT-ALT | diagram-id | missing diagram definition: D-ALT-RECOVERY", output)

    def test_single_flow_does_not_inherit_a_module_diagram(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            with (copied / "onboarding-spec.md").open("a", encoding="utf-8") as spec:
                spec.write("| Auth | `02-modules/auth.md` | yes | auth | D-AUTH | none | none | none | none | none |\n")
            self.assert_outcome(copied, "CURRENT", "1 planned, 0 deferred")

    def test_single_flow_keeps_unscoped_requirements_and_uses_exact_ids(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            tasks = copied / "onboarding-tasks.md"
            tasks.write_text(tasks.read_text(encoding="utf-8").replace("/S07", "/S070")
                             + "\nRequired Diagram IDs: D-EXTRA\n", encoding="utf-8")
            flow = copied / "03-flows/order-payment.md"
            flow.write_text(flow.read_text(encoding="utf-8").replace("/S07", "/S070")
                            .replace("Timeline — D-RECOVERY", "Timeline — D-RECOVERY-OLD"), encoding="utf-8")
            output = self.assert_outcome(copied, "CHANGED", "missing diagram definition: D-EXTRA")
            self.assertIn("missing CF-ORDER-PAYMENT/S07 in onboarding-tasks.md", output)
            self.assertIn("missing required slice: CF-ORDER-PAYMENT/S07", output)
            self.assertIn("missing diagram definition: D-RECOVERY", output)

    def test_flow_cross_reference_cannot_replace_missing_flow_or_gate(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            other = self.add_second_flow(copied)
            with other.open("a", encoding="utf-8") as handle:
                handle.write("\nSee also CF-ORDER-PAYMENT.\n")
            (copied / "03-flows/order-payment.md").unlink()
            review = copied / "batch-review.md"
            review.write_text(review.read_text(encoding="utf-8").replace(
                "## Completeness Hard Gate", "## Notes about the Completeness Hard Gate"
            ), encoding="utf-8")
            output = self.assert_outcome(copied, "CHANGED", "missing flow document: CF-ORDER-PAYMENT\n")
            self.assertIn("CF-ORDER-PAYMENT | declared-gate | missing Completeness Hard Gate in batch-review.md", output)

    def test_topic_rows_and_other_flow_ids_cannot_satisfy_a_gate(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            path = copied / "coverage-matrix.md"
            original = path.read_text(encoding="utf-8")
            topic = "\n| Topic | Status |\n|---|---|\n| CF-ORDER-PAYMENT | newcomer-ready |\n\n"
            path.write_text(topic + original, encoding="utf-8")
            self.assert_outcome(copied, "CURRENT", "1 planned")
            path.write_text(topic.replace("newcomer-ready", "PASS")
                            + original.replace("CF-ORDER-PAYMENT", "CF-ORDER-PAYMENT-ALT"),
                            encoding="utf-8")
            self.assert_outcome(copied, "CHANGED", "missing gate row in coverage-matrix.md")
            path.write_text(original.replace("| PASS | keep evidence current |", "| FAIL | PASS |"),
                            encoding="utf-8")
            self.assert_outcome(copied, "CHANGED", "not PASS for CF-ORDER-PAYMENT")

    def test_gate_slices_must_belong_to_the_declared_flow_plan(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            self.add_second_flow(copied)
            for name in ("coverage-matrix.md", "batch-review.md"):
                path = copied / name
                original = path.read_text(encoding="utf-8")
                for key in ("CF-ORDER-PAYMENT-ALT/S07", "CF-ORDER-PAYMENT/S08"):
                    with self.subTest(artifact=name, key=key):
                        path.write_text(original.replace("CF-ORDER-PAYMENT/S07", key, 1), encoding="utf-8")
                        output = self.assert_outcome(copied, "CHANGED", key)
                        self.assertIn("CF-ORDER-PAYMENT | declared-gate |", output)
                        self.assertIn(name, output)
                path.write_text(original, encoding="utf-8")

    def test_pass_requires_no_explicit_missing_slice_or_negative_gate_fact(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            for name in ("coverage-matrix.md", "batch-review.md"):
                path = copied / name
                baseline = path.read_text(encoding="utf-8")
                for old, new in (
                    ("| none | yes | PASS |", "| `CF-ORDER-PAYMENT/S07` | yes | PASS |"),
                    ("| none | yes | PASS |", "| none | no | PASS |"),
                    ("| critical | yes |", "| critical | no |"),
                ):
                    with self.subTest(name=name, conflict=new):
                        self.assertIn(old, baseline)
                        path.write_text(baseline.replace(old, new, 1), encoding="utf-8")
                        output = self.assert_outcome(copied, "CHANGED", "contradicts PASS")
                        self.assertIn(name, output)
                path.write_text(baseline, encoding="utf-8")

    def test_compact_gates_and_reviewed_slice_subsets_remain_valid(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            gate = "## Completeness Hard Gate\n\n"
            (copied / "coverage-matrix.md").write_text(
                gate + "| Flow ID | Result |\n|---|---|\n| CF-ORDER-PAYMENT | PASS |\n", encoding="utf-8")
            (copied / "batch-review.md").write_text(
                gate + "| Result | Required Slice IDs | Flow ID |\n|---|---|---|\n"
                "| PASS | `CF-ORDER-PAYMENT/S07` | CF-ORDER-PAYMENT |\n", encoding="utf-8")
            self.assert_outcome(copied, "CURRENT")

    def test_evidence_graph_cannot_cross_a_directory_link(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            review = copied / "08-review"
            outside = Path(temp) / "outside"
            review.rename(outside)
            try:
                review.symlink_to(outside, target_is_directory=True)
            except OSError as error:
                self.skipTest(f"host denies symlink creation: {error}")
            self.assert_blocked(copied, "unsafe local path is a symlink")
            (outside / "evidence-graph.md").unlink()
            (copied / "evidence-graph.md").write_text("# Fallback\n", encoding="utf-8")
            self.assert_blocked(copied, "unsafe local path is a symlink")

    def test_explicit_spec_selections_must_agree_with_the_graph(self) -> None:
        for source, before, after in (
            (FIXTURES / "valid-deferred", "deferred", "planned"),
            (EXAMPLE, "planned", "deferred"),
            (EXAMPLE, "planned", "pending"),
        ):
            with self.subTest(selection=after), tempfile.TemporaryDirectory() as temp:
                root = Path(temp) / "onboarding-db"
                shutil.copytree(source, root)
                spec = root / "onboarding-spec.md"
                body = spec.read_text(encoding="utf-8")
                self.assertIn(f"| {before} |", body)
                spec.write_text(body.replace(f"| {before} |", f"| {after} |", 1), encoding="utf-8")
                self.assert_outcome(root, "CHANGED", "Selection disagrees")

    def test_empty_selection_table_is_not_a_compact_slice_plan(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = self.copy_example(Path(temp))
            spec = root / "onboarding-spec.md"
            body = spec.read_text(encoding="utf-8")
            row = next(line for line in body.splitlines() if "| planned |" in line)
            key = "CF-ORDER-PAYMENT"
            for replacement in ("", row.replace(key, "")):
                with self.subTest(replacement=replacement):
                    spec.write_text(body.replace(row, replacement), encoding="utf-8")
                    self.assert_outcome(root, "CHANGED", f"missing selection for {key}")
            spec.write_text(body.replace(row, row + "\n" + row.replace(key, "")), encoding="utf-8")
            self.assert_outcome(root, "CHANGED", "missing selection Flow ID")
            # Omitted selection tables are still supported, even with a quoted example.
            compact = body[body.index("## Flow Slice Plan"):]
            spec.write_text(compact + "\n```md\n| Flow ID | Selection |\n|---|---|\n```\n",
                            encoding="utf-8")
            self.assert_outcome(root, "CURRENT")

    def test_core_inventory_takes_precedence_over_conflicting_projection_rows(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = self.copy_example(Path(temp))
            self.add_second_flow(root)
            for name in ("onboarding-spec.md", "coverage-matrix.md", "batch-review.md"):
                path = root / name
                source = path.read_text(encoding="utf-8")
                with self.subTest(name=name):
                    path.write_text(source.replace("| critical |", "| important |", 1), encoding="utf-8")
                    self.assert_outcome(root, "CHANGED", "Criticality disagrees")
                path.write_text(source, encoding="utf-8")
            spec = root / "onboarding-spec.md"
            source = spec.read_text(encoding="utf-8")
            # A remaining path or slice plan is not a selection decision.
            spec.write_text(source.replace("CF-ORDER-PAYMENT |", "CF-OTHER |", 1), encoding="utf-8")
            self.assert_outcome(root, "CHANGED", "missing selection for CF-ORDER-PAYMENT")

    def test_reasoned_deferred_flow_is_current(self) -> None:
        self.assert_outcome(
            FIXTURES / "valid-deferred", "CURRENT", "0 planned, 1 deferred"
        )

    def test_missing_recovery_slice_is_changed(self) -> None:
        self.assert_outcome(
            FIXTURES / "invalid-missing-recovery",
            "CHANGED",
            "missing required slice: CF-ORDER-PAYMENT/S07",
        )

    def test_detached_diagram_trace_is_changed(self) -> None:
        self.assert_outcome(
            FIXTURES / "invalid-detached-trace",
            "CHANGED",
            "missing diagram definition: D-RECOVERY",
        )

    def test_no_recognizable_onboarding_scope_is_not_applicable(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "notes.md").write_text("# unrelated notes\n", encoding="utf-8")
            self.assert_outcome(root, "NOT_APPLICABLE", "recognizable")

    def test_dangling_recognizable_onboarding_symlink_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            link = root / "evidence-graph.md"
            try:
                link.symlink_to("missing-evidence-graph.md")
            except OSError as error:
                self.skipTest(f"host denies symlink creation: {error}")
            self.assert_blocked(root, "unsafe local path is a symlink")

    def test_equivalent_non_english_direction_heading_is_not_a_hard_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            flow = copied / "03-flows/order-payment.md"
            text = flow.read_text(encoding="utf-8")
            flow.write_text(
                text.replace("| Claim | File / Symbol | Direction |", "| Claim | File / Symbol | 调用与数据方向 |"),
                encoding="utf-8",
            )
            self.assert_outcome(copied, "CURRENT", "1 planned, 0 deferred")

    def test_self_declared_covered_and_pass_do_not_replace_objective_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            flow = copied / "03-flows/order-payment.md"
            text = flow.read_text(encoding="utf-8")
            flow.write_text(
                text.replace(
                    "`internal/order/handler.go#Create` | D-BOUNDARY",
                    "handler create claim without a symbol locator | D-BOUNDARY",
                    1,
                ),
                encoding="utf-8",
            )
            output = self.assert_outcome(copied, "CHANGED", "symbol/config evidence")
            self.assertIn("covered", flow.read_text(encoding="utf-8"))
            self.assertIn("PASS", (copied / "coverage-matrix.md").read_text(encoding="utf-8"))
            self.assertIn("CF-ORDER-PAYMENT/S01", output)

    def test_each_declared_durable_diagram_requires_its_own_manifest_row(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = self.copy_example(Path(temp))
            self.add_visual_manifest(root, diagram_id="D-SEQUENCE")
            flow = root / "03-flows/order-payment.md"
            page = flow.read_text(encoding="utf-8")
            marker = "Representation: archify-source-render"
            flow.write_text(page.replace(marker, "图表说明（" + marker + "）"), encoding="utf-8")
            self.assert_outcome(root, "CURRENT")
            original = page.replace(marker, "")
            # Use the template's per-diagram fields alongside existing heading IDs.
            mixed = original.replace(
                "Boundary — D-BOUNDARY",
                "Boundary\n\n- Diagram ID：`D-BOUNDARY`\n- Representation: embedded-mermaid",
            ).replace("Machine — D-STATE", "Machine — D-STATE\n\n- Representation: embedded-ascii").replace(
                "Sequence — D-SEQUENCE",
                "Sequence\n\n- Diagram ID：D-SEQUENCE\n- Representation: archify-source-render",
            )
            flow.write_text(mixed, encoding="utf-8")
            self.assert_outcome(root, "CURRENT")
            for old, missing in (("embedded-mermaid", "D-BOUNDARY"), ("embedded-ascii", "D-STATE")):
                with self.subTest(missing=missing):
                    flow.write_text(mixed.replace(old, "archify-source-render"), encoding="utf-8")
                    output = self.assert_outcome(root, "CHANGED", missing)
                    self.assertIn("visual-manifest", output)
                    self.assertNotIn("D-SEQUENCE", output)

    def test_safe_per_flow_defects_are_accumulated_as_changed_facts(self) -> None:
        cases = {
            "missing-diagram-id": {"diagram_id": "none"},
            "missing-source-and-render-fields": {"source": "", "render": ""},
            "missing-source": {"source": "03-flows/missing.workflow.json"},
            "missing-render": {"render": "03-flows/missing.html"},
            "stale-source-digest": {"source_digest": "0" * 64},
            "stale-render-digest": {"render_digest": "0" * 64},
            "missing-evidence-reference": {"evidence": "none"},
        }
        for name, overrides in cases.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                copied = self.copy_example(Path(temp))
                self.add_visual_manifest(copied, **overrides)
                self.assert_outcome(
                    copied,
                    "CHANGED",
                    "D-DURABLE" if name != "missing-diagram-id" else "Diagram ID",
                )

        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            flow = copied / "03-flows/order-payment.md"
            flow.write_text(
                flow.read_text(encoding="utf-8").replace("| §3 | covered |", "| §99 | covered |", 1),
                encoding="utf-8",
            )
            self.assert_outcome(copied, "CHANGED", "missing document section")

        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            flow = copied / "03-flows/order-payment.md"
            flow.write_text(
                flow.read_text(encoding="utf-8").replace(
                    "Example trace:", "TODO replace with observed trace. Example trace:", 1
                ),
                encoding="utf-8",
            )
            self.assert_outcome(copied, "CHANGED", "unresolved placeholder")

    def test_missing_root_and_ambiguous_or_escaping_visual_authority_are_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            self.assert_blocked(Path(temp) / "missing", "onboarding root")

        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            self.add_visual_manifest(
                copied,
                render="03-flows/durable.workflow.json",
            )
            self.assert_blocked(copied, "source definition and render must differ")

        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            self.add_visual_manifest(copied, source="../outside.workflow.json")
            self.assert_blocked(copied, "escapes owning root")

        with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryDirectory() as outside:
            copied = self.copy_example(Path(temp))
            external = Path(outside) / "outside.workflow.json"
            external.write_text("{}", encoding="utf-8")
            link = copied / "03-flows/linked.workflow.json"
            try:
                link.symlink_to(external)
            except OSError as error:
                self.skipTest(f"host denies symlink creation: {error}")
            self.add_visual_manifest(copied, source="03-flows/linked.workflow.json")
            self.assert_blocked(copied, "unsafe local path is a symlink")

    @unittest.skipIf(os.name == "nt", "POSIX permission bits are not portable to Windows")
    def test_unreadable_visual_member_is_blocked_without_a_traceback(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            self.add_visual_manifest(copied)
            for name in ("durable.workflow.json", "durable.html"):
                with self.subTest(member=name):
                    member = copied / "03-flows" / name
                    member.chmod(0)
                    try:
                        if os.access(member, os.R_OK):
                            self.skipTest("current host privileges bypass file permission bits")
                        result = run_checker(SCRIPT, str(copied))
                        self.assertEqual(result.returncode, 1, combined_output(result))
                        self.assertTrue(result.stderr.startswith("BLOCKED:"), combined_output(result))
                        self.assertIn("D-DURABLE", result.stderr)
                        self.assertIn(name, result.stderr)
                        self.assertIn("unreadable", result.stderr)
                        self.assertNotIn("Traceback", combined_output(result))
                    finally:
                        member.chmod(0o600)

    @unittest.skipIf(os.name == "nt", "POSIX permission bits are not portable to Windows")
    def test_unreadable_onboarding_root_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            copied.chmod(0)
            try:
                result = run_checker(SCRIPT, str(copied))
                if result.returncode == 0:
                    self.skipTest("current host privileges bypass directory permission bits")
                self.assertEqual(result.returncode, 1, combined_output(result))
                self.assertIn("BLOCKED:", combined_output(result))
                self.assertIn("unreadable", combined_output(result))
            finally:
                copied.chmod(0o700)

    def test_bom_and_crlf_are_supported(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            copied = self.copy_example(Path(temp))
            for path in copied.rglob("*.md"):
                text = path.read_text(encoding="utf-8")
                path.write_bytes(("\ufeff" + text.replace("\n", "\r\n")).encode("utf-8"))
            self.assert_outcome(copied, "CURRENT", "1 planned, 0 deferred")


if __name__ == "__main__":
    unittest.main()
