#!/usr/bin/env python3
"""Agent Loop local delivery. The owning Codex session performs the work, never a stored command."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from board_project import build_project, summarize
from board_render import VIEWS, export_project
from checker_support import configure_utf8_stdio, require_supported_python
from delivery_loop import Controller, DeliveryError
from delivery_store import StoreError
from root_agents_support import codex_guidance
from legacy import migrate
from work import update
from work_memory import remember
from work_store import Workspace, parse_json


def arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for key, description in (
        ("start", "Inspect without writes. Only --goal or --plan opens a local work record."),
        ("report", "Owning Agent only. Record one outcome from JSON on stdin."),
        ("remember", "Record one sourced project observation or revision from JSON on stdin."),
        ("migrate", "Preview an immutable legacy index or a separate reviewed startup change."),
        ("check", "Read-only delivery gaps, pending work and evidence review."),
        ("tidy", "Preview potential record, template and memory cleanup. Never apply changes."),
        ("board", "Build a private local HTML snapshot."),
    ):
        cmd = sub.add_parser(key, help=description, description=description)
        cmd.add_argument("--root", type=Path, default=Path.cwd(), help="Target project root")
        if key == "start":
            source = cmd.add_mutually_exclusive_group()
            source.add_argument("--goal", help="Explicit implementation goal for local work")
            source.add_argument("--plan", choices=["-"], help="Read a Codex-decomposed goal from stdin")
            cmd.add_argument("--kind", choices=["code", "media", "general"])
            cmd.add_argument("--accept", action="append", help="One testable outcome. Repeat for independent results.")
        if key == "report":
            cmd.add_argument("--work", required=True)
            cmd.add_argument("--revision", required=True, type=int)
        if key == "check":
            cmd.add_argument("--history", action="store_true", help="Read one matching or latest valid legacy snapshot")
            cmd.add_argument("--memory", help="Search current and historical memory by topic or evidence")
            cmd.add_argument("--work", help="Match tasks within this delivery ID")
            cmd.add_argument("--task", help="Exact displayed task ID. Return all matches across Features.")
            cmd.add_argument("--feature", help="Narrow task matches to this exact Feature directory name.")
        if key == "migrate":
            cmd.add_argument("--part", default="history", choices=("history", "guidance", "restore"))
            cmd.add_argument("--apply", metavar="DIGEST", help="Apply only the exact previously reviewed plan")
        if key == "board":
            cmd.add_argument("--view", choices=VIEWS, default="overview", help="Initial page in the returned URL")
            cmd.add_argument("--if-present", action="store_true", help="Refresh only a previously exported page")
    return parser.parse_args(argv)


def task_matches(model, ref, feature, work=None):
    """The enclosing result still describes delivery for the current Feature only."""
    matches = []
    for item in model["tasks"]:
        if ((ref and item["ref"] != ref) or (feature and item["feature"] != feature)
                or (work and item.get("work") != work)):
            continue
        links = [m["ref"] for m in model["memory"] if item["id"] in m["uses"]]
        matches.append(dict(item, memory=links))
    return dict(matches=matches, ambiguous=bool(ref and len(matches) > 1))


def read_input():
    raw = sys.stdin.buffer.read(65537)
    if len(raw) > 65536:
        raise ValueError("单次输入请保持在 64 KiB 以内。")
    try:
        return parse_json(raw)
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise ValueError("需要标准输入提供一个有效的 UTF-8 JSON 对象。") from exc


def record(args, root):
    ws = Workspace(root)
    if args.command == "remember":
        result = remember(ws, read_input())
    elif args.command == "report":
        result = update(ws, read_input(), work_id=args.work, revision=args.revision)
    else:
        data = read_input() if args.plan else dict(goal=args.goal, kind=args.kind or "general")
        if args.accept:
            data["tasks"] = [dict(check=text) for text in args.accept]
        result = update(ws, data)
    refresh_existing(root, result)
    return dict(command=args.command, **result)


def refresh_existing(root, result):
    # A snapshot is disposable. Never repeat a successful report following an export error.
    try:
        board = export_project(root, Controller(root) if (root / ".git").exists() else None, if_present=True)
        if board["refreshed"]:
            result["board"] = board["board"]
    except Exception:
        result["board_warning"] = "进度已保存，单独刷新看板。请勿重复回报。"


def main(argv=None):
    require_supported_python()
    args = arguments(argv)
    try:
        root = args.root.resolve(strict=True)
        if args.command == "start" and args.goal is None and (args.accept or args.kind):
            raise ValueError("--kind 和 --accept 仅与 --goal 配合使用。")
        if args.command == "migrate":
            result = migrate(root, args.part, args.apply)
            if result["status"] == "applied" and result.get("refreshBoard"):
                refresh_existing(root, result)
        elif args.command in ("report", "remember") or (args.command == "start" and (args.goal is not None or args.plan)):
            result = record(args, root)
        else:
            controller = Controller(root) if (root / ".git").exists() else None
            if args.command == "board":
                result = export_project(root, controller, view=args.view, if_present=args.if_present)
            else:
                details = args.command == "check" and (args.history or args.memory is not None)
                model = build_project(root, controller, include_history=details)
                result = summarize(model, args.command)
                result["guidance"] = codex_guidance(root)
                if args.command == "check" and (args.task or args.feature or args.work):
                    result.update(task_matches(model, args.task, args.feature, args.work))
                if args.command == "check" and args.memory is not None:
                    query = args.memory.casefold()
                    result["knowledge"] = [m for m in model.get("knowledge", [])
                                           if any(query in str(s).casefold() for s in m.values())]
                    # Search original records too. A stale copy must not silently mask a newer ADR.
                    live = {m["id"]: dict(m, legacyState=m["state"], state="review", source="original")
                            for m in model["memory"] if "scope" not in m}
                    legacy = list(live.values())
                    for archived in model.get("historyMemory", []):
                        original = live.get(archived["id"], {})
                        if any(original.get(k) != value for k, value in archived.items() if k != "snapshot"):
                            legacy.append(dict(archived, source="history", state="review"))
                    result["legacyKnowledge"] = [m for m in legacy
                                                 if any(query in str(s).casefold() for s in m.values())]
                if args.command == "check" and args.history:
                    result["history"] = model.get("history", {})
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (DeliveryError, StoreError, OSError, ValueError) as error:
        print(json.dumps({"command": args.command, "status": "error", "error": str(error)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    configure_utf8_stdio()
    raise SystemExit(main())
