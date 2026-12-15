"""Historical display only for 1.x documents. Never applied to 2.0 notes.

These projections cannot authorize work, change lifecycle or prove fresh execution.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
import re
from textwrap import dedent

if __package__:
    from .board_text import summary_line
    from .stage_barrier import (TASK_ROW, barrier_start, checklist_rows, detail_issue, drift_resolved,
                                stage_barrier, task_fields)
else:
    from board_text import summary_line
    from stage_barrier import (TASK_ROW, barrier_start, checklist_rows, detail_issue, drift_resolved,
                               stage_barrier, task_fields)


NEED_STATES = {
    "proposed": "待确认", "accepted": "已确认", "deferred": "已暂缓",
    "in-progress": "执行中", "partially-implemented": "部分交付", "implemented": "已交付",
    "superseded": "已替代", "rejected": "已拒绝", "reference-only": "仅供参考",
    "archived": "已归档",
}
TASK_STATES = {"todo": "待执行", "in-progress": "执行中", "review": "待复核",
               "skipped": "已跳过", "blocked": "受阻"}
MONTH = r"[0-9]{4}-(?:0[1-9]|1[0-2])"
EMPTY = {"", "-", "none", "n/a", "not-applicable", "pending", "unknown", "tbd"}


def record_id(prefix: str, *parts: str) -> str:
    """Stable, selector-safe internal key independent of the displayed ID."""
    return prefix + sha256("\0".join(parts).encode()).hexdigest()[:16]


def _flag(changes, kind, title, issue, suggestion, target=""):
    changes.append(dict(kind=kind, title=title, issue=issue, suggestion=suggestion, id=target))


def _plain(text):
    text = text.strip()
    return text[1:-1].strip() if text.startswith("`") and text.endswith("`") and text.count("`") == 2 else text


def _value(text):
    value = _plain(text)
    return "" if value.lower() in EMPTY or re.fullmatch(r"<[^<>]+>", value) else value


def _label(text):
    title = text.strip()
    placeholders = {"<topic>", "<task title>", "<requirement name>", "<replace-with-topic>"}
    return "" if title.lower() in placeholders else title


def _header(text):
    return re.split(r"(?m)^##+[ \t]|^ {0,3}[-*+] \[[ xX]\]", text, maxsplit=1)[0]


def _section(text, name):
    sections = re.split(rf"(?m)^##[ \t]+{re.escape(name)}[ \t]*$", text)
    return re.split(r"(?m)^#{1,2}[ \t]+", sections[1], maxsplit=1)[0] if len(sections) == 2 else ""


def _fields(text):
    result = {}
    for key, value in re.findall(r"(?m)^[ \t]*(?:[-*+] )?([A-Za-z][A-Za-z0-9 /-]{0,70}):[ \t]*(.*)$", text):
        # Repeated fields are ambiguous. Never let the last Status win.
        result[key] = "" if key in result else _plain(value)
    return result


def _first(text):
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith(("#", "|")):
            return _value(re.sub(r"^[-*+] ", "", line))
    return ""


def _title(text):
    match = re.search(r"(?m)^#[ \t]+(?:(?:Product Requirement|Requirement Set|Requirement|"
                      r"Lightweight Change):[ \t]*)?(.+)$", text)
    return _label(match[1]) if match else ""


def _date(fields):
    for key in ("Updated At", "Updated", "Completed At", "Last Reviewed", "Archived", "Created At", "Created"):
        value = fields.get(key, "")[:10]
        try:
            if value and date.fromisoformat(value).isoformat() == value:
                return value
        except ValueError:
            continue
    return ""


def _links(text, root):
    """Only local, explicit paths. Never join on titles, dates or matching slugs."""
    names = set()
    text = re.sub(r"\[[^\[\]\n]*\]\(([^)\n]+)\)", r" \1 ", text)
    pattern = rf"(?<![\w./-])(?:\.?agent-loop/)?{root}/([\w.-]+(?:/[\w.-]+)*)/?(?=[#\s`|,;)\]]|$)"
    for path in re.findall(pattern, text):
        parts = path.split("/")
        if not {".", ".."}.intersection(parts):
            monthly = root == "features" and len(parts) > 1 and re.fullmatch(MONTH, parts[0])
            names.add(parts[1] if monthly else parts[0])
    return names


def _owners(text):
    metadata = _header(text) + "\n" + _section(text, "Lifecycle")
    blocks = re.findall(r"(?m)^(?:[-*+] )?(?:Owner Feature|Implemented By|Used By):[^\n]*"
                        r"(?:(?:\n[ \t]*)+[-*+] (?![A-Za-z -]+:)[^\n]*)*", metadata)
    blocks.extend(_section(text, name) for name in ("Used By", "Implemented By"))
    for name in ("Feature Mapping", "Delivery Phases"):
        column = None
        for line in _section(text, name).splitlines():
            if line.startswith("|"):
                cells = [v.strip() for v in line.strip("|").split("|")]
                if column is None:
                    column = next((i for i, key in enumerate(cells) if key in ("Feature", "Feature Mapping")), None)
                elif column is not None and column < len(cells):
                    blocks.append(cells[column])
    return _links("\n".join(blocks), "features")


def _need(folder, files, changes, docs):
    flat = folder in docs
    readme = files.get("README.md", "")
    header = _fields(_header(readme))
    key = record_id("R", folder)
    # A file can be a historical record without being the effective Product Definition.
    primary = next(name for name in ("README.md", "requirement.md", "product.md") if name in files)
    pointers = re.findall(r"(?m)^##[ \t]+(Effective Product Definition|Effective Concept Foundation)[ \t]*$", readme)
    has_product = any(name == "product.md" or "-product-follow-up-" in name for name in files)
    original_only = not pointers and not has_product and "requirement.md" in files
    source = ""
    if len(pointers) == 1:
        pointer = _section(readme, pointers[0])
        field = "Effective Source" if pointers[0] == "Effective Concept Foundation" else "Source"
        source = _fields(pointer).get(field, "").replace("\\", "/").removeprefix("./")
    elif original_only and primary == "requirement.md":
        source = primary
    preview = files.get(source, "")
    # Resolve only this set's explicit relative path in the snapshot. The
    # sources/ tree holds original human material, never the product definition.
    parts = source.split("/")
    if ("/" in source and source.endswith(".md") and ":" not in source
            and parts[0].casefold() != "sources" and all(part not in {"", ".", ".."} for part in parts)):
        preview = docs.get(f"{folder}/{source}", "")
    if parts[-1].casefold() == "readme.md" or not preview.strip():
        if source != "none" or has_product:
            _flag(changes, "需求来源", folder, "有效来源缺失或不唯一，待核对",
                  "保留历史材料，核对需求集 README 中的有效来源及对应文件。", key)
        preview = source = ""
    path = folder if flat else f"{folder}/{primary}"
    if original_only:
        preview = files["requirement.md"]
    if not readme:
        _flag(changes, "需求记录", folder, "没有需求集 README", "保留原始材料，核对需求状态和来源。", key)
    elif header.get("Status") not in NEED_STATES:
        count = len(re.findall(r"(?m)^[ \t]*(?:[-*+] )?Status:", _header(readme)))
        value = header.get("Status")
        issue = "存在重复的 Status 字段" if count > 1 else (
            f"尚未映射需求状态 {value}" if value else "尚未填写需求状态")
        _flag(changes, "需求状态", folder, issue, "请对照原始需求和确认记录核对状态，保留旧值。", key)
    product_id = _value(_fields(_header(preview)).get("Requirement ID", "")) if source else ""
    number = _value(header.get("Requirement ID", "")) or product_id
    ref = number or folder.split("/")[-1].removesuffix(".md")
    if product_id and number != product_id:
        _flag(changes, "需求编号", folder, "来源与 README 的编号不同", "核对产品定义所属的需求集。", key)
        preview = source = ""
    summary = _fields(_section(readme, "Summary")).get("One-line summary", "")
    goal = (_first(_section(preview, "Goal / Expected Product Outcome")) or _first(_section(preview, "Goal"))
            or _value(summary))
    rule = _first(_section(preview, "Acceptance Direction")) or _first(_section(preview, "Acceptance Criteria"))
    if source.rpartition("/")[-1] == "requirement.md" or original_only:
        legacy = re.split(r"(?m)^Acceptance:[ \t]*", _header(preview), maxsplit=1)
        if not _fields(legacy[0]):
            goal = goal or _first(legacy[0])
        if len(legacy) == 2:
            rule = rule or _first(legacy[1])
    source_path = folder if flat else f"{folder}/{source}"
    need = dict(id=key, ref=ref, title=_title(files[primary]) or _title(preview) or ref,
                state=NEED_STATES.get(header.get("Status"), "待核对"), date=_date(header),
                goal=goal, rule=rule, features=[], path=path, source=source_path if source else "")
    return need, number


def task_rows(text: str) -> list[tuple[str, str, str, list[str]]]:
    return [(check, ref, title, lines) for check, ref, _, title, lines in checklist_rows(text)]


def _summary(text):
    return " ".join(filter(None, map(summary_line, text.splitlines())))[:480]


def _ids(text, prefix):
    # Only structured references. Never turn mentions in prose into dependencies.
    parts = [v.strip("`") for v in re.split(r"[,，、\s]+", text) if v]
    if all(re.fullmatch(prefix + r"[0-9]+", v) for v in parts):
        return list(dict.fromkeys(parts))
    return []


def _feature(folder, files, uid, req, archived, hold, collision):
    spec = files.get("spec.md", "")
    header = _fields(_header(spec))
    ref = folder.split("/")[-1]
    title = re.sub(r"^Feature Spec:[ \t]*", "", _title(spec))
    path = next((name for name in ("spec.md", "tasks.md", "notes.md") if name in files), "")
    state = {"draft": "草稿", "active": "执行中", "accepted": "已确认",
             "blocked": "受阻"}.get(header.get("Status"), "待核对")
    if collision:
        state = "待核对"
    elif archived:
        state = "已归档"
    elif hold:
        state = "已暂停" if hold == "功能已暂停" else "受阻"
    stories = []
    for key, text in re.findall(r"(?m)^###[ \t]+(US[0-9]+)[:：][ \t]*(.*)$", _section(spec, "Stories")):
        stories.append(dict(ref=key, title=summary_line(text)))
    criteria = []
    for line in _section(spec, "Acceptance Criteria").splitlines():
        match = re.match(r"^(?:[-*+] +)?(?:\[(AC[0-9]+)\] +(?:\[(US[0-9]+)\] +)?)?(.+)$", line.strip())
        if match and (text := summary_line(match[3])):
            criteria.append(dict(ref=match[1] or "", story=match[2] or "", title=text))
    decisions = []
    for block in re.split(r"(?m)^(?=[-*+] +Decision:)", _section(spec, "Design Decisions")):
        fields = _fields(block)
        if title_text := summary_line(fields.get("Decision", "")):
            decisions.append(dict(title=title_text, reason=summary_line(fields.get("Reason", "")),
                                  applies=summary_line(fields.get("Applies To", "")),
                                  placement=summary_line(fields.get("Placement", ""))))
    return dict(id=uid, ref=ref, req=req, title=summary_line(title) or ref,
                path=f"{folder}/{path}", state=state, archived=archived,
                goal=_summary(_section(spec, "Problem / Goal")), scope=_summary(_section(spec, "Scope")),
                stories=stories, criteria=criteria, decisions=decisions, decisionIds=[])


def _proofs(notes):
    """Resolve recorded evidence only. This view cannot test code freshness."""
    parts = re.split(r"(?m)^#{1,6}[ \t]+(.+)$", notes)
    records = {}
    for i in range(1, len(parts), 2):
        pointer = "notes.md#" + parts[i].strip().lower()
        body = parts[i + 1]
        result = re.sub(r"\bT[0-9]+\b", "", body).strip(" \n\t:：-")
        records[pointer] = (set(re.findall(r"\bT[0-9]+\b", body))
                            if pointer not in records and _evidence(result) else set())
    return records


def _evidence(text):
    return (bool(_value(text)) and text.lower() not in {"unresolved", "stale", "failed", "todo", "失败", "未通过"}
            and not re.search(r"\bexit\s+[1-9]\d*\b", text, re.I))


def _state(ref, checked, fields, records, archived, hold):
    status = fields.get("Status")
    reason = _value(fields.get("Blocked By", ""))
    if status == "done":
        if reason:
            return "受阻", reason
        proof = fields.get("Evidence", "")
        drift = fields.get("Drift", "")
        if (checked and ref in records.get(proof, ()) and fields.get("Task Completion Review") == proof
                and fields.get("Task Completion Review Currentness") == "current"
                and drift_resolved(drift)):
            return "已完成", ""
        return "待复核", "核对完成勾选、验证证据、复核指针和偏差处置。"
    if status == "skipped":
        return "已跳过", ""
    if checked or status not in TASK_STATES:
        return "待核对", "核对任务勾选与 Status。"
    if archived:
        return "已归档", ""
    reason = reason or _value(fields.get("Human Gate", ""))
    if fields.get("Mode") == "Human-gated":
        reason = reason or "等待人工确认。"
    if reason or hold or status == "blocked":
        return "受阻", " · ".join(filter(None, (hold, reason))) or "核对阻塞原因。"
    return TASK_STATES[status], summary_line(_value(fields.get("Next", "")))


def _barriers(text):
    """A stage barrier is a reason to check a handoff, never evidence of permission."""
    barrier, pending, checks = "", [], {}
    stage = history = barrier_section = False
    for line in text.splitlines():
        if not history and barrier_start(line):
            barrier_section = True
        elif re.match(r"^ {0,3}#{1,2}[ \t]", line):
            stage = bool(re.match(r"^## Stage [0-9]+(?:[: \t]|$)", line))
            history = bool(re.match(r"^ {0,3}#{1,2} (?:Task )?History\b", line, re.I))
            barrier_section = False
        elif history:
            continue
        elif task := TASK_ROW.match(line):
            stage = True  # Older checklists may omit numbered Stage headings.
            barrier_section = False
            if pending:
                barrier = " · ".join(dict.fromkeys(pending))
                pending.clear()
            if barrier:
                checks[task[2]] = barrier
        elif stage or barrier_section:
            if reason := stage_barrier(line.lstrip() if barrier_section else line):
                pending.append(reason)
    return checks


def _tasks(folder, files, feature, feature_id, req, hold, archived, collision, changes):
    prefix = folder + "/" if folder else ""
    text = files.get("tasks.md", "")
    rows = checklist_rows(text)
    barriers = _barriers(text)
    if text.strip() and not rows:
        _flag(changes, "任务清单", prefix + "tasks.md", "未找到带编号的任务", "核对原始任务清单和编号格式。")
    counts = Counter(row[1] for row in rows)
    seen = Counter()
    records = _proofs(files.get("notes.md", ""))
    updated = _date(_fields(_header(text)))
    for check, ref, story, title, lines in rows:
        metadata = dedent("\n".join(lines)).splitlines()
        fields = task_fields(_fields("\n".join(line for line in metadata if not line.startswith((" ", "\t")))))
        detail = _value(fields.get("Detail", "")).removeprefix("./")
        issue = goal = verification = detail_acceptance = related_tests = ""
        if detail:
            body = files.get(detail, "") if detail.startswith("tasks/") else ""
            info = task_fields(_fields(_header(body) + "\n" + _section(body, "Task Done Gate")))
            issue = detail_issue(ref, fields, info)
            if issue:
                detail = ""
            else:
                # The live row owns its entire proof. Only a legacy index
                # without Status may use progress from a linked detail.
                if "Status" in fields:
                    for name in ("Evidence", "Task Completion Review", "Task Completion Review Currentness", "Drift"):
                        info.pop(name, None)
                fields = {**info, **fields}
                goal = _summary(_section(body, "Goal"))
                verification = _summary(_section(body, "Verification"))
                detail_acceptance = _summary(_section(body, "Acceptance"))
                related_tests = _summary(_section(body, "Related Tests"))
        if counts[ref] > 1:
            issue = "同一功能内的任务编号重复"
        key = record_id("T", folder if collision else feature, ref, str(seen[ref]))
        seen[ref] += 1
        hold_reason = " · ".join(filter(None, (hold, barriers.get(ref))))
        state, follow = _state(ref, check != " ", fields, records, archived, hold_reason)
        if issue or collision:
            state, follow = "待核对", issue or "核对功能的唯一目录。"
        if state == "待核对" or fields.get("Status") == "done" and state != "已完成":
            _flag(changes, "任务记录", f"{feature} · {ref}", follow, "对照任务清单、详情和 notes.md。", key)
        acceptance = _value(fields.get("Acceptance", "")) or detail_acceptance
        ids = [item.strip() for item in acceptance.split(",")]
        if not all(re.fullmatch(r"AC[0-9]+", item) for item in ids):
            ids = [acceptance] if acceptance else []
        prereq = _value(fields.get("Depends on", ""))
        dependencies = _ids(prereq, "T")
        slice_type = fields.get("Slice Type")
        yield dict(id=key, ref=ref, req=req, title=_label(title) or ref, state=state,
                   recordedState=fields.get("Status", ""),
                   date=_date(fields) or updated, proof=_value(fields.get("Evidence", "")), next=follow,
                   path=prefix + "tasks.md", feature=feature, archived=archived, detail=prefix + detail if detail else "",
                   acceptance=ids, featureId=feature_id, goal=goal,
                   stories=_ids(fields.get("Covers Stories") or fields.get("Story") or story or "", "US"),
                   depends=dependencies, prerequisite="" if dependencies else summary_line(prereq),
                   sliceType=slice_type if slice_type in {"vertical", "horizontal-foundation"} else "",
                   provedBy=summary_line(fields.get("Proved By Future Slices", "")), relatedTests=related_tests,
                   derived=_ids(fields.get("Derived From", ""), "T"),
                   parent=_ids(fields.get("Parent", ""), "T"),
                   mode=fields.get("Mode") if fields.get("Mode") in {"Agent-ready", "Human-gated"} else "",
                   verification=summary_line(_value(fields.get("Verification", ""))) or verification)


def _change(path, body, changes):
    fields = _fields(_header(body))
    key = record_id("T", path)
    ref = path.split("/")[-1].removesuffix(".md")
    proof = _first(_section(body, "Verification"))
    status = fields.get("Status")
    state = {"in-progress": "执行中", "stopped": "受阻"}.get(status, "待核对")
    if status == "completed" and _evidence(proof) and _date({"Completed At": fields.get("Completed At", "")}):
        state = "已完成"
    if state == "待核对":
        _flag(changes, "轻量变更", ref, "状态或完成证据不完整", "核对变更卡的状态、完成日期与验证记录。", key)
    progress = _first(_section(body, "Current Progress"))
    if _fields(_section(body, "Memory")).get("Memory Result") == "human-review":
        suggestion = "请人工核对变更卡中的依据和目标，再决定是否更新项目记忆。"
        _flag(changes, "轻量变更", ref, "项目记忆待核对", suggestion, key)
        progress = " · ".join(filter(None, (progress, suggestion)))
    return dict(id=key, ref=ref, req="", title=_title(body) or ref, state=state, date=_date(fields),
                proof=proof, next=progress, path=path, feature="",
                archived=False, detail="", acceptance=[], recordedState=status or "")


def _archive_index(text):
    locations = defaultdict(list)
    for line in text.splitlines():
        if line.startswith("|"):
            cells = [_plain(value) for value in line.strip("|").split("|")]
            if len(cells) >= 4 and cells[3] == "archived":
                feature, month, path = cells[:3]
                path = path.removeprefix(".agent-loop/").removeprefix("agent-loop/").rstrip("/")
                locations[feature].append(path if path == f"features/{month}/{feature}" else "")
    return locations


def inventory(docs: dict[str, str]) -> dict:
    """Project a deterministic inventory without opening any files or following links."""
    requirements, features = defaultdict(dict), defaultdict(dict)
    needs, tasks, changes, feature_rows = [], [], [], []
    for path, body in sorted(docs.items()):
        folder, _, file = path.rpartition("/")
        if re.fullmatch(r"requirements/[^/]+", folder) and file.endswith(".md"):
            requirements[folder][file] = body
        elif folder == "requirements" and file.lower() not in ("readme.md", "index.md") and file.endswith(".md"):
            requirements[path]["requirement.md"] = body
        elif match := re.fullmatch(rf"(features/(?:{MONTH}/)?[^/]+)/((?:spec|notes|tasks|tasks/.+)\.md)", path):
            features[match[1]][match[2]] = body
        elif path == "tasks.md":
            features[""][path] = body
        elif re.fullmatch(rf"changes/{MONTH}/{MONTH}-[0-9]{{2}}-[^/]+\.md", path):
            tasks.append(_change(path, body, changes))

    by_name, owners, numbers = {}, defaultdict(set), defaultdict(set)
    for folder, files in requirements.items():
        if not {"README.md", "product.md", "requirement.md"}.intersection(files):
            continue
        name = folder.split("/")[-1]
        need, number = _need(folder, files, changes, docs)
        by_name[name] = need
        if number:
            numbers[number].add(name)
        needs.append(need)
        for owner in _owners(files.get("README.md", "")):
            owners[owner].add(name)
    for number, names in numbers.items():
        if len(names) > 1:
            _flag(changes, "需求编号", number, "多个需求集共用同一编号", "核对来源，保留各自的原始材料。")

    current = _section(docs.get("project.md", ""), "Current Work")
    paused = re.findall(r"(?m)^(?:- )?Paused Features:[^\n]*(?:\n[ \t]*- (?![A-Za-z -]+:)[^\n]*)*", current)
    paused_ids = _links("\n".join(paused), "features")
    active_ids = _links(_fields(current).get("Active Feature", ""), "features")
    counts = Counter(folder.split("/")[-1] for folder in features)
    for missing in sorted((active_ids | paused_ids) - counts.keys()):
        _flag(changes, "当前工作", missing, "功能指针没有对应的记录", "核对 project.md 和功能目录。")
    locations = _archive_index(docs.get("features/archive.md", ""))
    for folder, files in features.items():
        feature = folder.split("/")[-1]
        spec = files.get("spec.md", "")
        collision = counts[feature] > 1
        monthly = folder.count("/") == 2
        statuses = {_fields(_header(files.get(name, ""))).get("Status")
                    for name in ("spec.md", "notes.md", "tasks.md")}
        archived = monthly or "closed" in statuses
        paused = "paused" in statuses or feature in paused_ids
        hold = "功能受阻" if "blocked" in statuses else ""
        if paused:
            hold = "功能已暂停"
        if collision:
            _flag(changes, "目录冲突", folder, "存在多个同名功能目录", "核对 features/archive.md 与实际目录。")
        if monthly and (locations[feature] != [folder] or "closed" not in statuses):
            _flag(changes, "历史目录", folder, "月度目录缺少定位或关闭记录", "核对归档索引与功能状态。")
        if feature in active_ids and (paused or archived):
            _flag(changes, "当前工作", folder, "当前功能与暂停或关闭记录重叠", "核对 project.md 和功能状态。")
        if not spec:
            _flag(changes, "功能记录", folder or "tasks.md", "缺少功能说明", "确认旧任务的范围和来源。")
        if not files.get("tasks.md") and "draft" not in statuses:
            _flag(changes, "任务清单", folder, "没有任务清单", "核对功能阶段和已有任务记录。")

        source = "\n".join((_header(spec), _section(spec, "Product Requirement Source"),
                            _section(spec, "Feature Authority")))
        refs = re.findall(r"(?m)^(?:- )?(Requirement Set|Requirement|Primary Authority Reference):[ \t]*(.*)$", source)
        names = set(owners[feature])
        for field, value in refs:
            names.update(_links(value, "requirements"))
            if field != "Primary Authority Reference":
                names.update(numbers.get(_value(value), ()))
        req = ""
        if names and not collision:
            if len(names) == 1 and next(iter(names)) in by_name:
                need = by_name[next(iter(names))]
                need["features"].append(feature)
                req = need["id"]
            else:
                _flag(changes, "需求关联", folder, "需求来源缺失或不唯一", "对照需求集 README 与功能说明。")
        uid = record_id("F", folder if collision else feature) if folder else ""
        if uid:
            feature_rows.append(_feature(folder, files, uid, req, archived, hold, collision))
        tasks.extend(_tasks(folder, files, feature, uid, req, hold, archived, collision, changes))
    return dict(needs=needs, features=feature_rows, tasks=tasks, changes=changes)
