from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

INTENT_FAMILIES = (
    "Chat, Requirements Discussion, already-defined ordinary non-Bug change, "
    "explicit Bug/follow-up, Feature Request, Operational Support, Project Skill, "
    "Archive/Rehydrate, Memory Reconciliation, proposal/deferred, and lifecycle requests"
)

DUAL_ROOT_RULE = (
    "If both `.agent-loop/` and legacy `agent-loop/` exist, fail closed and route to Recovery."
)


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def between(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]


class ProjectGuidanceConsistencyTests(unittest.TestCase):
    def test_ordinary_and_managed_codex_entry_do_not_require_other_clients(self) -> None:
        for name in ("managed-controller", "managed-project-guidance", "project-guidance",
                     "project-entry-scan", "stage-guides", "workflow-checklists", "validation-scenarios"):
            with self.subTest(name=name):
                text = read("references/" + name + ".md")
                self.assertIn("`CLAUDE.md` is optional", text)
                for stale in ("if either is missing or stale", "if `CLAUDE.md` is missing, include",
                              "Root `AGENTS.md` and `CLAUDE.md` are default",
                              "CLAUDE.md status = points-to-AGENTS | created-pointer | human-deferred",
                              "keeps required release validation separately confirmed"):
                    self.assertNotIn(stale, text)

    def test_root_should_contain_matches_stale_intent_contract(self) -> None:
        guidance = read("references/managed-project-guidance.md")
        stale_contract = between(
            guidance,
            "`AGENTS.md` is stale when any of these are missing or contradicted:",
            "`CLAUDE.md` is stale when",
        )
        should_contain = between(
            guidance,
            "## Root `AGENTS.md` Should Contain",
            "## Root `AGENTS.md` Should Not Contain",
        )

        self.assertIn(INTENT_FAMILIES, stale_contract)
        self.assertIn(INTENT_FAMILIES, should_contain)
        for delegated_detail in (
            "Brainstorm / Clarify",
            "Concept Foundation Gate",
            "suggest requirement `Delivery Phases`",
            "do not edit `requirement.md`",
        ):
            self.assertNotIn(delegated_detail, should_contain)

    def test_dual_memory_roots_fail_closed_in_controller_sources(self) -> None:
        for path in (
            "references/managed-controller.md",
            "references/managed-runtime.md",
            "references/managed-design.md",
            "references/managed-project-guidance.md",
        ):
            with self.subTest(path=path):
                self.assertIn(DUAL_ROOT_RULE, read(path))


if __name__ == "__main__":
    unittest.main()
