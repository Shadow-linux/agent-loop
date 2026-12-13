"""The execution adapter stays inside the existing Feature controller."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


class DeliveryGuidanceTests(unittest.TestCase):
    def test_recovery_and_push_require_the_same_evidence_across_entrypoints(self):
        for path in ("templates/root-AGENTS.md", "templates/managed-root-AGENTS.md",
                     "references/project-guidance.md", "references/managed-project-guidance.md",
                     "references/runtime.md", "references/managed-runtime.md",
                     "references/memory-reconciliation.md", "references/validation-scenarios.md"):
            with self.subTest(path=path):
                doc = read(path)
                if path.startswith("templates/"):
                    self.assertIn("restored audit still blocks work", doc)
                    self.assertIn("verified resolution clears only that conflict", doc)
                    self.assertIn("confirmed remote/ref", doc)
                else:
                    self.assertIn("已恢复", doc)
                    self.assertIn("已解决", doc)
        delivery = read("references/autonomous-delivery.md")
        self.assertIn("--resolve-deferred", delivery)
        self.assertIn("--resolve-deferred", read("references/validation-scenarios.md"))
        for phrase in ("Strict Mode", "Close Record", "frozen detail", "blocked/reconcile", "original failure"):
            self.assertIn(phrase, delivery)

    def test_execution_surfaces_reach_the_same_reference(self):
        for path in ("references/managed-controller.md", "references/managed-runtime.md", "references/managed-design.md",
                     "references/stage-guides.md", "references/workflow-checklists.md",
                     "references/managed-project-guidance.md", "references/validation-scenarios.md",
                     "templates/managed-root-AGENTS.md", "README.md", "Usage.md"):
            with self.subTest(path=path):
                self.assertIn("autonomous-delivery.md", read(path))

    def test_existing_gateways_and_user_ownership_are_preserved(self):
        root = read("templates/managed-root-AGENTS.md")
        block = root.split("## Workflow Gateway Map")[1].split("<!-- agent-loop:managed-end")[0]
        self.assertIn("Feature Auto-Loop", block)
        self.assertIn("references/autonomous-delivery.md", block)
        self.assertNotIn("deliver.py", block)
        self.assertEqual(root.count("section:workflow-stage-map source:agent-loop-skill block-version:2.0.0-20261213"), 1)
        self.assertEqual(root.count("section:bootstrap source:.agent-loop/project.md block-version:2.0.0-20261213"), 1)
        self.assertEqual(root.count("block-version:2.0.0-20261213"), 13)
        self.assertIn("## Unreleased", read("CHANGELOG.md"))

    def test_definition_drift_precedes_execution_changes_and_submission_failure_wins(self):
        for source in ("references/managed-runtime.md", "references/managed-design.md",
                       "references/managed-controller.md", "references/managed-project-guidance.md",
                       "references/stage-guides.md", "references/workflow-checklists.md",
                       "references/validation-scenarios.md", "templates/managed-root-AGENTS.md"):
            with self.subTest(source=source):
                self.assertIn("Gate 1 before Gate 2", read(source))
        stage = read("references/stage-guides.md")
        self.assertNotIn("Otherwise, if work remains, recommend the next task/story.", stage)
        self.assertIn("if submit succeeded and work remains", stage)
        self.assertIn("If submit failed or is blocked, recommend exactly one unblock stage.", stage)
        self.assertIn("submit succeeded and work remains", read("references/submit-and-integrate.md"))
        self.assertNotIn("a new or mismatched Story repeats Gate 2", read("references/validation-scenarios.md"))
        self.assertNotIn("A new Story/Product Slice/Acceptance, Human-gated Task", read("references/managed-runtime.md"))

    def test_owner_reconciles_real_failures_and_obsolete_tickets(self):
        guide = read("references/autonomous-delivery.md")
        for term in ("Strict Mode", "package-only", "pending ticket", "competing local",
                     "`review` with `Currentness: stale`", "blocked repair"):
            with self.subTest(term=term):
                self.assertIn(term, guide)
        for term in ("failure_review", "environment-restored", "restored", "--retire-ticket",
                     "Controller.drive", "failure", "recheck", "ticket", "explicit"):
            self.assertIn(term, guide)
        self.assertNotIn("restored", read("scripts/delivery_host.py").split("FIELDS = {")[1].split("SCHEMA =")[0])

    def test_outcome_format_and_old_project_compatibility(self):
        self.assertIn("- [AC1] [US1]", read("templates/spec.md"))
        self.assertIn("Acceptance: AC1, AC2", read("templates/tasks.md"))
        self.assertTrue((ROOT / "references/autonomous-delivery.md").is_file())
        ref = read("references/autonomous-delivery.md")
        for rule in ("Feature Auto-Loop", "Task Auto-Run", "Gate 2", "CURRENT",
                     "ready-for-review", "Final Review", "Existing Test Obligation",
                     "within-approved-boundary", "Delivery Contract", "--grant-ref",
                     "--report -", "resume", "--replace", "--html", "recheck", "deferred"):
            self.assertIn(rule, ref)
        for path in set(re.findall(r"\b(?:scripts|templates|references)/[A-Za-z0-9_./-]+\.(?:py|html|md)\b", ref)):
            self.assertTrue((ROOT / path).is_file(), path)

    def test_scenarios_cover_gaps_retries_and_reentry(self):
        scenarios = read("references/validation-scenarios.md")
        self.assertIn("## 6b-1. Autonomous delivery", scenarios)
        section = scenarios.partition("## 6b-1. Autonomous delivery")[2].partition("\n## ")[0]
        for word in ("AC2", "ticket", "budget", "recheck", "ready-for-review", "Human Gate"):
            self.assertIn(word, section)

    def test_adapter_retains_proof_first_and_owner_dispositions(self):
        guide = read("references/autonomous-delivery.md")
        for word in ("current failure-matched", "API/UI", "N/A", "owner_required", "--rebind-profile",
                     "review-freshness", "rejected-as-unsupported", "fresh-review-required",
                     "Scope Removal", "Prior Status", "Unblock Route", "Stage Helper Resolutions"):
            self.assertIn(word, guide)
        stages = read("references/stage-guides.md").partition("## Verify\n")[2].partition("\n## ")[0]
        self.assertIn("repeated same failure raises the tier one step", stages)
        self.assertNotIn("a repeated failure, weak Test Oracle discovery", stages)
        self.assertIn("weak Test Oracle", stages)
        routing = read("scripts/delivery_host.py")
        self.assertIn("API/UI", routing)
        self.assertIn("N/A", routing)
