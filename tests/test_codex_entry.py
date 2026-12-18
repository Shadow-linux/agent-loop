"""Check package structure and links without prescribing the wording of prompts."""
import json
from pathlib import Path
import re
import unittest


REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / "skills" / "agent-loop"


class EntryTests(unittest.TestCase):
    def test_installation_is_a_single_standalone_skill(self):
        # The installer copies the entire directory containing the discovered entry.
        self.assertFalse((REPO / "SKILL.md").exists())
        self.assertEqual(list((REPO / "skills").rglob("SKILL.md")), [ROOT / "SKILL.md"])
        self.assertEqual({path.name for path in ROOT.iterdir() if path.name != ".DS_Store"},
                         {"SKILL.md", "Usage.md", "plugin.json", "agents", "codex",
                          "references", "scripts", "templates"})
        self.assertFalse((ROOT / "references/validation-scenarios.md").exists())

    def test_current_skill_and_bootstrap_are_in_sync(self):
        meta = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        front = entry.split("---", 2)[1]
        self.assertEqual(set(re.findall(r"^([\w-]+):", front, re.M)), {"name", "description"})
        self.assertIn("name: " + meta["name"], front)
        self.assertIn("Version: " + meta["version"], entry)
        version = meta["version"]
        for path, label in [(REPO / "README.md", f"**Current version:** {version}"),
                            (ROOT / "Usage.md", f"# Agent Loop {version} ")]:
            text = path.read_text(encoding="utf-8")
            self.assertIn(label, text)
            self.assertIn(f"Shadow-linux/agent-loop/tree/v{version}", text)
        releases = (REPO / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertRegex(releases, rf"(?m)^## {re.escape(version)} — \d{{4}}-\d{{2}}-\d{{2}}$")
        guides = [ROOT / "templates" / name for name in ("root-AGENTS.md", "managed-root-AGENTS.md")]
        revisions = set()
        for guide in guides:
            text = guide.read_text(encoding="utf-8")
            starts = re.findall(r"managed-start section:([\w-]+)", text)
            ends = re.findall(r"managed-end section:([\w-]+)", text)
            self.assertEqual(starts, ends)
            self.assertEqual(len(starts), len(set(starts)))
            self.assertIn("bootstrap", starts)
            self.assertIn("workflow-stage-map", starts)
            names = ["agent-loop", *(p.parent.name for p in (ROOT / "codex").glob("*/SKILL.template.md"))]
            for prefix in ("$", "/"):
                for name in names:
                    self.assertIn(f"`{prefix}{name}`", text)
            markers = re.findall(r"block-version:([\d.-]+)\s", text)
            self.assertEqual(len(markers), len(starts))
            revisions.update(markers)
        self.assertEqual(len(revisions), 1)
        self.assertRegex(revisions.pop(), re.escape(meta["version"]) + r"-\d{8}$")

    def test_local_references_resolve_in_the_distributed_skill(self):
        docs = [ROOT / "SKILL.md", ROOT / "Usage.md", REPO / "README.md",
                REPO / "examples/README.md", REPO / "CHANGELOG.md"]
        docs.extend((ROOT / "references").glob("*.md"))
        docs.extend((ROOT / "codex").glob("*/SKILL.template.md"))
        for doc in docs:
            body = doc.read_text(encoding="utf-8")
            visible = re.sub(r"```.*?```", "", body, flags=re.S)
            for link in re.findall(r"\]\(([^)\s]+)\)", visible):
                path = link.partition("#")[0]
                upstream = "https://github.com/Shadow-linux/agent-loop/blob/main/"
                if path.startswith(upstream):
                    self.assertTrue((REPO / path.removeprefix(upstream)).is_file(), (doc, path))
                elif path and "://" not in path:
                    target = (doc.parent / path).resolve()
                    self.assertTrue(target.exists(), (doc, path))
                    if doc.is_relative_to(ROOT):
                        self.assertTrue(target.is_relative_to(ROOT), (doc, path))
            for path in re.findall(r"`(\.\./\.\./[^`]+)`", visible):
                self.assertTrue((doc.parent / path.split(" ")[0]).is_file(), (doc, path))
