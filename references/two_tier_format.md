# Two-Tier Format — Master Table + Detailed Sections

## Why both tiers

A register serves two reading modes:

1. **Scan mode** — operator at 3 AM scrolls for keywords; reviewer scanning IDs cited in a PR. Wants to see "what entries match this symptom" in 10 seconds.
2. **Deep mode** — developer about to touch a risky area; auditor verifying coverage. Wants the full failure trace, mitigation history, and improvement ideas.

A single tier optimizes for one mode and frustrates the other. Master-table-only is too dense for deep work. Detailed-only is too verbose for scanning.

The two-tier format keeps both modes fast.

## Tier 1: Master table

A single sortable/searchable table at the top of the file. One row per risk. Columns:

| ID | Risk (one-line title) | File:line | Severity | Status | Last reviewed |
|---|---|---|---|---|---|
| `R-D1` | HyperliquidError in modify path not caught → snapshot stuck `MODIFYING` | `[grid_manager.py:560-579](../src/bot/grid_manager.py#L560-L579)` | HIGH | OPEN | 2026-04-24 |

Rules:
- Title is **scan-friendly**: a clinician's one-liner ("X causes Y → Z"). Not a paragraph.
- File:line is a hyperlink when rendered (markdown `[text](url)`); plain `file:line` when not.
- Use exactly the status and severity literals from `structure.md` — typos break `validate_register`.
- One row per ID, never multiple — variants get sub-letters (`B2a`, `B2b`).

## Tier 2: Detailed sections

Grouped by layer. Each detailed section block has:

```markdown
**R-D1 — HyperliquidError in modify path not caught**

<Failure mode: 1-2 sentences. What does it look like in production? Concrete trigger conditions.>

Mitigation hiện tại: <existing guards, if any. Or "none" honestly.>

Ý tưởng cải thiện: <concrete fix proposal. Reference PRs, design docs, or pseudocode.>
```

Three labeled paragraphs, in this order:

1. **Failure mode** — what happens when the risk fires. Read by the operator at 3 AM. Be concrete: trigger conditions, observable symptoms, downstream impact.
2. **Mitigation hiện tại / Current mitigation** — guards already in place. Often "none" — write that explicitly. Don't pretend there's a guard when there isn't.
3. **Ý tưởng cải thiện / Improvement ideas** — concrete fix proposals. May reference PR numbers, design docs, or sketch pseudocode. Acceptable to write "no clean fix yet — accept the risk" if true.

Bilingual labels are optional. Pick one language per project. Mixing within a single entry is fine if the team is bilingual; mixing across entries (some Vietnamese, some English) reads inconsistent.

## Sync rules between tiers

The validator (`scripts/risk_helpers.py::sync_master_with_detail`) enforces:

1. **Every master row has a detailed section.** ID `R-D1` in the master table requires a heading `**R-D1 — ...**` somewhere in the detailed sections. Missing detail = lint error.
2. **Every detailed section has a master row.** A detailed section without a master row means a risk was added in detail but forgotten in the index. Lint error.
3. **Title in master row matches detailed heading.** Word-for-word match isn't required; the validator does fuzzy match (Levenshtein ≤ 0.3). Significant divergence = lint warning.

Run the validator before every commit that touches the register. It's a 1-second check that prevents silent inconsistency.

## Layer grouping in detailed sections

Order detailed sections by layer letter (A, B, C, ..., HL, I, L). Within a layer, by ID number. Sub-letters cluster together: `R-B2a`, `R-B2b`, `R-B2c`.

```markdown
## 2. Detailed risks

### Layer 1 / Tầng 1 — Trigger does not fire

**R-A1 — ...**
...

**R-A2 — ...**
...

### Layer 2 / Tầng 2 — Placement guards

**R-B1b — ...**
...

**R-B2a — ...**
**R-B2b — ...**
**R-B2c — ...**

### Boundary — Hyperliquid

**R-HL1 — ...**
...
```

This order lets a reader who knows the layer find related risks adjacently.

## Header section (above the master table)

```markdown
# <System Name> Risks — Risk Register

**Purpose**: <one paragraph: what failure surface this register covers>
**Scope**: <code paths in scope; what's excluded>
**Review cadence**: <when to review>
**Last full review**: YYYY-MM-DD (review #N)
```

The Purpose paragraph is what someone landing on this file for the first time reads. Make it clear: "this tracks every way the grid can fail to refresh." Not vague: "this is the project's risk register."

## Footer: changelog

The Changelog table at the bottom records review history. See `lifecycle.md` § Changelog discipline.

## Cross-references

- `templates/risk_register.md` — full file scaffold using this format
- `templates/risk_entry_short.md` — master table row template
- `templates/risk_entry_detail.md` — detailed section template
- `structure.md` — what fields each tier uses
