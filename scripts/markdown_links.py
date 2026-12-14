"""Find Markdown link destinations without following links or touching files."""
from __future__ import annotations

import re
from typing import Iterator


LINK_OPEN_RE = re.compile(r"!?\[(?:\\[^\r\n]|[^\[\]\\\r\n])*\]\(\s*")
ANGLE_DESTINATION_RE = re.compile(r"<[^>\r\n]+>")
DEFINITION = re.compile(r"^ {0,3}\[([^\]\n]+)\]:[ \t]*(<[^>\n]+>|\S+)[^\n]*$", re.M)
REFERENCE = re.compile(r"(?<!\\)\[([^\[\]\n]+)\]\[([^\[\]\n]*)\]")


def split_definitions(text: str) -> tuple[str, dict[str, str]]:
    """Keep definitions out of task summaries and resolve them per document."""
    targets = {}

    def collect(match):
        targets.setdefault(match[1].strip().casefold(), match[2])
        return ""

    return DEFINITION.sub(collect, text), targets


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
        if char == "(":
            depth += 1
        elif char == ")":
            if not depth:
                break
            depth -= 1
        cursor += 1
    return cursor


def markdown_targets(content: str, definitions: dict[str, str]) -> Iterator[str]:
    """Yield destinations of inline and explicit reference links in this section."""
    if definitions:
        for ref in REFERENCE.finditer(content):
            label = (ref[2] or ref[1]).strip().casefold()
            if label in definitions:
                yield definitions[label]
    cursor = 0
    while opening := LINK_OPEN_RE.search(content, cursor):
        start = opening.end()
        cursor = destination_end(content, opening)
        if cursor > start:
            yield content[start:cursor]
