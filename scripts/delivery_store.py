"""Worktree-local delivery checkpoint and read-only evidence digests."""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import subprocess
import threading
from contextlib import contextmanager
from pathlib import Path

from checker_support import atomic_write_bytes


class StoreError(Exception):
    """A checkpoint or Git snapshot cannot be trusted."""


@contextmanager
def _errors(message: str):
    try:
        yield
    except (OSError, RuntimeError, TypeError, ValueError, KeyError, OverflowError) as exc:
        raise StoreError(message) from exc


def _checkpoint(state: dict) -> bytes:
    if not isinstance(state, dict):
        raise StoreError("交付进度必须是 JSON 对象。")
    payload = json.dumps(state, ensure_ascii=False, allow_nan=False, sort_keys=True).encode()
    if json.loads(payload) != state:
        raise StoreError("交付进度无法无损保存为 JSON。")
    envelope = {"schema": 1, "checksum": hashlib.sha256(payload).hexdigest(), "state": state}
    return (json.dumps(envelope, ensure_ascii=False, sort_keys=True) + "\n").encode()


def _check_file(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise StoreError("交付进度文件或锁路径不安全。")
    return True


class DirectoryLock:
    """One writer per state directory, including plain folders without Git."""

    def __init__(self, directory: Path):
        self.directory = directory
        self._lock = directory / "delivery.lock"
        self._owner = None
        self._check_directory()

    def _check_directory(self):
        if self.directory.resolve() != self.directory or not self.directory.parent.is_dir():
            raise StoreError("拒绝使用不安全的交付进度目录。")
        if self.directory.exists() and not self.directory.is_dir():
            raise StoreError("交付进度目录不可用。")

    @contextmanager
    def locked(self):
        """Use OS locks. The fixed lock file stays in place across process exits."""
        with _errors("无法创建交付进度锁。"):
            self._check_directory()
            self.directory.mkdir(mode=0o700, exist_ok=True)
            _check_file(self._lock)
            flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0)
            fd = os.open(self._lock, flags, 0o600)
        try:
            with _errors("另一个进程正在更新交付进度，请稍后重试。"):
                if os.name == "nt":
                    import msvcrt

                    msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self._owner = (os.getpid(), threading.get_ident(), fd)
            try:
                yield
            finally:
                self._owner = None
        finally:
            os.close(fd)

    def require_lock(self):
        if not self._owner or self._owner[:2] != (os.getpid(), threading.get_ident()):
            raise StoreError("请先锁定交付进度。")
        with _errors("交付进度锁已失效，请重新读取进度。"):
            self._check_directory()
            if not os.path.samestat(self._lock.lstat(), os.fstat(self._owner[2])):
                raise StoreError("交付进度锁已被替换，请重新读取进度。")


class Store(DirectoryLock):
    """Only locked() may create a directory. Read and modify state under one lock."""

    def __init__(self, root: Path):
        with _errors("无法确认 Git 项目根目录。"):
            self.root = Path(root).resolve(strict=True)
            marker = self.root / ".git"
            if marker.is_symlink():
                raise StoreError("拒绝使用符号链接指向的 Git 目录。")
            location = self._git("rev-parse", "--is-inside-work-tree", "--show-prefix", "--absolute-git-dir")
            inside, prefix, absolute = location.rstrip(b"\n").split(b"\n", 2)
            if inside != b"true" or prefix:
                raise StoreError("请在 Git 项目根目录操作。")
            git_dir = Path(absolute.decode("utf-8"))
            if git_dir != marker:
                # A linked worktree's private Git directory points back to its own gitfile.
                backlink = git_dir / "gitdir"
                if not _check_file(marker) or not _check_file(backlink):
                    raise StoreError("无法确认工作树的私有 Git 目录。")
                target = backlink.read_text(encoding="utf-8").rstrip("\n")
                if (git_dir / target).resolve(strict=True) != marker:
                    raise StoreError("Git 工作树与进度目录不匹配。")
            super().__init__(git_dir / "agent-loop")
            self._path = self.directory / "delivery.json"

    def _git(self, *args: str, optional: bool = False) -> bytes:
        # Ignore inherited repository overrides, tracing and external filesystem monitors.
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1")
        result = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", *args],
            cwd=self.root, capture_output=True, env=env,
        )
        if optional and result.returncode == 1:
            return b""
        if result.returncode:
            raise StoreError("无法读取 Git 工作树，请检查项目根目录和仓库状态。")
        return result.stdout

    def read(self) -> dict | None:
        with _errors("交付进度损坏或不可读，请检查 delivery.json。"):
            self._check_directory()
            if not _check_file(self._path):
                return None
            data = self._path.read_bytes()
            state = json.loads(data)["state"]
            if _checkpoint(state) != data:
                raise StoreError("交付进度版本或校验和不匹配，已保留原文件。")
            return state

    def save(self, state: dict) -> None:
        self.require_lock()
        self.read()  # Never replace an unreadable or corrupt checkpoint.
        with _errors("保存交付进度失败，已保留原进度。"):
            atomic_write_bytes(self._path, _checkpoint(state))

    def candidate(self, ticket: str) -> Path:
        """Pending worker output is evidence for the owner, never a committed transition."""
        if not re.fullmatch(r"[0-9a-f]{32}", ticket):
            raise StoreError("待核对的执行编号错误。")
        with _errors("待回报文件路径异常。"):
            self._check_directory()
            path = self.directory / f"pending-{ticket}.json"
            _check_file(path)
            return path

    def archive(self) -> Path:
        """Preserve the validated checkpoint without moving the active file."""
        self.require_lock()
        state = self.read()
        if state is None:
            raise StoreError("当前没有可归档的交付进度。")
        with _errors("归档交付进度失败，已保留原进度。"):
            data = _checkpoint(state)
            target = self.directory / f"delivery-{hashlib.sha256(data).hexdigest()}.json"
            if not _check_file(target):
                atomic_write_bytes(target, data)
            elif target.read_bytes() != data:
                raise StoreError("已有归档内容不一致，已拒绝覆盖。")
            return target

    def _head(self):
        head = self._git("rev-parse", "--quiet", "--verify", "HEAD", optional=True)
        branch = self._git("symbolic-ref", "--quiet", "HEAD", optional=True)
        if not head and not branch:
            raise StoreError("无法确定当前 Git 提交或分支。")
        return hashlib.sha256(head + b"\0" + branch + b"\0")

    def identity(self) -> str:
        """Bind one task to the current commit, branch and logical staged entries."""
        with _errors("无法读取 Git 提交、分支或暂存区。"):
            digest = self._head()
            digest.update(self._git("ls-files", "--stage", "-z"))
            return digest.hexdigest()

    def fingerprint(self) -> str:
        """Hash the visible implementation without filters, hooks or per-file Git calls."""
        with _errors("无法可靠读取工作区内容，请检查文件及路径。"):
            digest = self._head()
            tracked = self._git("ls-files", "--stage", "-z")
            others = self._git("ls-files", "--others", "--exclude-standard", "-z")
            entries = dict.fromkeys(others.split(b"\0")[:-1], b"")
            for entry in tracked.split(b"\0")[:-1]:
                metadata, name = entry.split(b"\t", 1)
                entries[name] = metadata

            for name, metadata in sorted(entries.items()):
                if name.startswith((b".agent-loop/", b"agent-loop/")):
                    continue
                if metadata.startswith(b"160000 ") or name.endswith(b"/"):
                    raise StoreError("检测到子模块或嵌套仓库，无法确认完整证据。")
                if metadata and not metadata.endswith(b" 0"):
                    raise StoreError("暂存区仍有未合并的文件。")
                digest.update(metadata + b"\0" + name + b"\0")
                digest.update(self._content(name) + b"\0")
            return digest.hexdigest()

    def _content(self, name: bytes) -> bytes:
        relative = Path(name.decode("utf-8"))
        if relative.anchor or ".." in relative.parts:
            raise StoreError("工作区路径越界。")
        path = self.root / relative
        try:
            if path.parent.resolve() != path.parent:
                raise StoreError("拒绝经由符号链接目录读取工作区。")
            mode = path.lstat().st_mode
        except (FileNotFoundError, NotADirectoryError):
            return b"deleted"
        if stat.S_ISDIR(mode):
            # A tracked file has become a directory. Git lists new children separately.
            return b"deleted"
        if stat.S_ISLNK(mode):
            return b"link:" + os.fsencode(os.readlink(path))
        if not stat.S_ISREG(mode):
            raise StoreError("工作区中存在无法验证的特殊文件。")
        content = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                content.update(chunk)
        return b"file:" + bytes([mode & 0o111]) + content.digest()
