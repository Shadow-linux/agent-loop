from __future__ import annotations

import errno
import json
import os
import re
import secrets
import shutil
import unicodedata
from dataclasses import asdict, dataclass, replace
from datetime import date, datetime, timezone
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Iterator, Literal, Mapping, Sequence
from urllib.parse import quote, unquote, urlsplit, urlunsplit

from checker_support import (
    atomic_write_bytes,
    canonical_json_bytes,
    CheckFailure,
    discover_memory_root_authority,
    metadata,
    optional_section,
    read_text,
    sha256_bytes,
    strip_code_span,
)
from lightweight_change_support import _mask_fenced_code
from stage_barrier import checklist_rows


FEATURE_ID_RE = re.compile(
    r"^(?P<month>\d{4}-(?:0[1-9]|1[0-2]))-(?P<day>0[1-9]|[12]\d|3[01])-[a-z0-9][a-z0-9-]*$"
)
MONTH_RE = re.compile(r"^\d{4}-(?:0[1-9]|1[0-2])$")
HASH_RE = re.compile(r"^[0-9a-f]{64}$")
ARCHIVE_COLUMNS = (
    "Feature ID",
    "Month",
    "Current Path",
    "Archive State",
    "Closed At",
    "Delivered Summary",
    "Source Requirements",
    "Applicable Decisions",
    "Last Moved At",
)
ARCHIVE_STATES = frozenset({"archived", "rehydrated"})
ARCHIVE_CELL_MARKER = "<!-- agent-loop:archive-cells numeric-pipes-v1 -->"
UTF8_BOM = b"\xef\xbb\xbf"
MAX_MARKDOWN_BYTES = 2 * 1024 * 1024
FINAL_REVIEW_CONTRACT_CUTOFF = date(2026, 8, 29)
EXCLUDED_SCAN_DIRS = frozenset(
    {".git", ".archive-txn", "node_modules", "vendor", ".venv", "dist", "build"}
)
TRANSACTION_ID_RE = re.compile(r"^\d{8}T\d{6}Z-[0-9a-f]{12}$")
JOURNAL_STATES = frozenset(
    {
        "prepared",
        "moving",
        "references-updated",
        "checking",
        "restoring",
        "restored",
        "verified",
    }
)
ARCHIVE_TEMPLATE = """# Feature Archive

This file locates archived or rehydrated features. Feature specs, tests, notes, requirement sources, and accepted decisions remain authoritative.

| Feature ID | Month | Current Path | Archive State | Closed At | Delivered Summary | Source Requirements | Applicable Decisions | Last Moved At |
|---|---|---|---|---|---|---|---|---|
"""


@dataclass(frozen=True)
class ArchiveContractError(Exception):
    category: str
    detail: str
    exit_code: int = 1

    def __str__(self) -> str:
        return f"{self.category}: {self.detail}"


@dataclass(frozen=True)
class FeatureLocation:
    feature_id: str
    relative_path: str
    layout: Literal["flat", "archived"]
    month: str | None


@dataclass(frozen=True)
class ArchiveEntry:
    feature_id: str
    month: str
    current_path: str
    archive_state: Literal["archived", "rehydrated"]
    closed_at: str
    delivered_summary: str
    source_requirements: str
    applicable_decisions: str
    last_moved_at: str


@dataclass(frozen=True)
class ReferenceEdit:
    path: str
    kind: Literal["literal-path", "relative-link", "archive-index"]
    old: str
    new: str
    occurrences: int
    before_sha256: str
    after_sha256: str


@dataclass(frozen=True)
class SkippedReference:
    path: str
    classification: Literal[
        "immutable-requirement-source",
        "historical-evidence",
        "unsupported",
        "reference-scan-symlink",
        "feature-entry-symlink",
        "memory-root-alias",
    ]
    matched_value: str
    reason: str


@dataclass(frozen=True)
class Move:
    feature_id: str
    month: str
    source: str
    target: str


@dataclass(frozen=True)
class ArchiveCandidate:
    feature_id: str
    month: str
    current_path: str
    lifecycle: str
    close_evidence: Literal["complete", "incomplete"]
    open_follow_up: str
    delivered_summary: str
    source_requirements: str
    applicable_decisions: str
    blockers: Sequence[str]

    def __post_init__(self) -> None:
        object.__setattr__(self, "blockers", tuple(sorted(self.blockers)))


@dataclass(frozen=True)
class ArchivePlan:
    schema_version: int
    operation: Literal["archive", "rehydrate"]
    as_of: str
    selected_months: Sequence[str]
    selected_feature_ids: Sequence[str]
    candidates: Sequence[ArchiveCandidate]
    moves: Sequence[Move]
    archive_entries: Sequence[ArchiveEntry]
    reference_edits: Sequence[ReferenceEdit]
    skipped_references: Sequence[SkippedReference]
    snapshots: Mapping[str, str]

    def __post_init__(self) -> None:
        object.__setattr__(self, "selected_months", tuple(self.selected_months))
        object.__setattr__(self, "selected_feature_ids", tuple(self.selected_feature_ids))
        object.__setattr__(self, "candidates", tuple(self.candidates))
        object.__setattr__(self, "moves", tuple(self.moves))
        object.__setattr__(self, "archive_entries", tuple(self.archive_entries))
        object.__setattr__(self, "reference_edits", tuple(self.reference_edits))
        object.__setattr__(self, "skipped_references", tuple(self.skipped_references))
        object.__setattr__(
            self,
            "snapshots",
            MappingProxyType(dict(sorted(self.snapshots.items()))),
        )

    def to_payload(self, include_hash: bool = True) -> dict[str, object]:
        payload: dict[str, object] = {
            "schema_version": self.schema_version,
            "operation": self.operation,
            "as_of": self.as_of,
            "selected_months": sorted(set(self.selected_months)),
            "selected_feature_ids": sorted(set(self.selected_feature_ids)),
            "candidates": [
                asdict(item)
                for item in sorted(
                    self.candidates, key=lambda item: (item.month, item.feature_id)
                )
            ],
            "moves": [
                asdict(item)
                for item in sorted(
                    self.moves,
                    key=lambda item: (
                        item.month,
                        item.feature_id,
                        item.source,
                        item.target,
                    ),
                )
            ],
            "archive_entries": [
                asdict(item)
                for item in sorted(
                    self.archive_entries,
                    key=lambda item: (item.month, item.feature_id),
                )
            ],
            "reference_edits": [
                asdict(item)
                for item in sorted(
                    self.reference_edits,
                    key=lambda item: (item.path, item.kind, item.old, item.new),
                )
            ],
            "skipped_references": [
                asdict(item)
                for item in sorted(
                    self.skipped_references,
                    key=lambda item: (
                        item.path,
                        item.classification,
                        item.matched_value,
                    ),
                )
            ],
            "snapshots": dict(sorted(self.snapshots.items())),
        }
        if include_hash:
            payload["plan_sha256"] = self.computed_sha256()
        return payload

    def canonical_bytes(self) -> bytes:
        return canonical_json_bytes(self.to_payload(include_hash=False))

    def computed_sha256(self) -> str:
        return sha256_bytes(self.canonical_bytes())

    def assert_hash(self, expected: str) -> None:
        if not HASH_RE.fullmatch(expected):
            raise ArchiveContractError(
                "usage", "expected plan SHA-256 must be 64 lowercase hex characters", 2
            )
        actual = self.computed_sha256()
        if actual != expected:
            raise ArchiveContractError(
                "stale-plan", f"expected {expected}, rebuilt {actual}"
            )


def discover_memory_root(project_root: Path) -> Path:
    try:
        authority = discover_memory_root_authority(project_root)
    except CheckFailure as error:
        exit_code = 2 if "no agent-loop memory root" in error.detail else 1
        raise ArchiveContractError("memory-root", error.detail, exit_code) from error
    if authority is None:
        raise AssertionError("required memory root discovery returned none")
    return authority.logical


def _split_row(line: str) -> list[str]:
    value = line.strip()
    if not value.startswith("|") or not value.endswith("|"):
        raise ArchiveContractError("archive-index", f"invalid table row: {line}")
    return [cell.strip() for cell in value[1:-1].split("|")]


def _feature_month(feature_id: str) -> str:
    match = FEATURE_ID_RE.fullmatch(feature_id)
    if not match:
        raise ArchiveContractError("feature-id", f"invalid Feature ID: {feature_id}")
    return match.group("month")


def _memory_relative_from_current_path(value: str) -> str:
    cleaned = strip_code_span(value).strip().rstrip("/")
    if "\\" in cleaned:
        raise ArchiveContractError(
            "archive-index", f"Current Path must use POSIX separators: {value}"
        )
    pure = PurePosixPath(cleaned)
    if pure.is_absolute() or ".." in pure.parts:
        raise ArchiveContractError("path-escape", f"unsafe Current Path: {value}")
    parts = pure.parts
    if parts and parts[0] in {".agent-loop", "agent-loop"}:
        parts = parts[1:]
    relative = PurePosixPath(*parts).as_posix()
    if not relative.startswith("features/"):
        raise ArchiveContractError(
            "archive-index", f"Current Path must locate features/: {value}"
        )
    return relative


def _validate_entry(entry: ArchiveEntry) -> str:
    feature_month = _feature_month(entry.feature_id)
    if not MONTH_RE.fullmatch(entry.month) or entry.month != feature_month:
        raise ArchiveContractError(
            "month",
            f"Feature ID {entry.feature_id} requires month {feature_month}, got {entry.month}",
        )
    if entry.archive_state not in ARCHIVE_STATES:
        raise ArchiveContractError(
            "archive-index", f"unknown Archive State: {entry.archive_state}"
        )
    relative = _memory_relative_from_current_path(entry.current_path)
    archived = f"features/{entry.month}/{entry.feature_id}"
    flat = f"features/{entry.feature_id}"
    if entry.archive_state == "archived" and relative != archived:
        path_parts = PurePosixPath(relative).parts
        if len(path_parts) >= 3 and MONTH_RE.fullmatch(path_parts[1]):
            raise ArchiveContractError(
                "month", f"archived path month does not match {entry.feature_id}: {relative}"
            )
        raise ArchiveContractError(
            "archive-index", f"archived row must point to {archived}: {relative}"
        )
    if entry.archive_state == "rehydrated" and relative != flat:
        raise ArchiveContractError(
            "archive-index", f"rehydrated row must point to {flat}: {relative}"
        )
    return relative


def parse_archive_index(memory_root: Path) -> Sequence[ArchiveEntry]:
    index = memory_root / "features" / "archive.md"
    if not index.exists():
        return ()
    if not index.is_file():
        raise ArchiveContractError("archive-index", f"not a file: {index}")
    lines = read_text(index).splitlines()
    encoded = ARCHIVE_CELL_MARKER in lines
    header_at = None
    for position, line in enumerate(lines):
        if line.strip().startswith("|") and tuple(_split_row(line)) == ARCHIVE_COLUMNS:
            header_at = position
            break
    if header_at is None or header_at + 1 >= len(lines):
        raise ArchiveContractError("archive-index", "missing accepted archive table header")
    separator = _split_row(lines[header_at + 1])
    if len(separator) != len(ARCHIVE_COLUMNS) or not all(
        re.fullmatch(r":?-{3,}:?", cell) for cell in separator
    ):
        raise ArchiveContractError("archive-index", "invalid archive table separator")

    entries: list[ArchiveEntry] = []
    for line in lines[header_at + 2 :]:
        if not line.strip():
            continue
        if not line.strip().startswith("|"):
            break
        cells = _split_row(line)
        if len(cells) != len(ARCHIVE_COLUMNS):
            raise ArchiveContractError("archive-index", "archive row column mismatch")
        if encoded:
            # Decode exactly once. Unmarked legacy tables keep literal entities.
            cells = [c.replace("&#124;", "|").replace("&#38;#", "&#") for c in cells]
        row = dict(zip(ARCHIVE_COLUMNS, cells, strict=True))
        entry = ArchiveEntry(
            feature_id=strip_code_span(row["Feature ID"]),
            month=strip_code_span(row["Month"]),
            current_path=strip_code_span(row["Current Path"]),
            archive_state=strip_code_span(row["Archive State"]),
            closed_at=strip_code_span(row["Closed At"]),
            delivered_summary=row["Delivered Summary"].strip(),
            source_requirements=strip_code_span(row["Source Requirements"]),
            applicable_decisions=strip_code_span(row["Applicable Decisions"]),
            last_moved_at=strip_code_span(row["Last Moved At"]),
        )
        _validate_entry(entry)
        entries.append(entry)

    feature_ids: set[str] = set()
    normalized_paths: set[str] = set()
    for entry in entries:
        if entry.feature_id in feature_ids:
            raise ArchiveContractError(
                "archive-index", f"duplicate Feature ID: {entry.feature_id}"
            )
        feature_ids.add(entry.feature_id)
        relative = _memory_relative_from_current_path(entry.current_path)
        normalized = unicodedata.normalize("NFKC", relative).casefold()
        if normalized in normalized_paths:
            raise ArchiveContractError(
                "archive-index", f"duplicate normalized Current Path: {relative}"
            )
        normalized_paths.add(normalized)
    return tuple(sorted(entries, key=lambda item: (item.month, item.feature_id)))


def _one_line(value: str) -> str:
    # Keep significant spaces and tabs inside summaries and filenames.
    return " ".join(value.splitlines())


def _locator(value: str) -> str:
    cleaned = _one_line(value)
    return cleaned if cleaned.lower() == "none" else f"`{cleaned}`"


def render_archive_index(entries: Sequence[ArchiveEntry]) -> str:
    rows: list[str] = []
    seen: list[ArchiveEntry] = []
    # Older readers split on every pipe. Keep their nine-column layout,
    # including when a field contains a pipe, a backslash or an entity.
    encoded = any("|" in text for item in entries for text in (
        item.delivered_summary, item.source_requirements, item.applicable_decisions,
    ))
    for entry in sorted(entries, key=lambda item: (item.month, item.feature_id)):
        _validate_entry(entry)
        seen.append(entry)
        cells = [
            entry.feature_id, entry.month, f"`{_one_line(entry.current_path)}`",
            entry.archive_state, _one_line(entry.closed_at), _one_line(entry.delivered_summary),
            _locator(entry.source_requirements), _locator(entry.applicable_decisions),
            _one_line(entry.last_moved_at),
        ]
        if encoded:
            cells = [c.replace("&#", "&#38;#").replace("|", "&#124;") for c in cells]
        rows.append("| " + " | ".join(cells) + " |")
    if len({item.feature_id for item in seen}) != len(seen):
        raise ArchiveContractError("archive-index", "duplicate Feature ID while rendering")
    if encoded:
        rows.extend(("", ARCHIVE_CELL_MARKER))
    return ARCHIVE_TEMPLATE + (("\n".join(rows) + "\n") if rows else "")


def _project_root_for(memory_root: Path) -> Path:
    return (
        memory_root.parent
        if memory_root.name in {".agent-loop", "agent-loop"}
        else memory_root
    )


def _confined_path(root: Path, relative: str) -> Path:
    if not relative or "\\" in relative:
        raise ArchiveContractError("path-escape", f"unsafe workspace path: {relative}")
    pure = PurePosixPath(relative)
    if pure.is_absolute() or ".." in pure.parts:
        raise ArchiveContractError("path-escape", f"unsafe workspace path: {relative}")
    boundary = root.resolve()
    candidate = root / pure
    try:
        candidate.resolve().relative_to(boundary)
    except ValueError as error:
        raise ArchiveContractError("path-escape", f"unsafe workspace path: {relative}") from error
    return candidate


def _confined_existing_directory(memory_root: Path, relative: str) -> Path:
    candidate = memory_root / PurePosixPath(relative)
    boundary = _project_root_for(memory_root).resolve()
    resolved = candidate.resolve()
    try:
        resolved.relative_to(boundary)
    except ValueError as error:
        raise ArchiveContractError("path-escape", relative) from error
    if not candidate.is_dir():
        raise ArchiveContractError("archive-index", f"missing directory: {relative}")
    return candidate


def resolve_feature_location(memory_root: Path, feature_id: str) -> FeatureLocation:
    expected_month = _feature_month(feature_id)
    features_root = memory_root / "features"
    flat = features_root / feature_id
    month_locations = tuple(
        child / feature_id
        for child in sorted(features_root.iterdir() if features_root.is_dir() else ())
        if child.is_dir() and MONTH_RE.fullmatch(child.name) and (child / feature_id).exists()
    )
    entries = parse_archive_index(memory_root)
    matching = tuple(entry for entry in entries if entry.feature_id == feature_id)

    if flat.exists():
        conflicting_rows = tuple(
            entry
            for entry in matching
            if entry.archive_state != "rehydrated"
            or _memory_relative_from_current_path(entry.current_path)
            != f"features/{feature_id}"
        )
        if month_locations or conflicting_rows:
            raise ArchiveContractError(
                "path-collision", f"flat and archived locations exist for {feature_id}"
            )
        _confined_existing_directory(memory_root, f"features/{feature_id}")
        return FeatureLocation(feature_id, f"features/{feature_id}", "flat", None)

    if len(month_locations) > 1:
        raise ArchiveContractError(
            "path-collision", f"multiple archived locations exist for {feature_id}"
        )
    if month_locations and month_locations[0].parent.name != expected_month:
        raise ArchiveContractError(
            "month",
            f"Feature ID {feature_id} is under {month_locations[0].parent.name}",
        )
    if len(matching) != 1:
        raise ArchiveContractError(
            "archive-index", f"expected one locator row for {feature_id}, got {len(matching)}"
        )
    entry = matching[0]
    relative = _validate_entry(entry)
    if entry.archive_state != "archived":
        raise ArchiveContractError(
            "archive-index", f"rehydrated feature is missing flat path: {feature_id}"
        )
    _confined_existing_directory(memory_root, relative)
    if not month_locations:
        raise ArchiveContractError(
            "archive-index", f"locator row target is not discoverable: {relative}"
        )
    expected_relative = f"features/{expected_month}/{feature_id}"
    if relative != expected_relative:
        raise ArchiveContractError(
            "archive-index", f"locator path mismatch: {relative}"
        )
    return FeatureLocation(feature_id, relative, "archived", expected_month)


def _read_optional(path: Path) -> str:
    return read_text(path) if path.is_file() else ""


def _read_utf8_preserving(path: Path) -> tuple[str, bool]:
    content = path.read_bytes()
    has_bom = content.startswith(UTF8_BOM)
    payload = content[len(UTF8_BOM) :] if has_bom else content
    return payload.decode("utf-8"), has_bom


def _encode_utf8_preserving(content: str, has_bom: bool) -> bytes:
    encoded = content.encode("utf-8")
    return UTF8_BOM + encoded if has_bom else encoded


def _concrete_summary(value: str) -> bool:
    cleaned = strip_code_span(value).strip()
    if not cleaned or re.fullmatch(
        r"(?:none|n/a|na|tbd|todo|unknown|-)", cleaned, re.IGNORECASE
    ):
        return False
    return not re.search(r"<[^>]+>", cleaned)


def _visible_records(text: str) -> str:
    return re.sub(r"<!--.*?(?:-->|\Z)", "", _mask_fenced_code(text), flags=re.S)


def _current_close_notes(notes: str) -> str:
    """Select one close round. An unmarked duplicate never supersedes prior evidence."""
    def field(body: str, name: str) -> str:
        values = re.findall(rf"(?mi)^[ \t]*(?:[-*+] )?{name}:[ \t]*(.*)$", body)
        return strip_code_span(values[0]) if len(values) == 1 else ""

    def day(value: str) -> str:
        try:
            return value if date.fromisoformat(value).isoformat() == value else ""
        except ValueError:
            return ""

    notes = _visible_records(notes)
    headings = list(re.finditer(r"(?m)^ {0,3}#{1,2}[ \t]+(.+)$", notes))
    start = 0
    closed = reopened = ""
    seen = set()
    for i, heading in enumerate(headings):
        name = heading[1].strip()
        end = headings[i + 1].start() if i + 1 < len(headings) else len(notes)
        body = notes[heading.end():end]
        if name == "Follow-up Intake" and closed and field(body, "Flow-back Decision") == "flow-back":
            reopened = day(field(body, "Date"))
            decision = field(body, "Human Decision")
            if reopened < closed or not _concrete_summary(decision) or decision.casefold() in {
                "pending", "declined", "rejected", "defer", "no",
            }:
                return ""
            # Earlier evidence stays in the file but cannot close the reopened Feature.
            start = heading.start()
            closed = ""
            seen.clear()
        elif name in {"Close Record", "Final Review", "Feature Completion Check", "Archive Readiness"}:
            if name in seen:
                return ""
            seen.add(name)
            if name == "Close Record":
                closed = day(field(body, "Closed At"))
                if not closed or closed < reopened:
                    return ""
                if reopened and field(body, "Human Decision") not in {"confirmed", "confirmed-by-human"}:
                    return ""
    return notes[start:]


def _archive_tasks_complete(tasks: str) -> bool:
    """The ledger's top-level Status describes the document, never a task."""
    tasks = _visible_records(tasks)
    rows = checklist_rows(tasks)
    if not rows:
        # Older ledgers used a list of statuses without numbered checklist rows.
        live = re.split(r"(?im)^ {0,3}#{1,2}[ \t]+(?:Task )?History\b", tasks, maxsplit=1)[0]
        states = re.findall(r"(?im)^[ \t]*[-*+][ \t]+Status:[ \t]*(.*)$", live)
        return bool(states) and all(strip_code_span(s) in {"done", "skipped"} for s in states)
    seen = set()
    for checked, key, _, _, fields in rows:
        states = re.findall(r"(?im)^[ \t]+(?:[-*+] )?Status:[ \t]*(.*)$", "\n".join(fields))
        if key in seen or len(states) != 1:
            return False
        seen.add(key)
        state = strip_code_span(states[0])
        if state != "skipped" and (state != "done" or checked == " "):
            return False
    return True


def _readiness_values(notes: str) -> dict[str, str]:
    body = optional_section(notes, "Archive Readiness")
    if body is None:
        return {}
    names = (
        "Closed At",
        "Delivered Summary",
        "Verification",
        "Final Review",
        "Feature Close Review",
        "Drift",
        "Project Memory Impact",
        "Open Follow-up",
    )
    return {name: (metadata(body, name) or "").strip() for name in names}


def _record_value(body: str, name: str) -> str:
    """Read a record field whether the Markdown author used a list marker or not."""
    match = re.search(
        rf"(?mi)^\s*-?\s*{re.escape(name)}\s*:\s*(.*?)\s*$", body
    )
    return match.group(1).strip() if match else ""


def _metadata_with_bullets(text: str, name: str) -> str:
    """Read one metadata value plus its immediately following Markdown bullets."""
    field = re.compile(rf"^\s*{re.escape(name)}\s*:\s*(.*?)\s*$", re.IGNORECASE)
    bullet = re.compile(r"^\s*[-*+]\s+(.*?)\s*$")
    lines = text.splitlines()
    for index, line in enumerate(lines):
        match = field.match(line)
        if match is None:
            continue
        values = [match.group(1).strip()] if match.group(1).strip() else []
        for following in lines[index + 1 :]:
            item = bullet.match(following)
            if item is not None:
                values.append(item.group(1).strip())
                continue
            if not following.strip() and not values:
                continue
            break
        return "\n".join(values)
    return ""


def _references_feature(value: str, feature_id: str) -> bool:
    candidates = re.findall(
        r"(?<![a-z0-9-])\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])-[a-z0-9][a-z0-9-]*(?![a-z0-9-])",
        value,
    )
    return feature_id in candidates


def _current_final_review_blockers(notes: str) -> list[str]:
    body = optional_section(notes, "Final Review")
    if body is None:
        return ["archive-readiness-final-review-record:missing"]

    blockers: list[str] = []
    reviewer = _record_value(body, "Final Reviewer")
    reviewed_inputs = _record_value(body, "Reviewed Inputs") or _record_value(
        body, "Reviewed Input Identity / Digests"
    )
    findings = _record_value(body, "Final Review Findings")
    dispositions = _record_value(body, "Finding Dispositions")
    freshness = _record_value(body, "Post-Repair Freshness")
    for name, value in (
        ("reviewer", reviewer),
        ("inputs", reviewed_inputs),
    ):
        if not _concrete_summary(value):
            blockers.append(f"archive-readiness-final-review-{name}:missing")
    no_finding_values = {"none", "no finding", "no findings"}
    findings_value = strip_code_span(findings).strip().lower()
    dispositions_value = strip_code_span(dispositions).strip().lower()
    if findings_value not in no_finding_values and not _concrete_summary(findings):
        blockers.append("archive-readiness-final-review-findings:missing")
    if findings_value in no_finding_values:
        if dispositions_value not in {"none", "complete", "not-applicable"}:
            blockers.append("archive-readiness-final-review-dispositions:missing")
    elif not _concrete_summary(dispositions):
        blockers.append("archive-readiness-final-review-dispositions:missing")
    if freshness != "current":
        blockers.append(
            f"archive-readiness-final-review-freshness:{freshness or 'missing'}"
        )
    return blockers


def _archive_locators(spec: str) -> tuple[str, str]:
    """Index declared locators only, never examples or stale context snapshots."""
    visible = _visible_records(spec)
    header = re.split(r"(?m)^ {0,3}##[ \t]+", visible, maxsplit=1)[0]
    product = optional_section(visible, "Product Requirement Source") or ""
    sources, decisions = [], []
    fields = {
        "source requirements": sources, "requirement set": sources,
        "effective product definition": sources, "effective concept foundation": sources,
        "applicable decisions": decisions,
    }
    listing = None
    for line in (header + "\n## Product Requirement Source\n" + product).splitlines():
        bullet = re.match(r"^\s*[-*+][ \t]+(.*)$", line)
        value = (bullet[1] if bullet else line).strip()
        field = re.fullmatch(r"([A-Za-z][\w -]*):(?:[ \t]+(.*))?", value)
        if field:
            name = field[1].strip().casefold()
            if not (bullet and ((listing is sources and name in {"requirement", "prototype"})
                                or (listing is decisions and name in {"decision", "adr"}))):
                listing = fields.get(name)
            value = field[2] or ""
        elif not bullet:
            listing = None
        value = strip_code_span(value)
        if listing is not None and value.casefold() not in {"", "none", "n/a", "not-applicable"}:
            listing.append(value)
        if field and field[1].strip().casefold() in fields and value:
            listing = None
    # The Feature template also lists decisions independently of product
    # authority. Index explicit document links or ADR IDs, never the prose.
    section = optional_section(visible, "Applicable Decisions") or ""
    for line in section.splitlines():
        if re.match(r"^ {0,3}#{1,6}[ \t]+", line):
            break
        item = re.match(r"^ {0,3}[-*+][ \t]+(.+)$", line)
        if not item:
            continue
        value = re.sub(r"^(?:ADR|Decision):[ \t]*", "", item[1].strip(), flags=re.I)
        # Use the same destination as the move plan, without a link title.
        if LINK_OPEN_RE.match(value):
            target = next(_markdown_targets(value), None)
            if target is None:
                continue
            locator = value[target[0]:target[1]].strip("<>")
        else:
            code = re.match(r"^`([^`]+)`", value)
            locator = code[1].strip("<>") if code else re.split(r"[\s:：,，]", value, maxsplit=1)[0]
        if re.fullmatch(r".+\.md(?:[?#]\S*)?|ADR-[A-Z0-9-]+", locator, re.I):
            decisions.append(locator)
    return ", ".join(dict.fromkeys(sources)) or "none", ", ".join(dict.fromkeys(decisions)) or "none"


def inspect_feature(
    memory_root: Path, feature_id: str, as_of: date
) -> ArchiveCandidate:
    month = _feature_month(feature_id)
    location = resolve_feature_location(memory_root, feature_id)
    root = memory_root / PurePosixPath(location.relative_path)
    spec = _read_optional(root / "spec.md")
    sources, decisions = _archive_locators(spec)
    tasks = _read_optional(root / "tasks.md")
    notes = _read_optional(root / "notes.md")
    project = _read_optional(memory_root / "project.md")
    lifecycle = (metadata(spec, "Status") or "missing").strip()
    blockers: list[str] = []
    if root.is_symlink():
        blockers.append("feature-entry-symlink")
    if (memory_root / "features").is_symlink():
        blockers.append("features-container-symlink")
    if lifecycle != "closed":
        blockers.append(f"lifecycle:{lifecycle}")
    if month == as_of.strftime("%Y-%m"):
        blockers.append("current-month")

    created_value = (metadata(notes, "Created") or metadata(spec, "Created") or "").strip()
    current_review_record = (
        optional_section(notes, "Final Review") is not None
        or optional_section(notes, "Task Completion Reviews") is not None
    )
    notes = _current_close_notes(notes)
    close_record = optional_section(notes, "Close Record")
    close_at = metadata(close_record or "", "Closed At") or ""
    task_complete = _archive_tasks_complete(tasks)
    readiness = _readiness_values(notes)
    if not readiness:
        blockers.append("missing-archive-readiness")
    delivered_summary = readiness.get("Delivered Summary", "")
    if readiness and not _concrete_summary(delivered_summary):
        blockers.append("non-concrete-delivered-summary")
    required_values = {
        "Verification": {"complete"},
        "Drift": {"resolved"},
        "Project Memory Impact": {"complete", "none"},
    }
    for name, allowed in required_values.items():
        actual = readiness.get(name, "")
        if readiness and actual not in allowed:
            blockers.append(
                f"archive-readiness-{name.lower().replace(' ', '-')}:{actual or 'missing'}"
            )

    final_review = readiness.get("Final Review", "")
    legacy_close_review = readiness.get("Feature Close Review", "")
    try:
        created_at = date.fromisoformat(created_value)
    except ValueError:
        created_at = None
    try:
        legacy_closed_at = date.fromisoformat(close_at)
    except ValueError:
        legacy_closed_at = None
    if final_review:
        if final_review != "complete":
            blockers.append(f"archive-readiness-final-review:{final_review}")
        else:
            blockers.extend(_current_final_review_blockers(notes))
    elif (
        legacy_close_review == "complete"
        and created_at is not None
        and created_at < FINAL_REVIEW_CONTRACT_CUTOFF
        and legacy_closed_at is not None
        and legacy_closed_at < FINAL_REVIEW_CONTRACT_CUTOFF
        and not current_review_record
    ):
        # v1.5.8 required only the retired readiness key; its Review sections did
        # not carry a stable completion field. Pre-contract Created and Closed At
        # dates identify an already-closed historical record. Current-format
        # headings always disable this reader path even on an older Feature.
        pass
    else:
        blockers.append("archive-readiness-final-review:missing")
    readiness_closed_at = readiness.get("Closed At", "")
    if readiness and (
        not re.fullmatch(r"\d{4}-\d{2}-\d{2}", readiness_closed_at)
        or readiness_closed_at != close_at
    ):
        blockers.append("archive-readiness-closed-at")
    open_follow_up = readiness.get("Open Follow-up", "") or "unknown"
    if readiness and open_follow_up != "none":
        blockers.append(f"open-follow-up:{open_follow_up}")

    close_complete = bool(
        close_record
        and re.fullmatch(r"\d{4}-\d{2}-\d{2}", close_at)
        and task_complete
        and readiness
        and not any(
            blocker.startswith("archive-readiness")
            or blocker in {
                "missing-archive-readiness",
                "non-concrete-delivered-summary",
            }
            for blocker in blockers
        )
    )
    if not close_complete:
        blockers.append("incomplete-close-evidence")

    current_work = optional_section(project, "Current Work") or project
    active = strip_code_span(metadata(current_work, "Active Feature") or "")
    paused = _metadata_with_bullets(current_work, "Paused Features")
    if active and active.lower() != "none" and _references_feature(active, feature_id):
        blockers.append("project-memory-active")
    if paused and paused.lower() != "none" and _references_feature(paused, feature_id):
        blockers.append("project-memory-paused")

    return ArchiveCandidate(
        feature_id=feature_id,
        month=month,
        current_path=location.relative_path,
        lifecycle=lifecycle,
        close_evidence="complete" if close_complete else "incomplete",
        open_follow_up=open_follow_up,
        delivered_summary=delivered_summary,
        source_requirements=sources,
        applicable_decisions=decisions,
        blockers=tuple(sorted(set(blockers))),
    )


def discover_flat_features(memory_root: Path) -> Sequence[FeatureLocation]:
    root = memory_root / "features"
    if not root.is_dir():
        return ()
    locations: list[FeatureLocation] = []
    for child in sorted(root.iterdir(), key=lambda item: item.name):
        if child.is_dir() and FEATURE_ID_RE.fullmatch(child.name):
            locations.append(
                FeatureLocation(child.name, f"features/{child.name}", "flat", None)
            )
    return tuple(locations)


def _resolve_link_target_after_platform_error(candidate: Path) -> Path:
    """Resolve a relative link target without relying on the link's own resolve().

    Windows can raise an ``OSError`` while resolving a valid relative symlink.
    Read each link target from its containing directory first so factual scan output
    stays deterministic across platforms.
    """

    current = candidate
    seen: set[str] = set()
    while True:
        marker = os.path.normcase(os.path.normpath(os.path.abspath(current)))
        if marker in seen:
            raise RuntimeError(f"symlink cycle: {candidate}")
        seen.add(marker)
        raw_target = os.readlink(current)
        target = Path(raw_target)
        current = target if target.is_absolute() else current.parent / target
        if current.is_symlink():
            continue
        if not current.exists():
            raise FileNotFoundError(current)
        return current.resolve(strict=True)


def _symlink_reference_finding(
    project_root: Path,
    candidate: Path,
    kind: str,
    *,
    memory_root: Path | None = None,
) -> SkippedReference:
    relative = candidate.relative_to(project_root).as_posix()
    try:
        resolved = candidate.resolve(strict=True)
    except RuntimeError:
        resolved = None
        resolution, target = "cycle", ""
    except FileNotFoundError:
        resolved = None
        resolution, target = "broken", ""
    except OSError as error:
        if error.errno == errno.ELOOP:
            resolved = None
            resolution, target = "cycle", ""
        else:
            try:
                resolved = _resolve_link_target_after_platform_error(candidate)
            except RuntimeError:
                resolved = None
                resolution, target = "cycle", ""
            except FileNotFoundError:
                resolved = None
                resolution, target = "broken", ""
            except OSError:
                resolved = None
                resolution, target = "unresolved", ""
    if resolved is not None:
        try:
            target = resolved.relative_to(project_root.resolve()).as_posix()
        except ValueError:
            resolution, target = "external", ""
        else:
            resolution = "internal"
    matched = f"{kind}:{resolution}" + (f":{target}" if target else "")
    classification = "reference-scan-symlink"
    reason = "not-followed"
    if memory_root is not None and candidate == memory_root and resolution == "internal":
        classification = "memory-root-alias"
        reason = "verified-logical-alias"
    else:
        parts = PurePosixPath(relative).parts
        offset = 1 if parts and parts[0] in {".agent-loop", "agent-loop"} else 0
        feature_parts = parts[offset:]
        if (
            len(feature_parts) == 2
            and feature_parts[0] == "features"
            and FEATURE_ID_RE.fullmatch(feature_parts[1])
        ) or (
            len(feature_parts) == 3
            and feature_parts[0] == "features"
            and MONTH_RE.fullmatch(feature_parts[1])
            and FEATURE_ID_RE.fullmatch(feature_parts[2])
        ):
            classification = "feature-entry-symlink"
            reason = "not-a-movable-directory-entry"
    return SkippedReference(relative, classification, matched, reason)


def _markdown_files(
    project_root: Path, memory_root: Path
) -> tuple[Sequence[Path], Sequence[SkippedReference]]:
    files: list[Path] = []
    findings: list[SkippedReference] = []
    boundary = project_root.resolve()
    memory_target = memory_root.resolve()

    def collect(scan_root: Path, *, logical_memory_walk: bool) -> None:
        for current, directories, names in os.walk(scan_root, followlinks=False):
            current_path = Path(current)
            kept: list[str] = []
            for name in sorted(directories):
                candidate = current_path / name
                if name in EXCLUDED_SCAN_DIRS:
                    continue
                if candidate.is_symlink():
                    findings.append(
                        _symlink_reference_finding(
                            project_root,
                            candidate,
                            "directory",
                            memory_root=memory_root,
                        )
                    )
                    continue
                if (
                    memory_root.is_symlink()
                    and not logical_memory_walk
                    and candidate.resolve() == memory_target
                ):
                    continue
                kept.append(name)
            directories[:] = kept
            for name in sorted(names):
                candidate = current_path / name
                if candidate.is_symlink():
                    findings.append(
                        _symlink_reference_finding(
                            project_root,
                            candidate,
                            "markdown-file" if name.lower().endswith(".md") else "entry",
                            memory_root=memory_root,
                        )
                    )
                    continue
                if not name.lower().endswith(".md"):
                    continue
                try:
                    candidate.resolve().relative_to(boundary)
                except ValueError as error:
                    raise ArchiveContractError(
                        "path-escape", candidate.relative_to(project_root).as_posix()
                    ) from error
                files.append(candidate)

    collect(project_root, logical_memory_walk=False)
    if memory_root.is_symlink():
        collect(memory_root, logical_memory_walk=True)
    return tuple(sorted(files)), tuple(
        sorted(
            findings,
            key=lambda item: (
                item.path,
                item.classification,
                item.matched_value,
                item.reason,
            ),
        )
    )


def _preserved_reference_class(relative: str) -> str | None:
    parts = PurePosixPath(relative).parts
    if "requirements" in parts:
        requirement_at = parts.index("requirements")
        tail = parts[requirement_at + 1 :]
        # Only the lifecycle index and the set's own README may move
        # locators. A README below sources/ is still a human original.
        if tail != ("INDEX.md",) and not (
            len(tail) == 2 and tail[1] == "README.md" and tail[0] not in {"sources", "visuals"}
        ):
            return "immutable-requirement-source"
    if len(parts) >= 2 and parts[0] == "docs" and parts[1] in {
        "proposal",
        "reports",
    }:
        return "historical-evidence"
    return None


LINK_OPEN_RE = re.compile(
    r"(?P<inline>!?\[(?:\\[^\r\n]|[^\[\]\\\r\n])*\]\(\s*)|"
    r"^[ \t]*\[[^\]\r\n]+\]:\s*", re.MULTILINE,
)
ANGLE_DESTINATION_RE = re.compile(r"<[^>\r\n]+>")


def _markdown_targets(content: str) -> Iterator[tuple[int, int]]:
    """Yield exact destination spans for both planning and applying edits."""
    cursor = 0
    while opening := LINK_OPEN_RE.search(content, cursor):
        start = cursor = opening.end()
        if content.startswith("<", start):
            wrapped = ANGLE_DESTINATION_RE.match(content, start)
            if not wrapped:
                continue
            cursor = wrapped.end()
        else:
            # A ')' closes the inline link only at depth zero. Keeping the
            # whole URL together also protects paths in an external query.
            depth = 0
            while cursor < len(content) and not content[cursor].isspace():
                char = content[cursor]
                if char == "\\" and content[cursor + 1:cursor + 2] in ("(", ")", "\\"):
                    cursor += 2
                    continue
                if opening["inline"]:
                    if char == "(":
                        depth += 1
                    elif char == ")":
                        if not depth:
                            break
                        depth -= 1
                cursor += 1
        if cursor > start:
            yield start, cursor


def _relative_link_replacements(
    project_root: Path, memory_root: Path, file: Path, moves: Sequence[Move], content: str
) -> tuple[list[tuple[str, str]], list[SkippedReference]]:
    """Resolve both endpoints from the original tree into the same final tree."""
    if not moves:
        return [], []
    relative = file.relative_to(project_root).as_posix()
    target_file = project_root / PurePosixPath(_mapped_after_moves(relative, moves))
    replacements: list[tuple[str, str]] = []
    skipped: list[SkippedReference] = []
    for start, end in _markdown_targets(content):
        raw = content[start:end]
        wrapped = raw.startswith("<") and raw.endswith(">")
        target = raw[1:-1] if wrapped else raw
        try:
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path or parsed.path.startswith("/"):
                continue
            decoded = unquote(re.sub(r"\\([()])", r"\1", parsed.path))
            if "\x00" in decoded:
                raise ValueError("invalid path")
            original = Path(os.path.normpath(file.parent / decoded))
            path = original.relative_to(project_root)
        except (OSError, ValueError):
            skipped.append(SkippedReference(
                relative, "unsupported", target, "invalid relative Markdown link or path escapes project root"
            ))
            continue
        final = project_root / PurePosixPath(_mapped_after_moves(path.as_posix(), moves))
        if target_file == file and final == original:
            continue
        # The verified memory root can be an internal alias. Keep that logical path.
        parents = (project_root.joinpath(*path.parts[:i]) for i in range(1, len(path.parts) + 1))
        if any(p != memory_root and p.is_symlink() for p in parents):
            skipped.append(SkippedReference(
                relative, "unsupported", target, "relative Markdown link crosses a symlink"
            ))
            continue
        if not original.exists():
            skipped.append(SkippedReference(
                relative, "unsupported", target, "broken cross-boundary Markdown link target does not exist"
            ))
            continue
        new_path = os.path.relpath(final, target_file.parent).replace(os.sep, "/")
        if new_path == os.path.normpath(decoded).replace(os.sep, "/"):
            continue
        if decoded.endswith("/") and not new_path.endswith("/"):
            new_path += "/"
        # Keep encoded filename delimiters out of the query and fragment.
        new_path = quote(new_path, safe="/:@!$&'*+,-.;=~" + (" ()" if wrapped else ""))
        rebuilt = urlunsplit(("", "", new_path, parsed.query, parsed.fragment))
        if wrapped:
            rebuilt = f"<{rebuilt}>"
        if rebuilt != raw:
            replacements.append((raw, rebuilt))
    return replacements, skipped


AUTHORITY_VALUES_RE = re.compile(
    r"^[ \t]*(?:-[ \t]*)?(?P<name>Primary Authority Reference|Supporting Authority References)"
    r"[ \t]*:(?P<values>[^\r\n]*)", re.IGNORECASE | re.MULTILINE,
)


def _local_path_update(text: str, old: str, new: str) -> tuple[str, int]:
    """Match a standalone project path, never a substring of another locator."""
    if old not in text.replace("\\", "/"):
        return text, 0
    # Consume complete external locators first, including a local-looking
    # path inside their query or fragment. Allow an explicit ./ at the root.
    prefix = r"[/\\]".join(re.escape(part) for part in old.split("/"))
    tokens = re.compile(
        r"""(?<![A-Za-z0-9+.-])(?:[A-Za-z][A-Za-z0-9+.-]*:|//)[^\s`"<>|]+|"""
        r"""(?<![^\s`'"|<\[({“‘（【：、，])(?P<root>(?:\.[/\\])*)(?P<path>""" + prefix + ")"
    )
    count = 0

    def replace_local(match: re.Match[str]) -> str:
        nonlocal count
        if match["root"] is None:
            return match[0]
        count += 1
        updated = new.replace("/", "\\") if "/" not in match["path"] else new
        return match["root"] + updated

    # Apply the same field boundaries as feature_authority_support. Only
    # Supporting Authority References treats semicolons as separators.
    chunks = []
    offset = 0
    for field in AUTHORITY_VALUES_RE.finditer(text):
        chunks.append(tokens.sub(replace_local, text[offset:field.start("values")]))
        values = field["values"]
        items = values.split(";") if field["name"].casefold().startswith("supporting") else [values]
        chunks.append(";".join(tokens.sub(replace_local, item) for item in items))
        offset = field.end()
    chunks.append(tokens.sub(replace_local, text[offset:]))
    return "".join(chunks), count


def _reference_update(
    original: str, current: str, kind: str, old: str, new: str
) -> tuple[str, int]:
    """Never replace a URL substring or retarget an already rewritten link."""
    count = 0
    chunks = []
    offset = 0
    initial = _markdown_targets(original)
    for (left, right), (start, end) in zip(initial, _markdown_targets(current), strict=True):
        text = current[offset:start]
        link = current[start:end]
        if kind == "literal-path":
            text, changed = _local_path_update(text, old, new)
            count += changed
        elif original[left:right] == old and link == old:
            count += 1
            link = new
        chunks.extend((text, link))
        offset = end
    text = current[offset:]
    if kind == "literal-path":
        text, changed = _local_path_update(text, old, new)
        count += changed
    chunks.append(text)
    return "".join(chunks), count


def _discover_reference_impact(
    project_root: Path, moves: Sequence[Move], memory_root: Path
) -> tuple[Sequence[ReferenceEdit], Sequence[SkippedReference], dict[str, tuple[str, str]]]:
    planned: dict[str, list[tuple[str, str, str]]] = {}
    markdown_files, symlink_findings = _markdown_files(project_root, memory_root)
    skipped: list[SkippedReference] = list(symlink_findings)
    for path in markdown_files:
        relative = path.relative_to(project_root).as_posix()
        if relative in {
            ".agent-loop/features/archive.md",
            "agent-loop/features/archive.md",
        }:
            continue
        if path.stat().st_size > MAX_MARKDOWN_BYTES:
            skipped.append(
                SkippedReference(
                    relative,
                    "unsupported",
                    "file-size",
                    "Markdown file exceeds 2 MiB reference-scan limit",
                )
            )
            continue
        try:
            content, _ = _read_utf8_preserving(path)
        except UnicodeDecodeError:
            skipped.append(
                SkippedReference(
                    relative,
                    "unsupported",
                    "utf-8",
                    "Markdown file is not valid UTF-8",
                )
            )
            continue
        preserved = _preserved_reference_class(relative)
        links, findings = _relative_link_replacements(project_root, memory_root, path, moves, content)
        skipped.extend(findings)
        if preserved:
            references = [move.source for move in moves if move.source in content]
            references.extend(old for old, _ in links)
            for value in references:
                skipped.append(SkippedReference(
                    relative, preserved, value, "preserved source or historical evidence retains the original path"
                ))
            continue
        for old, new in links:
            planned.setdefault(relative, []).append(("relative-link", old, new))
        normalized = content.replace("\\", "/")
        for move in moves:
            if move.source not in normalized:
                continue
            old_prefix = move.source.rstrip("/") + "/"
            new_prefix = move.target.rstrip("/") + "/"
            if old_prefix in normalized:
                planned.setdefault(relative, []).append(("literal-path", old_prefix, new_prefix))
            if move.source in normalized.replace(old_prefix, ""):
                skipped.append(SkippedReference(
                    relative, "unsupported", move.source,
                    "old feature path appears in an unsupported or ambiguous form",
                ))

    edits: list[ReferenceEdit] = []
    locators = {}
    for relative, replacements in sorted(planned.items()):
        path = project_root / PurePosixPath(relative)
        current, has_bom = _read_utf8_preserving(path)
        original = current
        for kind, old, new in sorted(set(replacements)):
            updated, occurrences = _reference_update(original, current, kind, old, new)
            if not occurrences:
                continue
            before = _encode_utf8_preserving(current, has_bom)
            current = updated
            after = _encode_utf8_preserving(current, has_bom)
            edits.append(
                ReferenceEdit(
                    path=relative,
                    kind=kind,
                    old=old,
                    new=new,
                    occurrences=occurrences,
                    before_sha256=sha256_bytes(before),
                    after_sha256=sha256_bytes(after),
                )
            )
        if path.name == "spec.md" and current != original:
            # Project the exact planned text without writing the source.
            final = _mapped_after_moves(relative, moves)
            locators[final] = _archive_locators(current.replace("\r\n", "\n").replace("\r", "\n"))
    unique_skipped = {
        (item.path, item.classification, item.matched_value, item.reason): item
        for item in skipped
    }
    return (
        tuple(sorted(edits, key=lambda item: (item.path, item.kind, item.old, item.new))),
        tuple(unique_skipped[key] for key in sorted(unique_skipped)),
        locators,
    )


def discover_reference_impacts(
    project_root: Path, moves: Sequence[Move]
) -> Sequence[ReferenceEdit]:
    edits, _, _ = _discover_reference_impact(
        project_root, moves, discover_memory_root(project_root)
    )
    return edits


def _project_relative_prefix(project_root: Path, memory_root: Path) -> str:
    try:
        return memory_root.relative_to(project_root.resolve()).as_posix()
    except ValueError as error:
        raise ArchiveContractError(
            "path-escape", "memory root is outside project root"
        ) from error


def _candidate_closed_at(memory_root: Path, candidate: ArchiveCandidate) -> str:
    notes = _read_optional(
        memory_root / PurePosixPath(candidate.current_path) / "notes.md"
    )
    return _readiness_values(_current_close_notes(notes)).get("Closed At", "")


def _snapshot_plan_inputs(
    project_root: Path,
    memory_root: Path,
    candidates: Sequence[ArchiveCandidate],
    reference_edits: Sequence[ReferenceEdit],
    skipped_references: Sequence[SkippedReference],
) -> Mapping[str, str]:
    paths: set[Path] = set()
    for candidate in candidates:
        root = memory_root / PurePosixPath(candidate.current_path)
        if root.is_symlink():
            continue
        if root.is_dir():
            for path in root.rglob("*"):
                if path.is_symlink():
                    raise ArchiveContractError(
                        "path-escape",
                        path.relative_to(project_root).as_posix(),
                    )
                if path.is_file():
                    paths.add(path)
    for relative in ("project.md", "features/archive.md"):
        path = memory_root / PurePosixPath(relative)
        if path.is_file():
            paths.add(path)
    for item in reference_edits:
        paths.add(project_root / PurePosixPath(item.path))
    for item in skipped_references:
        path = project_root / PurePosixPath(item.path)
        if (
            not path.is_symlink()
            and path.is_file()
            and path.stat().st_size <= MAX_MARKDOWN_BYTES
        ):
            paths.add(path)
    return MappingProxyType(
        {
            path.relative_to(project_root).as_posix(): sha256_bytes(path.read_bytes())
            for path in sorted(paths)
        }
    )


def build_archive_plan(
    project_root: Path,
    *,
    operation: Literal["archive", "rehydrate"],
    selected_months: Sequence[str],
    selected_feature_ids: Sequence[str],
    as_of: date,
) -> ArchivePlan:
    project_root = project_root.resolve()
    memory_root = discover_memory_root(project_root)
    _assert_no_stranded_transactions(memory_root)
    months = tuple(sorted(set(selected_months)))
    feature_ids = tuple(sorted(set(selected_feature_ids)))
    if operation not in {"archive", "rehydrate"}:
        raise ArchiveContractError("usage", f"unsupported operation: {operation}", 2)
    if any(not MONTH_RE.fullmatch(month) for month in months):
        raise ArchiveContractError("usage", "month must be YYYY-MM", 2)
    if operation == "archive" and (not months or feature_ids):
        raise ArchiveContractError(
            "usage", "archive requires --month and forbids --feature-id", 2
        )
    if operation == "rehydrate" and (not feature_ids or months):
        raise ArchiveContractError(
            "usage", "rehydrate requires --feature-id and forbids --month", 2
        )

    existing_entries = tuple(parse_archive_index(memory_root))
    candidates: list[ArchiveCandidate] = []
    moves: list[Move] = []
    memory_prefix = _project_relative_prefix(project_root, memory_root)

    if operation == "archive":
        for location in discover_flat_features(memory_root):
            month = _feature_month(location.feature_id)
            if month not in months:
                continue
            resolve_feature_location(memory_root, location.feature_id)
            candidate = inspect_feature(memory_root, location.feature_id, as_of)
            candidates.append(candidate)
            if not candidate.blockers:
                moves.append(
                    Move(
                        candidate.feature_id,
                        candidate.month,
                        f"{memory_prefix}/features/{candidate.feature_id}",
                        f"{memory_prefix}/features/{candidate.month}/{candidate.feature_id}",
                    )
                )
        known = {candidate.feature_id for candidate in candidates}
        for entry in existing_entries:
            if (
                entry.month in months
                and entry.archive_state == "archived"
                and entry.feature_id not in known
            ):
                candidate = inspect_feature(memory_root, entry.feature_id, as_of)
                candidates.append(
                    replace(
                        candidate,
                        blockers=tuple(candidate.blockers) + ("already-archived",),
                    )
                )
    else:
        for feature_id in feature_ids:
            location = resolve_feature_location(memory_root, feature_id)
            candidate = inspect_feature(memory_root, feature_id, as_of)
            if location.layout != "archived":
                candidate = replace(
                    candidate,
                    blockers=tuple(candidate.blockers) + ("already-rehydrated",),
                )
            candidates.append(candidate)
            if not candidate.blockers and location.layout == "archived":
                moves.append(
                    Move(
                        feature_id,
                        _feature_month(feature_id),
                        f"{memory_prefix}/{location.relative_path}",
                        f"{memory_prefix}/features/{feature_id}",
                    )
                )

    entries_by_id = {entry.feature_id: entry for entry in existing_entries}
    candidates_by_id = {candidate.feature_id: candidate for candidate in candidates}
    for move in moves:
        candidate = candidates_by_id[move.feature_id]
        entries_by_id[move.feature_id] = ArchiveEntry(
            feature_id=move.feature_id,
            month=move.month,
            current_path=move.target.rstrip("/") + "/",
            archive_state="archived" if operation == "archive" else "rehydrated",
            closed_at=_candidate_closed_at(memory_root, candidate),
            delivered_summary=candidate.delivered_summary,
            source_requirements=candidate.source_requirements,
            applicable_decisions=candidate.applicable_decisions,
            last_moved_at=as_of.isoformat(),
        )

    reference_edits, skipped_references, locators = _discover_reference_impact(
        project_root, moves, memory_root
    )
    for key, entry in entries_by_id.items():
        spec = f"{memory_prefix}/{_memory_relative_from_current_path(entry.current_path)}/spec.md"
        if spec in locators:
            sources, decisions = locators[spec]
            entries_by_id[key] = replace(entry, source_requirements=sources, applicable_decisions=decisions)
    snapshots = _snapshot_plan_inputs(
        project_root,
        memory_root,
        candidates,
        reference_edits,
        skipped_references,
    )
    return ArchivePlan(
        schema_version=1,
        operation=operation,
        as_of=as_of.isoformat(),
        selected_months=months,
        selected_feature_ids=feature_ids,
        candidates=tuple(candidates),
        moves=tuple(moves),
        archive_entries=tuple(entries_by_id.values()),
        reference_edits=reference_edits,
        skipped_references=skipped_references,
        snapshots=snapshots,
    )


def archive_plan_from_payload(payload: Mapping[str, object]) -> ArchivePlan:
    expected_keys = {
        "schema_version",
        "operation",
        "as_of",
        "selected_months",
        "selected_feature_ids",
        "candidates",
        "moves",
        "archive_entries",
        "reference_edits",
        "skipped_references",
        "snapshots",
        "plan_sha256",
    }
    if set(payload) != expected_keys:
        raise ArchiveContractError("usage", "archive plan fields do not match schema", 2)
    try:
        plan = ArchivePlan(
            schema_version=int(payload["schema_version"]),
            operation=str(payload["operation"]),
            as_of=str(payload["as_of"]),
            selected_months=tuple(payload["selected_months"]),
            selected_feature_ids=tuple(payload["selected_feature_ids"]),
            candidates=tuple(
                ArchiveCandidate(**item) for item in payload["candidates"]
            ),
            moves=tuple(Move(**item) for item in payload["moves"]),
            archive_entries=tuple(
                ArchiveEntry(**item) for item in payload["archive_entries"]
            ),
            reference_edits=tuple(
                ReferenceEdit(**item) for item in payload["reference_edits"]
            ),
            skipped_references=tuple(
                SkippedReference(**item) for item in payload["skipped_references"]
            ),
            snapshots=dict(payload["snapshots"]),
        )
    except (KeyError, TypeError, ValueError) as error:
        raise ArchiveContractError("usage", f"invalid archive plan: {error}", 2) from error
    if plan.schema_version != 1:
        raise ArchiveContractError("usage", "unsupported archive plan schema", 2)
    plan.assert_hash(str(payload["plan_sha256"]))
    return plan


def _hash_at(path: Path) -> str:
    if not path.is_file():
        raise ArchiveContractError("post-check", f"missing file: {path}")
    return sha256_bytes(path.read_bytes())


def _assert_pre_transaction_move_paths(
    project_root: Path, memory_root: Path, moves: Sequence[Move]
) -> None:
    memory_prefix = PurePosixPath(
        _project_relative_prefix(project_root, memory_root)
    ).parts
    required_prefix = memory_prefix + ("features",)
    for move in moves:
        source_relative = PurePosixPath(move.source)
        target_relative = PurePosixPath(move.target)
        for label, relative in (("source", source_relative), ("target", target_relative)):
            if relative.parts[: len(required_prefix)] != required_prefix:
                raise ArchiveContractError(
                    "stale-plan",
                    f"move {label} is outside logical Feature storage: {relative.as_posix()}",
                )
            cursor = memory_root / "features"
            if cursor.is_symlink():
                raise ArchiveContractError(
                    "stale-plan", "features container became a symlink"
                )
            for part in relative.parts[len(required_prefix) :]:
                cursor = cursor / part
                if cursor.is_symlink():
                    raise ArchiveContractError(
                        "stale-plan",
                        f"move {label} became a symlink: {relative.as_posix()}",
                    )
                if not cursor.exists():
                    break

        source = _confined_path(project_root, move.source)
        target = _confined_path(project_root, move.target)
        if source.is_symlink() or not source.is_dir():
            raise ArchiveContractError(
                "stale-plan", f"move source is not a real directory: {move.source}"
            )
        if target.exists() or target.is_symlink():
            raise ArchiveContractError(
                "stale-plan", f"move target is no longer absent: {move.target}"
            )


def validate_archive_plan_state(
    project_root: Path, plan: ArchivePlan, operation: str
) -> str:
    project_root = project_root.resolve()
    if operation not in {plan.operation, "restore"}:
        raise ArchiveContractError(
            "usage", f"plan operation is {plan.operation}, requested {operation}", 2
        )
    sources = [_confined_path(project_root, move.source) for move in plan.moves]
    targets = [_confined_path(project_root, move.target) for move in plan.moves]
    pre = not plan.moves or (
        all(path.is_dir() for path in sources)
        and all(not path.exists() for path in targets)
    )
    post = bool(plan.moves) and all(not path.exists() for path in sources) and all(
        path.is_dir() for path in targets
    )
    if not pre and not post:
        raise ArchiveContractError(
            "post-check", "source/target paths are in a mixed or unexpected state"
        )

    if pre:
        memory_root = discover_memory_root(project_root)
        _assert_pre_transaction_move_paths(project_root, memory_root, plan.moves)
        try:
            rebuilt = build_archive_plan(
                project_root,
                operation=plan.operation,
                selected_months=plan.selected_months,
                selected_feature_ids=plan.selected_feature_ids,
                as_of=date.fromisoformat(plan.as_of),
            )
        except ValueError as error:
            raise ArchiveContractError("usage", "plan as_of must be YYYY-MM-DD", 2) from error
        if rebuilt.computed_sha256() != plan.computed_sha256():
            raise ArchiveContractError(
                "stale-plan",
                f"stored {plan.computed_sha256()}, rebuilt {rebuilt.computed_sha256()}",
            )
        return "restore-check" if operation == "restore" else "pre-check"

    if operation == "restore":
        raise ArchiveContractError(
            "restore", "project does not match the plan's pre-transaction state"
        )

    final_hashes = {
        item.path: item.after_sha256 for item in plan.reference_edits
    }
    memory_root = discover_memory_root(project_root)
    memory_prefix = _project_relative_prefix(project_root, memory_root)
    index_relative = f"{memory_prefix}/features/archive.md"
    rendered_index_hash = sha256_bytes(
        render_archive_index(plan.archive_entries).encode("utf-8")
    )
    for relative, expected in plan.snapshots.items():
        mapped = relative
        for move in plan.moves:
            source = move.source.rstrip("/")
            if relative == source or relative.startswith(source + "/"):
                mapped = move.target.rstrip("/") + relative[len(source) :]
                break
        actual_path = _confined_path(project_root, mapped)
        actual = _hash_at(actual_path)
        required = (
            rendered_index_hash
            if mapped == index_relative
            else final_hashes.get(relative, final_hashes.get(mapped, expected))
        )
        if actual != required:
            raise ArchiveContractError(
                "post-check", f"content hash mismatch: {mapped}"
            )
    actual_entries = tuple(parse_archive_index(memory_root))
    if actual_entries != tuple(
        sorted(plan.archive_entries, key=lambda item: (item.month, item.feature_id))
    ):
        raise ArchiveContractError("post-check", "archive index does not match plan")
    return "post-check"


def _transaction_root(project_root: Path, transaction_id: str) -> Path:
    if not TRANSACTION_ID_RE.fullmatch(transaction_id):
        raise ArchiveContractError(
            "usage", "transaction ID must match YYYYMMDDTHHMMSSZ-12hex", 2
        )
    memory_root = discover_memory_root(project_root.resolve())
    root = memory_root / "features" / ".archive-txn" / transaction_id
    boundary = (memory_root / "features" / ".archive-txn").resolve()
    try:
        root.resolve().relative_to(boundary)
    except ValueError as error:
        raise ArchiveContractError("path-escape", transaction_id) from error
    return root


def _assert_no_stranded_transactions(memory_root: Path) -> None:
    transaction_root = memory_root / "features" / ".archive-txn"
    if not transaction_root.exists():
        return
    if transaction_root.is_symlink() or not transaction_root.is_dir():
        raise ArchiveContractError(
            "transaction", "stranded-transaction: unsafe .archive-txn path"
        )
    stranded = sorted(path.name for path in transaction_root.iterdir())
    if stranded:
        raise ArchiveContractError(
            "transaction",
            "stranded-transaction: restore required for " + ", ".join(stranded),
        )


def _write_journal(transaction_root: Path, journal: Mapping[str, object]) -> None:
    atomic_write_bytes(
        transaction_root / "journal.json",
        json.dumps(
            journal, ensure_ascii=False, sort_keys=True, indent=2
        ).encode("utf-8")
        + b"\n",
    )


def _load_journal(transaction_root: Path) -> dict[str, object]:
    path = transaction_root / "journal.json"
    if not path.is_file():
        raise ArchiveContractError("restore", f"missing journal: {path}")
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ArchiveContractError("restore", f"invalid journal: {error}") from error
    if not isinstance(value, dict) or value.get("schema_version") != 1:
        raise ArchiveContractError("restore", "unsupported journal schema")
    if value.get("state") not in JOURNAL_STATES:
        raise ArchiveContractError("restore", "invalid journal state")
    return value


def _journal_index_relative(project_root: Path) -> str:
    memory_root = discover_memory_root(project_root)
    return f"{_project_relative_prefix(project_root, memory_root)}/features/archive.md"


def _validate_journal_scope(
    project_root: Path, journal: Mapping[str, object]
) -> tuple[ArchivePlan, tuple[Move, ...], tuple[Mapping[str, object], ...]]:
    expected_keys = {
        "schema_version",
        "transaction_id",
        "operation",
        "plan_sha256",
        "plan",
        "state",
        "moves",
        "backups",
        "completed_operations",
        "snapshots",
        "created_directories",
    }
    if set(journal) != expected_keys:
        raise ArchiveContractError("restore", "journal fields do not match schema")
    plan_payload = journal.get("plan")
    if not isinstance(plan_payload, dict):
        raise ArchiveContractError("restore", "journal plan is missing or invalid")
    try:
        plan = archive_plan_from_payload(plan_payload)
    except ArchiveContractError as error:
        raise ArchiveContractError(
            "restore", f"journal plan is invalid: {error}"
        ) from error
    if not plan.moves:
        raise ArchiveContractError("restore", "journal plan has no moves")
    if journal.get("plan_sha256") != plan.computed_sha256():
        raise ArchiveContractError("restore", "journal plan SHA-256 mismatch")
    if journal.get("operation") != plan.operation:
        raise ArchiveContractError("restore", "journal operation does not match plan")

    expected_moves = [asdict(move) for move in plan.moves]
    if journal.get("moves") != expected_moves:
        raise ArchiveContractError("restore", "journal move scope does not match plan")
    if journal.get("snapshots") != dict(plan.snapshots):
        raise ArchiveContractError("restore", "journal snapshots do not match plan")

    reference_hashes: dict[str, str] = {}
    for edit in sorted(
        plan.reference_edits,
        key=lambda item: (item.path, item.kind, item.old, item.new),
    ):
        expected_before = reference_hashes.get(
            edit.path, plan.snapshots.get(edit.path, "")
        )
        if (
            not expected_before
            or edit.before_sha256 != expected_before
            or not HASH_RE.fullmatch(edit.after_sha256)
            or edit.occurrences < 1
            or not edit.old
            or edit.old == edit.new
        ):
            raise ArchiveContractError(
                "restore",
                f"journal reference-edit chain does not match snapshots: {edit.path}",
            )
        reference_hashes[edit.path] = edit.after_sha256

    index_relative = _journal_index_relative(project_root)
    expected_backup_paths = {index_relative} | {
        edit.path for edit in plan.reference_edits
    }
    raw_backups = journal.get("backups")
    if not isinstance(raw_backups, list) or not all(
        isinstance(item, dict) for item in raw_backups
    ):
        raise ArchiveContractError("restore", "journal backups are invalid")
    backups = tuple(raw_backups)
    actual_paths = [str(item.get("path", "")) for item in backups]
    if (
        len(actual_paths) != len(set(actual_paths))
        or set(actual_paths) != expected_backup_paths
    ):
        raise ArchiveContractError("restore", "journal backup scope does not match plan")
    for item in backups:
        relative = str(item.get("path", ""))
        expected_state = "existing" if relative in plan.snapshots else "missing-before"
        if item.get("state") != expected_state:
            raise ArchiveContractError(
                "restore", f"journal backup state does not match plan: {relative}"
            )
        if expected_state == "existing":
            expected_item_keys = {"path", "state", "backup", "sha256"}
            if set(item) != expected_item_keys:
                raise ArchiveContractError(
                    "restore", f"journal backup fields are invalid: {relative}"
                )
            if item.get("backup") != f"backups/{relative}":
                raise ArchiveContractError(
                    "restore", f"journal backup path does not match plan: {relative}"
                )
            if item.get("sha256") != plan.snapshots[relative]:
                raise ArchiveContractError(
                    "restore", f"journal backup hash does not match plan: {relative}"
                )
        elif set(item) != {"path", "state"}:
            raise ArchiveContractError(
                "restore", f"journal missing-before fields are invalid: {relative}"
            )

    allowed_operations: set[tuple[tuple[str, str], ...]] = set()
    for move in plan.moves:
        allowed_operations.add(
            tuple(
                sorted(
                    {
                        "kind": "move",
                        "source": move.source,
                        "target": move.target,
                    }.items()
                )
            )
        )
    allowed_operations.add(
        tuple(sorted({"kind": "archive-index", "path": index_relative}.items()))
    )
    for edit in plan.reference_edits:
        allowed_operations.add(
            tuple(
                sorted(
                    {
                        "kind": "reference-edit",
                        "path": edit.path,
                        "mapped_path": _mapped_after_moves(edit.path, plan.moves),
                    }.items()
                )
            )
        )
    completed = journal.get("completed_operations")
    if not isinstance(completed, list) or not all(
        isinstance(item, dict) for item in completed
    ):
        raise ArchiveContractError("restore", "journal completed operations are invalid")
    if any(tuple(sorted(item.items())) not in allowed_operations for item in completed):
        raise ArchiveContractError(
            "restore", "journal completed operation exceeds plan scope"
        )

    allowed_directories = {
        PurePosixPath(move.target).parent.as_posix() for move in plan.moves
    }
    created = journal.get("created_directories")
    if not isinstance(created, list) or len(created) != len(set(created)) or any(
        not isinstance(item, str) or item not in allowed_directories for item in created
    ):
        raise ArchiveContractError(
            "restore", "journal created-directory scope does not match plan"
        )
    return plan, tuple(plan.moves), backups


def _restore_allowed_hashes(
    project_root: Path, plan: ArchivePlan, relative: str
) -> frozenset[str]:
    hashes = {plan.snapshots[relative]} if relative in plan.snapshots else set()
    for edit in plan.reference_edits:
        if edit.path == relative:
            hashes.add(edit.before_sha256)
            hashes.add(edit.after_sha256)
    if relative == _journal_index_relative(project_root):
        hashes.add(
            sha256_bytes(render_archive_index(plan.archive_entries).encode("utf-8"))
        )
    return frozenset(hashes)


def _restore_move_states(
    project_root: Path, moves: Sequence[Move]
) -> Mapping[str, str]:
    states: dict[str, str] = {}
    for move in moves:
        source = _confined_path(project_root, move.source)
        target = _confined_path(project_root, move.target)
        source_ready = source.is_dir() and not target.exists()
        target_ready = target.is_dir() and not source.exists()
        if source_ready:
            states[move.source] = "source"
        elif target_ready:
            states[move.source] = "target"
        else:
            raise ArchiveContractError(
                "restore",
                f"source/target drift blocks restore: {move.source} -> {move.target}",
            )
    return MappingProxyType(states)


def _restore_current_relative(
    relative: str, moves: Sequence[Move], states: Mapping[str, str]
) -> str:
    for move in moves:
        source = move.source.rstrip("/")
        if relative == source or relative.startswith(source + "/"):
            if states[move.source] == "target":
                return move.target.rstrip("/") + relative[len(source) :]
            return relative
    return relative


def _validate_restore_current_state(
    project_root: Path,
    transaction_root: Path,
    plan: ArchivePlan,
    moves: Sequence[Move],
    backups: Sequence[Mapping[str, object]],
    states: Mapping[str, str],
) -> None:
    for item in backups:
        if item.get("state") != "existing":
            continue
        relative = str(item["path"])
        backup = _confined_path(transaction_root, str(item["backup"]))
        if (
            not backup.is_file()
            or sha256_bytes(backup.read_bytes()) != item.get("sha256")
        ):
            raise ArchiveContractError(
                "restore", f"backup preflight failed for {relative}"
            )
    for relative in plan.snapshots:
        current_relative = _restore_current_relative(relative, moves, states)
        path = _confined_path(project_root, current_relative)
        if not path.is_file():
            raise ArchiveContractError(
                "restore", f"drift: missing transaction file {current_relative}"
            )
        if sha256_bytes(path.read_bytes()) not in _restore_allowed_hashes(
            project_root, plan, relative
        ):
            raise ArchiveContractError(
                "restore", f"drift: unexpected transaction bytes at {current_relative}"
            )
    for item in backups:
        if item.get("state") != "missing-before":
            continue
        relative = str(item["path"])
        path = _confined_path(project_root, relative)
        if not path.exists():
            continue
        if (
            not path.is_file()
            or sha256_bytes(path.read_bytes())
            not in _restore_allowed_hashes(project_root, plan, relative)
        ):
            raise ArchiveContractError(
                "restore", f"drift: unexpected file at {relative}"
            )


def _mapped_after_moves(relative: str, moves: Sequence[Move]) -> str:
    for move in moves:
        source = move.source.rstrip("/")
        if relative == source or relative.startswith(source + "/"):
            return move.target.rstrip("/") + relative[len(source) :]
    return relative


def _remove_transaction_tree(transaction_root: Path) -> None:
    parent = transaction_root.parent
    shutil.rmtree(transaction_root)
    try:
        parent.rmdir()
    except OSError:
        pass


def _failure_limit() -> int | None:
    raw = os.environ.get("AGENT_LOOP_ARCHIVE_FAIL_AFTER")
    if raw is None:
        return None
    if os.environ.get("AGENT_LOOP_ARCHIVE_TEST_MODE") != "1":
        raise ArchiveContractError(
            "transaction",
            "AGENT_LOOP_ARCHIVE_FAIL_AFTER is test-only and requires AGENT_LOOP_ARCHIVE_TEST_MODE=1",
        )
    try:
        value = int(raw)
    except ValueError as error:
        raise ArchiveContractError(
            "transaction", "AGENT_LOOP_ARCHIVE_FAIL_AFTER must be a positive integer"
        ) from error
    if value < 1:
        raise ArchiveContractError(
            "transaction", "AGENT_LOOP_ARCHIVE_FAIL_AFTER must be a positive integer"
        )
    return value


def _new_transaction_id(features_root: Path) -> str:
    for _ in range(100):
        value = (
            datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-")
            + secrets.token_hex(6)
        )
        if not (features_root / ".archive-txn" / value).exists():
            return value
    raise ArchiveContractError("transaction", "could not allocate transaction ID")


def apply_archive_plan(
    project_root: Path,
    plan: ArchivePlan,
    *,
    expected_plan_sha256: str,
) -> str:
    project_root = project_root.resolve()
    plan.assert_hash(expected_plan_sha256)
    memory_root = discover_memory_root(project_root)
    _assert_no_stranded_transactions(memory_root)
    validate_archive_plan_state(project_root, plan, plan.operation)
    failure_limit = _failure_limit()
    if not plan.moves:
        return "no-op"

    _assert_pre_transaction_move_paths(project_root, memory_root, plan.moves)

    features_root = memory_root / "features"
    transaction_id = _new_transaction_id(features_root)
    transaction_root = _transaction_root(project_root, transaction_id)
    transaction_root.mkdir(parents=True)
    memory_prefix = _project_relative_prefix(project_root, memory_root)
    index_relative = f"{memory_prefix}/features/archive.md"
    backup_paths = sorted(
        {item.path for item in plan.reference_edits} | {index_relative}
    )
    journal: dict[str, object] = {
        "schema_version": 1,
        "transaction_id": transaction_id,
        "operation": plan.operation,
        "plan_sha256": plan.computed_sha256(),
        "plan": plan.to_payload(),
        "state": "prepared",
        "moves": [asdict(move) for move in plan.moves],
        "backups": [],
        "completed_operations": [],
        "snapshots": dict(plan.snapshots),
        "created_directories": [],
    }
    _write_journal(transaction_root, journal)
    try:
        backups: list[dict[str, str]] = []
        for relative in backup_paths:
            source = _confined_path(project_root, relative)
            if source.is_file():
                backup_relative = f"backups/{relative}"
                atomic_write_bytes(
                    transaction_root / PurePosixPath(backup_relative), source.read_bytes()
                )
                backups.append(
                    {
                        "path": relative,
                        "state": "existing",
                        "backup": backup_relative,
                        "sha256": sha256_bytes(source.read_bytes()),
                    }
                )
            elif source.exists():
                raise ArchiveContractError(
                    "transaction", f"backup target is not a file: {relative}"
                )
            else:
                backups.append({"path": relative, "state": "missing-before"})
        journal["backups"] = backups
        _write_journal(transaction_root, journal)

        completed: list[dict[str, str]] = []
        created_directories: list[str] = []
        operation_count = 0

        def record_mutation(kind: str, **details: str) -> None:
            nonlocal operation_count
            operation_count += 1
            completed.append({"kind": kind, **details})
            journal["completed_operations"] = completed
            journal["created_directories"] = created_directories
            _write_journal(transaction_root, journal)
            if failure_limit is not None and operation_count >= failure_limit:
                raise RuntimeError(
                    f"injected archive failure after operation {operation_count}"
                )

        journal["state"] = "moving"
        _write_journal(transaction_root, journal)
        for move in plan.moves:
            source = _confined_path(project_root, move.source)
            target = _confined_path(project_root, move.target)
            if not source.is_dir() or target.exists():
                raise ArchiveContractError(
                    "transaction", f"move precondition failed: {move.source} -> {move.target}"
                )
            if not target.parent.exists():
                target.parent.mkdir(parents=True)
                created_directories.append(
                    target.parent.relative_to(project_root).as_posix()
                )
                journal["created_directories"] = created_directories
                _write_journal(transaction_root, journal)
            source.rename(target)
            record_mutation("move", source=move.source, target=move.target)

        index = memory_root / "features" / "archive.md"
        atomic_write_bytes(
            index, render_archive_index(plan.archive_entries).encode("utf-8")
        )
        record_mutation("archive-index", path=index_relative)

        original_path = None
        for edit in plan.reference_edits:
            mapped = _mapped_after_moves(edit.path, plan.moves)
            target = _confined_path(project_root, mapped)
            current, has_bom = _read_utf8_preserving(target)
            if edit.path != original_path:
                original_path, original = edit.path, current
            current_bytes = _encode_utf8_preserving(current, has_bom)
            if sha256_bytes(current_bytes) != edit.before_sha256:
                raise ArchiveContractError(
                    "stale-plan", f"reference changed before apply: {edit.path}"
                )
            updated, occurrences = _reference_update(original, current, edit.kind, edit.old, edit.new)
            if occurrences != edit.occurrences:
                raise ArchiveContractError(
                    "stale-plan", f"reference occurrence drift: {edit.path}"
                )
            updated_bytes = _encode_utf8_preserving(updated, has_bom)
            if sha256_bytes(updated_bytes) != edit.after_sha256:
                raise ArchiveContractError(
                    "transaction", f"reference edit hash mismatch: {edit.path}"
                )
            atomic_write_bytes(target, updated_bytes)
            record_mutation("reference-edit", path=edit.path, mapped_path=mapped)

        journal["state"] = "references-updated"
        _write_journal(transaction_root, journal)
        journal["state"] = "checking"
        _write_journal(transaction_root, journal)
        validate_archive_plan_state(project_root, plan, plan.operation)
        journal["state"] = "verified"
        _write_journal(transaction_root, journal)
        _remove_transaction_tree(transaction_root)
        return transaction_id
    except Exception as error:
        try:
            restore_transaction(project_root, transaction_id)
        except ArchiveContractError as restore_error:
            raise ArchiveContractError(
                "transaction",
                f"{error}; restore=failed: {restore_error.detail}",
            ) from error
        raise ArchiveContractError(
            "transaction", f"{error}; restore=complete"
        ) from error


def restore_transaction(project_root: Path, transaction_id: str) -> None:
    project_root = project_root.resolve()
    transaction_root = _transaction_root(project_root, transaction_id)
    journal = _load_journal(transaction_root)
    if journal.get("transaction_id") != transaction_id:
        raise ArchiveContractError("restore", "journal transaction ID mismatch")
    plan, moves, backups = _validate_journal_scope(project_root, journal)
    journal["state"] = "restoring"
    _write_journal(transaction_root, journal)
    states = _restore_move_states(project_root, moves)
    _validate_restore_current_state(
        project_root, transaction_root, plan, moves, backups, states
    )
    try:
        for move in reversed(moves):
            source = _confined_path(project_root, move.source)
            target = _confined_path(project_root, move.target)
            if source.exists() and target.exists():
                raise ArchiveContractError(
                    "restore", f"source collision blocks restore: {move.source}"
                )
            if source.is_dir() and not target.exists():
                continue
            if source.exists():
                raise ArchiveContractError(
                    "restore", f"restored source is not a directory: {move.source}"
                )
            if not target.is_dir():
                raise ArchiveContractError(
                    "restore", f"moved target is missing: {move.target}"
                )
            source.parent.mkdir(parents=True, exist_ok=True)
            target.rename(source)

        for item in backups:
            relative = str(item.get("path", ""))
            target = _confined_path(project_root, relative)
            state = item.get("state")
            if state == "existing":
                backup = _confined_path(
                    transaction_root, str(item.get("backup", ""))
                )
                if not backup.is_file():
                    raise ArchiveContractError(
                        "restore", f"missing backup for {relative}"
                    )
                content = backup.read_bytes()
                if sha256_bytes(content) != item.get("sha256"):
                    raise ArchiveContractError(
                        "restore", f"backup hash mismatch for {relative}"
                    )
                atomic_write_bytes(target, content)
            elif state == "missing-before":
                if target.is_dir():
                    raise ArchiveContractError(
                        "restore", f"cannot remove directory backup target: {relative}"
                    )
                target.unlink(missing_ok=True)
            else:
                raise ArchiveContractError(
                    "restore", f"invalid backup state for {relative}"
                )

        for relative, expected in dict(journal.get("snapshots", {})).items():
            actual = _hash_at(_confined_path(project_root, str(relative)))
            if actual != expected:
                raise ArchiveContractError(
                    "restore", f"restored content hash mismatch: {relative}"
                )
        for relative in reversed(list(journal.get("created_directories", []))):
            directory = _confined_path(project_root, str(relative))
            try:
                directory.rmdir()
            except OSError:
                pass
        journal["state"] = "restored"
        _write_journal(transaction_root, journal)
        _remove_transaction_tree(transaction_root)
    except ArchiveContractError:
        journal["state"] = "restoring"
        _write_journal(transaction_root, journal)
        raise
    except Exception as error:
        journal["state"] = "restoring"
        _write_journal(transaction_root, journal)
        raise ArchiveContractError("restore", str(error)) from error
