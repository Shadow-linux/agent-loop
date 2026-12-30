#!/usr/bin/env python3
"""Inspect project notes or build a private dashboard. No command runs project work."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from board_project import build_project, project_collaboration, summarize
from board_render import export_project, VIEWS
from checker_support import CheckFailure, configure_utf8_stdio, require_supported_python


def arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, description in (
        ("start", "List current goals and open task details. Read only."),
        ("check", "Inspect notes, evidence and historical references. Read only."),
        ("tidy", "List possible discrepancies. Read only."),
        ("board", "Generate or refresh the offline dashboard."),
    ):
        cmd = sub.add_parser(name, help=description, description=description)
        cmd.add_argument("--root", type=Path, default=Path.cwd(), help="Target project root")
        cmd.add_argument("--host", choices=("codex", "dsh"), default="codex",
                         help="Select guidance and dashboard commands for Codex or DeepSeek Harness")
        if name == "board":
            cmd.add_argument("--view", choices=VIEWS, default="overview")
            cmd.add_argument("--if-present", action="store_true", help="Refresh an existing page only")
        if name == "check":
            group = cmd.add_mutually_exclusive_group()
            group.add_argument("--memory", help="Find memory notes by visible text, history or summary fields")
            group.add_argument("--task", help="Search tasks by title or reference")
            group.add_argument("--history", action="store_true", help="List recognized historical records")
            group.add_argument("--collaboration", action="store_true",
                               help="Read the project collaboration preference and saved concurrency limit without notes")
    return parser.parse_args(argv)


def inspect(args, root):
    if args.command == "check" and args.collaboration:
        return dict(command="check", collaboration=project_collaboration(root, host=args.host))
    query = args.memory.casefold() if args.command == "check" and args.memory else None
    model = build_project(root, memory_query=query)
    result = dict(command=args.command, **summarize(model))
    if args.command == "start" or (
        args.command == "check" and args.memory is None and args.task is None and not args.history
    ):
        for field in ("projectLinkSources", "managedProjects"):
            if field in model:
                result[field] = model[field]
    if args.command == "tidy":
        result.update(changes=model["changes"], written=0)
    elif args.command == "start":
        result["collaboration"] = project_collaboration(root, host=args.host)
        # Keep a goal's own next step intact. The caller decides what (if anything) to resume.
        goals = {r["id"]: dict(r, openTasks=[]) for r in model["needs"] if r.get("note")}
        for task in model["tasks"]:
            if task.get("note") and task["req"] in goals and task["state"] not in ("已交付", "已核验"):
                goals[task["req"]]["openTasks"].append({
                    key: task[key] for key in ("title", "goal", "proof", "proofHidden", "handoff", "next", "date",
                                               "createdAt", "updatedAt", "progressAt", "deliveredAt", "verifiedAt",
                                               "linkedGoals", "linkedMemory") if task.get(key)
                })
        result["goals"] = list(goals.values())
    elif args.memory is not None:
        result["memory"] = []
        for row in model["memory"]:
            if query and not row.get("matched_in"):
                # A partial match in a generated graph ID is not a text hit.
                if not any(query in str(v).casefold() for k, v in row.items()
                           if k not in {"id", "origin", "uses", "useEvidence", "note", "matched_in"}):
                    continue
                row["matched_in"] = ["summary" if row.get("note") else "legacy"]
            result["memory"].append(row)
    elif args.task is not None:
        result["tasks"] = [row for row in model["tasks"]
                           if any(args.task.casefold() in str(v).casefold() for v in row.values())]
    else:
        for group in ("needs", "tasks", "memory"):
            result[group] = [row for row in model[group] if not args.history or not row.get("note")]
    return result


def main(argv=None):
    require_supported_python()
    args = arguments(argv)
    try:
        root = args.root.resolve(strict=True)
        if args.command == "board":
            result = export_project(root, view=args.view, if_present=args.if_present, host=args.host)
        else:
            result = inspect(args, root)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (CheckFailure, OSError, RuntimeError, ValueError) as error:
        print(json.dumps({"command": args.command, "error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    configure_utf8_stdio()
    raise SystemExit(main())
