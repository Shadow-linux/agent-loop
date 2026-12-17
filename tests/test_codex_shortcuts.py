"""Exercise the opt-in Codex installer without touching any real skill home."""

import os
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1] / "skills/agent-loop"
MODES = ("start", "check", "tidy", "board", "team")


class CodexShortcutTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.dest = self.home / "自定义 skills"
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                        CODEX_HOME=str(self.home / ".codex"), PYTHONUTF8="1")

    def invoke(self, *, default=False, source=ROOT, success=True, check=False, cwd=None):
        command = [sys.executable, "-B", str(source / "scripts/install_codex_skills.py")]
        if not default:
            command.extend(["--dest", str(self.dest)])
        if check:
            command.append("--check")
        result = subprocess.run(command, cwd=cwd or self.home, env=self.env, encoding="utf-8",
                                capture_output=True, timeout=15)
        self.assertEqual(result.returncode == 0, success, result.stderr + result.stdout)
        return result

    def install(self, **options):
        return self.invoke(**options).stderr

    def test_preview_and_install_describe_real_commands_without_editing_project(self):
        original = self.home / "AGENTS.md"
        original.write_bytes(b"team rules\r\n")
        before = self.invoke(check=True).stdout
        self.assertFalse(self.dest.exists())
        self.assertIn(f"有 {len(MODES)} 个入口可安装或更新", before)
        self.assertIn("install_codex_skills.py", before)
        after = self.invoke().stdout
        current = self.invoke(check=True).stdout
        self.assertNotEqual(before, current)
        for name in ("agent-loop", *("loop-" + mode for mode in MODES)):
            self.assertIn("$" + name, after)
            self.assertIn("$" + name, current)
        self.assertIn("AGENTS.md", after)
        self.assertEqual(original.read_bytes(), b"team rules\r\n")
        self.assertFalse((self.home / ".agent-loop").exists())

    def test_parallel_skill_homes_report_both_paths_before_any_install(self):
        self.env["CODEX_HOME"] = str(self.home / "alternate-codex")
        roots = [self.home / ".agents/skills", self.home / "alternate-codex/skills"]
        for folder in roots:
            path = folder / "agent-loop/SKILL.md"
            path.parent.mkdir(parents=True)
            path.write_text("local", encoding="utf-8")
        for preview in (True, False):
            result = self.invoke(default=True, check=preview, success=False)
            for folder in roots:
                self.assertIn(str(folder), result.stderr)
                self.assertEqual(list(folder.iterdir()), [folder / "agent-loop"])
                self.assertEqual((folder / "agent-loop/SKILL.md").read_bytes(), b"local")

    def test_a_second_shortcut_in_the_old_home_is_not_shadowed(self):
        own = self.home / ".codex/skills/loop-tidy/SKILL.md"
        own.parent.mkdir(parents=True)
        own.write_bytes(b"custom shortcut")
        self.assertIn("loop-tidy", self.install(default=True, success=False))
        self.assertEqual(own.read_bytes(), b"custom shortcut")
        self.assertFalse((self.home / ".agents").exists())

    def test_renamed_or_nested_project_skills_are_not_shadowed_from_a_subdirectory(self):
        project = self.home / "team"
        cwd = project / "src"
        cwd.mkdir(parents=True)
        (project / ".git").write_text("gitdir: ignored", encoding="utf-8")
        for base, subpath, name in (
            (project, "alias", "agent-loop"),
            (project, "tools/loop-check", "loop-check"),
            (cwd, "other", "loop-board"),
            (self.home, "team-tools/audit", "loop-tidy"),
        ):
            with self.subTest(name=name):
                path = base / ".agents/skills" / subpath / "SKILL.md"
                path.parent.mkdir(parents=True, exist_ok=True)
                content = f'---\nname: "{name}"\ndescription: Local example\n---\n'
                path.write_text(content, encoding="utf-8")
                for preview in (True, False):
                    self.assertIn(str(path.parent), self.install(cwd=cwd, check=preview, success=False))
                    self.assertFalse(self.dest.exists())
                self.assertEqual(path.read_text(encoding="utf-8"), content)
                path.unlink()
        unrelated = project / ".agents/skills/alias/SKILL.md"
        unrelated.write_text("---\nname: other\n---\nname: loop-check\n", encoding="utf-8")
        self.install(cwd=cwd, check=True)
        self.assertFalse(self.dest.exists())

    def test_user_skill_names_after_long_headers_or_in_yaml_blocks_are_not_shadowed(self):
        local = self.home / ".agents/skills/custom/SKILL.md"
        local.parent.mkdir(parents=True)
        for header in ("# Local skill docs\n" * 270 + "name: loop-tidy",
                       "name: >-\n  loop-check", "name: |-\n    loop-start",
                       'name: " loop-team "', "name: ' loop-team  ' # personal",
                       'name: !!str loop-team', 'name: &command loop-team',
                       r'name: "loop-\u0074eam"',
                       'name:\n  "loop-start"', "name:\n  'loop-tidy'",
                       "name:\n  loop-check # local", "name:\n  # local\n  agent-loop"):
            with self.subTest(name=header[-13:]):
                content = f"---\n{header}\ndescription: Local skill\n---\n"
                local.write_text(content, encoding="utf-8")
                for check in (True, False):
                    error = self.install(check=check, success=False)
                    self.assertIn(str(local.parent), error)
                    self.assertFalse(self.dest.exists())
                    self.assertEqual(local.read_text(encoding="utf-8"), content)
        # In a literal block the quotes are part of the value.
        local.write_text('---\nname: |-\n  "loop-start"\n---\n', encoding="utf-8")
        self.install(check=True)
        self.assertFalse(self.dest.exists())

    def test_indented_skill_headers_distinguish_top_level_and_nested_names(self):
        local = self.home / ".agents/skills/team-audit/SKILL.md"
        local.parent.mkdir(parents=True)
        for name in ("loop-check", "agent-loop"):
            with self.subTest(name=name):
                content = f"---\n# team skill\n\n  description: Project only\n  name: {name}\n---\n"
                local.write_text(content, encoding="utf-8")
                for check in (True, False):
                    self.assertIn(str(local.parent), self.install(check=check, success=False))
                    self.assertFalse(self.dest.exists())
                self.assertEqual(local.read_text(encoding="utf-8"), content)
        local.write_text("---\n  metadata:\n    name: loop-check\n  name: audit\n---\n", encoding="utf-8")
        self.install(check=True)
        self.assertFalse(self.dest.exists())

    def test_indirect_link_in_destination_is_refused_before_directories_are_created(self):
        other = self.home / "other"
        other.mkdir()
        link = self.home / "linked"
        try:
            link.symlink_to(other, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        self.dest = link / "subdir/skills"
        for preview in (True, False):
            self.install(check=preview, success=False)
        self.assertEqual(list(other.iterdir()), [])

    def test_nested_metadata_does_not_hide_or_impersonate_the_skill_name(self):
        skill = self.home / ".agents/skills/team/SKILL.md"
        skill.parent.mkdir(parents=True)
        for alias, name, safe in (("team", "loop-check", False), ("loop-check", "team", True)):
            with self.subTest(name=name):
                skill.write_text(f"---\nmetadata:\n  name: {alias}\nname: {name}\ndescription: Local\n---\n",
                                 encoding="utf-8")
                self.install(check=True, success=safe)
                self.assertFalse(self.dest.exists())

    def test_project_codex_home_and_linked_skill_aliases_preserve_originals(self):
        root = self.home / "project"
        folder = root / ".codex/skills/private"
        folder.mkdir(parents=True)
        skill = folder / "SKILL.md"
        skill.write_bytes(b'---\n"name": "loop-board"\ndescription: team board\n---\n')
        self.assertIn(str(folder), self.install(cwd=root, success=False))
        alias = folder.parent / "my-commands"
        saved = self.home / "modules"
        folder.rename(saved)
        try:
            alias.symlink_to(saved, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        for preview in (True, False):
            self.assertIn(str(alias), self.install(cwd=root, check=preview, success=False))
            self.assertFalse(self.dest.exists())
        self.assertTrue(alias.is_symlink())
        self.assertEqual(list(saved.iterdir()), [saved / "SKILL.md"])

    def test_only_the_controller_is_discoverable_before_opt_in(self):
        for folder in ("templates", "codex", "examples"):
            self.assertEqual(list((ROOT / folder).rglob("SKILL.md")), [], folder)
        for mode in MODES:
            self.assertTrue((ROOT / ("codex/loop-" + mode) / "SKILL.template.md").is_file())

    def test_checkout_must_not_silently_mix_with_an_existing_install(self):
        directory = self.home / ".agents/skills"
        stale = directory / "agent-loop/SKILL.md"
        stale.parent.mkdir(parents=True)
        stale.write_bytes(b"older controller")
        self.assertIn(str(stale.parent), self.install(default=True, success=False))
        self.assertEqual(stale.read_bytes(), b"older controller")
        self.assertEqual(list(directory.iterdir()), [stale.parent])

    def test_default_install_routes_each_shortcut_to_its_own_checkout(self):
        directory = self.home / ".agents/skills"
        source = directory / "agent-loop"
        for folder in ("codex", "references", "scripts", "templates"):
            shutil.copytree(ROOT / folder, source / folder, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copyfile(ROOT / "SKILL.md", source / "SKILL.md")
        result = self.invoke(default=True, source=source)
        self.assertIn("$agent-loop", result.stdout)
        self.assertEqual((source / "SKILL.md").read_bytes(), (ROOT / "SKILL.md").read_bytes())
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
                for relative in ("SKILL.md", "references/runtime.md", "references/design.md"):
                    self.assertIn((source / relative).as_posix(), body)
                    self.assertTrue((source / relative).is_file())
                if mode in ("board", "team"):
                    self.assertIn((source / "scripts/loop.py").as_posix(), body)
                    self.assertIn((source / "references/project-guidance.md").as_posix(), body)
                if mode in ("start", "tidy"):
                    self.assertNotIn((source / "scripts/loop.py").as_posix(), body)
                    self.assertIn((source / "references/work.md").as_posix(), body)
                    self.assertIn((source / "references/briefs.md").as_posix(), body)

    def test_existing_four_shortcuts_can_add_team_without_changing_the_others(self):
        self.install()
        team = self.dest / "loop-team"
        shutil.rmtree(team)
        before = {f: f.stat().st_mtime_ns for f in self.dest.rglob("*") if f.is_file()}
        self.assertIn("$loop-team  未安装", self.invoke(check=True).stdout)
        self.assertFalse(team.exists())
        self.assertIn("$loop-team  已写入", self.invoke().stdout)
        self.assertTrue((team / "SKILL.md").is_file())
        self.assertEqual(before, {f: f.stat().st_mtime_ns for f in before})
        self.assertIn("$loop-team  文件一致", self.invoke(check=True).stdout)

    def test_conflicting_team_skill_stops_the_entire_install(self):
        own = self.home / ".agents/skills/team-tools/SKILL.md"
        own.parent.mkdir(parents=True)
        original = b"---\nname: loop-team\n---\nCustom skill."
        own.write_bytes(original)
        for check in (True, False):
            self.assertIn("$loop-team", self.install(check=check, success=False))
            self.assertFalse(self.dest.exists())
            self.assertEqual(own.read_bytes(), original)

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
        for path in ("references/work.md", "references/project-guidance.md", "references/memory.md",
                     "references/briefs.md", "scripts/offline.py", "templates/shared/brand.html", "templates/shared/base.css",
                     "templates/shared/markdown.js", "templates/shared/markdown.css",
                     "scripts/board_project.py", "scripts/markdown_links.py", "templates/dashboard/index.html",
                     "templates/dashboard/graph.js", "templates/dashboard/reader.js",
                     "templates/dashboard/reader.css", "templates/dashboard/marked.umd.js"):
            with self.subTest(path=path):
                (moved / path).unlink()
                try:
                    error = self.install(source=moved, success=False)
                finally:
                    shutil.copyfile(ROOT / path, moved / path)
                self.assertIn(Path(path).name, error)
                self.assertNotIn("Traceback", error)
                self.assertEqual(page.stat().st_mtime_ns, before)
        optional = "templates/brief/brief.js"
        (moved / optional).unlink()
        self.assertIn("缺少独立报告资源", self.invoke(source=moved, check=True).stdout)
        self.assertEqual(page.stat().st_mtime_ns, before)
        shutil.copyfile(ROOT / optional, moved / optional)
        self.install(source=moved)
        project = self.home / "目标目录"
        project.mkdir()
        subprocess.run([sys.executable, "-B", str(moved / "scripts/loop.py"), "start", "--root", str(project)],
                       env=self.env, cwd=project, capture_output=True, check=True, timeout=20)
        for mode in MODES:
            body = (self.dest / f"loop-{mode}/SKILL.md").read_text(encoding="utf-8")
            self.assertIn((moved / "SKILL.md").as_posix(), body)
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
        self.assertIn("loop-check", self.install(check=True, success=False))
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
