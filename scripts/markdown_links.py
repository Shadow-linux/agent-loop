"""Find Markdown link destinations without following links or touching files."""
from __future__ import annotations

import re
from typing import Iterator


LINK_OPEN_RE = re.compile(
    r"(?P<inline>!?\[(?:\\[^\r\n]|[^\[\]\\\r\n])*\]\(\s*)|"
    r"^[ \t]*\[[^\]\r\n]+\]:\s*", re.MULTILINE,
)
ANGLE_DESTINATION_RE = re.compile(r"<[^>\r\n]+>")


def destination_end(content: str, opening: re.Match[str]) -> int:
    """Exclude titles but retain angle brackets and balanced filename parentheses."""
    cursor = opening.end()
    if content.startswith("<", cursor):
        wrapped = ANGLE_DESTINATION_RE.match(content, cursor)
        return wrapped.end() if wrapped else cursor
    depth = 0
    while cursor < len(content) and not content[cursor].isspace():
        char = content[cursor]
        if char == "\\" and content[cursor + 1:cursor + 2] in ("(", ")", "\\"):
            cursor += 2
            continue
        if opening["inline"]:
            if char == "(":
                depth += 1
            elif char == ")":
                if not depth:
                    break
                depth -= 1
        cursor += 1
    return cursor


def markdown_targets(content: str) -> Iterator[tuple[int, int]]:
    """Yield destination spans for the offline graph."""
    cursor = 0
    while opening := LINK_OPEN_RE.search(content, cursor):
        start = opening.end()
        cursor = destination_end(content, opening)
        if cursor > start:
            yield start, cursor
