"""Bundle one fixed offline Dashboard. Project text never becomes executable markup."""
from __future__ import annotations

import base64
import hashlib
import json
import re
import stat
from pathlib import Path

from board_project import build_project, summarize
from checker_support import atomic_write_bytes
from delivery_loop import Controller
from work_store import Workspace

ASSETS = Path(__file__).resolve().parents[1] / "templates" / "dashboard"
MARKER = "<!doctype html>\n<!-- Agent Loop project dashboard -->\n"
VIEWS = ("overview", "needs", "tasks", "memory", "tidy")


def _validate(data: dict) -> None:
    if data["schema"] != 1:
        raise ValueError("无法识别看板数据版本。")
    needs, tasks, memory = ([row["id"] for row in data[key]] for key in ("needs", "tasks", "memory"))
    keys = needs + tasks + memory + list(data["sources"])
    all_keys = set(keys)
    if len(keys) != len(all_keys) or not all(re.fullmatch(r"[A-Za-z][a-zA-Z0-9_-]*", k) for k in keys):
        raise ValueError("看板节点必须具有独立的内部编号。")
    task_set, need_set = set(tasks), set(needs)
    features = {row["id"]: row for row in data.get("features", [])}
    if (len(features) != len(data.get("features", [])) or all_keys.intersection(features)
            or not all(re.fullmatch(r"F[a-zA-Z0-9_-]+", k) for k in features)):
        raise ValueError("功能内部编号重复或无效。")
    decisions = set(memory)
    for feature in features.values():
        if ((feature["req"] and feature["req"] not in need_set)
                or not set(feature["decisionIds"]) <= decisions):
            raise ValueError("请核对功能关联的需求或决策。")
    for task in data["tasks"]:
        if task["req"] and task["req"] not in need_set:
            raise ValueError("请核对任务关联的需求编号。")
        if key := task.get("featureId"):
            if (key not in features or features[key]["ref"] != task["feature"]
                    or features[key]["req"] != task["req"]):
                raise ValueError("请核对任务所属的功能。")
    for item in data["memory"]:
        if not set(item["origin"]) <= all_keys or not set(item["uses"]) <= task_set:
            raise ValueError("请核对记忆来源和任务关联。")
    for edge in data["relations"]:
        if not {edge["from"], edge["to"]} <= all_keys or edge["from"] == edge["to"]:
            raise ValueError("发现无效的看板关系。")
    for item in data["changes"] + data["events"]:
        if item.get("id") and item["id"] not in all_keys:
            raise ValueError("无法定位整理建议或交付事件的来源。")


def render(data: dict) -> str:
    _validate(data)

    def bundle(*names):
        return "\n".join((ASSETS / name).read_text(encoding="utf-8") for name in names)

    shell = bundle("index.html")
    style = bundle("dashboard.css", "work.css")
    script = bundle("work.js", "dashboard.js")
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    payload = payload.translate(str.maketrans({"<": r"\u003c", ">": r"\u003e", "&": r"\u0026"}))
    # One substitution pass. Even literal template tokens inside project text stay data.
    parts = {"HASH": digest, "CSS": style, "JS": script, "DATA": payload}
    return re.sub(r"@@(HASH|CSS|JS|DATA)@@", lambda m: parts[m[1]], shell)


def _existing(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("拒绝覆盖链接或特殊文件形式的看板。")
    with path.open("rb") as html:
        if html.read(len(MARKER)) != MARKER.encode():
            raise ValueError("目标位置已有其他文件，已保留原内容。")
    return True


def export_board(controller: Controller, *, view="overview", if_present=False) -> dict:
    return export_project(controller.root, controller, view=view, if_present=if_present)


def export_project(root, controller=None, *, view="overview", if_present=False) -> dict:
    if controller:
        store = controller.store
    else:
        ws = Workspace(root)
        if not ws.memory.exists():
            if if_present:
                return dict(command="board", refreshed=False)
            raise ValueError("当前目录还没有工作记录。")
        store = ws.lock()
    path = store.directory / "dashboard.html"
    skipped = dict(command="board", refreshed=False)
    if if_present and not _existing(path):
        return skipped
    with store.locked():
        if not _existing(path) and if_present:
            return skipped
        model = build_project(root, controller)
        html = render(model).encode("utf-8")
        atomic_write_bytes(path, html)
    result = summarize(model, "board")
    result.update(board=str(path), url=path.as_uri() + "#" + view, refreshed=True)
    return result
