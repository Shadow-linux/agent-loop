"""A temporary accepted Feature with an intentionally uncovered second outcome."""

from pathlib import Path
import shutil


def make_project(root: Path) -> Path:
    source = Path(__file__).parent / "fixtures/feature-context/current/.agent-loop"
    memory = root.absolute() / ".agent-loop"
    shutil.copytree(source, memory)
    feature = memory / "features/2026-07-25-example"
    (memory / "project.md").write_text("""# Project Memory

Status: active

## Current Work

Active Feature: `.agent-loop/features/2026-07-25-example/`
Paused Features: none
Gate Mode: Feature Auto-Loop
Gate Mode Scope: 2026-07-25-example
Gate Mode Stop Conditions: Human-gated operations
""", encoding="utf-8")
    spec = feature / "spec.md"
    spec.write_text(spec.read_text(encoding="utf-8") + """
## Stories

### US1: 充值

## Acceptance Criteria

- [AC1] [US1] 充值成功后只入账一次
- [AC2] [US1] 未知状态可查询恢复
""", encoding="utf-8")
    (feature / "notes.md").write_text("""# Notes: Recharge

Status: active
Implementation Readiness: accepted
Gate 1 Decision: accepted
Verification Profile: high-assurance
Profile Rationale: 充值重复入账风险
Profile Floor: data
Escalation Triggers: payment regression
Gate 2 Decision: approve-and-start
Gate 2 Package Files: spec.md, tasks.md, tests.md, plan.md
Gate 2 Agent-ready Tasks: T001
Gate 2 Accepted Stories: US1
Active Plan Scope: US1
Gate 2 Plan Evidence: plan.md
No-Plan Decision: none
Feature Auto-Loop: enabled
Gate 2 Reviewed At: 2026-07-25T13:00:00+08:00
Later Start Decision: none
Later Start Authorized At: none
Later Start Evidence: none

## Human Decisions

2026-07-25 确认 US1 并启动实施。

## Verification Evidence
""", encoding="utf-8")
    (feature / "tasks.md").write_text("""# Tasks: Recharge

Status: active

## Stage 1: Recharge

- [ ] T001 [US1] 充值成功后只入账一次
  - Status: todo
  - Mode: Agent-ready
  - Depends on: none
  - Covers Stories: US1
  - Acceptance: AC1
  - Evidence: none
  - Task Completion Review: pending
  - Task Completion Review Currentness: stale
  - Drift: none
""", encoding="utf-8")
    (feature / "tests.md").write_text("""# Test Design: Recharge

Status: active

## Functional Test Cases

- AC1 重放同一笔成功通知，余额只增加一次。
- AC2 查询未知状态，仍可恢复该笔交易。
""", encoding="utf-8")
    (feature / "plan.md").write_text("""# Execution Plan

Status: active

Plan Scope:
- Type: story
- ID: US1
- Title: 充值
- Included Tasks: T001

## Goal

用充值回调重放和状态查询验证 US1。
""", encoding="utf-8")
    return feature
