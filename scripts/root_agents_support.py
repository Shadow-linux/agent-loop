"""Shared, read-only parsing of the root guidance managed by Agent Loop."""
from __future__ import annotations

import re
import stat
from dataclasses import dataclass, field
from pathlib import Path


START_RE = re.compile(r"<!--\s*agent-loop:managed-start\s+([^>]*)-->")
END_RE = re.compile(r"<!--\s*agent-loop:managed-end\s+section:([^\s>]+)\s*-->")


@dataclass
class ManagedBlock:
    section: str
    source: str | None
    version: str | None
    block_version: str | None
    start_line: int
    end_line: int | None = None
    body: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class MarkerError:
    section: str
    status: str
    detail: str


def attr_value(attrs: str, name: str) -> str | None:
    match = re.search(rf"(?:^|\s){re.escape(name)}:([^\s>]+)", attrs)
    return match.group(1) if match else None


def parse_blocks(text: str) -> tuple[dict[str, ManagedBlock], list[MarkerError]]:
    blocks: dict[str, ManagedBlock] = {}
    errors: list[MarkerError] = []
    active: ManagedBlock | None = None

    for line_no, line in enumerate(text.splitlines(), start=1):
        if len(re.findall(r"agent-loop:managed-(?:start|end)", line)) > 1:
            errors.append(
                MarkerError(
                    "(unknown)",
                    "malformed-marker",
                    f"multiple managed markers on one line at line {line_no}",
                )
            )
            continue

        start_match = START_RE.search(line)
        if start_match:
            attrs = start_match.group(1)
            section_name = attr_value(attrs, "section")
            if not section_name:
                errors.append(
                    MarkerError(
                        "(unknown)",
                        "malformed-marker",
                        f"start marker at line {line_no} is missing section",
                    )
                )
                continue
            if active:
                errors.append(
                    MarkerError(
                        active.section,
                        "broken-markers",
                        f"section {active.section} starts at line {active.start_line} "
                        f"but is not closed before line {line_no}",
                    )
                )
                errors.append(
                    MarkerError(
                        active.section,
                        "nested-managed-block",
                        f"section {active.section} starts at line {active.start_line} "
                        f"but a nested section starts at line {line_no}",
                    )
                )
            if section_name in blocks:
                errors.append(
                    MarkerError(
                        section_name,
                        "duplicate-section",
                        f"section {section_name} appears more than once",
                    )
                )
            active = ManagedBlock(
                section=section_name,
                source=attr_value(attrs, "source"),
                version=attr_value(attrs, "version"),
                block_version=attr_value(attrs, "block-version"),
                start_line=line_no,
            )
            continue

        if "agent-loop:managed-start" in line:
            errors.append(
                MarkerError(
                    "(unknown)",
                    "malformed-marker",
                    f"malformed managed-start marker at line {line_no}",
                )
            )
            continue

        end_match = END_RE.search(line)
        if end_match:
            end_section = end_match.group(1)
            if not active:
                errors.append(
                    MarkerError(
                        end_section,
                        "broken-markers",
                        f"orphan end marker at line {line_no}",
                    )
                )
                continue
            if active.section != end_section:
                errors.append(
                    MarkerError(
                        active.section,
                        "broken-markers",
                        f"section {active.section} starts at line {active.start_line} "
                        f"but ends as {end_section} at line {line_no}",
                    )
                )
                active = None
                continue
            active.end_line = line_no
            blocks[active.section] = active
            active = None
            continue

        if "agent-loop:managed-end" in line:
            errors.append(
                MarkerError(
                    "(unknown)",
                    "malformed-marker",
                    f"malformed managed-end marker at line {line_no}",
                )
            )
            continue

        if active:
            active.body.append(line)

    if active:
        errors.append(
            MarkerError(
                active.section,
                "broken-markers",
                f"section {active.section} starts at line {active.start_line} "
                "but has no end marker",
            )
        )
    return blocks, errors


# A root-only compatibility check for the default Codex project instruction budget.
# Do not load any target-project config, evaluate instructions or assume runtime activation.
_DEFAULT_BUDGET = 32 * 1024
_TEMPLATE = Path(__file__).resolve().parents[1] / "templates/root-AGENTS.md"
_MANAGED_TEMPLATE = _TEMPLATE.with_name("managed-root-AGENTS.md")


def normalized_body(block: ManagedBlock) -> str:
    return "\n".join(line.rstrip() for line in block.body).strip("\n")


def _matches(block: ManagedBlock, ref: ManagedBlock) -> bool:
    """Compare controlled guidance while leaving project-specific fields to the project."""
    def canonical(value: str | None) -> str:
        return (value or "").replace(".agent-loop/", "agent-loop/")

    if block.block_version != ref.block_version or canonical(block.source) != canonical(ref.source):
        return False
    if ref.source == "agent-loop-skill" or ref.section in {"bootstrap", "gates"}:
        return canonical(normalized_body(block)) == canonical(normalized_body(ref))
    return True


def codex_guidance(root: Path) -> dict[str, str | list[str]]:
    """Inspect the first root candidate. Never fall through a suspect override."""
    for name in ("AGENTS.override.md", "AGENTS.md"):
        path = root / name
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        except OSError:
            return _unreadable(name)
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            return _unreadable(name)
        try:
            with path.open("rb") as handle:
                data = handle.read(_DEFAULT_BUDGET + 1)
            if len(data) > _DEFAULT_BUDGET:
                return dict(file=name, status="oversize",
                            advice="文件超过默认 32 KiB 项目指令上限。核对实际配置和引导是否被截断。")
            blocks, errors = parse_blocks(data.decode("utf-8-sig"))
        except (OSError, UnicodeError):
            return _unreadable(name)
        if errors:
            return dict(file=name, status="invalid", advice="托管区块标记异常。先核对原文和区块边界。")
        block = blocks.get("bootstrap")
        if not block:
            if name == "AGENTS.override.md":
                return dict(file=name, status="shadowed",
                            advice="根目录覆盖文件优先，未发现 bootstrap。请核对实际生效的项目指令。")
            return dict(file=name, status="unmanaged",
                        advice="未发现 bootstrap。保留项目原有规则，按需提议补充引导。")
        # This is a hint about the guide on disk, never an execution or adoption decision.
        managed = block.source in {".agent-loop/project.md", "agent-loop/project.md"}
        source = _MANAGED_TEMPLATE if managed else _TEMPLATE
        try:
            template, errors = parse_blocks(source.read_text(encoding="utf-8"))
        except (OSError, UnicodeError):
            return _unreadable("templates/" + source.name)
        if errors or "bootstrap" not in template or not template["bootstrap"].block_version:
            return dict(file="templates/" + source.name, status="invalid",
                        advice="当前技能的引导模板不完整。请先核对安装来源。")
        expected = template["bootstrap"].block_version
        # A refreshed introduction can coexist with older sections or locally edited rules.
        review = [section for section, ref in template.items() if section != "bootstrap"
                  and (section not in blocks or not _matches(blocks[section], ref))]
        review.extend(section for section in blocks if section not in template)
        versions = dict(file=name, profile="managed" if managed else "local", found=block.block_version or "",
                        expected=expected, reviewSections=review)
        if block.block_version != expected:
            return dict(**versions, status="stale", advice="bootstrap 修订与当前模板不同。请先比较差异。")
        if not _matches(block, template["bootstrap"]):
            return dict(**versions, status="review",
                        advice="版本一致，但引导内容有差异。请核对角色、控制器和四个可选入口。")
        return dict(**versions, status="detected")
    return dict(file="AGENTS.md", status="missing",
                advice="未找到 AGENTS.md 或 AGENTS.override.md。接入时可提议创建引导，确认后再写入。")


def _unreadable(name: str) -> dict[str, str | list[str]]:
    return dict(file=name, status="unreadable", advice="无法安全读取引导。请检查链接、文件类型、权限和编码。")
