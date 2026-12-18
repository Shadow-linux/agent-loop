"""Offline briefs present selected material without changing project state."""
import base64
import hashlib
from html.parser import HTMLParser
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "skills/agent-loop"
sys.path.insert(0, str(ROOT / "scripts"))
from brief import render_brief, write_brief


class Elements(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.tags = []
        self.feed(page)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class BriefTests(unittest.TestCase):
    def test_english_brief_uses_the_readers_language_for_the_decision(self):
        page = render_brief("Export", "Same inputs", language="en",
                            views={"A": ([], "All"), "B": ([], "Selected")},
                            recommendation="Show both.", question="Preselect a scope?")
        self.assertIn('<html lang="en">', page)
        self.assertIn('Compare all', page)
        self.assertIn('Reply in the original conversation.', page)
        self.assertNotIn('for Codex', page)
        self.assertNotIn("需要你决定", page)
        self.assertNotRegex(page, r"@@[A-Z]+@@")

    def test_untrusted_text_never_becomes_markup_or_a_template(self):
        hostile = '</title></div><img src="https://example.invalid/x" onerror="bad()"><script>bad()</script>@@JS@@'
        page = render_brief(hostile, hostile, project=hostile, kind=hostile,
                            views={hostile: ([hostile], hostile)}, sections={hostile: hostile},
                            recommendation=hostile, question=hostile)
        tags = Elements(page).tags
        self.assertFalse(any(tag in ("img", "form", "iframe", "object", "link", "base")
                             for tag, _ in tags))
        self.assertFalse(any(key.startswith("on") or key == "src" for _, attrs in tags for key in attrs))
        self.assertEqual(sum(tag == "script" for tag, _ in tags), 1)
        self.assertNotIn(hostile, page)
        self.assertIn("@@JS@@", page)
        body, = re.findall(r"<script>(.*?)</script>", page, re.S)
        digest = base64.b64encode(hashlib.sha256(body.encode()).digest()).decode()
        self.assertIn("script-src 'sha256-" + digest + "'", page)
        self.assertIn("default-src 'none'", page)
        self.assertIn("form-action 'none'", page)

    def test_evidence_can_stand_alone_without_a_decision_or_options(self):
        page = render_brief("Search", "Two checks passed", sections={"Evidence": "Found IDs 8 and 2."})
        tags = Elements(page).tags
        self.assertIn("Found IDs 8 and 2.", page)
        self.assertFalse(any(tag == "aside" or "data-view" in attrs for tag, attrs in tags))
        self.assertNotRegex(page, r"@@[A-Z]+@@")

    def test_exports_are_private_new_files_independent_of_project_and_title(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            original = {root / name: ("unchanged " + name).encode()
                        for name in ("AGENTS.md", "dashboard.html", "orders.md")}
            for path, content in original.items():
                path.write_bytes(content)
            destination = root / "本地 样例"
            destination.mkdir()
            a, b = [write_brief("../dashboard", "仅比较", directory=destination,
                                views={"全部": (["128", "126"], "排除两笔")},
                                question="需要预选吗？") for _ in range(2)]
            self.assertEqual({a, b}, set(destination.iterdir()))
            self.assertNotEqual(a, b)
            for path in (a, b):
                self.assertEqual(path.parent, destination)
                self.assertEqual(path.suffix, ".html")
                self.assertIn("需要预选吗？", path.read_text(encoding="utf-8"))
                if os.name == "posix":
                    self.assertEqual(path.stat().st_mode & 0o077, 0)
            self.assertEqual({p: p.read_bytes() for p in original}, original)
            self.assertEqual(set(root.iterdir()), set(original) | {destination})

    def test_linked_output_directory_does_not_redirect_a_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            actual = root / "other"
            actual.mkdir()
            link = root / "linked"
            try:
                link.symlink_to(actual, target_is_directory=True)
            except OSError:
                self.skipTest("Directory symlinks unavailable")
            child = actual / "safe"
            child.mkdir()
            for dest in (link, link / child.name, root / "missing", ""):
                with self.subTest(dest=dest), self.assertRaises(ValueError):
                    write_brief("One", "Two", directory=dest)
            self.assertEqual(list(actual.iterdir()), [child])
            self.assertEqual(list(child.iterdir()), [])
