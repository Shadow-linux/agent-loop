"""Offline experiment. A deterministic host makes actual edits and runs a tiny test suite."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tests")]

from delivery_console import render
from delivery_loop import Controller
from delivery_project_support import make_project

GRANT = "isolated fixture · notes.md#human-decisions"
GOAL = "隔离实验 · 同一笔充值只入账一次，未知状态可恢复"
TESTS = {
    "T001": """    def test_once(self):
        self.assertEqual(app.credits(['confirmed']), 1)
        self.assertEqual(app.credits(['confirmed', 'confirmed']), 1)
        self.assertEqual(app.credits(['pending', 'unknown']), 0)
""",
    "T002": """    def test_recovery(self):
        self.assertEqual(app.status(['unknown']), 'unknown')
        self.assertEqual(app.status(['unknown', 'confirmed']), 'confirmed')
        self.assertEqual(app.credits(['unknown', 'confirmed']), 1)
""",
}


def edit(path, old, new):
    content = path.read_text(encoding="utf-8")
    if old not in content:
        raise ValueError(f"fixture changed in {path.name}")
    path.write_text(content.replace(old, new, 1), encoding="utf-8")


class Experiment:
    def __init__(self, root):
        self.root = root
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        subprocess.run(["git", "init", "-q", "--template="], check=True, cwd=root, env=env)
        self.feature = make_project(root)
        spec = self.feature / "spec.md"
        edit(spec, spec.read_text(encoding="utf-8").split("## Problem / Goal\n")[1].split("\n##")[0],
             "\n" + GOAL + "\n")
        self.tasks = self.feature / "tasks.md"
        self.notes = self.feature / "notes.md"
        self.app = root / "app.py"
        self.app.write_text("def credits(events):\n    return 0\n\ndef status(events):\n    return None\n")
        self.checks = root / "test_app.py"
        self.checks.write_text("import unittest\nimport app\n\nclass Cases(unittest.TestCase):\n")

    def check(self, key=None):
        test = {"T001": "test_app.Cases.test_once", "T002": "test_app.Cases.test_recovery",
                None: "test_app.Cases"}[key]
        run = subprocess.run([sys.executable, "-B", "-m", "unittest", test],
                             cwd=self.root, capture_output=True, text=True, timeout=15)
        detail = next((line for line in run.stderr.splitlines() if "AssertionError:" in line), "")
        if run.returncode and not detail:
            raise RuntimeError(run.stderr)
        return run.returncode, f"python -m unittest {test} → exit {run.returncode} {detail}".strip()

    def perform(self, item):
        action, key, step = item["action"], item["task"], item["step"]

        def report(summary, evidence, result="pass"):
            return dict(ticket=item["ticket"], result=result, scope="within-approved-boundary",
                        summary=summary, evidence=evidence,
                        recheck=(item.get("recheck") or {}).get("step", 0))

        if action == "replan":
            original = self.tasks.read_text(encoding="utf-8").split("- [ ] ", 1)[1]
            new = original.replace("T001", "T002").replace("AC1", "AC2")
            new = new.replace("充值成功后只入账一次", "未知状态可查询恢复").replace("Depends on: none", "Depends on: T001")
            new = new.replace("重放同一笔成功通知，检查入账次数。", "从未知状态恢复到成功，核对最终入账次数。")
            with self.tasks.open("a", encoding="utf-8") as stream:
                stream.write("\n- [ ] " + new)
            edit(self.feature / "plan.md", "Included Tasks: T001", "Included Tasks: T001, T002")
            with self.notes.open("a", encoding="utf-8") as stream:
                stream.write("\n## Gate Drift Assessments\n"
                             "AC2 · within-approved-boundary · US1 已接受查询恢复，补齐 T002 不改变接口及范围。\n")
            return report("发现漏掉的状态恢复场景，补入依赖 T001 的任务。", "US1 / AC2 → T002")
        if action == "prepare":
            return report("核对计划、验收和任务依赖。", f"plan.md · US1 / {key}")
        if action == "implement":
            with self.checks.open("a", encoding="utf-8") as stream:
                stream.write(TESTS[key])
            code, red = self.check(key)
            if not code:
                raise RuntimeError("expected a real failing baseline")
            if key == "T001":
                # This deliberate first attempt mishandles duplicate callbacks.
                edit(self.app, "return 0", "return events.count('confirmed')")
            else:
                edit(self.app, "return None", "return events[-1]")
            edit(self.tasks, "Status: todo", "Status: in-progress")
            return report("先复现失败，再实现当前场景。", red)
        if action in ("verify", "verify-feature"):
            code, proof = self.check(key)
            if code:
                return report("重复回调导致同一笔交易入账两次。", proof, "fail")
            return report("本次验证通过。" if key else "两条验收场景在同一版本通过。", proof)
        if action == "repair":
            edit(self.app, "events.count('confirmed')", "int('confirmed' in events)")
            return report("按单笔交易确认状态入账，重复通知不再累加。", "app.py · credits")
        if action == "review":
            row = next(t for t in item["tasks"] if t["id"] == key)
            tag = f"proof-{key.lower()}-{step}"
            pointer = f"notes.md#{tag}"
            with self.notes.open("a", encoding="utf-8") as stream:
                stream.write(f"\n### {tag}\n{key} · {item['proof']['evidence']}\n"
                             "隔离样例仅修改 app.py 与测试，可丢弃临时目录，无范围偏差。\n")
            if row["status"] != "done":
                edit(self.tasks, f"- [ ] {key}", f"- [x] {key}")
                edit(self.tasks, "Status: in-progress", "Status: done")
                edit(self.tasks, "Currentness: stale", "Currentness: current")
            edit(self.tasks, "Evidence: " + row["evidence"], "Evidence: " + pointer)
            edit(self.tasks, "Review: " + row["review"], "Review: " + pointer)
            return report("评审通过，更新任务证据。" if row["status"] != "done"
                          else "实现有变化，复验并刷新旧任务的证据。", pointer)
        if action == "final-review":
            # A deterministic, read-only probe stands in for an independent reviewer.
            probe = "import app; assert app.credits(['unknown'] + ['confirmed'] * 10) == 1"
            subprocess.run([sys.executable, "-B", "-c", probe], cwd=self.root, timeout=15, check=True)
            return report("独立进程补查十次重复回调，仍只计一次。", "隔离实验只读探针 · 10 次确认 → 1 次入账")
        if action == "memory":
            with self.notes.open("a", encoding="utf-8") as stream:
                stream.write(f"\n### handoff\n{item['verification']['evidence']}\n{item['review']['evidence']}\n")
            with (self.root / ".agent-loop/project.md").open("a", encoding="utf-8") as stream:
                stream.write("\nNext Suggested Action: Human review of US1\n")
            return report("已记录复核与交接。实验未提交、发布或关闭功能。", "notes.md#handoff")
        raise ValueError(action)


def add_project_history(host):
    """A previous Feature reuses T001. Only the current slice cites ADR-0001."""
    memory = host.root / ".agent-loop"
    edit(memory / "project.md", "## Current Work", """Updated: 2026-07-25

## Project Principles

- 一笔支付只能产生一条入账记录。
- 对账时保留原始业务流水号。

## Open Uncertainties

- 手动重试时是否需要记录操作原因？

## Current Work""")
    spec = host.feature / "spec.md"
    edit(spec, "# Feature Spec: Account Recharge Slice", "# Feature Spec: 充值入账")
    edit(spec, "## Stories", """## Scope
核对同一笔充值的重复通知和状态恢复。

## Design Decisions
- Decision: 状态查询返回最近一次通知的状态
  - Reason: 未知结果需要保留，等待新的确认通知。
  - Applies To: 本次隔离实验的状态查询
  - Placement: feature-local

## Stories""")
    edit(host.tasks, "  - Acceptance: AC1",
         "  - Acceptance: AC1\n  - Memory: ADR-0001\n  - Verification: 重放同一笔成功通知，检查入账次数。")
    requirement = memory / "requirements/2026-07-10-balance"
    requirement.mkdir()
    (requirement / "README.md").write_text("""# Requirement Set: 查询账户余额
Requirement ID: REQ-BALANCE
Updated: 2026-07-10
Status: implemented

## Effective Product Definition
Source: product.md
""", encoding="utf-8")
    (requirement / "product.md").write_text(
        "## Goal\n客户可查看已入账的余额。\n## Acceptance Direction\n待确认支付不计入可用余额。\n",
        encoding="utf-8")
    old = memory / "features/2026-07-10-balance"
    old.mkdir()
    (old / "spec.md").write_text(
        "# Feature Spec: 账户余额\nStatus: closed\n\n## Product Requirement Source\n"
        "Requirement Set: .agent-loop/requirements/2026-07-10-balance/README.md\n", encoding="utf-8")
    (old / "tasks.md").write_text("""# Tasks: 账户余额
Status: closed
Updated: 2026-07-10

## Stage 1: 账户余额
- [x] T001 [US1] 展示已确认的账户余额
  - Status: done
  - Evidence: notes.md#proof-balance
  - Task Completion Review: notes.md#proof-balance
  - Task Completion Review Currentness: current
  - Drift: none
""", encoding="utf-8")
    (old / "notes.md").write_text(
        "Status: closed\n\n### proof-balance\nT001 · 历史样例。余额展示的验证与复核已记录。\n", encoding="utf-8")


def run(max_repairs, board=None):
    with tempfile.TemporaryDirectory() as path:
        root = Path(path)
        host = Experiment(root)
        if board:
            add_project_history(host)
        controller = Controller(root)
        controller.start(GRANT, max_steps=24, max_repairs=max_repairs)
        while item := controller.claim(GRANT):
            result = host.perform(item)
            controller.finish(result)
            if result["result"] == "fail":
                # Re-open the checkpoint in a new controller with no in-memory plan.
                view = Controller(root).drive(GRANT, host.perform)
                break
        else:
            view = controller.inspect()
        if board:
            from board_project import build_project
            from board_render import render as render_board

            project = build_project(controller.root, controller)
            project["project"] = "云舟账本 · 隔离实验"
            with board.open("x", encoding="utf-8") as stream:
                stream.write(render_board(project))
        return view


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path, help="Create a new offline snapshot file")
    parser.add_argument("--board", type=Path, help="Create a new project dashboard including historical records")
    parser.add_argument("--max-repairs", type=int, default=2)
    args = parser.parse_args()
    view = run(args.max_repairs, args.board)
    if args.html:
        with args.html.open("x", encoding="utf-8") as stream:
            stream.write(render(view))
    print(json.dumps(view, ensure_ascii=True, indent=2))
