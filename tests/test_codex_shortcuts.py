"""Exercise opt-in shortcuts without touching either real skill home."""

import io
import os
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1] / "skills/agent-loop"
MODES = ("start", "check", "tidy", "board", "team", "manage", "maintain")

with patch.object(sys, "path", [str(ROOT / "scripts"), *sys.path]):
    import install_codex_skills as installer


class CodexShortcutTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.dest = self.home / "自定义 skills"
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                        CODEX_HOME=str(self.home / ".codex"), DSH_HOME=str(self.home / ".dsh"),
                        DSH_AGENTS_HOME=str(self.home / ".agents"), PYTHONUTF8="1")

    def invoke(self, *, default=False, source=ROOT, success=True, check=False, cwd=None, host=None,
               refresh_existing=False):
        command = [sys.executable, "-B", str(source / "scripts/install_codex_skills.py")]
        if not default:
            command.extend(["--dest", str(self.dest)])
        if check:
            command.append("--check")
        if refresh_existing:
            command.append("--refresh-existing")
        if host:
            command.extend(["--host", host])
        result = subprocess.run(command, cwd=cwd or self.home, env=self.env, encoding="utf-8",
                                capture_output=True, timeout=15)
        self.assertEqual(result.returncode == 0, success, result.stderr + result.stdout)
        return result

    def install(self, **options):
        return self.invoke(**options).stderr

    def test_loop_team_menu_and_command_names_match(self):
        result = self.invoke(host="both", default=True)
        team = self.home / ".agents/skills/loop-team"
        menu = (team / "agents/openai.yaml").read_text(encoding="utf-8")
        self.assertRegex(menu, r'(?m)^\s*display_name: "Loop Team · 团队协作"$')
        self.assertIn('default_prompt: "$loop-team"', menu)
        self.assertIn("\nname: loop-team\n", (team / "SKILL.md").read_text(encoding="utf-8"))
        for prefix in ("$", "/"):
            line = next(line for line in result.stdout.splitlines() if line.strip().startswith(prefix + "loop-team "))
            self.assertIn("Loop Team", line)
            self.assertNotIn("Agent Team", line)

    def test_maintain_menu_and_installation_leave_scheduling_off(self):
        shared = self.home / ".agents/skills"
        maintain = shared / "loop-maintain"
        purpose = "后台定时巡检项目任务、整理项目记忆"
        for check in (True, False):
            output = self.invoke(host="both", default=True, check=check).stdout
            for prefix in ("$", "/"):
                line = next((line for line in output.splitlines()
                             if line.strip().startswith(prefix + "loop-maintain ")), "")
                for hint in ("Loop Maintain · 定时维护", "Beta", purpose, "只读", "6 小时", "开启后先整理",
                             "on HH:MM", "off 暂停并保留记录"):
                    self.assertIn(hint, line)
                beta = [s.strip().split()[0] for s in output.splitlines() if s.strip().startswith(prefix) and "Beta" in s]
                self.assertEqual(beta, [prefix + "loop-maintain"])
            self.assertIn("不会自动开启", output)
            if check:
                self.assertEqual(list(self.home.iterdir()), [])
        menu = (maintain / "agents/openai.yaml").read_text(encoding="utf-8")
        self.assertIn('display_name: "Loop Maintain · 定时维护 (Beta)"', menu)
        self.assertIn('default_prompt: "$loop-maintain"', menu)
        self.assertIn('short_description: "' + purpose, menu)
        body = (maintain / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("\nname: loop-maintain\n", body)
        self.assertIn(purpose, body.split("---", 2)[1])
        self.assertIn("Beta", body.split("---", 2)[1])
        for mode in MODES:
            if mode != "maintain":
                for f in installer.FILES:
                    self.assertNotIn("Beta", (shared / f"loop-{mode}" / f).read_text(encoding="utf-8"))
        self.assertEqual({p for p in self.home.rglob("*") if p.is_file()},
                         {shared / f"loop-{mode}" / name for mode in MODES
                          for name in (*installer.FILES, installer.RECEIPT)})

    def test_maintain_is_opt_in_when_refreshing_six_shortcuts(self):
        args = dict(host="both", default=True)
        shared = self.home / ".agents/skills"
        maintain = shared / "loop-maintain"
        self.install(**args)
        if maintain.exists():
            shutil.rmtree(maintain)
        before = {f: f.stat().st_mtime_ns for f in shared.rglob("*") if f.is_file()}
        for check in (True, False):
            output = self.invoke(**args, check=check, refresh_existing=True).stdout
            for prefix in ("$", "/"):
                self.assertIn(prefix + "loop-maintain  未安装，跳过", output)
            self.assertIn("补装", output)
            self.assertIn("--check", output)
            self.assertFalse(maintain.exists())
        preview = self.invoke(**args, check=True).stdout
        self.assertIn("有 1 个入口可安装或更新", preview)
        self.assertIn("--refresh-existing", preview)
        self.assertFalse(maintain.exists())
        self.assertIn("已写入 1 个", self.invoke(**args).stdout)
        self.assertEqual(before, {f: f.stat().st_mtime_ns for f in before})
        written = {f: f.stat().st_mtime_ns for f in shared.rglob("*") if f.is_file()}
        self.assertIn(maintain / installer.RECEIPT, written)
        self.assertIn("已写入 0 个", self.invoke(**args).stdout)
        self.assertEqual(written, {f: f.stat().st_mtime_ns for f in shared.rglob("*") if f.is_file()})

    def test_maintain_preserves_custom_commands_before_writing_any_shortcut(self):
        for relative in (".codex/skills/custom/SKILL.md", ".dsh/skills/custom.md",
                         ".agents/skills/loop-maintain/SKILL.md"):
            path = self.home / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            content = b"---\nname: loop-maintain\ndescription: Personal\n---\n"
            path.write_bytes(content)
            for check in (True, False):
                with self.subTest(relative=relative, check=check):
                    error = self.install(default=True, host="both", check=check, success=False)
                    self.assertIn("loop-maintain", error)
                    self.assertEqual(path.read_bytes(), content)
                    self.assertFalse((self.home / ".agents/skills/loop-start").exists())
            path.unlink()

    def test_maintain_missing_resources_leave_other_shortcuts_available(self):
        source = self.home / "bundle"
        shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns("__pycache__"))
        target = self.dest / "loop-maintain"
        for relative in ("scripts/maintain.py", "references/maintenance.md",
                         "codex/loop-maintain/SKILL.template.md", "codex/loop-maintain/agents/openai.yaml"):
            with self.subTest(relative=relative):
                path = source / relative
                self.assertTrue(path.is_file(), relative)
                path.unlink()
                try:
                    output = self.invoke(source=source).stdout
                    self.assertIn(relative, output)
                    self.assertIn("$loop-maintain  未安装", output)
                    self.assertFalse(target.exists())
                    self.assertEqual({p.name for p in self.dest.iterdir()},
                                     {"loop-" + mode for mode in MODES if mode != "maintain"})
                finally:
                    shutil.copyfile(ROOT / relative, path)
        self.install(source=source)
        before = installer.installed(target)
        self.assertTrue(before)
        (source / "scripts/maintain.py").unlink()
        self.assertIn("保留原入口", self.invoke(source=source, refresh_existing=True).stdout)
        self.assertEqual(installer.installed(target), before)

    def test_manage_is_opt_in_on_upgrade_and_conflicts_do_not_replace_user_skills(self):
        self.invoke(host="both", default=True)
        shared = self.home / ".agents/skills"
        manage = shared / "loop-manage"
        menu = (manage / "agents/openai.yaml").read_text(encoding="utf-8")
        self.assertIn('display_name: "Loop Manage · 管理子项目"', menu)
        self.assertIn('default_prompt: "$loop-manage"', menu)
        self.assertIn("\nname: loop-manage\n", (manage / "SKILL.md").read_text(encoding="utf-8"))
        shutil.rmtree(manage)
        before = {f: f.read_bytes() for f in shared.rglob("*") if f.is_file()}
        for check in (True, False):
            output = self.invoke(host="both", default=True, check=check, refresh_existing=True).stdout
            self.assertIn("/loop-manage  未安装，跳过", output)
            self.assertIn("补装", output)
            self.assertFalse(manage.exists())
        custom = self.home / ".dsh/skills/own.md"
        custom.parent.mkdir(parents=True)
        content = b"---\nname: loop-manage\ndescription: own\n---\n"
        custom.write_bytes(content)
        for check in (True, False):
            self.assertIn(str(custom), self.install(host="both", default=True, check=check, success=False))
            self.assertEqual(custom.read_bytes(), content)
            self.assertFalse(manage.exists())
        custom.unlink()
        result = self.invoke(host="both", default=True)
        self.assertIn("$loop-manage  已写入", result.stdout)
        self.assertIn("/loop-manage", result.stdout)
        self.assertEqual(before, {f: f.read_bytes() for f in before})

    def test_manage_respects_aliases_recognized_by_both_native_hosts(self):
        local = self.home / ".agents/skills/custom-extension/SKILL.md"
        local.parent.mkdir(parents=True)
        for header in ('{name: loop-manage, description: Own}',
                       r'name: "loop\x2dmanage"' + '\ndescription: Own',
                       r'{description: "own, custom", name: "loop\x2dmanage"}',
                       "{'name': 'loop-manage', description: Own}"):
            with self.subTest(header=header):
                data = f"---\n{header}\n---\nMy own project workflow.".encode()
                local.write_bytes(data)
                for host in ("codex", "dsh", "both"):
                    for check in (True, False):
                        error = self.install(default=True, host=host, check=check, success=False)
                        self.assertIn(str(local.parent), error)
                        self.assertFalse((local.parent.parent / "loop-start").exists())
                        self.assertFalse((self.home / ".dsh/skills/loop-manage").exists())
                        self.assertEqual(local.read_bytes(), data)
        for header in ('{description: "My tool, name: loop-manage", name: unrelated}',
                       '{metadata: {name: loop-manage}, name: unrelated}',
                       r'name: "loop\\x2dmanage"'):
            with self.subTest(unrelated=header):
                local.write_text(f"---\n{header}\n---\n", encoding="utf-8")
                self.invoke(default=True, host="both", check=True)

    def test_shared_install_is_one_set_of_portable_shortcuts_for_two_hosts(self):
        shared = self.home / ".agents/skills"
        source = shared / "agent-loop"
        shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns("__pycache__"))
        for check in (True, False, True):
            result = self.invoke(source=source, default=True, host="both", check=check)
            for name in ("agent-loop", *("loop-" + mode for mode in MODES)):
                self.assertIn("$" + name, result.stdout)
                self.assertIn("/" + name, result.stdout)
            if not check:
                self.assertIn(f"已写入 {len(MODES)} 个", result.stdout)
        self.assertIn("有 0 个入口", result.stdout)
        self.assertEqual({p.name for p in shared.iterdir()}, {"agent-loop", *("loop-" + mode for mode in MODES)})
        self.assertEqual(self.invoke(default=True, source=source).stdout.count("文件一致"), len(MODES))
        for name in MODES:
            body = (shared / f"loop-{name}/SKILL.md").read_text(encoding="utf-8")
            self.assertIn((source / "SKILL.md").as_posix(), body)
        for path in (".dsh", ".codex", "AGENTS.md", ".agent-loop"):
            self.assertFalse((self.home / path).exists())

    def test_harness_private_home_and_flat_alias_conflicts(self):
        dsh = self.home / "local harness"
        self.env["DSH_HOME"] = str(dsh)
        self.env["DSH_AGENTS_HOME"] = str(self.home / "shared")
        project = self.home / "proj"
        (project / ".git").mkdir(parents=True)
        cwd = project / "src"
        cwd.mkdir()
        args = dict(host="dsh", default=True, cwd=cwd)
        for path in (project / ".dsh/skills/other.md", self.home / "shared/skills/other.md",
                     dsh / "skills/other.md"):
            path.parent.mkdir(parents=True)
            content = b"---\nname: loop-team\ndescription: old\n---\n"
            path.write_bytes(content)
            for preview in (True, False):
                self.assertIn(str(path), self.install(**args, check=preview, success=False))
            self.assertEqual(path.read_bytes(), content)
            self.assertFalse((dsh / "skills/loop-board").exists())
            path.unlink()
        result = self.invoke(**args)
        self.assertIn("/loop-team", result.stdout)
        self.assertNotIn("$loop-team", result.stdout)
        self.assertNotIn("on 2", result.stdout)
        self.assertFalse((self.home / ".agents").exists())
        self.assertTrue((dsh / "skills/loop-start/SKILL.md").is_file())

    def test_both_checks_for_harness_shadowing_and_mismatched_shared_root(self):
        dup = self.home / ".dsh/skills/loop-start/SKILL.md"
        dup.parent.mkdir(parents=True)
        dup.write_bytes(b"---\nname: loop-start\n---\n")
        self.assertIn(str(dup.parent), self.install(host="both", default=True, success=False))
        dup.unlink()
        self.env["DSH_AGENTS_HOME"] = str(self.home / "other")
        self.assertIn("DSH_AGENTS_HOME", self.install(host="both", default=True, success=False))
        self.assertFalse((self.home / ".agents").exists())

    def test_explicit_shared_directory_must_be_visible_to_both_hosts(self):
        project = self.home / "test"
        (project / ".git").mkdir(parents=True)
        self.env["DSH_AGENTS_HOME"] = str(self.home / "other")
        for path in (".agents/skills", ".dsh/skills", "test/.codex/skills", "test/.dsh/skills"):
            self.dest = self.home / path
            for check in (True, False):
                with self.subTest(path=path, check=check):
                    self.assertIn("共享", self.install(cwd=project, host="both", check=check, success=False))
                    self.assertFalse(self.dest.exists())
        self.dest = project / ".agents/skills"
        source = self.dest / "agent-loop"
        shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns("__pycache__"))
        self.assertIn(f"已写入 {len(MODES)} 个", self.invoke(cwd=project, source=source, host="both").stdout)

    def test_harness_accepts_linked_flat_and_bundle_aliases_so_check_their_names(self):
        folder = self.home / ".dsh/skills"
        (folder / "alias").mkdir(parents=True)
        source = self.home / "my-original.md"
        data = b"---\nname: loop-team\ndescription: Custom control.\n---\n"
        source.write_bytes(data)
        for link in (folder / "my.md", folder / "alias/SKILL.md"):
            with self.subTest(path=link):
                try:
                    link.symlink_to(source)
                except OSError:
                    self.skipTest("symlinks unavailable")
                try:
                    self.assertIn("/loop-team", self.install(host="both", default=True, success=False))
                    self.assertFalse((self.home / ".agents").exists())
                    self.assertTrue(link.is_symlink())
                    self.assertEqual(source.read_bytes(), data)
                finally:
                    link.unlink()

    def test_shared_install_identifies_a_harness_only_flat_conflict(self):
        skill = self.home / ".dsh/skills/alias.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("---\nname: loop-team\ndescription: Custom control.\n---\n", encoding="utf-8")
        self.assertIn("/loop-team", self.install(host="both", default=True, success=False))
        self.assertFalse((self.home / ".agents").exists())

    def test_codex_only_source_cannot_be_reported_as_harness_main(self):
        source = self.home / ".codex/skills/agent-loop"
        shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns("__pycache__"))
        preview = self.invoke(source=source, default=True, host="both", check=True).stdout
        self.assertIn("未检测到 /agent-loop", preview)
        self.assertNotIn("未检测到 $agent-loop", preview)
        self.assertFalse((self.home / ".dsh").exists())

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
                if mode in ("board", "team", "manage"):
                    self.assertIn((source / "scripts/loop.py").as_posix(), body)
                    self.assertIn((source / "references/project-guidance.md").as_posix(), body)
                if mode == "maintain":
                    self.assertIn((source / "scripts/maintain.py").as_posix(), body)
                    self.assertIn((source / "references/maintenance.md").as_posix(), body)
                if mode in ("start", "tidy"):
                    self.assertNotIn((source / "scripts/loop.py").as_posix(), body)
                    self.assertIn((source / "references/work.md").as_posix(), body)
                    self.assertIn((source / "references/briefs.md").as_posix(), body)

    def test_existing_shortcuts_can_add_team_without_changing_the_others(self):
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

    def test_refresh_existing_does_not_create_an_empty_install(self):
        for check in (True, False):
            result = self.invoke(default=True, host="dsh", refresh_existing=True, check=check)
            self.assertIn(str(self.home / ".dsh/skills"), result.stdout)
            self.assertEqual(result.stdout.count("未安装，跳过"), len(MODES))
            self.assertNotIn("可安装或更新", result.stdout)
            self.assertFalse((self.home / ".dsh").exists())
            self.assertFalse((self.home / ".agents").exists())

    def test_refresh_existing_only_replaces_stale_managed_shortcuts_in_the_chosen_project(self):
        project = self.home / "项目"
        self.dest = project / ".agents/skills"
        source = self.dest / "agent-loop"
        shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns("__pycache__"))
        options = dict(host="both", cwd=project, source=source)
        self.install(**options)
        missing = self.dest / "loop-team"
        shutil.rmtree(missing)
        personal = self.dest / "loop-start/personal.txt"
        personal.write_bytes(b"personal")
        page = self.dest / "loop-start/SKILL.md"
        menu = self.dest / "loop-tidy/agents/openai.yaml"
        # Simulate an in-place upgrade of the main skill, with an unchanged version label.
        for name in ("loop-start/SKILL.template.md", "loop-tidy/agents/openai.yaml"):
            template = source / "codex" / name
            template.write_bytes(template.read_bytes() + b"\n# Updated\n")
        before = {p: p.stat().st_mtime_ns for p in self.dest.rglob("*") if p.is_file()}
        self.assertIn("--refresh-existing", self.invoke(**options, check=True).stdout)
        options["refresh_existing"] = True
        preview = self.invoke(**options, check=True).stdout
        self.assertIn("--refresh-existing", preview)
        self.assertIn("待更新 2 个", preview)
        self.assertIn("$loop-start  待更新", preview)
        self.assertIn("/loop-tidy  待更新", preview)
        self.assertIn("/loop-team  未安装，跳过", preview)
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in before})
        self.assertFalse(missing.exists())
        result = self.invoke(**options).stdout
        self.assertIn("已更新 2 个", result)
        self.assertIn("$loop-team  未安装，跳过", result)
        self.assertIn("/loop-board  文件一致", result)
        for path in (page, menu):
            self.assertTrue(path.read_bytes().endswith(b"# Updated\n"))
        self.assertIn(source.as_posix(), page.read_text(encoding="utf-8"))
        self.assertEqual(personal.read_bytes(), b"personal")
        self.assertIn("已更新 0 个", self.invoke(**options).stdout)
        self.assertFalse(missing.exists())
        self.assertFalse((self.home / ".agents").exists())
        receipts = {self.dest / name / ".agent-loop-shortcut.sha256" for name in ("loop-start", "loop-tidy")}
        for path in before.keys() - {page, menu} - receipts:
            self.assertEqual(path.stat().st_mtime_ns, before[path], path)

    def test_refresh_existing_preserves_customizations_and_checks_receipts_before_writing(self):
        self.install()
        moved = self.home / "new location"
        shutil.copytree(ROOT, moved, ignore=shutil.ignore_patterns("__pycache__"))
        page = self.dest / "loop-start/SKILL.md"
        before = page.read_bytes()
        team = self.dest / "loop-team"
        edited = team / "agents/openai.yaml"
        edited.write_bytes(b"personal menu")
        for reason in ("本地修改", "未托管"):
            if reason == "未托管":
                (team / ".agent-loop-shortcut.sha256").unlink()
            for check in (True, False):
                error = self.install(source=moved, refresh_existing=True, check=check, success=False)
                self.assertIn(reason, error)
                self.assertIn(str(team), error)
                self.assertEqual(edited.read_bytes(), b"personal menu")
                self.assertEqual(page.read_bytes(), before)

    def stale_menu(self):
        source = self.home / "bundle"
        shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns("__pycache__"))
        self.install(source=source)
        template = source / "codex/loop-start/agents/openai.yaml"
        template.write_bytes(template.read_bytes() + b"\n# Updated\n")
        return source, self.dest / "loop-start"

    def refresh_in_process(self, source, *, refresh_existing=True):
        with (patch.dict(os.environ, self.env), patch.object(Path, "cwd", return_value=self.home),
              patch.object(installer, "ROOT", source), redirect_stdout(io.StringIO())):
            installer.install(self.dest, refresh_existing=refresh_existing)

    def test_refresh_preserves_a_menu_edit_during_staging(self):
        source, target = self.stale_menu()
        menu = target / "agents/openai.yaml"
        receipt = (target / installer.RECEIPT).read_bytes()
        fsync = os.fsync

        def save_during_flush(fd):
            fsync(fd)
            nonlocal writes
            writes += 1
            if writes == save_at:
                menu.write_bytes(b"editor customization")

        original = menu.read_bytes()
        for existing in (False, True):
            for save_at in (1, 2):  # staging the menu or its receipt
                menu.write_bytes(original)
                (target / installer.RECEIPT).write_bytes(receipt)
                writes = 0
                with self.subTest(existing=existing, save_at=save_at):
                    with patch.object(os, "fsync", save_during_flush), self.assertRaises(ValueError):
                        self.refresh_in_process(source, refresh_existing=existing)
                    self.assertEqual(menu.read_bytes(), b"editor customization")
                    self.assertEqual((target / installer.RECEIPT).read_bytes(), receipt)
                    self.assertEqual(list(menu.parent.iterdir()), [menu])

    def test_refresh_interrupt_immediately_before_or_after_menu_replacement(self):
        source, target = self.stale_menu()
        template = source / "codex/loop-start/SKILL.template.md"
        template.write_bytes(template.read_bytes() + b"\n# Updated\n")
        before = installer.installed(target)
        menu = target / "agents/openai.yaml"
        replace = os.replace

        def interrupt_at_replace(temp, path):
            if path == menu and menu.read_bytes() == before["agents/openai.yaml"]:
                if after:
                    replace(temp, path)
                raise KeyboardInterrupt("interrupted")
            replace(temp, path)

        for after in (False, True):
            with patch.object(os, "replace", interrupt_at_replace), self.assertRaisesRegex(KeyboardInterrupt, "^interrupted$"):
                self.refresh_in_process(source)
            self.assertEqual(menu.read_bytes(), before["agents/openai.yaml"])
            self.assertEqual(installer.installed(target), before)

    def test_install_preserves_a_file_created_after_preview(self):
        target = self.dest / "loop-start/SKILL.md"
        fsync = os.fsync

        def create_during_flush(fd):
            fsync(fd)
            if not target.exists():
                target.write_bytes(b"another owner")

        with patch.object(os, "fsync", create_during_flush), self.assertRaises((OSError, ValueError)):
            self.refresh_in_process(ROOT, refresh_existing=False)
        self.assertEqual(target.read_bytes(), b"another owner")
        self.assertFalse((target.parent / installer.RECEIPT).exists())

    def test_failed_or_interrupted_receipt_write_leaves_the_old_menu_valid_for_retry(self):
        source, target = self.stale_menu()
        menu = target / "agents/openai.yaml"
        before = menu.read_bytes()
        replace = os.replace

        def deny_receipt(temp, path):
            if path == target / installer.RECEIPT:
                self.assertNotEqual(menu.read_bytes(), before)
                raise failure("receipt denied")
            replace(temp, path)

        for failure in (PermissionError, KeyboardInterrupt):
            with patch.object(os, "replace", deny_receipt), self.assertRaisesRegex(failure, "receipt denied"):
                self.refresh_in_process(source)
            self.assertEqual(menu.read_bytes(), before)
        self.assertIn("待更新 1 个", self.invoke(source=source, refresh_existing=True, check=True).stdout)
        self.assertIn("已更新 1 个", self.invoke(source=source, refresh_existing=True).stdout)

    def test_concurrent_refresh_committed_before_our_menu_replace_survives_rollback(self):
        source, target = self.stale_menu()
        menu = target / "agents/openai.yaml"
        updated = (source / "codex/loop-start/agents/openai.yaml").read_bytes()
        replace = os.replace

        def finish_another_refresh_first(temp, path):
            if path == menu and menu.read_bytes() != updated:
                self.install(source=source, refresh_existing=True)
            replace(temp, path)

        with patch.object(os, "replace", finish_another_refresh_first), self.assertRaises(ValueError):
            self.refresh_in_process(source)
        self.assertEqual(menu.read_bytes(), updated)
        self.assertIn("待更新 0 个", self.invoke(source=source, refresh_existing=True, check=True).stdout)

    def test_failed_refresh_undoes_its_own_writes_and_keeps_concurrent_edits(self):
        source, target = self.stale_menu()
        page = target / "SKILL.md"
        menu = target / "agents/openai.yaml"
        before = page.read_bytes()
        template = source / "codex/loop-start/SKILL.template.md"
        template.write_bytes(template.read_bytes() + b"\n# Updated\n")
        replace = os.replace

        def edit_during_failure(temp, path):
            if path == target / installer.RECEIPT:
                menu.write_bytes(b"concurrent edit")
                raise ValueError("receipt failed")
            replace(temp, path)

        with patch.object(os, "replace", edit_during_failure), self.assertRaisesRegex(ValueError, "未能恢复") as error:
            self.refresh_in_process(source)
        self.assertIn(str(menu), str(error.exception))
        self.assertEqual(menu.read_bytes(), b"concurrent edit")
        self.assertEqual(page.read_bytes(), before)

    def test_refresh_rechecks_the_source_after_preflight(self):
        source, target = self.stale_menu()
        menu = target / "agents/openai.yaml"
        before = menu.read_bytes()
        installed = installer.installed

        def upgrade_after_read(path):
            if path.name == "loop-team":
                (source / "codex/loop-start/agents/openai.yaml").write_bytes(b"newer template")
            return installed(path)

        with patch.object(installer, "installed", upgrade_after_read), self.assertRaises(ValueError):
            self.refresh_in_process(source)
        self.assertEqual(menu.read_bytes(), before)

    def test_conflicting_team_skill_stops_the_entire_install(self):
        own = self.home / ".agents/skills/team-tools/SKILL.md"
        own.parent.mkdir(parents=True)
        original = b"---\nname: loop-team\n---\nCustom skill."
        own.write_bytes(original)
        for check in (True, False):
            self.assertIn("$loop-team", self.install(check=check, success=False))
            self.assertIn("$loop-team", self.install(check=check, refresh_existing=True, success=False))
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
        self.install(refresh_existing=True, success=False)
        self.assertEqual(list(outside.iterdir()), [])
        self.dest.unlink()
        self.install()
        for suffix in ("agents/openai.yaml", "agents", ""):
            path = self.dest / "loop-tidy" / suffix
            saved = outside / path.name
            path.rename(saved)
            path.symlink_to(saved, target_is_directory=saved.is_dir())
            self.assertIn("loop-tidy", self.install(success=False))
            self.assertIn("loop-tidy", self.install(refresh_existing=True, success=False))
            self.assertTrue(path.is_symlink())
            path.unlink()
            saved.rename(path)


if __name__ == "__main__":
    unittest.main()
