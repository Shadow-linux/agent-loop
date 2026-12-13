#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import stat
import sys
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from checker_support import (
    CheckFailure,
    optional_section,
    read_text,
    require_supported_python,
    table,
)
from visual_artifact_support import VisualArtifactError, normalized, validate_durable_visual


FLOW_ID = re.compile(r"(?<![A-Za-z0-9_-])CF-[A-Z0-9-]+(?![A-Za-z0-9_-])")
SLICE_ID = re.compile(r"(?<![A-Za-z0-9_-])CF-[A-Z0-9-]+/S[0-9]{2,}(?![A-Za-z0-9_-])")
DIAGRAM_ID = re.compile(r"(?<![A-Za-z0-9_-])D-[A-Z0-9-]+(?![A-Za-z0-9_-])")
FLOW_FIELD = re.compile(r"(?mi)^[ \t]*(?:[-*+] )?Flow ID[ \t]*[:：][ \t]*(.*)$")
FLOW_TITLE = re.compile(r"(?mi)^#[ \t]+(?:Flow[ \t]*[:：]?[ \t]+)?`?(CF-[A-Z0-9-]+)`?(?=[ \t]|$)")
DIAGRAM_FIELD = re.compile(r"(?i)^[ \t]*(?:[-*+] )?Diagram ID[ \t]*[:：]")
REPRESENTATION_FIELD = re.compile(r"(?i)^[ \t]*(?:[-*+] )?Representation[ \t]*[:：](.*)$")
ONBOARDING_VISUAL_COLUMNS = (
    "Diagram ID",
    "Evidence References",
    "Source Definition",
    "Render",
    "Type",
    "Source SHA-256",
    "Render SHA-256",
    "Generator",
    "Validation Evidence",
    "Status",
)
RECOGNIZABLE_PATHS = (
    "08-review/evidence-graph.md",
    "evidence-graph.md",
    "onboarding-spec.md",
    "onboarding-tasks.md",
    "coverage-matrix.md",
    "batch-review.md",
    "flow.md",
    "03-flows",
)


@dataclass(frozen=True, order=True)
class CoverageFinding:
    scope: str
    category: str
    detail: str

    def line(self) -> str:
        return f"FINDING: {self.scope} | {self.category} | {self.detail}"


@dataclass(frozen=True)
class CoverageReport:
    applicable: bool
    planned: int
    deferred: int
    findings: tuple[CoverageFinding, ...]


class CoverageBlocked(Exception):
    pass


def _cells(line: str) -> list[str]:
    # Retain the code spans used for evidence and empty cells at either end.
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line[1:-1])]


def _structure(text: str) -> str:
    """Keep source line numbers, without using sample Markdown as declarations."""
    lines = text.splitlines()
    fence = ""
    for index, line in enumerate(lines):
        if fence:
            if line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = ""
        elif marker := re.match(r"^ {0,3}(`{3,}|~{3,})", line):
            fence = marker[1]
        else:
            continue
        lines[index] = ""
    return "\n".join(lines) + "\n"


def _planned_diagrams(text: str, flow_id: str, *, single_flow: bool) -> set[str]:
    diagrams = set()
    owner_column = None
    for line in text.splitlines():
        owner = line
        if line.startswith("|"):
            cells = [normalized(cell) for cell in _cells(line.strip())]
            if owner_column is None:
                owner_column = next((i for i, cell in enumerate(cells)
                                     if cell in {"Flow ID", "Topic / Flow ID"}), None)
            if owner_column is not None and owner_column < len(cells):
                owner = cells[owner_column]
        else:
            owner_column = None
        owners = FLOW_ID.findall(owner)
        # A named module in the shared Diagram Plan owns its own diagrams.
        # Retain standalone declarations from older single-flow plans.
        if flow_id in owners or (single_flow and owner_column is None and not owners):
            diagrams.update(DIAGRAM_ID.findall(line))
    return diagrams


def _durable_diagrams(text: str) -> tuple[bool, set[str]]:
    """Bind per-diagram declarations, preserving the older page-level marker."""
    has_durable = "Representation: archify-source-render" in text
    required = set()
    current = []
    for line in text.splitlines():
        if line.startswith("#") or DIAGRAM_FIELD.match(line):
            current = DIAGRAM_ID.findall(line)
        elif match := REPRESENTATION_FIELD.match(line):
            if normalized(match[1]) == "archify-source-render":
                has_durable = True
                required.update(current)
            current = []
    return has_durable, required


class CoreFlowCoverage:
    def __init__(self, root: Path) -> None:
        self.requested_root = root
        self.root = root
        self.findings: set[CoverageFinding] = set()
        self.flow_docs: dict[Path, str] = {}
        self.owned_docs: dict[str, dict[Path, str]] = defaultdict(dict)
        self.placeholders: set[Path] = set()
        self.slices: dict[str, list[dict[str, str]]] = defaultdict(list)
        self.durable_diagram_ids: dict[str, Path] = {}

    def validate(self) -> CoverageReport:
        self._validate_root()
        if not self._is_applicable():
            return CoverageReport(False, 0, 0, ())

        evidence = self._read_required(
            "onboarding", "08-review/evidence-graph.md", "evidence-graph.md"
        )
        spec = self._read_required("onboarding", "onboarding-spec.md")
        tasks = self._read_required("onboarding", "onboarding-tasks.md")
        coverage = self._read_required("onboarding", "coverage-matrix.md")
        review = self._read_required("onboarding", "batch-review.md")
        core_flow_rows = []
        if evidence is not None:
            seen = set()
            for row in self._rows(evidence, "Criticality", "evidence-graph.md"):
                if normalized(row.get("Criticality")) not in {"critical", "important"}:
                    continue
                flow_id = normalized(row.get("Flow ID"))
                if not FLOW_ID.fullmatch(flow_id):
                    self._finding("onboarding", "flow-inventory", "invalid or missing inventory Flow ID")
                    continue
                if flow_id in seen:
                    self._finding(flow_id, "flow-inventory", "duplicate core flow inventory row")
                seen.add(flow_id)
                core_flow_rows.append((flow_id, normalized(row.get("Selection")), row))
            if not core_flow_rows:
                self._finding(
                    "onboarding", "flow-inventory", "no critical/important core flow rows found"
                )

        self._check_inventory_projections(
            {key: row for key, _, row in core_flow_rows}, spec, coverage, review
        )

        planned = {key for key, selection, _ in core_flow_rows if selection == "planned"}
        if planned:
            self._index_flow_docs()
            self._check_flow_locators(planned, spec, tasks, coverage)
            self.durable_diagram_ids = self._validate_visual_manifests()

        planned_count = 0
        deferred_count = 0
        for flow_id, selection, row in core_flow_rows:
            for content, artifact in (
                (spec, "onboarding-spec.md"),
                (tasks, "onboarding-tasks.md"),
                (coverage, "coverage-matrix.md"),
                (review, "batch-review.md"),
            ):
                if content is not None and flow_id not in FLOW_ID.findall(content):
                    self._finding(flow_id, "reference", f"missing {flow_id} in {artifact}")

            if selection == "deferred":
                self._validate_deferred(normalized(row.get("Selection Reason")), flow_id)
                deferred_count += 1
            elif selection == "planned":
                planned_count += 1
                self._validate_planned(
                    flow_id, spec, tasks, coverage, review, single_flow=len(core_flow_rows) == 1
                )
            else:
                self._finding(
                    flow_id,
                    "selection",
                    f"core flow selection must be planned or deferred: {flow_id}",
                )

        return CoverageReport(
            True,
            planned_count,
            deferred_count,
            tuple(sorted(self.findings)),
        )

    def _validate_root(self) -> None:
        if self.requested_root.is_symlink():
            raise CoverageBlocked("onboarding root must not be a symlink")
        if not self.requested_root.exists() or not self.requested_root.is_dir():
            raise CoverageBlocked(f"onboarding root not found: {self.requested_root}")
        try:
            tuple(self.requested_root.iterdir())
            self.root = self.requested_root.resolve(strict=True)
        except OSError as error:
            raise CoverageBlocked("onboarding root is unreadable") from error

    def _is_applicable(self) -> bool:
        return any(self._local_artifact(relative) for relative in RECOGNIZABLE_PATHS)

    def _local_artifact(self, relative: str) -> Path | None:
        # Inspect every component before probing children, even for a missing
        # canonical graph with a readable fallback. Windows junctions also redirect.
        current = self.root
        for part in Path(relative).parts:
            current /= part
            try:
                info = current.lstat()
            except FileNotFoundError:
                return None
            except OSError as error:
                raise CoverageBlocked(f"cannot inspect local path: {relative}") from error
            if stat.S_ISLNK(info.st_mode) or (
                getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            ):
                raise CoverageBlocked(f"unsafe local path is a symlink: {relative}")
        return current

    def _finding(self, scope: str, category: str, detail: str) -> None:
        self.findings.add(CoverageFinding(scope, category, detail))

    def _rows(self, text: str, column: str, label: str) -> Iterator[dict[str, str]]:
        """Read repeated Markdown tables by header, including compact forms without a heading."""
        headers = []
        in_table = False
        for number, line in enumerate(text.splitlines(), 1):
            line = line.strip()
            if not line.startswith("|"):
                headers = []
                in_table = False
                continue
            if not headers:
                candidate = [normalized(cell) for cell in _cells(line)]
                if column not in candidate:
                    continue
                if len(set(candidate)) != len(candidate):
                    self._finding(label, "table", f"duplicate column in {column} table at line {number}")
                    continue
                headers = candidate
                continue
            cells = _cells(line)
            if not line.endswith("|") or len(cells) != len(headers):
                self._finding(label, "table", f"invalid {column} row at line {number}")
                continue
            if not in_table:
                if not all(re.fullmatch(r":?-+:?", cell) for cell in cells):
                    self._finding(label, "table", f"missing {column} separator at line {number}")
                    headers = []
                    continue
                in_table = True
                continue
            yield dict(zip(headers, cells, strict=True))

    def _safe_read(self, path: Path, label: str) -> str:
        if path.is_symlink():
            raise CoverageBlocked(f"unsafe local path is a symlink: {label}")
        if not path.is_file():
            raise CoverageBlocked(f"declared local artifact is not a readable file: {label}")
        try:
            return read_text(path)
        except (OSError, UnicodeError) as error:
            raise CoverageBlocked(f"declared local artifact is unreadable: {label}") from error

    def _read_required(self, scope: str, *candidates: str) -> str | None:
        for candidate in candidates:
            path = self._local_artifact(candidate)
            if path is not None:
                return _structure(self._safe_read(path, candidate))
        self._finding(scope, "artifact", f"missing artifact: {candidates[0]}")
        return None

    def _flow_paths(self) -> list[Path]:
        flow_root = self._local_artifact("03-flows")
        paths: list[Path] = []
        pending = [flow_root] if flow_root is not None else []
        while pending:
            directory = pending.pop()
            try:
                for entry in sorted(directory.iterdir()):
                    relative = entry.relative_to(self.root).as_posix()
                    if self._local_artifact(relative) is None:
                        raise CoverageBlocked(f"flow path changed during inspection: {relative}")
                    if entry.is_dir():
                        pending.append(entry)
                    elif entry.suffix.lower() == ".md":
                        paths.append(entry)
            except OSError as error:
                raise CoverageBlocked(f"cannot enumerate {directory.relative_to(self.root)}") from error
        if not paths:
            fallback = self._local_artifact("flow.md")
            if fallback is not None:
                paths.append(fallback)
        if not paths:
            self._finding("onboarding", "artifact", "missing artifact: 03-flows/**/*.md")
        return sorted(paths)

    def _index_flow_docs(self) -> None:
        owners = {}
        directories = defaultdict(set)
        for path in self._flow_paths():
            label = path.relative_to(self.root).as_posix()
            raw = self._safe_read(path, label)
            if re.search(r"<\.\.\.|TBD|TODO|待补充|看代码|see code", raw, re.IGNORECASE):
                self.placeholders.add(path)
            text = _structure(raw)
            self.flow_docs[path] = text
            declared = {normalized(value) for value in FLOW_FIELD.findall(text)}
            rows = list(self._rows(text, "Slice ID", label))
            # Retain older title-only and compact tables. A neighbouring flow
            # mentioned in a subsection or narrative does not own this file.
            if not declared:
                declared = set(FLOW_TITLE.findall(text))
            if not declared:
                declared = {normalized(row["Slice ID"]).partition("/")[0] for row in rows}
            if not declared:
                continue
            owner = next(iter(declared))
            if len(declared) != 1 or not FLOW_ID.fullmatch(owner):
                self._finding(label, "flow-owner", "invalid or conflicting Flow ID")
                continue
            owners[path] = owner
            directories[path.parent].add(owner)
            for row in rows:
                key = normalized(row["Slice ID"])
                if (not SLICE_ID.fullmatch(key) or key.partition("/")[0] != owner
                        or normalized(row.get("Flow ID", owner)) != owner):
                    self._finding(owner, "slice", f"invalid slice or conflicting Flow ID in {label}: {key}")
                    continue
                if self.slices[key]:
                    self._finding(owner, "slice", f"duplicate coverage row: {key}")
                self.slices[key].append(row)

        # A split diagram or narrative can inherit its nearest unambiguous
        # directory owner. Flat documents never inherit from the shared root.
        for path, text in self.flow_docs.items():
            owner = owners.get(path)
            if owner is None:
                for parent in path.parents:
                    if parent in {self.root, self.root / "03-flows"}:
                        break
                    if parent in directories:
                        if len(directories[parent]) == 1:
                            owner = next(iter(directories[parent]))
                        break
            if owner is not None:
                self.owned_docs[owner][path] = text

    def _check_inventory_projections(
        self, inventory: dict[str, dict[str, str]], spec: str | None, coverage: str | None, review: str | None
    ) -> None:
        # Compact plans may only list slices. A declared selection table,
        # however, must cover the core inventory without changing its decisions.
        has_selection_table = any(
            {"Flow ID", "Selection"}.issubset(normalized(cell) for cell in _cells(line.strip()))
            for line in (spec or "").splitlines() if line.lstrip().startswith("|")
        )
        listed = set()
        for content, label, selector in (
            (spec, "onboarding-spec.md", "Selection"),
            (coverage, "coverage-matrix.md", "Criticality"),
            (review, "batch-review.md", "Criticality"),
        ):
            for row in self._rows(content or "", selector, label):
                key = normalized(row.get("Flow ID"))
                if not key:
                    if selector == "Selection" and "Flow ID" in row:
                        self._finding(label, "selection", "missing selection Flow ID")
                    continue
                if selector == "Selection":
                    listed.add(key)
                if key not in inventory:
                    if normalized(row.get("Criticality")) in {"critical", "important"}:
                        self._finding(key, "flow-inventory", f"{label} has no matching core flow in evidence-graph.md")
                    continue
                for field in ("Selection", "Criticality"):
                    if field in row and normalized(row[field]) != normalized(inventory[key].get(field)):
                        self._finding(key, "flow-inventory", f"{label} {field} disagrees with evidence-graph.md")
        if has_selection_table:
            for key in inventory.keys() - listed:
                self._finding(key, "selection", f"missing selection for {key} in onboarding-spec.md")

    def _check_flow_locators(
        self, planned: set[str], spec: str | None, tasks: str | None, coverage: str | None
    ) -> None:
        # Check explicit file pointers against the already inspected flow tree.
        # Compact tables can omit paths, and split pages need not share a filename.
        owners = {path: key for key, docs in self.owned_docs.items() for path in docs}
        for content, label, column in (
            (spec, "onboarding-spec.md", "Planned Document"),
            (spec, "onboarding-spec.md", "Planned Path"),
            (tasks, "onboarding-tasks.md", "Output"),
            (coverage, "coverage-matrix.md", "Doc Path"),
        ):
            selector = "Topic" if column == "Doc Path" else column
            for row in self._rows(content or "", selector, label):
                if column == "Doc Path":
                    if normalized(row.get("Type")) != "flow":
                        continue
                    key = normalized(row.get("Topic"))
                else:
                    key = normalized(row.get("Flow ID") or row.get("Topic / Flow ID") or row.get("Flow"))
                value = normalized(row.get(column)).replace("\\", "/")
                path = Path(value)
                owner = owners.get(self.root / path)
                status = normalized(row.get("Status"))
                missing_topic_page = False
                if column == "Doc Path" and not FLOW_ID.fullmatch(key):
                    # A lost page has no owner. Report the topic without guessing a Flow ID.
                    missing_topic_page = (
                        bool(value) and self.root / path not in self.flow_docs
                        and status in {"draft", "needs-review", "newcomer-ready", "stale", "needs-refresh"}
                    )
                    key = owner or key
                if key not in planned and not missing_topic_page:
                    continue
                if column == "Doc Path" and status in {"stale", "needs-refresh"}:
                    self._finding(key, "declared-status", f"{label} flow status is {status}")
                # A non-empty declared locator must resolve even when the
                # filename or extension was mistyped. An empty cell is optional.
                if not value:
                    continue
                if path.is_absolute() or ".." in path.parts or re.match(r"^[A-Za-z]:/", value):
                    raise CoverageBlocked(f"{label} {column} escapes owning root")
                # The row identifies the flow. A typo in its directory must
                # not let a valid page elsewhere satisfy this locator.
                if owner != key:
                    self._finding(key, "flow-path", f"{label} {column} does not resolve to {key}: {value}")

    def _validate_deferred(self, reason: str, flow_id: str) -> None:
        for field in ("impact", "missing", "next"):
            values = re.findall(rf"(?:^|[;；])\s*{field}\s*=\s*([^;；|]*)", reason, re.I)
            value = normalized(values[0]).strip() if len(values) == 1 else ""
            if (not value or re.fullmatch(r"[-.…—]+|<[^>]+>|todo|tbd|pending|unknown|none|n/a|待填写|待定",
                                          value, re.I)):
                self._finding(
                    flow_id,
                    "deferred",
                    f"deferred flow missing {field}: {flow_id}",
                )

    def _validate_planned(
        self,
        flow_id: str,
        spec: str | None,
        tasks: str | None,
        coverage: str | None,
        review: str | None,
        *,
        single_flow: bool,
    ) -> None:
        def planned_slices(content: str, label: str) -> set[str]:
            keys = set()
            for row in self._rows(content, "Required Slice IDs", label):
                if normalized(row.get("Flow ID")) != flow_id:
                    continue
                for key in SLICE_ID.findall(row["Required Slice IDs"]):
                    if key.partition("/")[0] != flow_id:
                        self._finding(flow_id, "slice", f"conflicting required slice in {label}: {key}")
                    else:
                        keys.add(key)
            return keys

        required_slices = planned_slices(spec or "", "onboarding-spec.md")
        if not required_slices:
            self._finding(flow_id, "slice", f"no required slices declared: {flow_id}")
        if tasks is not None:
            listed = planned_slices(tasks, "onboarding-tasks.md")
            for slice_id in required_slices - listed:
                self._finding(flow_id, "reference", f"missing {slice_id} in onboarding-tasks.md")
            for slice_id in listed - required_slices:
                self._finding(flow_id, "slice", f"missing {slice_id} in onboarding-spec.md")
            required_slices.update(listed)

        self._record_gate_facts(coverage, flow_id, "coverage-matrix.md", required_slices)
        self._record_gate_facts(review, flow_id, "batch-review.md", required_slices)
        documents = self.owned_docs[flow_id]
        flow_text = "\n".join(documents.values())
        if not flow_text:
            self._finding(flow_id, "artifact", f"missing flow document: {flow_id}")
            return
        if self.placeholders.intersection(documents):
            self._finding(
                flow_id,
                "placeholder",
                f"unresolved placeholder in flow document: {flow_id}",
            )

        required_diagrams = _planned_diagrams(spec or "", flow_id, single_flow=single_flow)
        required_diagrams.update(_planned_diagrams(tasks or "", flow_id, single_flow=single_flow))
        for slice_id in sorted(required_slices):
            if not self.slices.get(slice_id):
                self._finding(flow_id, "slice", f"missing required slice: {slice_id}")
            for row in self.slices[slice_id]:
                if normalized(row.get("Coverage Status")) != "covered":
                    self._finding(flow_id, "declared-status", f"slice is not covered: {slice_id}")
                if not re.search(r"`[^`]+#[^`]+`", row.get("Evidence", "")):
                    self._finding(flow_id, "evidence-reference", f"slice missing symbol/config evidence: {slice_id}")
                diagrams = DIAGRAM_ID.findall(row.get("Diagram IDs", ""))
                if not diagrams:
                    self._finding(flow_id, "diagram-id", f"slice missing Diagram ID: {slice_id}")
                required_diagrams.update(diagrams)
                sections = re.findall(r"§(\d+)", row.get("Document Section", ""))
                if not sections:
                    self._finding(flow_id, "section-locator", f"slice missing document section: {slice_id}")
                for number in sections:
                    if not re.search(rf"^#{{2,6}}\s+{number}(?:\.|\s)", flow_text, re.MULTILINE):
                        self._finding(flow_id, "section-locator", f"missing document section: {slice_id} -> §{number}")

        definitions = defaultdict(set)
        for path, text in documents.items():
            for line in text.splitlines():
                if line.startswith("#") or DIAGRAM_FIELD.match(line):
                    for key in DIAGRAM_ID.findall(line):
                        definitions[key].add(path)
        for diagram_id in sorted(required_diagrams):
            durable = self.durable_diagram_ids.get(diagram_id)
            if durable in documents:
                definitions[diagram_id].add(durable)
            if len(definitions[diagram_id]) > 1:
                self._finding(flow_id, "diagram-id", f"duplicate diagram definition: {diagram_id}")
            if not definitions[diagram_id]:
                self._finding(
                    flow_id,
                    "diagram-id",
                    f"missing diagram definition: {diagram_id}",
                )

    def _validate_visual_manifests(self) -> dict[str, Path]:
        seen: dict[str, Path] = {}
        source_to_render: dict[Path, Path] = {}
        render_to_source: dict[Path, Path] = {}
        for path, content in self.flow_docs.items():
            relative = path.relative_to(self.root).as_posix()
            manifest = optional_section(content, "Diagram Artifact Manifest")
            representation, required = _durable_diagrams(content)
            if not representation and manifest is None:
                continue
            if not representation:
                self._finding(
                    relative,
                    "visual-manifest",
                    "Diagram Artifact Manifest requires Representation: archify-source-render",
                )
                continue
            if manifest is None:
                self._finding(
                    relative,
                    "visual-manifest",
                    "archify-source-render requires Diagram Artifact Manifest",
                )
                continue
            if "Visual Manifest Contract: source-render-v1" not in manifest:
                self._finding(
                    relative,
                    "visual-manifest",
                    "Diagram Artifact Manifest must declare source-render-v1",
                )
            try:
                rows = table(content, "Diagram Artifact Manifest")
            except CheckFailure as error:
                self._finding(relative, "visual-manifest", str(error))
                continue
            for row in rows:
                if tuple(row.keys()) != ONBOARDING_VISUAL_COLUMNS:
                    self._finding(relative, "visual-manifest", "Onboarding source-render-v1 columns mismatch")
                    continue
                diagram_id = normalized(row.get("Diagram ID"))
                scope = diagram_id if diagram_id else relative
                if DIAGRAM_ID.fullmatch(diagram_id) is None:
                    self._finding(scope, "diagram-id", "Diagram ID must match D-[A-Z0-9-]+")
                    continue
                if diagram_id in seen:
                    raise CoverageBlocked(
                        f"mechanically ambiguous source/render authority: duplicate Diagram ID {diagram_id}"
                    )
                seen[diagram_id] = path
                required.discard(diagram_id)
                evidence = row.get("Evidence References", "")
                if not re.search(r"`[^`]+#[^`]+`", evidence):
                    self._finding(scope, "evidence-reference", f"Onboarding visual {diagram_id} needs symbol/config evidence")
                if normalized(row.get("Status")) != "current":
                    self._finding(scope, "declared-status", f"Onboarding visual {diagram_id} status is not current")

                source_raw = normalized(row.get("Source Definition"))
                render_raw = normalized(row.get("Render"))
                self._validate_visual_path_authority(source_raw, "source definition")
                self._validate_visual_path_authority(render_raw, "render")
                if source_raw and render_raw:
                    source_path = (self.root / Path(source_raw.replace("\\", "/"))).resolve()
                    render_path = (self.root / Path(render_raw.replace("\\", "/"))).resolve()
                    if source_path == render_path:
                        raise CoverageBlocked("source definition and render must differ")
                    if source_path in source_to_render and source_to_render[source_path] != render_path:
                        raise CoverageBlocked("mechanically ambiguous source/render authority for source definition")
                    if render_path in render_to_source and render_to_source[render_path] != source_path:
                        raise CoverageBlocked("mechanically ambiguous source/render authority for render")
                    source_to_render[source_path] = render_path
                    render_to_source[render_path] = source_path
                try:
                    validate_durable_visual(
                        self.root,
                        diagram_id=diagram_id,
                        source_definition=source_raw,
                        render=render_raw,
                        diagram_type=row.get("Type", ""),
                        source_sha256=row.get("Source SHA-256", ""),
                        render_sha256=row.get("Render SHA-256", ""),
                        generator=row.get("Generator", ""),
                        validation_evidence=row.get("Validation Evidence", ""),
                    )
                except OSError as error:
                    member = Path(error.filename).name if error.filename else "source or render"
                    raise CoverageBlocked(f"Onboarding visual {diagram_id} is unreadable: {member}") from error
                except VisualArtifactError as error:
                    detail = str(error)
                    if self._visual_error_is_hard(detail):
                        raise CoverageBlocked(detail) from error
                    category = "digest" if "SHA-256" in detail else "source-render"
                    self._finding(scope, category, detail)
            for missing in sorted(required):
                self._finding(missing, "visual-manifest", f"missing Diagram Artifact Manifest row in {relative}")
        return seen

    def _validate_visual_path_authority(self, raw: str, label: str) -> None:
        value = raw.replace("\\", "/")
        candidate = Path(value)
        if not value:
            return
        if candidate.is_absolute() or re.match(r"^[A-Za-z]:/", value) or ".." in candidate.parts:
            raise CoverageBlocked(f"{label} escapes owning root")
        self._local_artifact(value)

    @staticmethod
    def _visual_error_is_hard(detail: str) -> bool:
        return any(
            token in detail
            for token in (
                "escapes owning root",
                "must be relative",
                "source definition and render must differ",
            )
        )

    def _record_gate_facts(
        self, text: str | None, flow_id: str, artifact: str, required_slices: set[str]
    ) -> None:
        if text is None:
            return
        gates = list(re.finditer(r"(?m)^##[ \t]+Completeness Hard Gate[ \t]*$", text))
        if not gates:
            self._finding(flow_id, "declared-gate", f"missing Completeness Hard Gate in {artifact}")
            return
        score = re.search(r"(?m)^##[ \t]+Score(?: Dimensions)?[ \t]*$", text)
        if score and gates[0].start() > score.start():
            self._finding(
                flow_id,
                "declared-gate",
                f"Completeness Hard Gate must precede score in {artifact}",
            )
        results = []
        for gate in gates:
            try:
                rows = table(text[gate.start():], "Completeness Hard Gate")
            except CheckFailure:
                self._finding(flow_id, "declared-gate", f"invalid gate table in {artifact}")
                continue
            for row in rows:
                if normalized(row.get("Flow ID")) != flow_id:
                    continue
                result = normalized(row.get("Result"))
                results.append(result)
                if result == "PASS":
                    # Compare explicit facts only. The owner evaluates the
                    # actual business terminals and the quality of evidence.
                    missing = SLICE_ID.findall(row.get("Missing / Blocked Slice IDs", ""))
                    for key in missing:
                        self._finding(flow_id, "declared-gate", f"missing slice {key} contradicts PASS in {artifact}")
                    for field in ("Business Terminals Closed?", "Evidence + Diagram + Section Trace Complete?"):
                        if normalized(row.get(field)).casefold() in {"no", "false", "blocked-by-unknown"}:
                            self._finding(flow_id, "declared-gate", f"{field} contradicts PASS in {artifact}")
                # A batch may cite only its subset. Compact gates omit this column.
                for key in SLICE_ID.findall(row.get("Required Slice IDs", "")):
                    if key not in required_slices:
                        self._finding(flow_id, "declared-gate", f"unplanned slice in {artifact}: {key}")
        if not results:
            self._finding(flow_id, "declared-gate", f"missing gate row in {artifact}")
        elif any(result != "PASS" for result in results):
            self._finding(
                flow_id,
                "declared-gate",
                f"recorded Completeness Hard Gate is not PASS for {flow_id} in {artifact}",
            )


def main() -> int:
    require_supported_python()
    parser = argparse.ArgumentParser(
        description="Report onboarding core-flow coverage facts."
    )
    parser.add_argument("onboarding_root", type=Path)
    args = parser.parse_args()
    try:
        report = CoreFlowCoverage(args.onboarding_root).validate()
    except CoverageBlocked as error:
        print(f"BLOCKED: {error}", file=sys.stderr)
        return 1
    if not report.applicable:
        print("NOT_APPLICABLE: no recognizable Evidence-Graph + DDD Onboarding scope")
        return 0
    counts = f"{report.planned} planned, {report.deferred} deferred"
    if report.findings:
        print(
            f"CHANGED: core-flow coverage has {len(report.findings)} objective finding(s) "
            f"({counts})"
        )
        for finding in report.findings:
            print(finding.line())
        return 0
    print(f"CURRENT: core-flow coverage objective facts are current ({counts})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
