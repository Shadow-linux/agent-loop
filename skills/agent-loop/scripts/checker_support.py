"""Small filesystem and console helpers. No project workflow or execution logic."""
from __future__ import annotations

import os
import stat
import sys
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CheckFailure(Exception):
    category: str
    detail: str

    def __str__(self) -> str:
        return f"{self.category}: {self.detail}"


@dataclass(frozen=True)
class MemoryRootAuthority:
    logical: Path
    resolved: Path
    alias_target: str | None


def discover_memory_root_authority(
    project_root: Path, *, allow_missing: bool = False
) -> MemoryRootAuthority | None:
    """Resolve one accepted memory root while preserving its logical project path."""
    if not project_root.exists() or not project_root.is_dir():
        raise CheckFailure("memory-root", "project root must be an existing directory")
    boundary = project_root.resolve()
    candidates = (boundary / ".agent-loop", boundary / "agent-loop")
    present = [path for path in candidates if path.exists() or path.is_symlink()]
    if len(present) > 1:
        raise CheckFailure(
            "memory-root", "both .agent-loop and legacy agent-loop exist"
        )
    if not present:
        if allow_missing:
            return None
        raise CheckFailure("memory-root", "no agent-loop memory root exists")

    logical = present[0]
    if logical.is_symlink():
        try:
            resolved = logical.resolve(strict=True)
        except RuntimeError as error:
            raise CheckFailure("memory-root", f"{logical.name} alias is cyclic") from error
        except FileNotFoundError as error:
            raise CheckFailure("memory-root", f"{logical.name} alias is broken") from error
        except OSError as error:
            raise CheckFailure(
                "memory-root", f"{logical.name} alias cannot be resolved"
            ) from error
        try:
            target = resolved.relative_to(boundary)
        except ValueError as error:
            raise CheckFailure(
                "memory-root", f"{logical.name} alias resolves outside project"
            ) from error
        if resolved == boundary or not resolved.is_dir():
            raise CheckFailure(
                "memory-root", f"{logical.name} alias must resolve to an internal directory"
            )
        return MemoryRootAuthority(logical, resolved, target.as_posix())

    if not logical.is_dir():
        raise CheckFailure("memory-root", f"{logical.name} must be a directory")
    resolved = logical.resolve(strict=True)
    # Directory junctions need not identify themselves as symbolic links.
    # They must never turn an external directory into a writable project root.
    if resolved == boundary or not resolved.is_relative_to(boundary):
        raise CheckFailure("memory-root", f"{logical.name} resolves outside project memory")
    return MemoryRootAuthority(logical, resolved, None if resolved == logical else resolved.relative_to(boundary).as_posix())


def configure_utf8_stdio() -> None:
    """Make CLI output deterministic on hosts with a non-UTF-8 console code page."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8", errors="strict")


def require_supported_python(version: tuple[int, int] | None = None) -> None:
    current = version or sys.version_info[:2]
    if current < (3, 10):
        print("usage error: Python 3.10+ is required", file=sys.stderr)
        raise SystemExit(2)


def direct_exists(path, *, directory=False):
    """Refuse links (including broken links and Windows junctions) before following them."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    expected = stat.S_ISDIR(info.st_mode) if directory else (
        stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    )
    if not expected or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Refusing linked or unexpected path: {path}")
    return True


def direct_destination(dest):
    """Reject redirects even when the final directory has not been created."""
    if ".." in dest.parts:
        raise ValueError(f"Use a direct destination without '..': {dest}")
    for folder in [*reversed(dest.parents), dest]:
        # macOS aliases for system locations, including its standard temporary folders.
        if sys.platform == "darwin" and folder in (Path("/var"), Path("/tmp")):
            if folder.resolve() == Path("/private") / folder.name:
                continue
        direct_exists(folder, directory=True)
    return dest.resolve()


def atomic_write_bytes(path: Path, content: bytes, *, before_replace: Callable[[], None] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        if before_replace is not None:
            before_replace()
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise
