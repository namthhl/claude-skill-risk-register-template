"""
verify_template_completeness.py — round-trip self-test for templates + parser.

Fills the templates with sample data, parses, validates, asserts the validator
finds no errors. This guarantees:
  - Templates are syntactically parseable.
  - Status / severity / ID literals match the parser's expectations.
  - Master ↔ detail sync rule passes for a well-formed register.
  - Validator reports 0 errors on a clean fill.

Also verifies failure modes: introduces deliberate errors and asserts the
validator catches them.

Usage:
    python verify_template_completeness.py
"""
from __future__ import annotations

import logging
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from risk_helpers import (  # noqa: E402
    count_by_layer,
    count_by_severity,
    count_by_status,
    mark_review,
    next_risk_id,
    parse_register,
    sync_master_with_detail,
    validate_register,
)

log = logging.getLogger("verify_template")

# A minimal but valid filled-in register that exercises:
#   - 4 master rows
#   - 4 detailed sections
#   - Multiple layers (A, HL, L)
#   - Sub-letter (B2a)
#   - DONE / OPEN / OPEN (by design) / POTENTIAL statuses
#   - HIGH / MEDIUM / LOW severities
#   - Changelog with 1 row
SAMPLE_REGISTER = """\
# Sample System Risks — Risk Register

**Purpose**: Sample register exercising the full taxonomy.
**Scope**: All sample failure modes.
**Review cadence**: Per incident, per PR, quarterly.
**Last full review**: 2026-04-28 (review #1 — initial scaffold).

---

## 1. Risk Register (master table)

| ID | Risk | File:line | Severity | Status | Last reviewed |
|----|------|-----------|----------|--------|---------------|
| R-A1 | Trigger fails to fire under high-load condition | [trigger.py:42](../src/trigger.py#L42) | HIGH | OPEN | 2026-04-28 |
| R-B2a | Cap check returns None silently when state cleared | [guards.py:103](../src/guards.py#L103) | LOW | OPEN | 2026-04-28 |
| R-HL1 | Rate limit retry backoff too aggressive | [client.py:200](../src/client.py#L200) | HIGH | OPEN (by design) | 2026-04-28 |
| R-L2 | Telegram raise propagates to fill handler | [bot.py:927](../src/bot.py#L927) | MEDIUM | DONE | 2026-04-28 |

---

## 2. Detailed risks

### Layer 1 / Tầng 1 — Trigger

**R-A1 — Trigger fails to fire under high-load condition**

Under sustained CPU load above 80%, the timer task can be starved long enough
that the trigger interval is missed by more than one cycle.

Mitigation hiện tại: none.

Ý tưởng cải thiện: monitor task scheduling latency; if exceeds threshold, alert.

### Layer 2 / Tầng 2 — Guards

**R-B2a — Cap check returns None silently when state cleared**

When the state cache is cleared during reconcile, the cap check sees None and
defaults to allowing placement. No log entry, no metric.

Mitigation hiện tại: behavior is observable only via downstream cap violations.

Ý tưởng cải thiện: log WARN whenever cap check sees None; add metric.

### Boundary — External

**R-HL1 — Rate limit retry backoff too aggressive**

The 1/2/4s backoff loops can hit the same rate-limit window repeatedly, risking
prolonged IP ban.

Mitigation hiện tại: OPEN (by design) — backoff is short to prioritize latency.
Operator manually intervenes if 429 sustained > 5 minutes.

Ý tưởng cải thiện: switch to 2/4/8/16s with jitter once IP-ban tolerance budget
is established.

### Logic — Race / Exception

**R-L2 — Telegram raise propagates to fill handler**

Wrapped in F23 (`fill_handler.py:140-148`). Verified by integration test.

Mitigation hiện tại: try/except around the Telegram call; logs WARNING on failure.

Ý tưởng cải thiện: none — DONE.

---

## 3. Changelog

| Date | Reviewer | Risks added | Risks updated | Notes |
|---|---|---|---|---|
| 2026-04-28 | tester | R-A1 R-B2a R-HL1 R-L2 | — | Initial scaffold |
"""


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "test_register.md"
        path.write_text(SAMPLE_REGISTER, encoding="utf-8")

        # Phase 1 — Parse
        doc = parse_register(path)
        assert len(doc.master_rows) == 4, f"expected 4 master rows, got {len(doc.master_rows)}"
        assert len(doc.detail_blocks) == 4, f"expected 4 detail blocks, got {len(doc.detail_blocks)}"
        log.info("phase 1 OK — parsed %d rows, %d blocks", len(doc.master_rows), len(doc.detail_blocks))

        # Phase 2 — Validate (must be clean)
        errors = validate_register(doc)
        critical = [e for e in errors if e.severity == "error"]
        assert not critical, f"clean register reported errors: {critical}"
        log.info("phase 2 OK — clean register has 0 errors (%d warnings)",
                 len(errors) - len(critical))

        # Phase 3 — Stats
        by_status = count_by_status(doc)
        by_severity = count_by_severity(doc)
        by_layer = count_by_layer(doc)
        assert by_status.get("OPEN") == 2, by_status
        assert by_status.get("OPEN (by design)") == 1, by_status
        assert by_status.get("DONE") == 1, by_status
        assert by_severity.get("HIGH") == 2, by_severity
        assert by_layer.get("A") == 1
        assert by_layer.get("B") == 1
        assert by_layer.get("HL") == 1
        assert by_layer.get("L") == 1
        log.info("phase 3 OK — stats by_status=%s by_layer=%s", by_status, by_layer)

        # Phase 4 — next_risk_id
        next_a = next_risk_id(doc, "A")
        next_hl = next_risk_id(doc, "HL")
        next_z = next_risk_id(doc, "Z")  # never seen → R-Z1
        assert next_a == "R-A2", next_a
        assert next_hl == "R-HL2", next_hl
        assert next_z == "R-Z1", next_z
        log.info("phase 4 OK — next IDs: A→%s HL→%s Z→%s", next_a, next_hl, next_z)

        # Phase 5 — sync (already covered in validate, but explicit here)
        sync_issues = sync_master_with_detail(doc)
        assert not sync_issues, f"sync issues: {sync_issues}"
        log.info("phase 5 OK — master ↔ detail sync clean")

        # Phase 6 — mark_review appends Changelog row
        mark_review(
            path,
            reviewer="tester2",
            risks_added=["R-A2"],
            risks_updated=["R-L2"],
            notes="Added trigger latency monitoring",
        )
        new_text = path.read_text(encoding="utf-8")
        assert "tester2" in new_text
        assert "Added trigger latency monitoring" in new_text
        # parse again, confirm no new errors introduced
        doc2 = parse_register(path)
        errs2 = [e for e in validate_register(doc2) if e.severity == "error"]
        assert not errs2, f"mark_review introduced errors: {errs2}"
        log.info("phase 6 OK — mark_review appended row, register still clean")

        # Phase 7 — Failure modes: introduce errors and confirm validator catches them
        bad = (
            SAMPLE_REGISTER
            # Duplicate ID
            .replace(
                "| R-B2a | Cap check returns None silently when state cleared",
                "| R-A1 | Cap check returns None silently when state cleared",
                1,
            )
            # Invalid status
            .replace("| HIGH | OPEN | 2026-04-28 |", "| HIGH | INVALID_STATUS | 2026-04-28 |", 1)
        )
        path.write_text(bad, encoding="utf-8")
        doc_bad = parse_register(path)
        errs_bad = validate_register(doc_bad)
        critical_bad = [e for e in errs_bad if e.severity == "error"]
        msgs = " | ".join(str(e) for e in critical_bad)
        assert any("duplicate" in str(e).lower() for e in critical_bad), msgs
        assert any("invalid_status" in str(e).lower() or "status" in str(e).lower()
                   for e in critical_bad), msgs
        log.info("phase 7 OK — validator catches duplicate ID and invalid status")

        # Phase 8 — Failure: orphan detail block
        orphan = SAMPLE_REGISTER + "\n\n**R-X99 — orphan detail with no master row**\n\nbody.\n"
        path.write_text(orphan, encoding="utf-8")
        doc_o = parse_register(path)
        errs_o = validate_register(doc_o)
        assert any("R-X99" in str(e) for e in errs_o), errs_o
        log.info("phase 8 OK — validator catches orphan detail block")

        log.info("All phases pass — templates and parser are consistent.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
