"""Optional, read-only display of 1.x documents. Migration is handled by Codex."""
from __future__ import annotations

import os
from pathlib import Path
import re
import stat

from board_inventory import inventory
from board_memory import project_memory
from board_text import visible_markdown


# Read only recognized records. In particular, do not sweep repository code, remote
# entry files, the environment map, private checkpoint payloads or arbitrary links.
_DOCUMENT = re.compile(
    r"tasks\.md|project\.md|project/(?:architecture|boundaries|capabilities|domain-language|product-context|testing)\.md"
    r"|decisions/(?:[^/]+/)*[^/]+\.md|requirements/(?:[^/]+/)*[^/]+\.md"
    r"|features/archive\.md|features/(?:\d{4}-\d{2}/)?[^/]+/(?:spec|tasks|notes|tasks/(?:[^/]+/)*[^/]+)\.md"
    r"|changes/\d{4}-\d{2}/[^/]+\.md"
)
_TREES = {"project", "decisions", "requirements", "features", "changes"}


def documents(memory: Path, warnings: list[str]) -> dict[str, str]:
    docs = {}

    def unreadable(_):
        warnings.append("部分目录无法读取，列表可能不完整。")

    for folder, dirs, files in os.walk(memory, onerror=unreadable, followlinks=False):
        base = Path(folder)
        accepted = []
        for name in sorted(dirs):
            if (base == memory and name not in _TREES) or name.startswith("."):
                continue
            item = base / name
            try:
                external = item.is_symlink() or item.resolve(strict=True) != item
            except (OSError, RuntimeError):
                external = True
            if external:
                warnings.append(f"已跳过外部或链接目录 {item.relative_to(memory).as_posix()}。")
            else:
                accepted.append(name)
        dirs[:] = accepted
        for name in sorted(files):
            item = base / name
            key = item.relative_to(memory).as_posix()
            if not _DOCUMENT.fullmatch(key):
                continue
            try:
                info = item.lstat()
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or item.resolve() != item or info.st_size > 8 * 1024 * 1024:
                    warnings.append(f"已跳过链接、特殊文件或大于 8 MiB 的记录 {key}。")
                    continue
                raw = item.read_bytes()
                text = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
                docs[key] = visible_markdown(text, skip_indented_examples=True)
            except (OSError, UnicodeError):
                warnings.append(f"无法读取 UTF-8 记录 {key}，列表可能不完整。")
    return docs


def projection(docs):
    content = inventory(docs)
    needs, tasks = content["needs"], content["tasks"]
    facts = project_memory(docs, needs, tasks)
    # Reuse only the graph's resolved spec citations. A feature-wide decision
    # never implies that every task in that Feature used it.
    features = content["features"]
    by_spec = {row["path"]: row for row in features}
    for edge in facts["relations"]:
        source = facts["sources"].get(edge["from"])
        if source and source[2] in by_spec:
            decisions = by_spec[source[2]]["decisionIds"]
            if edge["to"] not in decisions:
                decisions.append(edge["to"])
    return content, facts



def add_history(model, memory):
    """Keep old facts and links for reference, without a second execution path."""
    docs = documents(memory, model["warnings"])
    if not docs:
        return
    content, facts = projection(docs)
    for group in ("needs", "tasks", "features"):
        for item in content[group]:
            item["archived"] = True
        model[group].extend(content[group])
    for note in facts["memory"]:
        note["state"] = "历史参考"
        model["memory"].append(note)
    model["sources"].update(facts["sources"])
    model["relations"].extend(facts["relations"])
