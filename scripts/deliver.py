#!/usr/bin/env python3
"""Operate one bounded, resumable Agent Loop delivery in a target Git worktree."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from checker_support import atomic_write_bytes, configure_utf8_stdio, require_supported_python
from delivery_console import render
from delivery_host import OWNER_ACTIONS, assignment, codex_worker
from delivery_loop import Controller, DeliveryError, require
from delivery_store import StoreError


def arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("status", "Inspect only. Never dispatch or infer authorization."),
        ("step", "Accept a report and reserve at most one assignment. Failures return to the owner first."),
        ("run", "Explicitly dispatch bounded Codex workers. May incur provider charges."),
        ("resume", "Reconcile a known interruption. Never dispatch or refill a budget implicitly."),
    ):
        p = sub.add_parser(name, help=help_text, description=help_text)
        p.add_argument("--root", type=Path, default=Path.cwd(), help="Target Git project root")
        p.add_argument("--html", action="store_true", help="Write a private, offline console under the Git directory")
        if name == "status":
            continue
        p.add_argument("--grant-ref", required=True, help="Host-verified Human decision reference, never a secret")
        p.add_argument("--max-steps", type=int, help="New runs only, 1–256, default 48")
        p.add_argument("--max-repairs", type=int, help="New runs only, 0–32, default 3")
        if name in ("step", "run"):
            p.add_argument("--report", choices=["-"], help="Read one assignment report from stdin")
        if name == "run":
            p.add_argument("--codex", action="store_true", required=True, help="Allow Codex CLI worker calls")
            p.add_argument("--timeout", type=int, default=900, help="Seconds per worker, 1–3600")
        elif name == "resume":
            p.add_argument("--evidence", required=True, help="Evidence of reconciliation or fresh authorization")
            p.add_argument("--ticket", help="Exact interrupted ticket after checking the worker has exited")
            p.add_argument("--resolve-deferred", metavar="TASK",
                           help="Resume one deferred task after verifying that its local obstacle is resolved")
            p.add_argument("--retire-ticket", action="store_true",
                           help="Stop an obsolete assignment after reviewing its effects and changed authority")
            p.add_argument("--replace", type=int, metavar="REVISION", help="Archive that revision and start a new round")
            p.add_argument("--rebind-profile", metavar="NOTES_POINTER",
                           help="Owner-verified escalation within the original scope. Preserve all budgets and failures.")
    return parser.parse_args(argv)


def export(controller):
    store = controller.store
    with store.locked():
        view = controller.inspect()
        path = store.directory / "delivery.html"
        require(not path.is_symlink(), "网页路径是符号链接，请核对。")
        atomic_write_bytes(path, render(view).encode())
    return str(path)


def refresh_board(controller):
    """A failed optional projection must never mask a successfully reserved ticket."""
    path = controller.store.directory / "dashboard.html"
    try:
        if not path.exists() and not path.is_symlink():
            return {}
        from board_render import export_board

        result = export_board(controller, if_present=True)
        return {"board": result["board"]} if result["refreshed"] else {}
    except Exception:
        # The primary action is durable already. Never invite a retry of that action.
        return {"board_warning": "项目看板未刷新。单独运行 loop.py board 核对，勿重复派发。"}


def operate(args, controller):
    if args.command == "status":
        return controller.inspect()
    limits = {k: getattr(args, k) for k in ("max_steps", "max_repairs") if getattr(args, k) is not None}
    if args.command == "resume":
        if args.replace is not None:
            require(args.rebind_profile is None and not args.retire_ticket and args.resolve_deferred is None,
                    "重新绑定验证、解除暂缓或终止票据不能重置交付轮次。")
            return controller.start(args.grant_ref, **limits, replace=args.replace,
                                    evidence=args.evidence, ticket=args.ticket)
        require(not limits, "续接不能重置已有执行额度。")
        return controller.resume(args.grant_ref, args.evidence, ticket=args.ticket, resolve_deferred=args.resolve_deferred,
                                 rebind_profile=args.rebind_profile, retire_ticket=args.retire_ticket)
    if args.command == "run":
        worker = codex_worker(controller.root, args.grant_ref, args.timeout)
    if controller.store.read() is None:
        require(not getattr(args, "report", None), "当前没有待回报动作。")
        controller.start(args.grant_ref, **limits)
    else:
        require(not limits, "已有交付进度，不能在执行中修改额度。")
    def accept(report):
        view = controller.finish(report, grant_ref=args.grant_ref)
        if view.get("failure_review"):
            # Do not reserve a repair until the owner has diagnosed the failure
            # and, where necessary, rebound the verification profile.
            return view

    if args.report:
        payload = sys.stdin.buffer.read(65537)
        require(len(payload) <= 65536, "回报超出 64 KiB。")
        if review := accept(json.loads(payload.decode("utf-8"))):
            return review
    while (item := controller.claim(args.grant_ref)) is not None:
        owner = (item["action"] in OWNER_ACTIONS or
                 item["action"] == "repair" and bool(item["proof"].get("repair_candidate")))
        if args.command == "step" or owner:
            job = assignment(item)
            if item["action"] == "repair":
                job["instruction"] += (" 若主管已恢复本地验证环境且代码未变，在 notes.md 新标题记录任务号、"
                                       "environment-restored、proof.evidence 原文和含探测结果的 summary，"
                                       "以 restored 和对应证据指针回报。仍需复验原失败项。")
            return {"status": "dispatched", "assignment": job, "owner_required": owner}
        if args.html:
            export(controller)
        refresh_board(controller)
        if review := accept(worker(item)):
            return review
    return controller.inspect()


def main(argv=None):
    require_supported_python()
    args = arguments(argv)
    try:
        controller = Controller(args.root)
        view = operate(args, controller)
        if args.command != "status":
            view.update(refresh_board(controller))
        if args.html:
            view["console"] = export(controller)
        print(json.dumps(view, ensure_ascii=False))
        if (args.command in ("status", "resume") or view["status"] in ("dispatched", "ready-for-review")
                or view["status"] == "running" and view.get("failure_review")):
            return 0
        return 3 if view["status"] == "in-flight" else 2
    except (DeliveryError, StoreError, OSError, ValueError) as error:
        print(json.dumps({"status": "error", "error": str(error)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    configure_utf8_stdio()
    raise SystemExit(main())
