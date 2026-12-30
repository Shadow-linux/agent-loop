"""Read-only project memory and relationships from a visible Markdown snapshot.

This projection never resolves external links or decides whether work is authorized.
Only named evidence fields contribute links. A Feature citation is not a Task use.
"""
from __future__ import annotations

import posixpath
import re
from collections import defaultdict
from datetime import date
from urllib.parse import unquote, urlsplit

if __package__:
    from .board_inventory import record_id, task_rows
    from .board_text import _BULLET, note_lines, public_link_text, summary_line as _clean
    from .markdown_links import LINK_OPEN_RE, destination_end, inline_captions, split_definitions
else:
    from board_inventory import record_id, task_rows
    from board_text import _BULLET, note_lines, public_link_text, summary_line as _clean
    from markdown_links import LINK_OPEN_RE, destination_end, inline_captions, split_definitions

# Keep the source allowlist narrow. Commands, credentials, environments, entry
# pointers, personal review records and execution logs don't belong in this view.
_PROJECT = re.compile(r"project\.md|project/(architecture|boundaries|capabilities|domain-language|product-context|testing)\.md")
_SECTIONS = {
    "project summary": "项目概况", "product context": "产品背景", "project principles": "项目原则",
    "domain language": "领域术语", "development rules": "开发规则", "testing rules": "测试规则",
    "known constraints": "已知约束", "long-term decisions": "长期决策", "capabilities": "项目能力",
    "project entry uncertainties": "未决问题", "open uncertainties": "未决问题",
    "system shape": "系统结构", "dependency direction": "依赖方向", "cross-boundary rules": "边界规则",
    "architecture decisions": "架构决策", "durable boundaries": "项目边界", "terms": "领域术语",
    "product positioning": "产品定位", "target users": "目标用户", "core workflows": "核心流程",
    "durable business rules": "业务规则", "cross-feature product constraints": "跨功能约束",
    "durable out of scope": "范围限制", "open product questions": "未决问题",
    "capability gaps": "未决问题", "testing gaps": "未决问题", "boundary questions": "未决问题",
    "terminology conflicts": "未决问题",
}
_SECTIONS.update({label: label for label in _SECTIONS.values()})
_RESUME = re.compile(
    r"(?i)^(?:[-*+] )?(?:Current (?:Work|Stage|Task|Feature|Memory Merge (?:Report|Status|Blocker))|"
    r"Active (?:Feature|Task)|Paused Features?|Target Release Context|Next Suggested Action|"
    r"Gate Mode(?: Scope| Stop Conditions)?|Feature Follow-up Lookback|Recent Feature Flow-back Policy|"
    r"下一步建议|当前任务|当前阶段|当前功能|暂停的功能)\s*[:：]"
)
_SLICE = re.compile(r"DS-[\w-]+")


def _sections(text):
    parts = re.split(r"(?m)^ {0,3}#{2,6}[ \t]+(.+)$", text)
    result = defaultdict(list)
    result[""].append(parts[0])
    for heading, body in zip(parts[1::2], parts[2::2]):
        key = heading.strip(" #\t").casefold()
        result[key].append(body)
    return {key: "\n".join(values) for key, values in result.items()}


def _declarations(text):
    """Keep explicit review and citation fields, including real nested list items."""
    # Preserve a nonempty separator. Dropping a quoted line could join unrelated lists.
    return "\n".join("> " + line if embedded else line for line, embedded in note_lines(text, fields_only=True))


def _values(text, field, *, citations=False):
    """Read a named field or its following list, stopping before adjacent fields."""
    pattern = re.compile(rf"^\s*(?:[-*+] )?(?:{field})[ \t]*[:：][ \t]*(.*)$", re.I)
    listing = False
    for line in text.splitlines():
        match = pattern.match(line)
        if match:
            value = match[1].strip()
            listing = not value
            if value:
                yield value
        elif listing and line.strip():
            bullet = _BULLET.match(line.lstrip())
            value = _BULLET.sub("", line.strip())
            listing = bool(bullet)
            if listing and re.match(r"[\w -]+[:：]", value):
                listing = citations and _citation_item(value, field)
            if listing:
                yield value


def _field(text, field):
    values = list(_values(text, field))
    return values[0].strip(" \t`") if len(values) == 1 else ("?" if values else "")


def _summary(text):
    if "[" in text:
        text, _ = split_definitions(text, public_link_text)
        text = inline_captions(text)
    return " ".join(filter(None, map(_clean, text.splitlines())))[:360]


def _table(body, *, citations=False):
    for line in body.splitlines():
        if line.strip().startswith("|"):
            trim = " \t" if citations else " \t`"
            yield [cell.strip(trim) for cell in line.strip().strip("|").split("|")]


def _history(header, review="", snapshot=""):
    events = [(_field(header, "Created"), "来源文件创建"), (_field(header, "Updated"), "来源文件更新")]
    if _field(review, "Decision").casefold() == "accepted":
        events.insert(1, (_field(review, "Confirmed At"), "记录了人工接受决定"))
    if snapshot:
        events.append((_field(snapshot, "Last Compatibility Check"), "核对上游兼容性"))
    history = []
    for value, label in events:
        try:
            day = date.fromisoformat(value[:10])
        except ValueError:
            continue
        history.append([day.isoformat(), label])
    return sorted(history, key=lambda event: event[0])


def _record(uid, ref, name, kind, desc, why, state, history, path):
    return dict(id=uid, ref=ref, name=name, kind=kind, desc=desc, why=why, state=state,
                date=history[-1][0] if history else "", history=history, path=path,
                origin=[record_id("S", path)], uses=[], useEvidence={})


def _uncertain_confidence(text):
    # Older files may omit Confidence. A low or ambiguous value still needs review.
    return _field(text, "Confidence").casefold() not in {"", "high", "medium"}


def _project_records(path, sections):
    status = _field(sections[""], "Status|状态").casefold()
    if status == "remote-entry":
        return
    history = _history(sections[""])
    file_uncertain = (_uncertain_confidence(sections[""])
                      or _uncertain_confidence(sections.get("evidence and confidence", "")))
    for heading, kind in _SECTIONS.items():
        if heading not in sections:
            continue
        for block in re.split(r"\n(?=\S)", sections[heading].strip()):
            first, _, detail = block.partition("\n")
            # Older project files sometimes append Current Work without a new
            # heading. Leave its pointers and following lists out of this section.
            if _RESUME.match(first):
                break
            title = _clean(first.rstrip(":： ") if detail.strip() else first)
            if not title:
                continue
            # Only selected nested fields can contribute content. In particular
            # never serialize raw Evidence, which may contain shell transcripts.
            fields = _values(detail, "Meaning|Responsibility|Constraints")
            desc = " · ".join(filter(None, map(_clean, fields)))[:360]
            pending = (kind == "未决问题" or status not in {"active", "已启用"}
                       or file_uncertain or _uncertain_confidence(detail)
                       or _field(detail, "Status").lower() not in {"", "implemented", "active", "accepted"})
            key = record_id("M", path, heading, title)
            name = title if len(title) <= 72 else title[:71] + "…"
            ref = posixpath.basename(path)
            if not desc:
                desc = title if title != name else f"记录于 {ref} 的「{kind}」部分。"
            yield _record(key, ref, name, kind, desc, _clean(_field(detail, "Reason|Why")),
                          "待核实" if pending else "生效中", history, path), heading


def _decision(path, sections):
    header = sections[""]
    title = re.search(r"(?m)^#\s+(.+)$", header)
    heading = title[1].strip() if title else ""
    number = re.match(r"(?i)ADR-(\d+)\b[\s:：-]*", heading)
    stem = posixpath.basename(path)[:-3]
    if not number and not ("decision" in sections or "决策" in sections
                           or re.match(r"(?i)(?:Decision|决策)[:： ]", heading)):
        return None
    ref = "ADR-" + number[1] if number else stem
    if number and heading[number.end():].startswith("<"):
        return None
    name = _clean(heading[number.end():] if number else heading) or ref
    status = _field(header, "Status|状态").casefold()
    snapshot = sections.get("effective requirement snapshot", "")
    compatibility = _field(header + "\n" + snapshot, "Upstream Compatibility").casefold()
    review = _declarations(sections.get("human review evidence", ""))
    issue = ""
    if status in {"superseded", "已替代"}:
        state = "已替代"
    elif status not in {"accepted", "已接受"}:
        state = "待核实"
        issue = {"proposed": "原决策仍为提案。", "deprecated": "原决策已废止，不能作为当前依据。"}.get(
            status, "决策状态不明确。")
    elif compatibility not in {"current", ""} or (snapshot and not compatibility):
        state, issue = "待核实", "原记录的上游兼容性需复核。"
    elif (snapshot or review) and _field(review, "Decision").casefold() != "accepted":
        state, issue = "待核实", "未读取到与接受状态一致的人工复核决定。"
    else:
        state = "生效中"
    context = sections.get("requirement and decision context", "")
    why = next((_clean(row[1]) for row in _table(context) if len(row) > 1 and row[0] == "Problem To Solve"), "")
    why = why or _summary(sections.get("rationale") or sections.get("context") or sections.get("背景", ""))
    desc = _summary(sections.get("decision") or sections.get("决策", "")) or _clean(_field(header, "Decision"))
    history = _history(header, review, snapshot)
    record = _record(record_id("M", path), ref, name, "项目决策", desc or name, why or issue, state, history, path)
    return record, issue


_LABEL = re.compile(r"(?:ADR|Decision)[ \t]*[:：][ \t]*", re.I)
_DESCRIBED_ID = re.compile(r"(ADR-[0-9]+)[:：]")
_SEPARATOR = ",，;；、"
_LINK_END = re.compile(r"""(?:[ \t]+(?:"[^"]*"|'[^']*'|\([^()]*\)))?[ \t]*\)""")
_PART = re.compile(
    r"(?P<code>`[^`]+`)|(?P<angle><[^>]+>)|"
    r"(?P<url>(?:[a-z][a-z0-9+.-]{0,31}://|//|mailto:)\S+)|"
    r"(?P<word>[^\s,，;；、`<\[]+)|.", re.I,
)


def _citation_item(value, field):
    """A colon may belong to a URL, a citation label or an annotated ID."""
    if _PART.match(value)["url"] or _DESCRIBED_ID.match(value):
        return True
    if not _LABEL.match(value):
        return False
    # Decision: can start its own field in a task, unlike ADR:.
    return value.upper().startswith("ADR") or field in {
        "Applicable Decisions", "Related Decisions", "Supersedes", "Superseded By",
    }


def _citations(value):
    """Yield (locator, is_link) only at the start of a list item or field.

    Consume code spans, URLs and complete links even in prose. A comma inside
    one of them cannot start a second citation.
    """
    for line in value.splitlines():
        line = _BULLET.sub("", line.strip())
        cursor = 0
        leading = True
        while cursor < len(line):
            if line[cursor].isspace():
                cursor += 1
                continue
            if line[cursor] in _SEPARATOR:
                cursor += 1
                leading = True
                continue
            if leading and (label := _LABEL.match(line, cursor)):
                cursor = label.end()
                continue
            opening = LINK_OPEN_RE.match(line, cursor)
            if opening:
                end = destination_end(line, opening)
                close = _LINK_END.match(line, end)
                if not close:
                    break
                if leading and line[cursor] == "[":
                    yield line[opening.end():end], True
                cursor = close.end()
            else:
                part = _PART.match(line, cursor)
                cursor = part.end()
                if part["url"]:
                    # A trailing list delimiter before whitespace is outside the URL.
                    if line[cursor - 1] in _SEPARATOR:
                        cursor -= 1
                elif leading and part["code"]:
                    yield part[0][1:-1].strip("<>"), False
                elif leading and part["angle"]:
                    yield part[0][1:-1], True
                elif leading and part["word"]:
                    word = part[0].strip("()（）")
                    described = _DESCRIBED_ID.match(word)
                    yield (described[1] if described else word), False
            leading = False


def _locator(token, markdown, path, aliases, docs):
    if markdown:
        try:
            url = urlsplit(token.removeprefix("<").removesuffix(">"))
            if url.scheme or url.netloc or not url.path:
                return None
            # Split before decoding. A filename containing %23 keeps its hash.
            token = unquote(re.sub(r"\\([()])", r"\1", url.path), errors="strict")
            fragment = unquote(url.fragment, errors="strict")
        except ValueError:
            return None
    else:
        token, _, fragment = token.partition("#")

    # Project-root spellings take precedence. Other Markdown destinations are
    # file paths relative to the referring document, including sibling files.
    rooted = token.startswith((".agent-loop/", "agent-loop/"))
    if rooted:
        key = token.partition("/")[2]
    elif markdown or token.startswith(("../", "./")):
        key = posixpath.normpath(posixpath.join(posixpath.dirname(path), token))
        # Older records also use unprefixed memory-root paths. Prefer an
        # actual sibling or descendant over this compatibility spelling.
        conventional = token.startswith(("decisions/", "requirements/", "project/")) or token == "project.md"
        if conventional and key not in docs and key not in aliases:
            key = token
    else:
        key = token
    # Normalizing a path like ../ADR-0001 must never turn it into an ID.
    if (markdown or "/" in token) and "/" not in key and key != "project.md":
        return None
    if key.startswith("project") and fragment:
        key += "#" + fragment
    return key


def _links(value, aliases, path, docs):
    """Resolve exact identifiers and local Markdown links, never labels or topical matches."""
    for token, markdown in _citations(value):
        matches = aliases.get(_locator(token, markdown, path, aliases, docs))
        if matches and len(matches) == 1:
            yield next(iter(matches))


def _unique_rows(text):
    rows = {}
    for _, ref, _, lines in task_rows(text):
        rows[ref] = None if ref in rows else "\n".join(lines)
    return rows


def _task_references(docs, tasks, aliases, slices):
    parsed = {}
    for task in tasks:
        path = task["path"].partition("#")[0]
        if path != "tasks.md" and not path.startswith("features/"):
            continue
        if path not in parsed:
            parsed[path] = _unique_rows(docs.get(path, ""))
        folder = posixpath.dirname(path)
        text = parsed[path].get(task["ref"])
        if text is None:
            continue
        fields = [(path, text)]
        detail = task.get("detail", "")
        if detail.startswith(posixpath.join(folder, "tasks/")) and detail in docs:
            header = _sections(docs[detail])[""]
            if _field(header, "Task ID") == task["ref"]:
                fields.append((detail, header))
        used = {}
        for origin, body in fields:
            # Export the locator, never the field body or a task's test output.
            prefix = f"{origin} · {task['ref']} · "
            for field in ("Memory", "References", "Decision", "Decisions"):
                for value in _values(body, field, citations=True):
                    for key in _links(value, aliases, origin, docs):
                        used.setdefault(key, prefix + field)
            for field in ("Design Slices", "Design Slice"):
                for value in _values(body, field, citations=True):
                    for design, _ in _citations(value):
                        targets = slices.get((folder, design), set())
                        if len(targets) == 1 and "" not in targets:
                            link = f"{field} {design} → {folder}/spec.md · Implements Decisions"
                            used.setdefault(next(iter(targets)), prefix + link)
        for key, evidence in used.items():
            yield key, task, evidence


def project_memory(docs: dict[str, str], needs: list[dict], tasks: list[dict]) -> dict:
    """Build selectors from stable source keys. Never read or write the filesystem."""
    records, sources, edges, changes = {}, {}, {}, []
    aliases, requirements = defaultdict(set), defaultdict(set)
    decisions = {}

    def suggest(record, issue, suggestion):
        changes.append(dict(id=record["id"], kind=record["kind"], title=record["name"],
                            issue=issue, suggestion=suggestion))

    def connect(start, end, tag, back, reason, style=""):
        if start != end:
            edges[start, end, tag] = {"from": start, "to": end, "tag": tag, "back": back,
                                      "reason": reason, "style": style}

    for need in needs:
        for name in ("path", "source", "ref"):
            key = need.get(name, "").partition("#")[0]
            if key:
                requirements[key].add(need["id"])
        folder = posixpath.dirname(need["path"])
        if folder.startswith("requirements/"):
            requirements[folder].add(need["id"])
            requirements[folder + "/"].add(need["id"])

    for path in sorted(docs):
        if _PROJECT.fullmatch(path):
            for record, heading in _project_records(path, _sections(docs[path])):
                if record["id"] in records:
                    continue
                records[record["id"]] = record
                sources[record["origin"][0]] = [posixpath.basename(path), "项目记忆", path, "收录项目长期事实的原始文件。"]
                aliases[path + "#" + heading.replace(" ", "-")].add(record["id"])
                if record["state"] == "待核实":
                    suggest(record, "项目记录仍有未决问题，或缺少明确的生效依据。", "对照原文件与当前实现，确认这条记录是否仍然适用。")
        elif path.startswith("decisions/") and path.endswith(".md") and docs[path].strip():
            sections = _sections(docs[path])
            result = _decision(path, sections)
            if not result:
                continue
            record, issue = result
            key = record["id"]
            records[key] = record
            decisions[key] = sections
            sources[record["origin"][0]] = [record["ref"], "决策原文", path, "查看原始决策、状态与评审记录。"]
            aliases[path].add(key)
            if re.fullmatch(r"ADR-[0-9]+", record["ref"]):
                aliases[record["ref"]].add(key)
            if issue:
                suggest(record, issue, "对照原始决策与人工复核记录，确认当前适用范围。")
            elif not record["why"] and record["state"] == "生效中":
                suggest(record, "未读取到决策理由。", "核对原始评审材料，确认是否已有可引用的理由。")

    replacements = set()
    for key, sections in decisions.items():
        record = records[key]
        path = record["path"]
        if len(aliases.get(record["ref"], ())) > 1:
            suggest(record, "决策编号重复，无法按编号唯一定位。", "核对决策文件和历史引用，按完整路径区分来源。")
        metadata = "\n".join(sections.get(s, "") for s in ("", "effective requirement snapshot", "relationship mapping"))
        source_fields = "Source Requirements?|Requirement(?: README| Set)?|Effective (?:Product|Concept) Source|Triggered By"
        for value in _values(metadata, source_fields, citations=True):
            for origin in _links(value, requirements, path, docs):
                if origin not in record["origin"]:
                    record["origin"].append(origin)
        for field in ("Supersedes", "Superseded By", "Related Decisions"):
            for value in _values(metadata, field, citations=True):
                for target in _links(value, aliases, path, docs):
                    if target not in decisions or target == key:
                        continue
                    if field == "Related Decisions":
                        connect(key, target, "关联", "关联", "决策原文的 Related Decisions 明确列出此项。")
                    else:
                        replacements.add((key, target) if field == "Superseded By" else (target, key))

    # Evaluate each pair against what its documents actually declared. Marking
    # a conflict on one edge must not obscure another conflict in the same chain.
    declared = {key: records[key]["state"] for key in decisions}
    for old, new in sorted(replacements):
        earlier = records[old]
        if declared[old] == "已替代" and declared[new] != "待核实":
            connect(old, new, "被替代", "替代了", "原记录已标记 superseded，并有明确的替代引用。", "old")
        else:
            connect(old, new, "待核对替代关系", "待核对替代关系", "存在替代引用，决策状态尚不能确认替代已生效。", "draft")
            if earlier["state"] == declared[new] == "生效中":
                earlier["state"] = "待核实"
                suggest(earlier, "替代关系与两份决策的接受状态不一致。", "请核对双方原文和人工决定，保留历史记录。")
    linked = {old for old, new in replacements}
    for key in decisions:
        record = records[key]
        if record["state"] == "已替代" and key not in linked:
            suggest(record, "未定位到替代决策。", "核对 Superseded By 或后续决策的 Supersedes 引用。")

    def citations(path, source, sections):
        values = list(_values(_declarations(docs[path]), "Applicable Decisions", citations=True))
        values.append(sections.get("applicable decisions", ""))
        for value in values:
            for target in _links(value, aliases, path, docs):
                if target in decisions:
                    connect(source, target, "引用了", "被引用", f"{path} 的 Applicable Decisions 列出此决策。")

    for need in needs:
        for path in dict.fromkeys([need["path"].partition("#")[0], need.get("source", "")]):
            if path not in docs:
                continue
            sections = _sections(docs[path])
            citations(path, need["id"], sections)
            for row in _table(sections.get("triggered decisions", ""), citations=True):
                for target in _links(row[0], aliases, path, docs):
                    if target in decisions and need["id"] not in records[target]["origin"]:
                        records[target]["origin"].append(need["id"])

    slices = defaultdict(set)
    for path in sorted(docs):
        if not path.startswith("features/") or not path.endswith("/spec.md"):
            continue
        source = record_id("S", path)
        before = len(edges)
        sections = _sections(docs[path])
        citations(path, source, sections)
        folder = posixpath.dirname(path)
        for row in _table(sections.get("implements decisions", ""), citations=True):
            if len(row) < 2:
                continue
            targets = {key for key in _links(row[0], aliases, path, docs) if key in decisions}
            for design, _ in _citations(row[1]):
                if _SLICE.fullmatch(design):
                    slices[folder, design].update(targets or {""})
            for key in sorted(targets):
                connect(source, key, "映射了", "映射至", f"{path} 的 Implements Decisions 声明了设计映射。")
        if len(edges) > before:
            sources[source] = [posixpath.basename(folder), "功能规格", path, "规格中的引用与设计映射不代表任务已经完成。"]

    for key, task, evidence in _task_references(docs, tasks, aliases, slices):
        record = records[key]
        record["uses"].append(task["id"])
        record["useEvidence"][task["id"]] = evidence
        if record["state"] == "已替代" and not task.get("archived") and task.get("state") not in {"已完成", "已跳过"}:
            suggest(record, f"{task['feature']} 的 {task['ref']} 仍引用已替代的记录。",
                    "核对替代决策与任务范围，再确认是否要更新引用。")

    return dict(memory=list(records.values()), sources=sources, relations=list(edges.values()), changes=changes)
