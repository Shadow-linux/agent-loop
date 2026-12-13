from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from delivery_store import Store, StoreError


class DeliveryStoreTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.root = self.base / "项目 root"
        self.root.mkdir()
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        return subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
            cwd=self.root, env=env, capture_output=True, check=True,
        ).stdout.decode("utf-8").rstrip("\n")

    def symlink(self, path, target):
        try:
            path.symlink_to(target, target_is_directory=target.is_dir())
        except OSError as exc:
            if os.name == "nt" and exc.winerror == 1314:
                self.skipTest("Creating symlinks requires Windows Developer Mode")
            raise

    def test_read_and_fingerprint_do_not_create_files_even_before_first_commit(self):
        def snapshot():
            return {p: p.read_bytes() if p.is_file() else None for p in self.root.rglob("*")}

        before = snapshot()
        store = Store(self.root)
        self.assertEqual(store.directory, self.root / ".git/agent-loop")
        self.assertIsNone(store.read())
        self.assertRegex(store.fingerprint(), r"^[0-9a-f]{64}$")
        self.assertEqual(snapshot(), before)

    def test_only_git_root_and_its_private_git_directory_are_allowed(self):
        child = self.root / "child"
        child.mkdir()
        for target in (self.base, child, self.root / ".git", self.base / "missing"):
            with self.subTest(target=target), self.assertRaises(StoreError):
                Store(target)
        with mock.patch.dict(os.environ, {"GIT_DIR": str(self.base), "GIT_WORK_TREE": str(child)}):
            self.assertEqual(Store(self.root).directory, self.root / ".git/agent-loop")

    def test_worker_outputs_are_confined_and_never_follow_links(self):
        store = Store(self.root)
        for ticket in ("../outside", "A" * 32, "a" * 40):
            with self.assertRaises(StoreError):
                store.candidate(ticket)
        with store.locked():
            target = store.candidate("a" * 32)
            self.symlink(target, self.base / "missing")
            with self.assertRaises(StoreError):
                store.candidate("a" * 32)

    def test_linked_worktree_does_not_share_checkpoint_or_lock(self):
        self.git("commit", "-qm", "base", "--allow-empty")
        linked = self.base / "另一份"
        self.git("worktree", "add", "-q", "--detach", str(linked))
        original, other = Store(self.root), Store(linked)
        self.assertEqual(other.directory.parent, Path(self.git("-C", str(linked), "rev-parse", "--absolute-git-dir")))
        with original.locked(), other.locked():
            original.save({"name": "main"})
            self.assertIsNone(other.read())
            other.save({"name": "另一个"})
        self.assertEqual(original.read(), {"name": "main"})
        self.assertEqual(other.read(), {"name": "另一个"})
        self.assertNotEqual(original.fingerprint(), other.fingerprint())

    def test_checkpoint_roundtrip_requires_lock_and_does_not_mutate_argument(self):
        store = Store(self.root)
        state = {"任务": ["回归检查", {"done": False}], "schema": "user"}
        expected = json.loads(json.dumps(state))
        with self.assertRaises(StoreError):
            store.save(state)
        self.assertFalse(store.directory.exists())
        with store.locked():
            store.save(state)
        self.assertEqual(state, expected)
        self.assertEqual(Store(self.root).read(), expected)
        self.assertEqual(self.git("status", "--porcelain"), "")
        with self.assertRaises(StoreError):
            store.save({})

    def test_corruption_is_never_silently_reset(self):
        store = Store(self.root)
        with store.locked():
            store.save({"task": "A"})
            path = store.directory / "delivery.json"
            original = path.read_bytes()
            for data in (b"{", b"[]", b"\xff", original.replace(b'"A"', b'"B"')):
                path.write_bytes(data)
                with self.assertRaises(StoreError):
                    store.read()
                with self.assertRaises(StoreError):
                    store.save({"task": "C"})
                self.assertEqual(path.read_bytes(), data)

    def test_failed_replace_and_invalid_input_keep_last_valid_state(self):
        store = Store(self.root)
        with store.locked():
            store.save({"task": "A"})
            before = set(store.directory.iterdir())
            with mock.patch("os.replace", side_effect=OSError("fault")), self.assertRaises(StoreError):
                store.save({"task": "B"})
            for bad in ([], {"task": object()}, {"n": float("nan")}):
                with self.assertRaises(StoreError):
                    store.save(bad)
            self.assertEqual(set(store.directory.iterdir()), before)
            self.assertEqual(store.read(), {"task": "A"})

    def test_archive_is_locked_idempotent_and_preserves_previous_revisions(self):
        store = Store(self.root)
        with self.assertRaises(StoreError):
            store.archive()
        self.assertFalse(store.directory.exists())
        with store.locked():
            with self.assertRaises(StoreError):
                store.archive()
            store.save({"revision": 1})
            current = store.directory / "delivery.json"
            data = current.read_bytes()
            first = store.archive()
            self.assertEqual(first, store.directory / f"delivery-{hashlib.sha256(data).hexdigest()}.json")
            self.assertEqual(current.read_bytes(), data)
            self.assertEqual(first.read_bytes(), data)
            with mock.patch("os.replace", side_effect=OSError("unexpected replacement")):
                self.assertEqual(store.archive(), first)
            store.save({"revision": 2})
            second = store.archive()
            self.assertNotEqual(first, second)
            self.assertEqual(first.read_bytes(), data)
            self.assertEqual(second.read_bytes(), current.read_bytes())
        with self.assertRaises(StoreError):
            store.archive()

    def test_archive_rejects_collisions_symlinks_and_corrupt_source(self):
        store = Store(self.root)
        with store.locked():
            store.save({"revision": 1})
            archive = store.archive()
            archive.write_bytes(b"collision")
            with self.assertRaises(StoreError):
                store.archive()
            self.assertEqual(archive.read_bytes(), b"collision")
            archive.unlink()
            current = store.directory / "delivery.json"
            self.symlink(archive, current)
            with self.assertRaises(StoreError):
                store.archive()
            self.assertEqual(store.read(), {"revision": 1})
            archive.unlink()
            current.write_bytes(b"{")
            with self.assertRaises(StoreError):
                store.archive()
            self.assertEqual(list(store.directory.glob("delivery-*.json")), [])

    def test_process_lock_is_released_on_abrupt_exit(self):
        code = """import os, sys
from delivery_store import Store
with Store(sys.argv[1]).locked():
    print("locked", flush=True)
    sys.stdin.readline()
    os._exit(0)
"""
        with subprocess.Popen(
            [sys.executable, "-B", "-c", code, str(self.root)], cwd=SCRIPTS,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
        ) as process:
            try:
                self.assertEqual(process.stdout.readline().strip(), "locked")
                with self.assertRaises(StoreError), Store(self.root).locked():
                    self.fail("A second process acquired the same lock")
            finally:
                process.communicate("\n", timeout=10)
        store = Store(self.root)
        with store.locked():
            store.save({"ok": True})
        self.assertEqual(store.read(), {"ok": True})

    def test_reject_symlinked_git_storage_and_state_files(self):
        store = Store(self.root)
        self.symlink(store.directory, self.base)
        with self.assertRaises(StoreError):
            store.read()
        with self.assertRaises(StoreError), store.locked():
            self.fail("escaped store")
        store.directory.unlink()
        store.directory.mkdir()
        outside = self.base / "outside"
        for name in ("delivery.lock", "delivery.json"):
            path = store.directory / name
            self.symlink(path, outside)
            with self.assertRaises(StoreError), store.locked():
                store.save({})
            self.assertFalse(outside.exists())
            path.unlink()
        (self.root / ".git").rename(self.base / "outside-git")
        self.symlink(self.root / ".git", self.base / "outside-git")
        with self.assertRaises(StoreError):
            Store(self.root)

    def test_fingerprint_tracks_content_deletions_index_head_and_branch(self):
        source = self.root / "项目 源码.bin"
        store = Store(self.root)
        states = [store.fingerprint()]
        source.write_bytes(b"\x00\xff")
        states.append(store.fingerprint())
        self.git("add", ".")
        states.append(store.fingerprint())
        self.git("commit", "-qm", "base")
        states.append(store.fingerprint())
        self.git("branch", "-m", "renamed")
        states.append(store.fingerprint())
        source.write_bytes(b"\x00\xfe")
        states.append(store.fingerprint())
        if os.name != "nt":
            source.chmod(0o755)
            states.append(store.fingerprint())
        source.unlink()
        states.append(store.fingerprint())
        self.assertEqual(len(states), len(set(states)))

    def test_identity_only_changes_with_head_branch_or_index(self):
        store = Store(self.root)
        before = store.identity()
        self.assertRegex(before, r"^[0-9a-f]{64}$")
        path = self.root / "code"
        path.write_bytes(b"new")
        self.assertEqual(store.identity(), before)
        self.git("add", ".")
        staged = store.identity()
        self.git("commit", "-qm", "base")
        committed = store.identity()
        path.write_bytes(b"edited")
        self.assertEqual(store.identity(), committed)
        self.git("branch", "-m", "renamed")
        self.assertEqual(len({before, staged, committed, store.identity()}), 4)

    def test_fingerprint_handles_file_directory_replacements(self):
        store = Store(self.root)
        path = self.root / "module"
        path.write_bytes(b"original")
        self.git("add", ".")
        before = store.fingerprint()
        path.unlink()
        path.mkdir()
        child = path / "code"
        child.write_bytes(b"new")
        expanded = store.fingerprint()
        self.assertNotEqual(expanded, before)
        child.write_bytes(b"edited")
        self.assertNotEqual(expanded, store.fingerprint())
        self.git("add", "-A")
        staged = store.fingerprint()
        child.unlink()
        path.rmdir()
        path.write_bytes(b"replacement")
        self.assertNotEqual(store.fingerprint(), staged)

    def test_replaced_lock_does_not_authorize_overwriting_another_writer(self):
        store = Store(self.root)
        with store.locked():
            store.save({"task": "first"})
            lock = store.directory / "delivery.lock"
            try:
                lock.unlink()
            except PermissionError:
                self.skipTest("The OS forbids replacing an open lock file")
            other = Store(self.root)
            with other.locked():
                other.save({"task": "second"})
                with self.assertRaises(StoreError):
                    store.save({"task": "stale"})
        self.assertEqual(store.read(), {"task": "second"})

    def test_fingerprint_excludes_only_root_memory_and_git_ignored_files(self):
        (self.root / ".gitignore").write_bytes(b"*.log\n")
        store = Store(self.root)
        before = store.fingerprint()
        for directory in (".agent-loop", "agent-loop"):
            path = self.root / directory
            path.mkdir()
            (path / "task.md").write_bytes(b"change")
            self.git("add", "-f", directory)
        (self.root / "ignored.log").write_bytes(b"ignored")
        self.assertEqual(store.fingerprint(), before)
        nested = self.root / "src/.agent-loop"
        nested.mkdir(parents=True)
        (nested / "code.py").write_bytes(b"visible")
        self.assertNotEqual(store.fingerprint(), before)

    def test_fingerprint_hashes_link_text_and_never_follows_symlinked_ancestors(self):
        link = self.root / "link"
        outside = self.base / "outside"
        outside.mkdir()
        self.symlink(link, outside)
        store = Store(self.root)
        before = store.fingerprint()
        (outside / "file").write_bytes(b"secret")
        self.assertEqual(store.fingerprint(), before)
        link.unlink()
        self.symlink(link, self.base / "missing")
        self.assertNotEqual(store.fingerprint(), before)
        link.unlink()
        link.mkdir()
        (link / "file").write_bytes(b"tracked")
        self.git("add", ".")
        (link / "file").unlink()
        link.rmdir()
        self.symlink(link, outside)
        with self.assertRaises(StoreError):
            store.fingerprint()

    def test_submodule_fails_closed_even_when_uninitialized(self):
        self.git("commit", "-qm", "base", "--allow-empty")
        self.git("update-index", "--add", "--cacheinfo", f"160000,{self.git('rev-parse', 'HEAD')},vendor")
        with self.assertRaises(StoreError):
            Store(self.root).fingerprint()


if __name__ == "__main__":
    unittest.main()
