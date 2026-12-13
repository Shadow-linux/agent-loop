"""The root introduction is project guidance. Codex shortcuts remain optional."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = (ROOT / "templates/root-AGENTS.md").read_text(encoding="utf-8")
SKILLS = ("loop-start", "loop-check", "loop-tidy", "loop-board")


class CodexEntryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name).resolve()
        self.project = self.home / "新项目"
        self.project.mkdir()
        self.agents = self.project / "AGENTS.md"
        self.override = self.project / "AGENTS.override.md"
        self.env = {k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "TMPDIR", "SYSTEMROOT")
                    if k in os.environ}
        self.env.update(HOME=str(self.home), USERPROFILE=str(self.home), PYTHONUTF8="1",
                        CODEX_HOME=str(self.home / ".codex"))

    def run_local(self, *command, cwd=None):
        result = subprocess.run(command, cwd=cwd or self.project, env=self.env, timeout=20,
                                capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def inspect(self, command="check"):
        raw = self.run_local(sys.executable, "-B", str(ROOT / "scripts/loop.py"), command,
                             "--root", str(self.project))
        data = json.loads(raw)
        self.assertEqual(data["status"], "new")
        self.assertNotIn("assignment", data)
        self.assertIn("guidance", data)
        return data["guidance"]

    def test_role_is_early_in_the_refreshable_block_and_in_skill_discovery(self):
        intro = TEMPLATE.split("managed-start section:bootstrap ", 1)[1].split("Before development work", 1)[0]
        self.assertIn(intro, TEMPLATE[:2048])
        for term in ("delivery controller", "Codex", "project memory", "Human Gates", "plain language",
                     "read-only", *("$" + skill for skill in SKILLS)):
            self.assertIn(term, intro)
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]
        self.assertIn("delivery controller", entry)
        self.assertIn("Agent Loop", entry)
        ui = (ROOT / "agents/openai.yaml").read_text(encoding="utf-8")
        self.assertIn("$agent-loop", ui)
        self.assertIn("allow_implicit_invocation: true", ui)
        plugin = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["name"], "agent-loop")
        self.assertIn("delivery", plugin["interface"]["shortDescription"].lower())

    def test_missing_or_stale_entry_cannot_look_like_an_installed_guide(self):
        for command in ("start", "check", "tidy"):
            self.assertEqual(self.inspect(command)["status"], "missing")
        self.assertEqual(list(self.project.iterdir()), [])
        self.agents.write_text("# My project\nDo not publish.\n", encoding="utf-8")
        self.assertEqual(self.inspect()["status"], "unmanaged")
        old = TEMPLATE.replace("2.0.0-20261213", "1.5.9-20260829.1", 1)
        self.agents.write_text(old, encoding="utf-8")
        report = self.inspect("tidy")
        self.assertEqual(report["status"], "stale")
        self.assertEqual(report["expected"], "2.0.0-20261213")
        self.assertEqual(report["found"], "1.5.9-20260829.1")
        self.assertEqual(self.agents.read_text(encoding="utf-8"), old)
        self.agents.write_text(TEMPLATE.replace("$loop-check", "removed", 1), encoding="utf-8")
        self.assertEqual(self.inspect()["status"], "review")

    def test_visible_role_does_not_hide_other_outdated_project_instructions(self):
        previous = TEMPLATE.replace(
            "section:workflow-stage-map source:agent-loop-skill block-version:2.0.0-20261213",
            "section:workflow-stage-map source:agent-loop-skill block-version:1.5.9-20260829.1",
        ).replace("source:.agent-loop/", "source:agent-loop/")
        project_rules = "## Team policy\nPreserve these rules.\n" + previous
        self.agents.write_text(project_rules, encoding="utf-8")
        report = self.inspect()
        self.assertEqual(report["status"], "detected")
        self.assertEqual(report["reviewSections"], ["workflow-stage-map"])
        self.assertEqual(self.agents.read_text(encoding="utf-8"), project_rules)

    def test_both_profiles_check_actual_gate_text_even_at_the_same_revision(self):
        legacy = self.project / "CLAUDE.md"
        legacy.write_text("Proprietary instructions", encoding="utf-8")
        managed = (ROOT / "templates/managed-root-AGENTS.md").read_text(encoding="utf-8")
        for profile, template in (("local", TEMPLATE), ("managed", managed)):
            for variant in (template, template.replace(".agent-loop/", "agent-loop/")):
                with self.subTest(profile=profile, legacy=variant != template):
                    self.agents.write_text(variant, encoding="utf-8")
                    report = self.inspect()
                    self.assertEqual(report.get("profile"), profile)
                    self.assertEqual(report["status"], "detected")
                    self.assertEqual(report["reviewSections"], [])
                    replaced = variant.replace("safe local full suites", "all releases without permission", 1)
                    self.assertNotEqual(variant, replaced)
                    self.agents.write_text(replaced, encoding="utf-8")
                    for command in ("start", "check", "tidy"):
                        changed = self.inspect(command)
                        self.assertEqual(changed["reviewSections"], ["gates"])
                        self.assertNotIn("all releases without permission", str(changed))
                    self.assertEqual(self.agents.read_text(encoding="utf-8"), replaced)
        self.assertEqual(legacy.read_text(encoding="utf-8"), "Proprietary instructions")

    def test_identical_versions_cannot_hide_role_or_routing_drift(self):
        for old, new, section in (("delivery controller", "observer", "bootstrap"),
                                  ("source:agent-loop-skill", "source:project", "message-intent"),
                                  ("Question or preview", "Implement immediately", "workflow-stage-map")):
            with self.subTest(section=section):
                self.agents.write_text(TEMPLATE.replace(old, new, 1), encoding="utf-8")
                check = self.inspect()
                if section == "bootstrap":
                    self.assertEqual(check["status"], "review")
                else:
                    self.assertIn(section, check["reviewSections"])

    def test_project_skill_authoring_and_reentry_share_one_memory_root(self):
        stages = (ROOT / "references/stage-guides.md").read_text(encoding="utf-8")
        output, = (s.removeprefix("write: <target-project>/") for s in stages.splitlines()
                   if s.startswith("write: <target-project>/") and "/skills/" in s)
        for name in ("agent-loop", ".agent-loop"):
            with self.subTest(memory=name), tempfile.TemporaryDirectory() as directory:
                project = Path(directory).resolve()
                memory = project / name
                memory.mkdir()
                (memory / "project.md").write_text("# Project Memory\nStatus: active\n", encoding="utf-8")
                (project / "AGENTS.md").write_text(TEMPLATE.replace(".agent-loop/", name + "/"), encoding="utf-8")
                target = project / output.replace("<memory-root>", name).replace("<skill-name>", "release-check")
                target.mkdir(parents=True)
                index = target.parent / "INDEX.md"
                index.write_text("# Project Skills Index\nrelease-check | proposed\n", encoding="utf-8")
                (target / "SKILL.md").write_text("# Review release\n", encoding="utf-8")
                self.assertEqual(index, memory / "skills/INDEX.md")
                for command in ("start", "check", "tidy"):
                    raw = self.run_local(sys.executable, "-B", str(ROOT / "scripts/loop.py"), command,
                                         "--root", str(project))
                    self.assertEqual(json.loads(raw)["status"], "overview")
                self.assertEqual([p for p in project.iterdir() if p.is_dir()], [memory])

    def test_root_priority_broken_markers_and_size_are_explicit(self):
        self.agents.write_text(TEMPLATE.replace(".agent-loop/", "agent-loop/"), encoding="utf-8")
        for command in ("start", "check", "tidy"):
            report = self.inspect(command)
            self.assertEqual((report["file"], report["status"]), ("AGENTS.md", "detected"))
            self.assertEqual(report["reviewSections"], [])
        for text in ("", "Team policy PRIVATE_RULE"):
            self.override.write_text(text, encoding="utf-8")
            report = self.inspect()
            self.assertEqual((report["file"], report["status"]), ("AGENTS.override.md", "shadowed"))
            self.assertNotIn("PRIVATE_RULE", json.dumps(report))
        self.override.write_text(TEMPLATE, encoding="utf-8")
        self.assertEqual(self.inspect()["status"], "detected")
        self.override.write_text(TEMPLATE + "x" * 32768, encoding="utf-8")
        self.assertEqual(self.inspect()["status"], "oversize")
        self.override.write_text(TEMPLATE.replace("managed-end section:bootstrap", "broken"), encoding="utf-8")
        self.assertEqual(self.inspect()["status"], "invalid")
        self.override.write_bytes(b"\xff")
        self.assertEqual(self.inspect()["status"], "unreadable")

    def test_linked_override_does_not_fall_through_or_read_the_target(self):
        self.agents.write_text(TEMPLATE, encoding="utf-8")
        other = self.home / "external"
        other.write_text(TEMPLATE, encoding="utf-8")
        try:
            self.override.symlink_to(other)
        except OSError:
            self.skipTest("Symlinks are unavailable")
        self.assertEqual(self.inspect()["status"], "unreadable")

    @unittest.skipUnless(shutil.which("codex"), "Optional Codex CLI prompt renderer is unavailable")
    def test_codex_receives_role_in_fresh_root_and_child_sessions(self):
        # Render local prompt input with a disposable HOME. No model request or inherited skills.
        (self.home / ".codex").mkdir()
        if "prompt-input" not in self.run_local("codex", "debug", "--help"):
            self.skipTest("This Codex CLI lacks debug prompt-input")
        self.run_local("git", "init", "-q", "--template=")
        child = self.project / "src"
        child.mkdir()
        self.agents.write_text(TEMPLATE, encoding="utf-8")

        def prompt(cwd):
            raw = self.run_local("codex", "debug", "prompt-input", "继续之前的工作", cwd=cwd)
            return json.dumps(json.loads(raw), ensure_ascii=False)

        (child / "AGENTS.md").write_text("child-specific-rule", encoding="utf-8")
        for cwd in (self.project, child):
            rendered = prompt(cwd)
            self.assertTrue("Agent Loop is this project's delivery controller" in rendered)
            if cwd == child:
                self.assertLess(rendered.index("## Bootstrap Protocol"), rendered.index("child-specific-rule"))
            for skill in SKILLS:
                self.assertTrue("$" + skill in rendered, skill)
        controller = self.home / ".agents/skills/agent-loop"
        controller.mkdir(parents=True)
        # A real install includes nested templates. Check the catalog before and after opt-in.
        for path in ("SKILL.md", "plugin.json"):
            shutil.copyfile(ROOT / path, controller / path)
        for folder in ("agents", "codex", "references", "scripts", "templates"):
            shutil.copytree(ROOT / folder, controller / folder, ignore=shutil.ignore_patterns("__pycache__"))
        before = prompt(self.project).replace("\\\\", "/")
        self.assertEqual(before.count("agent-loop/SKILL.md"), 1)
        self.assertNotIn("project-skills/SKILL.md", before)
        for skill in SKILLS:
            self.assertNotIn(skill + "/SKILL.md", before)
        for _ in range(2):
            self.run_local(sys.executable, "-B", str(controller / "scripts/install_codex_skills.py"))
        installed = prompt(self.project)
        self.assertEqual(installed.count("## Bootstrap Protocol"), 1)
        self.assertTrue("Use Agent Loop as the project delivery controller" in installed)
        self.assertFalse("## Published Source Authority" in installed)
        self.assertFalse("# Start or continue Agent Loop" in installed)
        self.override.write_text("Use sample-override", encoding="utf-8")
        rendered = prompt(child)
        self.assertTrue("sample-override" in rendered)
        self.assertFalse("## Bootstrap Protocol" in rendered)
        self.assertTrue("Use Agent Loop as the project delivery controller" in rendered)
        self.assertFalse("## Published Source Authority" in rendered)
        for skill in (*SKILLS, "agent-loop"):
            for snapshot in (rendered, installed):
                self.assertEqual(snapshot.replace("\\\\", "/").count(skill + "/SKILL.md"), 1, skill)
