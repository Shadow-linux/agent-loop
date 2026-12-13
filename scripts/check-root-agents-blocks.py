#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from checker_support import (
    CheckFailure,
    confined_path,
    read_text,
    require_supported_python,
)
from root_agents_support import normalized_body, parse_blocks


def local_source(source: str | None) -> bool:
    return bool(
        source
        and source != "agent-loop-skill"
        and not source.startswith(("http://", "https://"))
        and ("/" in source or source.endswith(".md"))
    )


def escape_cell(value: object) -> str:
    return str(value).replace("|", r"\|")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Read-only checker for agent-loop root AGENTS managed blocks. "
            "Verifies marker structure, required sections, and block versions."
        )
    )
    parser.add_argument("--template", required=True, type=Path)
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--no-source-check", action="store_true")
    return parser


def main() -> int:
    require_supported_python()
    parser = build_parser()
    args = parser.parse_args()
    template: Path = args.template
    target: Path = args.target
    if not template.is_file():
        parser.error(f"Template not found: {template}")
    if not target.is_file():
        parser.error(f"Target not found: {target}")

    template_blocks, template_errors = parse_blocks(read_text(template))
    target_blocks, target_errors = parse_blocks(read_text(target))
    findings: list[tuple[str, list[object]]] = []

    def add(severity: str, row: list[object]) -> None:
        findings.append((severity, row))

    for error in template_errors:
        add(
            "invalid",
            [error.section, error.status, "-", "-", error.detail, "fix template markers"],
        )

    for error in target_errors:
        expected = template_blocks.get(error.section)
        add(
            "invalid",
            [
                error.section,
                error.status,
                expected.block_version if expected else "-",
                "-",
                error.detail,
                "repair target managed markers before refresh",
            ],
        )

    for section_name, expected in template_blocks.items():
        actual = target_blocks.get(section_name)
        if not actual:
            add(
                "changed",
                [
                    section_name,
                    "missing",
                    expected.block_version,
                    "none",
                    "template section is absent from target AGENTS.md",
                    "add managed block after human review",
                ],
            )
            continue
        if not actual.block_version:
            add(
                "changed",
                [
                    section_name,
                    "missing-block-version",
                    expected.block_version,
                    "none",
                    f"expected {expected.block_version}",
                    "refresh marker metadata after human review",
                ],
            )
        elif actual.block_version != expected.block_version:
            add(
                "changed",
                [
                    section_name,
                    "stale-block-version",
                    expected.block_version,
                    actual.block_version,
                    f"expected {expected.block_version}, found {actual.block_version}",
                    "refresh managed block after human review",
                ],
            )

        if expected.source == "agent-loop-skill":
            if actual.source != "agent-loop-skill":
                add(
                    "changed",
                    [
                        section_name,
                        "source-drift",
                        expected.block_version,
                        actual.block_version,
                        f"expected source agent-loop-skill, found {actual.source or 'none'}",
                        "review and refresh the Agent Loop-owned block",
                    ],
                )
            elif normalized_body(actual) != normalized_body(expected):
                add(
                    "changed",
                    [
                        section_name,
                        "body-drift",
                        expected.block_version,
                        actual.block_version,
                        "Agent Loop-owned block body differs from the template",
                        "Agent reviews the diff before proposing refresh",
                    ],
                )

        if args.no_source_check or not local_source(actual.source):
            continue
        try:
            source_path = confined_path(target.parent, str(actual.source))
        except CheckFailure:
            add(
                "invalid",
                [
                    section_name,
                    "source-outside-workspace",
                    expected.block_version,
                    actual.block_version,
                    f"source {actual.source} escapes {target.parent}",
                    "move source inside the project before human review",
                ],
            )
            continue
        if not source_path.exists():
            add(
                "changed",
                [
                    section_name,
                    "source-missing",
                    expected.block_version,
                    actual.block_version,
                    f"source {actual.source} does not exist relative to {target.parent}",
                    "verify source path or update block source after human review",
                ],
            )

    for section_name, actual in target_blocks.items():
        if section_name not in template_blocks:
            add(
                "changed",
                [
                    section_name,
                    "unexpected-managed-section",
                    "none",
                    actual.block_version,
                    "target section is not present in template",
                    "ask whether to keep, migrate, or remove",
                ],
            )

    if not findings:
        print(
            "STRUCTURAL_CURRENT: root AGENTS markers, revisions, sources, and "
            "Agent Loop-owned block bodies align"
        )
        return 0

    invalid = any(severity == "invalid" for severity, _ in findings)
    if invalid:
        print("STRUCTURAL_INVALID: root AGENTS structure requires repair\n")
    else:
        print(
            "STRUCTURAL_CHANGED: root AGENTS facts changed; "
            "Agent review is required before any refresh\n"
        )
    print("| Section | Status | Template Block | Target Block | Detail | Action |")
    print("|---|---|---|---|---|---|")
    for _, row in findings:
        print(f"| {' | '.join(escape_cell(cell) for cell in row)} |")
    return 1 if invalid else 0


if __name__ == "__main__":
    raise SystemExit(main())
