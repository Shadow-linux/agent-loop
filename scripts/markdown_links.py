"""Find Markdown link destinations without following links or touching files."""
from __future__ import annotations

import re
from typing import Iterator


LINK_OPEN_RE = re.compile(r"!?\[(?:\\[^\r\n]|[^\[\]\\\r\n])*\]\(\s*")
ANGLE_DESTINATION_RE = re.compile(r"<[^>\r\n]+>")
TITLE = r"""(?:"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|\((?:\\.|[^()\\\n])*\))"""
DEFINITION = re.compile(
    r"^ {0,3}\[([^\]\n]+)\]:[ \t]*(<[^>\n]+>|[^\s<>]+)(?:[ \t]+" + TITLE + r")?[ \t]*$", re.M
)
REFERENCE = re.compile(r"(?<!\\)\[([^\[\]\n]+)\]\[([^\[\]\n]*)\]")
INLINE_END = re.compile(r"(?:\s+" + TITLE + r")?\s*\)")
# Equal-length backtick runs can enclose soft line breaks, but not new blocks.
CODE_SPAN = re.compile(
    r"(?<![\\`])(`+)(?!`)(?:[^\n]|\n(?![ \t]*(?:\n|#{1,6}\s|>|[-+*]\s|\d+[.)]\s)))*?(?<!`)\1(?!`)"
)


def split_definitions(text: str) -> tuple[str, dict[str, str]]:
    """Keep definitions out of task summaries and resolve them per document."""
    targets = {}

    def collect(match):
        targets.setdefault(match[1].strip().casefold(), match[2])
        return ""

    # Keep the example readable while preventing its lines from becoming hints.
    text = CODE_SPAN.sub(lambda m: m[0].replace("\n", " "), text)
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
    content = CODE_SPAN.sub(" ", content)
    if definitions:
        for ref in REFERENCE.finditer(content):
            label = (ref[2] or ref[1]).strip().casefold()
            if label in definitions:
                yield definitions[label]
    cursor = 0
    while opening := LINK_OPEN_RE.search(content, cursor):
        start = opening.end()
        before = opening.start()
        while before and content[before - 1] == "\\":
            before -= 1
        if (opening.start() - before) % 2:
            cursor = start
            continue
        cursor = destination_end(content, opening)
        if cursor > start and (end := INLINE_END.match(content, cursor)):
            yield content[start:cursor]
            cursor = end.end()
