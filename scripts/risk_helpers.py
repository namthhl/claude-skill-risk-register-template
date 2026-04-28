"""
Risk Register Helpers — drop-in lint/parse/stat utilities.

Stdlib-only Python. Copy into your project's `scripts/` or `tools/` directory
and run from CI / pre-commit. No external deps.

Capabilities:
  - parse_register(path)         → RegisterDoc
  - validate_register(doc)       → list of issues (lint)
  - count_by_status / by_layer / by_severity
  - next_risk_id(doc, layer)     → next ID following the project's scheme
  - sync_master_with_detail(doc) → list of missing/orphan/title-mismatch
  - mark_review(path, reviewer, summary) → append a Changelog row
  - dump_summary(doc)            → markdown distribution summary

Conventions assumed by this parser:
  - The master table is a markdown table with columns:
      | ID | Risk | File:line | Severity | Status | Last reviewed |
  - Detailed entries have headings of the form `**R-X1 — Title**` (bold,
    in-paragraph, ID followed by an em-dash or hyphen).
  - The ID format is `R-<letter><number>[<sub>]` where letter is 1-3 chars,
    number is 1+ digits, optional sub is a single lowercase letter.
  - Status / severity literals match the canonical taxonomy (see structure.md).

These conventions match the templates in this skill. If your project diverges,
adjust the regex patterns at the top of the file.
"""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Constants — tweak if the project's conventions differ
# ---------------------------------------------------------------------------

VALID_STATUSES = {
    "DONE",
    "DONE (residual)",
    "OPEN",
    "OPEN (by design)",
    "IN_PROGRESS",
    "POTENTIAL",
    "RETIRED",
}

VALID_SEVERITIES = {"HIGH", "MEDIUM", "LOW", "—"}

# Allow `DONE (anything)` and `OPEN (anything)` patterns for project-specific
# status notes like `DONE (F19 MUST)` or `OPEN (by design)`.
_STATUS_FLEX_RE = re.compile(r"^(DONE|OPEN)\s*\([^)]+\)$")

# ID pattern: R-<letter1-3><number><optional sub>
_ID_RE = re.compile(r"^R-[A-Z]{1,3}\d+[a-z]?$")

# Master-table row: pipe-separated, 6+ cells (ID, Risk, File, Sev, Status, Date)
_MASTER_ROW_RE = re.compile(
    r"^\|\s*(R-[A-Z]{1,3}\d+[a-z]?)\s*\|"
    r"\s*(.*?)\s*\|"
    r"\s*(.*?)\s*\|"
    r"\s*(.*?)\s*\|"
    r"\s*(.*?)\s*\|"
    r"\s*(.*?)\s*\|"
)

# Detail block heading: `**R-X1 — Title**` (em-dash or hyphen)
_DETAIL_HEAD_RE = re.compile(
    r"^\*\*\s*(R-[A-Z]{1,3}\d+[a-z]?)\s*[—–-]\s*(.+?)\s*\*\*\s*$"
)


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class MasterRow:
    risk_id: str
    title: str
    file_line: str
    severity: str
    status: str
    last_reviewed: str
    line_no: int  # 1-indexed line in source file


@dataclass
class DetailBlock:
    risk_id: str
    title: str
    body: str
    line_no: int


@dataclass
class RegisterDoc:
    path: Path
    raw_lines: List[str]
    master_rows: List[MasterRow] = field(default_factory=list)
    detail_blocks: List[DetailBlock] = field(default_factory=list)


@dataclass
class ValidationError:
    severity: str  # "error" | "warning"
    line_no: Optional[int]
    risk_id: Optional[str]
    message: str

    def __str__(self) -> str:
        loc = f"line {self.line_no}" if self.line_no else "—"
        rid = f" {self.risk_id}" if self.risk_id else ""
        return f"[{self.severity}] {loc}{rid}: {self.message}"


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def parse_register(path: str | Path) -> RegisterDoc:
    """Read a markdown register and extract master rows + detail blocks."""
    p = Path(path)
    raw = p.read_text(encoding="utf-8").splitlines()
    doc = RegisterDoc(path=p, raw_lines=raw)

    for i, line in enumerate(raw, start=1):
        m = _MASTER_ROW_RE.match(line.strip())
        if m and not _is_table_separator(line):
            risk_id, title, file_line, severity, status, last_reviewed = (
                g.strip() for g in m.groups()
            )
            doc.master_rows.append(
                MasterRow(
                    risk_id=risk_id,
                    title=title,
                    file_line=file_line,
                    severity=severity,
                    status=status,
                    last_reviewed=last_reviewed,
                    line_no=i,
                )
            )

    # Detail blocks: heading line + paragraph body until the next heading or H2/H3
    for i, line in enumerate(raw):
        m = _DETAIL_HEAD_RE.match(line.strip())
        if not m:
            continue
        risk_id, title = m.group(1), m.group(2)
        body_lines: List[str] = []
        for j in range(i + 1, len(raw)):
            nxt = raw[j].strip()
            if _DETAIL_HEAD_RE.match(nxt):
                break
            if nxt.startswith("## ") or nxt.startswith("### "):
                break
            body_lines.append(raw[j])
        doc.detail_blocks.append(
            DetailBlock(
                risk_id=risk_id,
                title=title,
                body="\n".join(body_lines).strip(),
                line_no=i + 1,
            )
        )
    return doc


def _is_table_separator(line: str) -> bool:
    """Detect markdown table separator rows like |---|---|..."""
    stripped = line.strip()
    if not (stripped.startswith("|") and stripped.endswith("|")):
        return False
    return all(c in "|-: " for c in stripped)


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_register(doc: RegisterDoc) -> List[ValidationError]:
    """Lint the register for structural issues."""
    errors: List[ValidationError] = []

    # ID uniqueness in master table
    seen_ids: Dict[str, int] = {}
    for row in doc.master_rows:
        if not _ID_RE.match(row.risk_id):
            errors.append(
                ValidationError(
                    "error", row.line_no, row.risk_id,
                    f"ID does not match pattern R-<letter><number>[<sub>]",
                )
            )
            continue
        if row.risk_id in seen_ids:
            errors.append(
                ValidationError(
                    "error", row.line_no, row.risk_id,
                    f"duplicate ID (also at line {seen_ids[row.risk_id]})",
                )
            )
        else:
            seen_ids[row.risk_id] = row.line_no

    # Severity / status validity
    for row in doc.master_rows:
        if row.severity not in VALID_SEVERITIES:
            errors.append(
                ValidationError(
                    "error", row.line_no, row.risk_id,
                    f"severity {row.severity!r} not in {sorted(VALID_SEVERITIES)}",
                )
            )
        if (
            row.status not in VALID_STATUSES
            and not _STATUS_FLEX_RE.match(row.status)
        ):
            errors.append(
                ValidationError(
                    "error", row.line_no, row.risk_id,
                    f"status {row.status!r} not in {sorted(VALID_STATUSES)} "
                    f"or DONE(...)/OPEN(...) pattern",
                )
            )

    # Last reviewed date format
    for row in doc.master_rows:
        if not _looks_like_iso_date(row.last_reviewed):
            errors.append(
                ValidationError(
                    "warning", row.line_no, row.risk_id,
                    f"last_reviewed {row.last_reviewed!r} doesn't look like YYYY-MM-DD",
                )
            )

    # Master ↔ detail consistency
    for issue in sync_master_with_detail(doc):
        errors.append(issue)

    return errors


def _looks_like_iso_date(s: str) -> bool:
    return bool(re.match(r"^\d{4}-\d{2}-\d{2}$", s.strip()))


def sync_master_with_detail(doc: RegisterDoc) -> List[ValidationError]:
    """Verify every master row has a detail block, and vice versa."""
    issues: List[ValidationError] = []
    master_ids = {r.risk_id: r for r in doc.master_rows}
    detail_ids = {b.risk_id: b for b in doc.detail_blocks}

    for rid, row in master_ids.items():
        if rid not in detail_ids:
            issues.append(
                ValidationError(
                    "error", row.line_no, rid,
                    "master row has no matching detailed section",
                )
            )

    for rid, block in detail_ids.items():
        if rid not in master_ids:
            issues.append(
                ValidationError(
                    "error", block.line_no, rid,
                    "detailed section has no matching master-table row",
                )
            )

    # Title fuzzy-match
    for rid in master_ids.keys() & detail_ids.keys():
        m_title = master_ids[rid].title
        d_title = detail_ids[rid].title
        # very rough divergence check: more than 50% different in length
        if (m_title and d_title
                and abs(len(m_title) - len(d_title)) > max(len(m_title), len(d_title)) * 0.6):
            issues.append(
                ValidationError(
                    "warning", master_ids[rid].line_no, rid,
                    "master title and detail title diverge significantly "
                    f"({m_title!r} vs {d_title!r})",
                )
            )

    return issues


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------

def count_by_status(doc: RegisterDoc) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for row in doc.master_rows:
        out[row.status] = out.get(row.status, 0) + 1
    return out


def count_by_layer(doc: RegisterDoc) -> Dict[str, int]:
    """Count by the layer/source letter portion of the ID (R-A1 → 'A')."""
    out: Dict[str, int] = {}
    for row in doc.master_rows:
        m = re.match(r"^R-([A-Z]{1,3})", row.risk_id)
        if not m:
            continue
        layer = m.group(1)
        out[layer] = out.get(layer, 0) + 1
    return out


def count_by_severity(doc: RegisterDoc) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for row in doc.master_rows:
        out[row.severity] = out.get(row.severity, 0) + 1
    return out


# ---------------------------------------------------------------------------
# ID generation
# ---------------------------------------------------------------------------

def next_risk_id(doc: RegisterDoc, layer: str) -> str:
    """
    Generate the next ID for a given layer letter (e.g. 'A', 'HL', 'I').

    Returns 'R-{layer}{n+1}' where n is the highest existing number for that
    letter (ignoring sub-letters). Sub-letter management is the caller's
    responsibility — call this for fresh root IDs only.
    """
    layer = layer.upper()
    pattern = re.compile(rf"^R-{re.escape(layer)}(\d+)[a-z]?$")
    max_n = 0
    for row in doc.master_rows:
        m = pattern.match(row.risk_id)
        if m:
            max_n = max(max_n, int(m.group(1)))
    return f"R-{layer}{max_n + 1}"


# ---------------------------------------------------------------------------
# Mark review (append Changelog row)
# ---------------------------------------------------------------------------

def mark_review(
    path: str | Path,
    reviewer: str,
    risks_added: List[str],
    risks_updated: List[str],
    notes: str,
) -> None:
    """
    Append a row to the Changelog table at the bottom of the register.

    Looks for the last `| Date | Reviewer | ...` line and inserts a new row
    after it. If no Changelog exists yet, no-op (the user should add one
    manually first).
    """
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    today = dt.date.today().isoformat()
    new_row = (
        f"| {today} | {reviewer} | "
        f"{' '.join(risks_added) or '—'} | "
        f"{' '.join(risks_updated) or '—'} | "
        f"{notes} |"
    )
    # Find the LAST changelog table row and insert after it
    lines = text.splitlines()
    last_changelog_row = -1
    in_changelog = False
    for i, line in enumerate(lines):
        if "Changelog" in line and line.lstrip().startswith("#"):
            in_changelog = True
            continue
        if in_changelog and line.strip().startswith("|") and "Date" not in line:
            if not _is_table_separator(line):
                last_changelog_row = i
    if last_changelog_row < 0:
        raise ValueError(
            f"No Changelog table found in {p}. Add one before calling mark_review."
        )
    lines.insert(last_changelog_row + 1, new_row)
    p.write_text("\n".join(lines) + ("\n" if text.endswith("\n") else ""), encoding="utf-8")


# ---------------------------------------------------------------------------
# Summary dump
# ---------------------------------------------------------------------------

def dump_summary(doc: RegisterDoc) -> str:
    """Markdown summary of distributions, suitable for paste-back into PR descriptions."""
    n = len(doc.master_rows)
    by_status = count_by_status(doc)
    by_severity = count_by_severity(doc)
    by_layer = count_by_layer(doc)

    lines = [f"# Register summary ({n} risks)\n"]

    lines.append("## By status\n")
    lines.append("| Status | Count |")
    lines.append("|---|---|")
    for k in sorted(by_status):
        lines.append(f"| {k} | {by_status[k]} |")

    lines.append("\n## By severity\n")
    lines.append("| Severity | Count |")
    lines.append("|---|---|")
    for k in ("HIGH", "MEDIUM", "LOW", "—"):
        if k in by_severity:
            lines.append(f"| {k} | {by_severity[k]} |")

    lines.append("\n## By layer / source\n")
    lines.append("| Layer | Count |")
    lines.append("|---|---|")
    for k in sorted(by_layer):
        lines.append(f"| {k} | {by_layer[k]} |")

    return "\n".join(lines)
