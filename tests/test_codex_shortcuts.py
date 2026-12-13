"""Exercise the opt-in Codex installer without touching any real skill home."""

import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODES = ("start", "check", "tidy", "board")


class CodexShortcutTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.dest = self.home / "自定义 skills"
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                        CODEX_HOME=str(self.home / ".codex"), PYTHONUTF8="1")

    def install(self, *, default=False, source=ROOT, success=True):
        command = [sys.executable, "-B", str(source / "scripts/install_codex_skills.py")]
        if not default:
            command.extend(["--dest", str(self.dest)])
        result = subprocess.run(command, cwd=self.home, env=self.env, encoding="utf-8",
                                capture_output=True, timeout=15)
        self.assertEqual(result.returncode == 0, success, result.stderr + result.stdout)
        return result.stderr

    def test_only_the_controller_is_discoverable_before_opt_in(self):
        for folder in ("templates", "codex", "examples"):
            self.assertEqual(list((ROOT / folder).rglob("SKILL.md")), [], folder)
        self.assertTrue((ROOT / "templates/project-skills/SKILL.template.md").is_file())
        for mode in MODES:
            self.assertTrue((ROOT / ("codex/loop-" + mode) / "SKILL.template.md").is_file())

    def test_default_install_routes_each_shortcut_to_its_own_checkout(self):
        directory = self.home / ".agents/skills"
        stale = directory / "agent-loop/SKILL.md"
        stale.parent.mkdir(parents=True)
        stale.write_bytes(b"older controller")
        self.install(default=True)
        self.assertEqual(stale.read_bytes(), b"older controller")
        self.assertEqual({p.name for p in directory.iterdir()},
                         {"agent-loop", *("loop-" + mode for mode in MODES)})
        for mode in MODES:
            name = "loop-" + mode
            with self.subTest(name=name):
                body = (directory / name / "SKILL.md").read_text(encoding="utf-8")
                ui = (directory / name / "agents/openai.yaml").read_text(encoding="utf-8")
                self.assertIn(f"\nname: {name}\n", body)
                self.assertIn("$" + name, ui)
                self.assertFalse(any(unicodedata.category(c) == "Cf" for c in body + ui))
                self.assertNotIn("../../", body)
                for relative in ("SKILL.md", "scripts/loop.py"):
                    self.assertIn((ROOT / relative).as_posix(), body)
                    self.assertTrue((ROOT / relative).is_file())
                commands = [shlex.split(line) for line in body.splitlines()
                            if line.startswith("python3 ")]
                expected = [["python3", "-B", "$LOOP", mode, "--root", "$PROJECT"]]
                if mode == "start":
                    expected.append(["python3", "-B", "$LOOP", "board", "--if-present",
                                     "--root", "$PROJECT"])
                    for reference in ("runtime", "design", "work", "memory", "managed-controller",
                                      "autonomous-delivery", "project-guidance"):
                        self.assertIn((ROOT / f"references/{reference}.md").as_posix(), body)
                    self.assertIn("Human Gate", body)
                else:
                    self.assertLess(body.index("scripts/loop.py"), body.index("SKILL.md"))
                self.assertEqual(commands, expected)

    def test_repeat_is_a_noop_and_relocation_updates_only_managed_files(self):
        self.install()
        page = self.dest / "loop-start/SKILL.md"
        personal = self.dest / "loop-start/personal.txt"
        personal.write_bytes(b"personal")
        before = page.stat().st_mtime_ns
        self.install()
        self.assertEqual(page.stat().st_mtime_ns, before)
        moved = self.home / "项目 $A's checkout"
        shutil.copytree(ROOT / "codex", moved / "codex")
        shutil.copyfile(ROOT / "SKILL.md", moved / "SKILL.md")
        for folder in ("scripts", "references", "templates"):
            shutil.copytree(ROOT / folder, moved / folder, ignore=shutil.ignore_patterns("__pycache__", "root-AGENTS.md"))
        self.assertIn("root-AGENTS.md", self.install(source=moved, success=False))
        self.assertEqual(page.stat().st_mtime_ns, before)
        shutil.copyfile(ROOT / "templates/root-AGENTS.md", moved / "templates/root-AGENTS.md")
        missing = moved / "scripts/legacy.py"
        missing.unlink()
        self.assertIn("legacy.py", self.install(source=moved, success=False))
        shutil.copyfile(ROOT / "scripts/legacy.py", missing)
        for path in ("references/onboarding-knowledge-base.md", "references/project-skills.md", "scripts/delivery_host.py",
                     "scripts/check-feature-context.py", "scripts/feature_authority_support.py",
                     "scripts/requirement_product_support.py", "scripts/check-root-agents-blocks.py",
                     "scripts/deliver.py", "templates/delivery-console.html"):
            with self.subTest(path=path):
                (moved / path).unlink()
                self.assertIn(Path(path).name, self.install(source=moved, success=False))
                self.assertEqual(page.stat().st_mtime_ns, before)
                shutil.copyfile(ROOT / path, moved / path)
        self.install(source=moved)
        project = self.home / "目标目录"
        project.mkdir()
        subprocess.run([sys.executable, "-B", str(moved / "scripts/loop.py"), "start", "--root", str(project)],
                       env=self.env, cwd=project, capture_output=True, check=True, timeout=20)
        for mode in MODES:
            body = (self.dest / f"loop-{mode}/SKILL.md").read_text(encoding="utf-8")
            self.assertIn((moved / "scripts/loop.py").as_posix(), body)
            self.assertNotIn(ROOT.as_posix(), body)
        self.assertEqual(personal.read_bytes(), b"personal")
        self.assertFalse((self.home / ".agents").exists())

    def test_collision_has_no_partial_install(self):
        own = self.dest / "loop-board/SKILL.md"
        own.parent.mkdir(parents=True)
        own.write_bytes(b"own skill")
        self.assertIn("loop-board", self.install(success=False))
        self.assertEqual(list(self.dest.iterdir()), [own.parent])
        self.assertEqual(own.read_bytes(), b"own skill")

    def test_locally_edited_files_survive_reinstall(self):
        self.install()
        page = self.dest / "loop-check/agents/openai.yaml"
        page.write_bytes(b"my edits")
        self.assertIn("loop-check", self.install(success=False))
        self.assertEqual(page.read_bytes(), b"my edits")

    def test_linked_destination_and_nested_paths_are_refused(self):
        outside = self.home / "outside"
        outside.mkdir()
        try:
            self.dest.symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        self.install(success=False)
        self.assertEqual(list(outside.iterdir()), [])
        self.dest.unlink()
        self.install()
        for suffix in ("agents/openai.yaml", "agents", ""):
            path = self.dest / "loop-tidy" / suffix
            saved = outside / path.name
            path.rename(saved)
            path.symlink_to(saved, target_is_directory=saved.is_dir())
            self.assertIn("loop-tidy", self.install(success=False))
            self.assertTrue(path.is_symlink())
            path.unlink()
            saved.rename(path)


if __name__ == "__main__":
    unittest.main()
