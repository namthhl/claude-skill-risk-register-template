# <System Name> Risks — Risk Register

**Purpose**: <one paragraph describing what failure surface this register covers. Be specific: "tracks every way the grid can fail to refresh against mid-price" beats "the project's risks".>

**Scope**: <code paths in scope; explicitly state what's excluded if ambiguous. e.g. "rebalance trigger + cancel/place + replace_cancelled_level + risk guards. Excludes: TP placement (covered by tp_risks.md).">

**Review cadence**: <when to review. e.g. "after every grid-drift incident, after every PR touching rebalance code, end of each phase">

**Last full review**: YYYY-MM-DD (review #N — <one-line summary of what changed, e.g. "added 20 risks across 3 sources: HL/I/L">)

---

## 1. Risk Register (master table)

Status:
- `DONE` — fix landed + has guards + has tests
- `DONE (residual)` — mostly fixed; minor edge case remains and is acceptable
- `OPEN` — known but not yet fixed
- `OPEN (by design)` — explicit decision to accept; rationale documented in detailed section
- `IN_PROGRESS` — fix is in flight (PR/branch open)
- `POTENTIAL` — code-path analysis only; not yet observed at runtime
- `RETIRED` — relevant code path was removed; entry kept for archaeology

Severity (calibrate to your system):
- `HIGH` — <e.g. "grid disappears entirely, financial exposure, cascading failure">
- `MEDIUM` — <e.g. "temporary drift, recoverable without manual intervention">
- `LOW` — <e.g. "rare edge case, observability gap, cosmetic">

| ID | Risk | File:line | Severity | Status | Last reviewed |
|----|------|-----------|----------|--------|---------------|
| R-A1 | <one-line title — clinician's "X causes Y → Z" form> | [<file>:<line>](../<repo-relative-path>#L<line>) | HIGH | OPEN | YYYY-MM-DD |
| R-A2 | <...> | [...](...) | MEDIUM | OPEN | YYYY-MM-DD |
| ... | ... | ... | ... | ... | ... |

---

## 2. Detailed risks

### Layer 1 / Tầng 1 — <Layer Name, e.g. "Trigger does not fire">

**R-A1 — <Title>**

<Failure mode: 1-2 sentences. Concrete trigger conditions. Observable symptoms. Downstream impact.>

Mitigation hiện tại: <existing guards, or "none" honestly>.

Ý tưởng cải thiện: <concrete fix proposal, may include PR link or pseudocode; or explicit "no clean fix" rationale for OPEN (by design)>.

**R-A2 — <Title>**

<...>

### Layer 2 / Tầng 2 — <Layer Name>

**R-B1 — <Title>**

<...>

### Layer 3 / Tầng 3 — <Layer Name>

<...>

### Boundary — <External system, e.g. "Hyperliquid">

**R-HL1 — <Title>**

<...>

### Infrastructure — OS / Network / Supervisor

**R-I1 — <Title>**

<...>

### Logic — Race conditions / Locks / Exceptions

**R-L1 — <Title>**

<...>

---

## 3. Changelog

One row per review session, not per individual entry change. Reviewer name + date make the register's history transparent.

| Date | Reviewer | Risks added | Risks updated | Notes |
|---|---|---|---|---|
| YYYY-MM-DD | <reviewer> | R-A1 R-A2 R-HL1 (... N total) | R-D2 → DONE; R-F1 → OPEN (by design) | Review #N — <headline finding or theme> |

---

<!--
Template notes (delete this comment block in your filled-in register):

1. Replace all <placeholder> markers with project-specific values.
2. The Status and Severity legends above are the canonical taxonomy. Keep them intact;
   the validator (scripts/risk_helpers.py::validate_register) checks for these literals.
3. ID format: R-<letter><number>[<sub>]. See structure.md for the scheme.
4. Cite root code location with file:line. Use N/A only for boundary failures with no
   single in-code root.
5. Every master-table row MUST have a corresponding detailed section block. Run
   sync_master_with_detail() before committing.
6. Bilingual headings (Layer N / Tầng N) are optional. Pick one form per project and
   stay consistent.
-->
