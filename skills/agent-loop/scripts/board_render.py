"""Bundle one fixed offline Dashboard. Project text never becomes executable markup."""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
import re
import stat
from pathlib import Path

from board_project import build_project, project_collaboration, summarize
from checker_support import atomic_write_bytes, discover_memory_root_authority
from offline import page

MARKER = "<!doctype html>\n<!-- Agent Loop project dashboard -->\n"
VIEWS = ("overview", "needs", "tasks", "memory", "tidy")
SNAPSHOT_TIME = re.compile(rb'<time id="snapshot-time" datetime="\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ">')


def render(data: dict) -> str:
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    payload = payload.translate(str.maketrans({"<": r"\u003c", ">": r"\u003e", "&": r"\u0026"}))
    return page("dashboard", DATA=payload, GENERATED=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                styles=["dashboard/dashboard.css", "dashboard/work.css", "shared/markdown.css",
                        "dashboard/reader.css"],
                scripts=["dashboard/reader.js", "dashboard/work.js", "dashboard/graph.js",
                         "dashboard/dashboard.js"])


def _existing(path: Path) -> os.stat_result | None:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("拒绝覆盖链接或特殊文件形式的看板。")
    with path.open("rb") as html:
        if html.read(len(MARKER)) != MARKER.encode():
            raise ValueError("目标位置已有其他文件，已保留原内容。")
    return info


def _directory(parent, name):
    path = parent / name
    if path.is_symlink() or path.resolve() != path or (path.exists() and not path.is_dir()):
        raise ValueError("看板输出目录不安全，原件未改。")
    return path


def export_project(root, *, view="overview", if_present=False, host="codex"):
    """Write only the generated, private HTML, never a note or instruction."""
    source = discover_memory_root_authority(root, allow_missing=True)
    if (root / ".git").is_dir():
        folder = _directory(_directory(root, ".git"), "agent-loop")
    else:
        memory = source.resolved if source else _directory(root, ".agent-loop")
        folder = _directory(memory, ".local")
    path = folder / "dashboard.html"
    existing = _existing(path)
    if if_present and existing is None:
        return dict(command="board", refreshed=False)
    model = build_project(root, documents=True)
    if not source and folder.name == ".local":
        # The first export creates this notes directory. Record it on that first page too.
        model["source"] = folder.parent.name
    model["host"] = host
    model["collaboration"] = project_collaboration(root, host=host)
    # A local snapshot only. An older/partial installation can still export the board.
    try:
        from maintain import maintenance_snapshot
    except ImportError:
        model["maintenance"] = {"state": "unknown"}
    else:
        model["maintenance"] = maintenance_snapshot(root)
    html = render(model).encode("utf-8")
    result = dict(**summarize(model), collaboration=model["collaboration"], command="board", board=str(path),
                  url=path.as_uri() + "#" + view, refreshed=True)
    if existing is not None:
        # Keep the original export time if only the clock changed.
        private = os.name != "posix" or not (existing.st_mode & 0o077)
        if private and existing.st_size == len(html):
            prior = path.read_bytes()
            if SNAPSHOT_TIME.sub(b"", prior, count=1) == SNAPSHOT_TIME.sub(b"", html, count=1):
                result["refreshed"] = False
                return result
        atomic_write_bytes(path, html)
    else:
        folder.mkdir(parents=True, exist_ok=True)
        with open(path, "xb", opener=lambda name, flags: os.open(name, flags, 0o600)) as stream:
            stream.write(html)
    return result
