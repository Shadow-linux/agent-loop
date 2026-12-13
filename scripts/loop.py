#!/usr/bin/env python3
"""Inspect project notes or build a private dashboard. No command runs project work."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from board_project import build_project, summarize
from board_render import export_project, VIEWS
from checker_support import CheckFailure, configure_utf8_stdio, require_supported_python


def arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, description in (
        ("start", "List existing goals for Codex to inspect. Read only."),
        ("check", "Inspect notes, evidence and historical references. Read only."),
        ("tidy", "List possible discrepancies. Edits are up to Codex. Read only."),
        ("board", "Generate or refresh the offline dashboard."),
    ):
        cmd = sub.add_parser(name, help=description, description=description)
        cmd.add_argument("--root", type=Path, default=Path.cwd(), help="Target project root")
        if name == "board":
            cmd.add_argument("--view", choices=VIEWS, default="overview")
            cmd.add_argument("--if-present", action="store_true", help="Refresh an existing page only")
        if name == "check":
            group = cmd.add_mutually_exclusive_group()
            group.add_argument("--memory", help="Search project memory by text")
            group.add_argument("--task", help="Search tasks by title or reference")
            group.add_argument("--history", action="store_true", help="List recognized historical records")
    return parser.parse_args(argv)


def inspect(args, root):
    model = build_project(root)
    result = dict(command=args.command, **summarize(model))
    if args.command == "tidy":
        result.update(changes=model["changes"], written=0)
    elif args.command == "start":
        result["goals"] = [r for r in model["needs"] if r.get("note")]
    elif args.memory is not None or args.task is not None:
        group, term = ("memory", args.memory) if args.memory is not None else ("tasks", args.task)
        result[group] = [row for row in model[group]
                         if any(term.casefold() in str(v).casefold() for v in row.values())]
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
            result = export_project(root, view=args.view, if_present=args.if_present)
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
