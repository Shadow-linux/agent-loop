"""Bundle one fixed offline Dashboard. Project text never becomes executable markup."""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import stat
from pathlib import Path

from board_project import build_project, summarize
from checker_support import atomic_write_bytes, discover_memory_root_authority

ASSETS = Path(__file__).resolve().parents[1] / "templates" / "dashboard"
MARKER = "<!doctype html>\n<!-- Agent Loop project dashboard -->\n"
VIEWS = ("overview", "needs", "tasks", "memory", "tidy")


def render(data: dict) -> str:
    def bundle(*names):
        return "\n".join((ASSETS / name).read_text(encoding="utf-8") for name in names)

    shell = bundle("index.html")
    style = bundle("dashboard.css", "work.css", "reader.css")
    script = bundle("marked.umd.js", "reader.js", "work.js", "graph.js", "dashboard.js")
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    payload = payload.translate(str.maketrans({"<": r"\u003c", ">": r"\u003e", "&": r"\u0026"}))
    # One substitution pass. Even literal template tokens inside project text stay data.
    parts = {"HASH": digest, "CSS": style, "JS": script, "DATA": payload}
    return re.sub(r"@@(HASH|CSS|JS|DATA)@@", lambda m: parts[m[1]], shell)


def _existing(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("拒绝覆盖链接或特殊文件形式的看板。")
    with path.open("rb") as html:
        if html.read(len(MARKER)) != MARKER.encode():
            raise ValueError("目标位置已有其他文件，已保留原内容。")
    return True


def _directory(parent, name):
    path = parent / name
    if path.is_symlink() or path.resolve() != path or (path.exists() and not path.is_dir()):
        raise ValueError("看板输出目录不安全，原件未改。")
    return path


def export_project(root, *, view="overview", if_present=False):
    """Write only the generated, private HTML, never a note or instruction."""
    source = discover_memory_root_authority(root, allow_missing=True)
    if (root / ".git").is_dir():
        folder = _directory(_directory(root, ".git"), "agent-loop")
    else:
        memory = source.resolved if source else _directory(root, ".agent-loop")
        folder = _directory(memory, ".local")
    path = folder / "dashboard.html"
    exists = _existing(path)
    if if_present and not exists:
        return dict(command="board", refreshed=False)
    model = build_project(root, documents=True)
    html = render(model).encode("utf-8")
    if exists:
        atomic_write_bytes(path, html)
    else:
        folder.mkdir(parents=True, exist_ok=True)
        with open(path, "xb", opener=lambda name, flags: os.open(name, flags, 0o600)) as stream:
            stream.write(html)
    return dict(**summarize(model), command="board", board=str(path),
                url=path.as_uri() + "#" + view, refreshed=True)
