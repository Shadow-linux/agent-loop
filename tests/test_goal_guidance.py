"""The short primary controller selects work. Older rules are scoped to their owner."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class GoalGuidanceTests(unittest.TestCase):
    def test_changed_checks_and_competing_owners_route_to_scoped_recovery(self):
        for path in ("references/design.md", "references/runtime.md", "references/work.md",
                     "references/project-guidance.md", "templates/root-AGENTS.md",
                     "references/validation-scenarios.md", "Usage.md"):
            with self.subTest(path=path):
                body = read(path)
                for signal in ("`revise`", "`conflictingWork`"):
                    self.assertIn(signal, body)
        for path in ("references/autonomous-delivery.md", "Usage.md"):
            with self.subTest(path=path):
                body = read(path)
                self.assertIn("--retire-ticket", body)
                self.assertIn("`restored`", body)

    def test_local_verification_and_human_authority_agree_across_entrypoints(self):
        for path in ("SKILL.md", "references/design.md", "references/runtime.md", "references/work.md",
                     "references/managed-controller.md", "references/managed-design.md",
                     "references/managed-runtime.md", "references/project-guidance.md",
                     "references/managed-project-guidance.md", "templates/root-AGENTS.md",
                     "templates/managed-root-AGENTS.md", "codex/loop-start/SKILL.template.md"):
            with self.subTest(path=path):
                body = read(path)
                self.assertIn("safe local", body.lower())
                self.assertRegex(body.lower(), r"(?:full suites?|full validation)")
                self.assertNotRegex(body.lower(), r"(?:get separate authority for a full suite|"
                                    r"newly proposed full suite needs|one matching approval covers one run)")
        for path in ("references/design.md", "references/managed-runtime.md", "templates/root-AGENTS.md",
                     "templates/managed-root-AGENTS.md", "references/submit-and-integrate.md"):
            with self.subTest(path=path):
                body = read(path).lower()
                for rule in ("one decision", "explicit", "independent", "tag", "push", "release"):
                    self.assertIn(rule, body)
        worker = read("scripts/delivery_host.py")
        self.assertIn("本次派发范围", worker)
        self.assertNotIn("执行未经确认的全量测试", worker)

    def test_normal_submit_asks_only_for_uncovered_decisions(self):
        guide = read("references/submit-and-integrate.md")
        options = guide.split("## Submit Options\n")[1].split("\n## ")[0]
        checks = guide.split("## Normal Submit Required Checks\n")[1].split("\n## ")[0]
        confirmation = guide.split("## Normal Submit Confirmation\n")[1].split("\n## ")[0]
        checklist = read("references/workflow-checklists.md").split("## Submit / Integrate\n")[1].split("\n## ")[0]
        stage = read("references/stage-guides.md").split("## Submit / Integrate\n")[1].split("\n## ")[0]
        self.assertNotIn("has not explicitly requested commit/PR/merge", stage)
        self.assertIn("Default to `prepare only` when no submit action is specified", stage)
        self.assertIn("Push alone", stage)
        self.assertIn("Release alone", stage)
        for section, prompt in ((options, "Ask the human which submit action they want"),
                                (checks, "Ask human confirmation for the exact submit action"),
                                (confirmation, "ask again for the exact submit action"),
                                (checklist, "Ask human which action to take")):
            with self.subTest(prompt=prompt):
                self.assertNotIn(prompt, section)
        self.assertIn("Default to `prepare only` when no submit action is specified", options)
        self.assertIn("authorizes entry into normal Submit / Integrate only", confirmation)
        self.assertIn("one lightweight Commit Confirmation", confirmation)
        self.assertIn("explicitly accepted an itemized plan", confirmation)
        self.assertIn("target or input falls outside the approved boundary", confirmation)
        self.assertIn("tag creation, tag push and default branch updates", confirmation)
        self.assertIn("stop dependent later rows", confirmation)
        for section in (confirmation, checklist, stage):
            self.assertIn("Do not ask again for a covered action", section)
            self.assertIn("Ask only for the missing or changed decision", section)

    def test_new_goals_look_up_project_methods_before_generic_fallback(self):
        for path in ("references/design.md", "references/runtime.md", "references/project-guidance.md",
                     "templates/root-AGENTS.md", "references/validation-scenarios.md"):
            with self.subTest(path=path):
                body = read(path)
                self.assertIn("skills/INDEX.md", body)
                self.assertIn("project-skills.md", body)
                self.assertIn("project-skill-drift", body)
        runtime = read("references/runtime.md")
        self.assertLess(runtime.index("skills/INDEX.md"), runtime.index("5. **New goal.**"))
        for term in ("active", "manifest", "index-absent", "no-active-match", "Execution Gate"):
            self.assertIn(term, runtime)
        self.assertIn("skills/INDEX.md", read("codex/loop-start/SKILL.template.md"))

    def test_owner_retains_verification_limits_and_repair_decisions(self):
        host = read("scripts/delivery_host.py")
        self.assertNotIn("包括确有要求的全量验证和修复后复验", host)
        self.assertIn("限次检查由主管执行", host)
        rules = read("references/autonomous-delivery.md")
        for term in ("failure_review", "owner_required", "repair_candidate", "Next Suggested Action",
                     "step", "per-run limits"):
            self.assertIn(term, rules)

    def test_codex_is_the_only_validated_host_and_shortcuts_are_optional(self):
        for path, claim in (("README.md", "Codex is the only supported Agent host"),
                            ("Usage.md", "仅正式适配 Codex")):
            with self.subTest(path=path):
                doc = read(path)
                self.assertIn(claim, doc)
                self.assertIn("--global --skill agent-loop --agent codex --yes", doc)
                self.assertIn("scripts/install_codex_skills.py", doc)
                for command in ("start", "check", "tidy", "board"):
                    self.assertIn("$loop-" + command, doc)

    def test_formal_knowledge_base_requests_keep_their_two_authorizations(self):
        for path in ("SKILL.md", "references/runtime.md", "templates/root-AGENTS.md",
                     "references/project-guidance.md", "codex/loop-start/SKILL.template.md"):
            with self.subTest(path=path):
                text = read(path)
                self.assertIn("onboarding-db", text)
                self.assertIn("managed-controller.md", text)
        for term in ("Spec", "Tasks Full Execution", "onboarding-db"):
            self.assertIn(term, read("references/runtime.md"))

    def test_the_release_has_one_public_version_and_two_synchronized_profiles(self):
        import json
        version = json.loads(read("plugin.json"))["version"]
        self.assertEqual(version, "2.0.0")
        for filename in ("SKILL.md", "references/managed-controller.md"):
            self.assertIn(f"\nVersion: {version}\n", read(filename))
        for filename, count in (("templates/root-AGENTS.md", 6), ("templates/managed-root-AGENTS.md", 13)):
            self.assertEqual(re.findall(r"block-version:(\S+)", read(filename)), [version + "-20261213"] * count)
        for filename in ("README.md", "Usage.md"):
            self.assertIn("stable-v" + version, read(filename))
        self.assertIn(f"## {version} — 2026-12-13", read("CHANGELOG.md"))

    def test_default_entry_is_small_and_does_not_pull_managed_stages_into_every_request(self):
        skill, runtime = read("SKILL.md"), read("references/runtime.md")
        self.assertLess(len((skill + runtime).encode()), 12 * 1024)
        self.assertLess(len(read("templates/root-AGENTS.md").encode()), 8 * 1024)
        self.assertIn("Do not start delivery from conversation history alone", skill)
        self.assertIn("Do not load these for ordinary new work", skill)
        self.assertIn("no new files beyond the requested work and its tests", skill)
        for term in ("Stage Helper Capability Scan", "Before every stage", "load all references"):
            self.assertNotIn(term, skill + runtime)
        headings = re.findall(r"^\d+\. \*\*(.*?)\.\*\*", runtime, re.M)
        self.assertEqual(headings, ["Questions and plans", "Safety and ownership", "Special operations",
                                    "Resume", "New goal"])
        for term in ("Do not require project adoption", "a Gate 1 or Gate 2 re-approval",
                     "Never demand that the user provide a task list", "no task becomes done without current",
                     "pending actions", "continue the current outcome"):
            self.assertIn(term.casefold(), runtime.casefold())
        for path in ("stage-guides", "workflow-checklists"):
            self.assertIn("managed-controller.md", read(f"references/{path}.md")[:480])

    def test_every_managed_and_ordinary_link_resolves_relative_to_its_source(self):
        for path in ("SKILL.md", "references/runtime.md", "references/design.md", "references/work.md",
                     "references/project-guidance.md", "references/managed-controller.md", "references/memory.md"):
            for link in re.findall(r"\]\(([^) #]+)(?:#[^)]*)?\)", read(path)):
                if "://" not in link:
                    self.assertTrue(((ROOT / path).parent / link).is_file(), (path, link))

    def test_templates_and_shortcuts_share_primary_routes_without_implied_authority(self):
        template = read("templates/root-AGENTS.md")
        for guide in ("runtime", "design", "work", "memory", "managed-controller", "project-guidance"):
            self.assertIn(f"references/{guide}.md", template)
        for guide in ("SKILL.md", "references/runtime.md", "references/design.md", "references/project-guidance.md"):
            self.assertIn("fail closed and route to Recovery", read(guide))
        for term in ("Delivery Contract", "creation", "acceptance", "breaking changes", "commit", "push", "PR",
                     "merge", "release", "publish", "pause", "close", "reopen", "submit"):
            self.assertIn(term, template)
        start = read("codex/loop-start/SKILL.template.md")
        for term in ("work.next", "current", "start --plan -", "references/work.md", "references/managed-controller.md"):
            self.assertIn(term, start)
        for path in ("codex/loop-check/SKILL.template.md", "codex/loop-tidy/SKILL.template.md"):
            self.assertIn("read-only", read(path))
            self.assertNotIn("--goal", read(path))
        self.assertEqual({p.name for p in (ROOT / "codex").glob("loop-*") if p.is_dir()},
                         {"loop-start", "loop-check", "loop-tidy", "loop-board"})

    def test_examples_and_handoff_rules_agree_across_interfaces(self):
        memory = read("references/memory.md")
        work = read("references/work.md")
        for term in ("observation", "replaces", "retire", "scope", "evidence", "reconcile", "uses"):
            self.assertIn(term, memory)
        for term in ("recheck", "reverify", "never runs or proves a test", "actual files", "review",
                     "artifacts", "code", "media", "drift"):
            self.assertIn(term, work)
        for path in ("README.md", "Usage.md"):
            doc = read(path)
            self.assertIn("examples/local_delivery.py", doc)
            self.assertIn("$loop-start", doc)
            self.assertIn("--media", doc)
        for signal in ("Goal delivery in Codex", "Project memory after handoff", "Managed profile scenarios"):
            self.assertIn(signal, read("references/validation-scenarios.md"))
