# Anti-Patterns Checklist

Sixteen patterns that cause risk registers to rot or mislead. Scan this list when starting a register, reviewing one, or auditing an inherited one.

| # | Anti-pattern | Use instead | Reference |
|---|---|---|---|
| 1 | Treating the register as a static doc written once at launch | Living document; review per-incident, per-PR, quarterly | lifecycle.md |
| 2 | One severity bin (everything `HIGH`, or everything `MEDIUM`) | Severity rubric calibrated so the distribution looks like a long tail | structure.md |
| 3 | Speculation overflow — `POTENTIAL` count >> `OPEN` count | Promote `POTENTIAL → OPEN` when observed; retire `POTENTIAL` if speculation isn't paying off | lifecycle.md |
| 4 | No fix path on entries — register becomes a wishlist | Every entry has either a concrete fix idea OR explicit "OPEN (by design)" rationale | structure.md |
| 5 | Missing file:line citation — reader has to grep | Cite the root of the failure with a clickable link; use `N/A` honestly when at a system boundary | structure.md |
| 6 | One person writes all entries — blind spots accumulate | Multiple reviewers contribute; especially during postmortems | extraction.md |
| 7 | Sub-letter abuse (B2a, B2b, ..., B2g) — sprawl | At ~3 sub-letters reconsider; new root number may be appropriate | structure.md |
| 8 | Status drift — entry says DONE but the fix was reverted | `Last reviewed` column enforces re-verification; audit DONE entries during quarterly review | lifecycle.md |
| 9 | Mixing risk register with postmortem | Register tracks living failure surface; postmortem is one-incident archaeology | methodology.md |
| 10 | Hidden in personal notes / unshared Notion / private gist | Lives in the repo or a wiki linked from the repo; CI checks for staleness | methodology.md |
| 11 | Vague severity wording — "HIGH" with no rubric | Publish the rubric in the file header; calibrate examples | structure.md |
| 12 | Master table without detailed sections | Two-tier format; every master row has a detail block (lint enforces) | two_tier_format.md |
| 13 | Detailed sections without master rows | Same — bidirectional consistency | two_tier_format.md |
| 14 | Deleting entries when fixed | Mark `DONE`; only mark `RETIRED` when the code path is gone | lifecycle.md |
| 15 | "We'll add the detail paragraph later" — never happens | Write the rough paragraph at extraction time; the context is freshest then | extraction.md |
| 16 | No changelog — register history is opaque | Changelog table at the bottom; one row per review session | lifecycle.md |
| 17 | Risk titles like "BUG" or "RACE CONDITION" — opaque | Title is a clinician's one-liner: "X causes Y → Z" | two_tier_format.md |
| 18 | Mixing multiple unrelated registers in one file | One register per system; cross-link across files | methodology.md |
| 19 | Treating the register as confidential / restricted | Operators, reviewers, and devs all need it; restrict only obvious secrets | methodology.md |

## How to use

When starting a new register: skim once before writing, again after the first 10 entries.

When reviewing an existing register: scan top-to-bottom, flag any pattern observed. Not every match needs a fix — some are tradeoffs. But every match deserves a deliberate decision.

When inheriting a register from someone else: walk this list as the audit checklist. Patterns observed reveal what previous maintainers missed. Use the audit as the basis for the next review.

## Cross-references

- `methodology.md` — what the register is for
- `structure.md` — format that prevents many of these
- `lifecycle.md` — keeps the register from rotting
