"""Plain summaries and safe Markdown excerpts for the offline board."""
import re

if __package__:
    from .markdown_links import inline_captions
else:
    from markdown_links import inline_captions


_SENSITIVE = re.compile(
    r"(?i)(?:\b(?:[\w-]{0,48}(?:secret|token|password|api[_ -]?key|credential|host|env|command|url)s?|"
    r"access key|test account|ssh|curl|bearer|npm|pnpm|pytest)\b|"
    r"^(?:git|export|python3?|bash|sh|docker|make|sudo)\s|"
    r"(?:\b\w{1,64}_\w{1,64}|passphrase|secret key)\s*[:：=]|"
    r"(?:密码|令牌|密钥|主机|命令|环境变量|environment|access|evidence|confirmed by|"
    r"guidance language|user(?:name)?|auth|account|server|path)\s*[:：=]|"
    r"://|/Users/|/home/|\b[A-Z_]\w*=\S|\$[({A-Z_])"
)
_BULLET = re.compile(r"^(?:[-*+]|\d+[.)])\s+")


def heading_pattern(marker):
    """Share Markdown heading boundaries between examples, tasks and history."""
    return re.compile(r"^ {0,3}" + marker + r"([ \t].*|)$", re.M)


HEADING = heading_pattern(r"(#{1,6})")


def summary_line(line):
    line = _BULLET.sub("", line.strip()).strip(" *`\t")
    if (not line.strip("-|:： ") or line.startswith(("|", "#", "<")) or line.endswith((":", "："))
            or " | " in line or line.casefold() in {"none", "n/a", "unknown", "tbd"} or _SENSITIVE.search(line)):
        return ""
    return line[:360]


def note_content(line):
    return _BULLET.sub("", line.strip())


def _captions(text):
    # Keep captions, never destinations. The separate relationship reader resolves
    # references against known notes without opening any linked file.
    if "](" in text:
        text = inline_captions(text)
    return re.sub(r"!?\[([^\[\]]+)\]\[[^\[\]]*\]", r"\1", text)


def _private(text):
    # Check the readable text as well as the decorated line. A quote, heading,
    # checklist or bold marker must not hide a command or a private field.
    # Runner names in prose are useful evidence. Invocation arguments are private.
    if re.search(r"\b(?:p?npm\s+(?:run|exec)\b|pytest\s+(?:[-./~]|tests?/))", text, re.I):
        return True
    visible = re.sub(r"\b(?:pytest|npm|pnpm)\b", "", text)
    if _SENSITIVE.search(visible):
        return True
    bare = re.sub(r"[*`~]|__", "", visible)
    for cell in bare.split("|"):
        cell = re.sub(r"^(?:\s*(?:>+|#{1,6}|[-+]|\d+[.)]|\[[ xX]\])\s*)+", "", cell)
        cell = re.sub(r"^(?:下一步|进展|已核验|已交付|Next|Progress|Verified|Delivered)\s*[:：]\s*", "", cell.strip(), flags=re.I)
        if _SENSITIVE.search(cell) or re.fullmatch(r"密码|令牌|密钥|环境变量", cell.strip()):
            return True
    return False


def note_lines(text):
    """Drop private table rows before either summaries or documents can use them."""
    # A destination can span lines. Keep link syntax until progress hints are parsed.
    if "](" in text and "\n" in text:
        text = inline_captions(text, keep_markup=True)
    lines = text.splitlines()
    in_table = hidden = False
    for i, line in enumerate(lines):
        if "|" not in line:
            in_table = hidden = False
        else:
            # Only a table header should hide subsequent rows. An ordinary line
            # containing a pipe might be a next step that must remain visible.
            separator = lines[i + 1].lstrip(" >\t").rstrip() if i + 1 < len(lines) else ""
            if "|" in separator and all(re.fullmatch(r":?-+:?", cell.strip())
                                        for cell in separator.strip("|").split("|")):
                in_table = True
                hidden = _private(_captions(line))
            if hidden or (in_table and _private(_captions(line))):
                continue
        yield line


def reading_line(raw):
    """Return only the Markdown that the offline reader can display."""
    line = _captions(raw.rstrip())
    stripped = line.lstrip()
    if stripped.startswith("<") or re.match(r"^#(?:[ \t]|$)", stripped) or _private(line):
        return ""
    return line


def reading_body(lines, document):
    """Keep Markdown layout only in the board. Omit examples, comments and private data."""
    if document is None:
        return
    shown, length = [], 0
    for raw in lines:
        line = reading_line(raw)
        if not line and (not shown or not shown[-1]):
            continue
        if length + len(line) > 65536:
            if not shown:
                shown.append(line[:65536])
            document["truncated"] = True
            break
        length += len(line) + 1
        shown.append(line)
    document["body"] = "\n".join(shown).strip()


def reading_hint(raw, fallback):
    """Preserve safe inline formatting in a separate result or next-step field."""
    text = _captions(note_content(raw))
    parts = re.split(r"[:：]", text, maxsplit=1)
    if len(parts) < 2 or _private(text) or _private(parts[1].strip()):
        return fallback
    return parts[1].strip()[:1400]


def note_line(line, *, limit=480):
    """Show the prose of a user-authored note, without making Markdown executable."""
    text = note_content(line)
    if not text or text.startswith(("#", "|", "<")):
        return ""
    text = _captions(text).replace("`", "")
    # Names of test runners are ordinary evidence in these purpose-written notes.
    if _private(text):
        # Do not let a redacted follow-up make open work look complete.
        if re.match(r"(?:下一步|Next)\s*[:：]\s*\S", text, re.I):
            return "下一步：有后续事项，请查看原始笔记。"
        return ""
    return text[:limit]


def visible_markdown(text, *, skip_indented_examples=False):
    """Skip commented text and fenced examples when extracting note summaries."""
    shown, fence = [], None
    block_start = True
    for line in text.splitlines():
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{%d,}" % len(fence) + r"[ \t]*", line):
                fence = None
                block_start = True
        elif match := re.match(r" {0,3}(`{3,}|~{3,})", line):
            fence = match[1]
        elif skip_indented_examples and block_start and re.match(r" {4}| {0,3}\t", line):
            continue
        else:
            shown.append(line)
            block_start = not line.strip() or HEADING.match(line) is not None
    return re.sub(r"<!--.*?(?:-->|\Z)", "", "\n".join(shown), flags=re.S)
