"""Append-only, scoped project knowledge. A work log is not a standing instruction."""
from __future__ import annotations

from graphlib import CycleError, TopologicalSorter
import re

from work_store import current, fingerprints, new_id, now, require


HUMAN = {"rule", "preference", "decision"}
KINDS = HUMAN | {"fact", "lesson", "observation"}
SENSITIVE = re.compile(
    r"-----BEGIN [\w ]*PRIVATE KEY-----|(?:api[_-]?key|access[_-]?token|password|secret)\s*[:=]\s*\S+"
    r"|\bbearer\s+[\w.-]{8,}|sk-[\w-]{20,}", re.I)


def words(value, field, limit=1500):
    require(isinstance(value, str) and 0 < len(value.strip()) <= limit
            and value.strip().casefold() not in {"none", "nil", "n/a", "tbd", "pending", "todo", "-", "unknown"}
            and not any(ord(c) < 32 and c not in "\n\t" for c in value),
            f"请提供有效的 {field}，上限 {limit} 字符。")
    require(not SENSITIVE.search(value), "请移除凭据和敏感内容，仅保存可复核的简短依据。")
    return value.strip()


def fields(data, allowed):
    require(isinstance(data, dict) and set(data) <= set(allowed.split()), f"允许的字段为 {allowed}")


def evidence(value, field="evidence"):
    text = words(value, field)
    require(text.casefold().strip(" .!。！") not in {
        "ok", "done", "pass", "passed", "verified", "checked", "success", "yes", "通过", "已通过",
        "已检查", "完成", "已完成", "正常", "成功", "无", "是", "待填写", "不适用", "无误", "无问题",
    }, f"{field} 需提供实际核对过的内容或依据。")
    return text


def entries(workspace, records):
    # Memory recorded during handoff shares that work's atomic commit.
    items = workspace.records("knowledge")
    for work in records:
        items.extend(work.get("handoff", {}).get("memory", []))
    return sorted(items, key=lambda m: (m["created"], m["id"]))


def topic(row):
    return row["scope"].casefold(), row["key"].casefold()


def project_memory(root, items, cache=None):
    """Recompute conflicts and source freshness every time, including on read-only checks."""
    cache = {} if cache is None else cache
    rows = {m["id"]: dict(m, state="active") for m in items}
    require(len(rows) == len(items), "项目记忆编号重复。")
    # Branches can replace the same parent independently. Clocks only affect display.
    successors, latest = {}, {}
    for entry in items:
        key = topic(entry)
        mid = entry["id"]
        for former in entry["replaces"]:
            require(former in rows and topic(rows[former]) == key and entry["kind"] != "observation"
                    and (rows[former]["authority"] != "human" or entry["authority"] == "human"),
                    "记忆引用缺失、主题不一致或缺少人类依据，请核对来源。")
            successors.setdefault(former, []).append(mid)
    try:
        TopologicalSorter({mid: row["replaces"] for mid, row in rows.items()}).prepare()
    except CycleError as exc:
        raise ValueError("记忆替代关系存在循环，请核对原始版本。") from exc
    for mid, row in rows.items():
        if following := successors.get(mid):
            row.update(state="superseded", successors=following)
            if len(following) == 1:
                row["successor"] = following[0]
        else:
            latest.setdefault(topic(row), []).append(mid)
    for ids in latest.values():
        for mid in ids:
            row = rows[mid]
            if len(ids) > 1:
                row.update(state="review", reason="同一范围存在多条记录，核对后再引用")
            elif row["kind"] == "observation":
                row.update(state="review", reason="观察尚未核实")
            elif not current(root, row["files"], cache):
                row.update(state="review", reason="来源文件已改变或不可用")
            elif row.get("retire"):
                row.update(state="retired", reason="有明确的停用依据")
    return list(rows.values())


def prepare_memory(workspace, data, items, *, origin="", defaults=None):
    fields(data, "key scope kind text evidence files authority replaces retire")
    created = now()
    kind = words(data.get("kind"), "kind", 32)
    require(kind in KINDS, "记忆分类无效。")
    row = dict(id=new_id("M"), created=created, origin=origin, kind=kind,
               scope=words(data.get("scope", "project"), "scope", 120),
               key=words(data.get("key"), "key", 120), text=words(data.get("text"), "text", 600),
               evidence=evidence(data.get("evidence")),
               authority=data.get("authority", "observed"), retire=data.get("retire", False))
    require(row["authority"] in ("human", "observed") and type(row["retire"]) is bool, "记忆来源或停用标记无效。")
    existing = [m for m in project_memory(workspace.root, items) if topic(m) == topic(row)
                and m["state"] != "superseded"]
    replace = data.get("replaces", [])
    require(isinstance(replace, list) and all(isinstance(x, str) for x in replace)
            and (not replace or sorted(replace) == sorted(m["id"] for m in existing)),
            "更新需列出同一范围该条记忆的所有当前版本。")
    row["replaces"] = replace
    if replace:
        require(kind != "observation", "未经核实的观察不能替代有效记忆。")
    if kind in HUMAN or row["retire"] or replace and any(m["authority"] == "human" for m in existing):
        require(row["authority"] == "human", "规则、偏好、长期决策及其替换需要明确的人类依据。")
    if row["retire"]:
        require(bool(replace), "停用需要指定当前记忆。")
    files = data.get("files", defaults if kind in {"fact", "lesson"} else [])
    if kind in {"fact", "lesson"} and not row["retire"]:
        require(files, "可复用事实或经验需绑定当前来源文件。")
    require(isinstance(files, list), "files 必须是路径列表。")
    row["files"] = fingerprints(workspace.root, files) if files else {}
    if not replace and any(all(prior.get(k) == row[k] for k in ("kind", "text", "authority", "files", "retire"))
                           for prior in existing):
        return None
    return row


def summary(row):
    result = {k: row[k] for k in ("id", "scope", "key", "kind", "text", "state", "evidence", "reason",
                                   "origin", "successor", "successors", "created", "replaces", "authority") if k in row}
    return dict(result, files=list(row["files"]))


def remember(workspace, data):
    if not workspace.memory.exists():
        prepare_memory(workspace, data, [])
    with workspace.writer() as lock:
        items = entries(workspace, workspace.records())
        row = prepare_memory(workspace, data, items)
        if row is None:
            return {"status": "unchanged"}
        updated = project_memory(workspace.root, items + [row])
        workspace.save(row, lock, group="knowledge")
        return {"status": "recorded", "entry": summary(updated[-1])}
