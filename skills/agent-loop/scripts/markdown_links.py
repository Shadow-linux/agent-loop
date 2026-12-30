"""Find Markdown link destinations without following links or touching files."""
from __future__ import annotations

import re
from typing import Iterator


LINK_OPEN_RE = re.compile(r"!?\[(?:\\[^\r\n]|[^\[\]\\\r\n])*\]\(\s*")
# Allow bracketed asides and wrapped images in captions. Keep nesting bounded.
_CHAR = r"\\[^\r\n]|[^\[\]\\\r\n]"
_CAPTION = _CHAR
for _ in range(5):
    _CAPTION = rf"{_CHAR}|\[(?:{_CAPTION})*\]"
CAPTION_OPEN = re.compile(rf"!?\[((?:{_CAPTION})*)\]\([ \t]*")
_AFTER_LABEL = re.compile(r"(?<=\])\([ \t]*(?=[^\s)])")
SOFT_BREAK = re.compile(r"(?<!\n)\n(?![ \t]*(?:\n|#{1,6}\s|>|\||[-+*]\s|\d+[.)]\s))")
ANGLE_DESTINATION_RE = re.compile(r"<[^>\r\n]+>")
TITLE = r"""(?:"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|\((?:\\.|[^()\\\n])*\))"""
# If a reference title wraps, hide the destination but leave continuation
# lines in place. A later progress line must survive even a malformed title.
_WRAPPED_TITLE = r"""(?=[ \t]+(?:"[^"\n]*|'[^'\n]*|\([^()\n]*)\n)"""
# A dangling "[label]:" must not swallow a progress field on the next line.
# Only join path-like continuations at the same quote depth.
_PATH_START = r"(?=<|\.{1,2}/|/|[a-zA-Z]+://|[^\s<>:：]+\.md(?:[ \t#?]|$))"
DEFINITION = re.compile(
    r"^ {0,3}(?P<quote>(?:>[ \t]*|(?:[-+*]|\d{1,9}[.)])[ \t]+)*)"
    r"\[(?P<label>[^\]\n]+)\]:[ \t]*(?:\n[ \t]*(?P<continued>(?:>[ \t]*)*)" + _PATH_START + r")?"
    r"(?P<target><[^>\n]+>|[^\s<>]+)(?:(?:[ \t]+" + TITLE + r")?[ \t]*$|" + _WRAPPED_TITLE + r")", re.M
)
_QUOTE = r" {0,3}(?:>[ \t]*)+"
_FIRST_QUOTE = re.compile(r"(?: {0,3}(?:[-+*]|\d{1,9}[.)])[ \t]+)?" + _QUOTE)
REFERENCE = re.compile(r"\[([^\[\]\n]+)\]\[([^\[\]\n]*)\]")
INLINE_END = re.compile(r"(?:\s+" + TITLE + r")?\s*\)")
# Equal-length backtick runs can enclose soft line breaks, but not new blocks.
CODE_SPAN = re.compile(
    r"(?<![\\`])(`+)(?!`)(?:[^\n]|\n(?![ \t]*(?:\n|#{1,6}\s|>|[-+*]\s|\d+[.)]\s)))*?(?<!`)\1(?!`)"
)


def split_definitions(text: str, public_text) -> tuple[str, dict[str, str]]:
    """Keep definitions out of task summaries and resolve them per document."""
    targets = {}

    def same_container(match):
        return match["continued"] is None or match["continued"].count(">") == match["quote"].count(">")

    # Keep the example readable while preventing its lines from becoming hints.
    text = CODE_SPAN.sub(lambda m: m[0].replace("\n", " "), text)
    if "]:" in text:
        # Never link through a hidden definition. Still strip its destination
        # from the reading view, before sections and fields are separated.
        for match in DEFINITION.finditer(public_text(text)):
            if same_container(match):
                targets.setdefault(match["label"].strip().casefold(), match["target"])
        text = DEFINITION.sub(lambda m: "" if same_container(m) else m[0], text)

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


def _inline_scan(text: str) -> str:
    """Mask soft breaks inside a quote without changing offsets outside links."""
    if "\n" not in text:
        return text
    if ">" in text:
        def continuation(m):
            start = text.rfind("\n", 0, m.start()) + 1
            prefix = _FIRST_QUOTE.match(text, start, m.start())
            if prefix and prefix.end() < m.start() and prefix[0].count(">") == m[0].count(">"):
                return " " * len(m[0])
            return m[0]

        text = re.sub(r"\n" + _QUOTE + r"(?=[^\s>])", continuation, text)
    return SOFT_BREAK.sub(" ", text)


def inline_captions(text: str, *, keep_markup=False) -> str:
    """Strip balanced destinations, optionally keeping labels marked as links."""
    # Match across soft breaks, but preserve every line outside an actual link.
    scan = _inline_scan(text)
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
    rendered = "".join(parts)
    # An unusually deep caption can exceed the hint reader's nesting limit.
    # Still conceal complete destinations, without consuming the next field.
    if "](" in rendered:
        scan = _inline_scan(rendered)
        parts = []
        start = cursor = 0
        while opening := _AFTER_LABEL.search(scan, cursor):
            cursor = destination_end(scan, opening)
            if cursor > opening.end() and (end := INLINE_END.match(scan, cursor)):
                parts.extend((rendered[start:opening.start()], "()" if keep_markup else ""))
                start = cursor = end.end()
        parts.append(rendered[start:])
        rendered = "".join(parts)
    if keep_markup:
        return rendered
    # Keep concealing older, unescaped paths containing spaces.
    return re.sub(r"!?\[([^\[\]]*)\]\((?:[^()]|\([^()]*\))*\)", r"\1", rendered)


def _escaped(content: str, pos: int) -> bool:
    before = pos
    while before and content[before - 1] == "\\":
        before -= 1
    return (pos - before) % 2 == 1


def _link_label(text: str, pos: int) -> bool:
    """The '[' starts a link unless escaped or prefixed by an unescaped '!'."""
    return not _escaped(text, pos) and (not pos or text[pos - 1] != "!" or _escaped(text, pos - 1))


def markdown_targets(content: str, definitions: dict[str, str]) -> Iterator[str]:
    """Yield destinations of inline and explicit reference links in this section."""
    content = CODE_SPAN.sub(" ", content)
    if definitions:
        # Brackets inside a URL or its title are not references to other notes.
        captions = _inline_scan(inline_captions(content))
        # With [![alt][image]][link], only the outer destination is a link.
        captions = re.sub(r"!\[([^\[\]\n]+)\]\[[^\[\]\n]*\]",
                          lambda m: m[0] if _escaped(captions, m.start()) else m[1], captions)
        for ref in REFERENCE.finditer(captions):
            label = (ref[2] or ref[1]).strip().casefold()
            if label in definitions and _link_label(captions, ref.start()):
                yield definitions[label]
    content = _inline_scan(content)
    cursor = 0
    while opening := CAPTION_OPEN.search(content, cursor):
        start = opening.end()
        cursor = destination_end(content, opening)
        if cursor > start and (end := INLINE_END.match(content, cursor)):
            if _link_label(content, opening.start(1) - 1):
                yield re.sub(r"\\([()])", r"\1", content[start:cursor])
            cursor = end.end()
