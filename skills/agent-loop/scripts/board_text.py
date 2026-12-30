"""Plain summaries and safe Markdown excerpts for the offline board."""
import re

if __package__:
    from .markdown_links import CODE_SPAN, inline_captions, inline_link
else:
    from markdown_links import CODE_SPAN, inline_captions, inline_link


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
_DECORATION = re.compile(r"^(?:\[[ xX]\]|\d+[.)]|[\W_])+")
# Strip even imprecise clocks from the start of a command or empty result.
# Only ACTION_TIME establishes an actual timestamp.
LOOSE_CLOCK = r"(?:\d{4}-\d\d-\d\d[T ])?\d\d:\d\d(?::\d\d(?:[.,]\d+)?)?(?: ?(?:Z|[+-]\d\d:?\d\d))?|\d{4}-\d\d-\d\d"
_DATE_PREFIX = re.compile(r"^(?:" + LOOSE_CLOCK + r")(?=[\s:：])", re.I)
ACTION_TIME = re.compile(
    r"(\d{4}-\d\d-\d\d)[T ](\d\d:\d\d(?::\d\d)?) ?(Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)\s+"
)


def heading_pattern(marker):
    """Share Markdown heading boundaries between examples, tasks and history."""
    return re.compile(r"^ {0,3}" + marker + r"([ \t].*|)$", re.M)


HEADING = heading_pattern(r"(#{1,6})")


def summary_line(line):
    line = _BULLET.sub("", line.strip()).strip(" *`\t")
    if (not line.strip("-|:： ") or line.startswith(("|", "#", "<")) or line.endswith((":", "："))
            or " | " in line or line.casefold() in {"none", "n/a", "unknown", "tbd"} or _SENSITIVE.search(line)):
        return ""
    return _captions(line)[:360]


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
    if re.match(r"(?:- )?管理子项目\s+.*[/\\]", text):
        return True
    if re.search(r"pytest|npm", text, re.I):
        invocation = (r"\b(?:p?npm\s+(?:-|(?:run|exec|test)\b)|"
                      r"pytest\s+(?:[-./~]|tests?\b|[^\s/\\]+[/\\]|[^\s/\\]+\.py\b))")
        plain = re.sub(r"[*`]|~~|__", "", text)
        if re.search(invocation, text, re.I) or re.search(invocation, plain, re.I):
            return True
    visible = re.sub(r"\b(?:pytest|npm|pnpm)\b", "", text)
    if _SENSITIVE.search(visible):
        return True
    bare = re.sub(r"[*`~]|__", "", visible)
    for cell in bare.split("|"):
        cell = _DECORATION.sub("", cell)
        cell = re.sub(r"^(?:创建|更新|下一步|进展|已核验|已交付|Created|Updated|Next|Progress|Verified|Delivered)\s*[:：]\s*", "", cell.strip(), flags=re.I)
        # A date, local clock or separator must not conceal a private command.
        cell = _DECORATION.sub("", _DATE_PREFIX.sub("", cell))
        cell = _DECORATION.sub("", re.sub(r"^(?:形成|修正|失效)\s*[:：]", "", cell))
        if _SENSITIVE.search(cell) or re.fullmatch(r"密码|令牌|密钥|环境变量", cell.strip()):
            return True
    return False


def public_link_text(text):
    # A hidden line cannot contribute a path to either the graph or the tidy preview.
    if "[" not in text:
        return ""
    rows = (row for row, _ in note_lines(text, links=True))
    # A soft-wrapped caption may contain a private continuation without "[".
    return "\n".join("" if _private(_captions(row)) else row for row in rows)


def _fold_depth(depth, line):
    for tag in _TAG.finditer(CODE_SPAN.sub("", line)):
        if tag[2].lower() == "details" and not tag[0].endswith("/>"):
            depth = max(0, depth + (-1 if tag[1] else 1))
    return depth


def protect_folded_headings(text):
    """Keep a heading in a nested example from starting a task or history."""
    if "<" not in text:
        return text
    lines = text.split("\n")
    depth = 0
    for i, row in enumerate(lines):
        if depth and HEADING.match(row):
            lines[i] = row.replace("#", r"\#", 1)
        if "<" in row:
            depth = _fold_depth(depth, row)
    return "\n".join(lines)


def note_lines(text, *, fields_only=False, links=False, memory=False):
    """Flag examples for field readers. Filter private rows in displayed notes."""
    # A destination can span lines. Keep link syntax until progress hints are parsed.
    if not (fields_only or links) and "](" in text and "\n" in text:
        text = inline_captions(text, keep_markup=True)
    lines = text.splitlines()
    in_table = hidden = quoted = listed = False
    folded = 0
    private_indent = None
    private_open = False
    for i, line in enumerate(lines):
        # Apply the same list boundary to the reader, action parser and link index.
        # A private item can introduce a value on a further-indented line.
        if private_indent is not None and line.strip():
            expanded = line.expandtabs(4)
            if len(expanded) - len(expanded.lstrip()) > private_indent:
                # Preserve the existence of nested work without exporting any
                # of its text, timestamp or links, once per private parent.
                detail = note_content(line)
                if (not (links or memory or private_open) and
                        (re.match(r"\[\s\]\s+\S", detail) or _OPEN_WORK.match(detail))):
                    yield "- [ ] 有后续事项，请查看原始笔记。", False
                    private_open = True
                continue
            private_indent = None
        in_example = folded
        if not fields_only and "<" in line:
            folded = _fold_depth(folded, line)
        if links and (in_example or folded or re.search(r"<details\b", line, re.I)):
            # Preserve a block boundary without promoting collapsed examples to graph edges.
            yield "", True
            continue
        # An unmarked line can still be a short table row or continue a quote or list.
        item = _BULLET.match(line.lstrip())
        if item and not fields_only and _private(_captions(line)):
            expanded = line.expandtabs(4)
            private_indent = len(expanded) - len(expanded.lstrip())
            private_open = bool(re.match(r"\[\s\]\s+\S", note_content(line)))
        if not line.strip() or HEADING.match(line) or _BREAK.match(line) or line.startswith("\0agent-loop:"):
            in_table = hidden = quoted = listed = False
        elif item:
            in_table = hidden = quoted = False
            listed = bool(line.lstrip()[item.end():].strip())
        if quote := _QUOTE.match(line):
            quoted = bool(line[quote.end():].strip())
        if "|" in line:
            separator = lines[i + 1].lstrip(" >\t").rstrip() if i + 1 < len(lines) else ""
            if "|" in separator and all(re.fullmatch(r":?-+:?", cell.strip())
                                        for cell in separator.strip("|").split("|")):
                in_table = True
                hidden = not fields_only and _private(_captions(line))
        if not fields_only and in_table and (hidden or _private(_captions(line))):
            continue
        # Keep real checklist items and open work. A continuation alone cannot
        # establish a project setting, a delivery or an approval.
        continued = listed and not item and (fields_only or bool(_RESULT.match(line)))
        # Folded examples do not establish success. Keep actual open items visible.
        yield line, in_table or quoted or continued or bool(in_example and (memory or _RESULT.match(note_content(line))))


def reading_line(raw):
    """Return only the Markdown that the offline reader can display."""
    line = _captions(raw.rstrip())
    stripped = line.lstrip()
    if stripped.startswith("<") or re.match(r"^#(?:[ \t]|$)", stripped) or _private(line):
        return ""
    return line


def reading_body(lines, document, *, field="body"):
    """Keep Markdown layout only in the board. Omit examples, comments and private data."""
    if document is None:
        return
    # Reserve the shared excerpt budget for current work before older changes.
    budget = 65536 - len(document.get("body", ""))
    shown, length = [], 0
    for raw in lines:
        line = reading_line(raw)
        if not line and (not shown or not shown[-1]):
            continue
        if length + len(line) > budget:
            if not shown:
                shown.append(line[:budget])
            document["truncated"] = True
            break
        length += len(line) + 1
        shown.append(line)
    document[field] = "\n".join(shown).strip()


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


_CONTAINER = re.compile(r" {0,3}(?:(>) ?|(?:[-+*]|\d{1,9}[.)])(?: {1,4}(?! )| ))")
_QUOTE = re.compile(r" {0,3}> ?")
_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")
_BREAK = re.compile(r" {0,3}([*_-])(?:[ \t]*\1){2,}[ \t]*$")
_MARKUP = re.compile(r"\\[\\<`\[]|`+|<!--|<(?=/?[a-zA-Z])|\[")
_TAG = re.compile(r"""<(/?)([a-zA-Z][\w:-]*)(?=[\s/>])(?:[^<>"']|"[^"]*"|'[^']*')*>""")
_RAW = {"pre", "code", "script", "style", "textarea", "samp", "template"}
_GUIDE_WRAPPERS = {"details", "div", "article", "section", "aside", "figure", "table", "ul", "ol", "dl"}
_OPEN_WORK = re.compile(r"\s*(?:下一步|进展|Next|Progress)\s*[:：]", re.I)
_RESULT = re.compile(r"\s*(?:创建|更新|已核验|已交付|Created|Updated|Verified|Delivered)\s*[:：]", re.I)


def next_detail(line):
    """A bare Next marker can wrap onto one plain line, never a field or section."""
    # Without a timestamp these may be literal verbs in a pending instruction.
    if re.match(r"\s*(?:创建|更新|Created|Updated)\s*[:：]", line, re.I):
        return True
    return not any(pattern.match(line) for pattern in (HEADING, _BREAK, _OPEN_WORK, _RESULT))


def standalone_line(before, after):
    """Keep a setting separate from prose, with managed markers as boundaries."""
    def boundary(line):
        return not line.strip() or line.startswith("\0") or HEADING.match(line) or _BREAK.match(line)

    # A dash underline directly below a choice makes it a Setext heading.
    return boundary(before) and boundary(after) and not re.fullmatch(r" {0,3}-+[ \t]*", after)


def _tag_boundary(tag):
    """Preserve markup boundaries without treating attributes as project evidence."""
    token = tag[0]
    if tag.string[tag.end(2)].isspace() and ("=" in token or "\n" in token):
        return tag.string[tag.start():tag.end(2)] + ("/>" if token.endswith("/>") else ">")
    return token


def _markup_token(text, match, *, raw=False):
    """Consume a literal, comment, link or tag without interpreting its contents twice."""
    start, stop = match.span()
    if match[0] == "<!--":
        close = text.find("-->", stop)
        return (len(text) if close < 0 else close + 3), " ", None
    if match[0].startswith("`"):
        # A fence inside raw HTML cannot span two examples.
        end = text.find("\n", stop) if raw else -1
        if span := CODE_SPAN.match(text, start, end if end >= 0 else len(text)):
            return span.end(), span[0].replace("\n", " "), None
    elif match[0] == "[" and (link := inline_link(text, start)):
        # Strip attributes inside the caption only. Angle-bracket destinations are paths.
        caption, dest, stop = link
        label = _TAG.sub(_tag_boundary, text[start:caption])
        return stop, label + text[caption:dest] + ")", None
    elif match[0] == "<" and (tag := _TAG.match(text, start)):
        return tag.end(), _tag_boundary(tag), tag
    return stop, match[0], None


def _raw_end(text, opening, pairs):
    """Look for a real closing tag before treating Markdown fences as literal data."""
    if opening.start() in pairs:
        return pairs[opening.start()]
    name = opening[2].lower()
    stack = [opening.start()]
    cursor = opening.end()
    while match := _MARKUP.search(text, cursor):
        cursor, _, tag = _markup_token(text, match, raw=True)
        if not tag or tag[2].lower() != name or tag[0].endswith("/>"):
            continue
        if not tag[1]:
            stack.append(tag.start())
        else:
            pairs[stack.pop()] = tag
            if not stack:
                return tag
    # Do not rescan the remaining document for each unmatched literal.
    pairs.update(dict.fromkeys(stack))
    return None


def _append_line(text, start, end, shown, wrappers, pairs, *, guide_tags):
    """Fold wrappers in source order. Only paired raw HTML can hide later Markdown."""
    guide = guide_tags is not None
    cursor = start
    while match := _MARKUP.search(text, cursor, end):
        stop, replacement, tag = _markup_token(text, match)
        if tag:
            name = tag[2].lower()
            if not tag[1] and name in _RAW and not tag[0].endswith("/>"):
                close = _raw_end(text, tag, pairs)
                if close:
                    stop = close.end()
                    replacement = " "
                    if name == "code" and not guide and stop <= end:
                        content = text[tag.end():close.start()]
                        if content.strip() and "`" not in content and "<" not in content:
                            replacement = f"`{content}`"
                elif guide:
                    shown.append("\n\0unclosed\n")
                    return len(text)
            elif tag[1] and wrappers and wrappers[-1][0] == name:
                _, boundary = wrappers.pop()
                del shown[boundary:]
                start = match.start()
                replacement = " "
            elif (not tag[1] and not tag[0].endswith("/>") and
                  (name == "blockquote" or guide and name in guide_tags)):
                wrappers.append((name, len(shown) + 1))
        shown.append(text[start:match.start()])
        if stop > end:
            end = text.find("\n", stop)
            if end < 0:
                end = len(text)
        if replacement == " " and not guide:
            # Removing markup must neither promote a fragment to a result nor
            # conceal an explicit outstanding check just after a closing tag.
            if _OPEN_WORK.match(text, stop, end):
                replacement = "\n"
            elif _RESULT.match(text, stop, end):
                replacement = " … "
        shown.append(replacement)
        start = cursor = stop
    shown.append(text[start:end])
    return end + 1


def _continuation(line, parents):
    """Match prior list padding or quote markers, up to the first container that ended."""
    pos = 0
    for depth, width in enumerate(parents):
        if width is None and (quote := _QUOTE.match(line, pos)):
            pos = quote.end()
        elif width and line.startswith(" " * width, pos):
            pos += width
        else:
            return pos, depth
    return pos, len(parents)


def visible_markdown(text, *, skip_indented_examples=False, guide=False):
    """Keep examples out of project preferences, progress and historical evidence."""
    shown, parents, wrappers, pairs, closing = [], [], [], {}, None
    guide_tags = None
    if guide:
        # Exclude paired HTML examples without treating placeholders like
        # <project> or void tags as wrappers around the rest of the guide.
        guide_tags = _GUIDE_WRAPPERS.union(re.findall(r"</([a-z][\w:-]*)\s*>", text.lower()))
    block_start = True
    cursor = 0
    while cursor < len(text):
        start = cursor
        end = text.find("\n", start)
        if end < 0:
            end = len(text)
        line = text[start:end]
        cursor = end + 1
        if not line.strip():
            if not closing:
                shown.extend((line, "\n"))
                block_start = True
            continue
        expanded = line.expandtabs(4)
        pos, depth = _continuation(expanded, parents)
        if depth < len(parents):
            # A list item or quote can end without an explicit closing fence.
            del parents[depth:]
            closing = None
            block_start = True
        if closing:
            if closing.fullmatch(expanded, pos):
                closing = None
                block_start = True
            continue
        while marker := _CONTAINER.match(expanded, pos):
            parents.append(None if marker[1] else marker.end() - pos)
            pos = marker.end()
        if skip_indented_examples and pos and expanded.startswith("    ", pos):
            continue  # Four spaces beyond a list or quote marker start a code example.
        if match := _FENCE.match(expanded, pos):
            fence = match[1]
            closing = re.compile(r" {0,3}" + fence[0] + "{%d,}" % len(fence) + r"[ \t]*")
            shown.append("\n")  # Keep paragraphs on opposite sides of a sample separate.
            continue
        if skip_indented_examples and not pos and block_start and expanded.startswith("    "):
            continue
        if "<" in line or "`" in line or "](" in line:
            cursor = _append_line(text, start, end, shown, wrappers, pairs, guide_tags=guide_tags)
        else:
            shown.append(line)
        shown.append("\n")
        block_start = bool(HEADING.match(line) or _BREAK.match(line) or _QUOTE.match(line)
                           or line.lstrip().startswith("<!--") or cursor > end + 1)
    if guide and wrappers:
        return "\0unclosed"
    return "".join(shown).removesuffix("\n")
