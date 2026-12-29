"""Find Markdown link destinations without following links or touching files."""
from __future__ import annotations

import re
from typing import Iterator


LINK_OPEN_RE = re.compile(r"!?\[(?:\\[^\r\n]|[^\[\]\\\r\n])*\]\(\s*")
# A caption may itself contain a bracketed aside, even for links we do not graph.
CAPTION_OPEN = re.compile(r"!?\[((?:\\[^\r\n]|[^\[\]\\\r\n]|\[[^\[\]\r\n]*\])*)\]\([ \t]*")
SOFT_BREAK = re.compile(r"(?<!\n)\n(?![ \t]*(?:\n|#{1,6}\s|>|\||[-+*]\s|\d+[.)]\s))")
ANGLE_DESTINATION_RE = re.compile(r"<[^>\r\n]+>")
TITLE = r"""(?:"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|\((?:\\.|[^()\\\n])*\))"""
DEFINITION = re.compile(
    r"^ {0,3}\[([^\]\n]+)\]:[ \t]*(<[^>\n]+>|[^\s<>]+)(?:[ \t]+" + TITLE + r")?[ \t]*$", re.M
)
REFERENCE = re.compile(r"\[([^\[\]\n]+)\]\[([^\[\]\n]*)\]")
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
    text = DEFINITION.sub(collect, text)

    def fold_reference(match):
        # Only a defined link may join lines. Leave separate blocks untouched.
        ref = REFERENCE.fullmatch(SOFT_BREAK.sub(" ", match[0]))
        if ref and (ref[2] or ref[1]).strip().casefold() in targets:
            return ref[0]
        return match[0]

    if targets and "][" in text:
        text = re.sub(r"(?<!\\)\[[^\[\]]+\]\[[^\[\]]*\]", fold_reference, text)
    return text, targets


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


def inline_link(text: str, pos: int):
    """Return the caption, destination and whole-link end offsets for a complete link."""
    if opening := CAPTION_OPEN.match(text, pos):
        dest = destination_end(text, opening)
        if closing := INLINE_END.match(text, dest):
            return opening.end(1), dest, closing.end()
    return None


def inline_captions(text: str, *, keep_markup=False) -> str:
    """Strip balanced destinations, optionally keeping labels marked as links."""
    # Match across soft breaks, but preserve every line outside an actual link.
    scan = SOFT_BREAK.sub(" ", text) if "\n" in text else text
    parts = []
    cursor = start = 0
    while opening := CAPTION_OPEN.search(scan, cursor):
        cursor = destination_end(scan, opening)
        if end := INLINE_END.match(scan, cursor):
            caption = opening[1]
            if "](" in caption:  # An image wrapped in a link.
                caption = inline_captions(caption)
            parts.extend((text[start:opening.start()], f"[{caption}]()" if keep_markup else caption))
            start = cursor = end.end()
    parts.append(text[start:])
    if keep_markup:
        return "".join(parts)
    # Keep concealing older, unescaped paths containing spaces.
    return re.sub(r"!?\[([^\[\]]*)\]\((?:[^()]|\([^()]*\))*\)", r"\1", "".join(parts))


def _escaped(content: str, pos: int) -> bool:
    before = pos
    while before and content[before - 1] == "\\":
        before -= 1
    return (pos - before) % 2 == 1


def markdown_targets(content: str, definitions: dict[str, str]) -> Iterator[str]:
    """Yield destinations of inline and explicit reference links in this section."""
    content = CODE_SPAN.sub(" ", content)
    if definitions:
        # Brackets inside a URL or its title are not references to other notes.
        captions = inline_captions(content, keep_markup=True)
        for ref in REFERENCE.finditer(captions):
            label = (ref[2] or ref[1]).strip().casefold()
            if label in definitions and not _escaped(captions, ref.start()):
                yield definitions[label]
    content = SOFT_BREAK.sub(" ", content)
    cursor = 0
    while opening := CAPTION_OPEN.search(content, cursor):
        start = opening.end()
        if _escaped(content, opening.start()):
            cursor = start
            continue
        cursor = destination_end(content, opening)
        if cursor > start and (end := INLINE_END.match(content, cursor)):
            yield re.sub(r"\\([()])", r"\1", content[start:cursor])
            cursor = end.end()
