# Lifecycle — Cadence, Transitions, Retirement

A register that isn't reviewed dies. Three review triggers, explicit transition rules, and a discipline for retiring entries are what keep it alive.

## Review cadence

Three triggers, each catches different drift:

### Per-incident (the highest-yield trigger)

After every incident is resolved, before closing the postmortem:

1. Find the matching register entry. If none, create one — the incident proves it's `OPEN`, not `POTENTIAL`.
2. Check adjacent entries: is the same pattern documented elsewhere with `POTENTIAL` status? Promote them to `OPEN` if the current incident proves the pattern is real.
3. Add new entries for any failure modes the incident revealed beyond the proximate cause: missing guards, observability gaps, similar code paths.
4. Update `Last reviewed` on every touched row.
5. Add a Changelog entry with date, reviewer, summary.

This trigger is the single most valuable habit. Skipping it means the register loses its connection to reality.

### Per-PR touching critical paths

When opening a PR that modifies code cited in any register entry, the PR description should:

1. List the relevant risk IDs by reference (`addresses R-D1`, `partial fix for R-E1`, `does not affect R-HL1 yet`).
2. Update the status of any risk the PR fixes (`OPEN → IN_PROGRESS`, then `IN_PROGRESS → DONE` when merged).
3. Surface any new risks the change introduces — even if speculative, log them as `POTENTIAL`.

This trigger keeps the register synchronized with the codebase commit by commit.

### Periodic (quarterly, or end-of-phase)

A full-pass review every 8-12 weeks. The agenda:

1. Scan all `POTENTIAL` entries: any of these now observed? Promote.
2. Scan all `OPEN` entries: still relevant? Code path changed? Maybe `RETIRED`.
3. Scan all `DONE` entries: re-verify the fix is still in place. Code rot is real.
4. Recompute distribution: too many HIGH? Tighten the rubric. Too many `POTENTIAL` and few `OPEN`? Either over-speculating or not observing closely.
5. Add a Changelog entry: review #N, date, headline findings.

Block off real time for this. It's not optional admin — it's the one moment the register gets bird's-eye attention.

## Status transitions (DAG)

These are the only legal transitions:

```
                                    ┌───────────────────┐
        ┌───────────► OPEN ─────────► OPEN (by design)  │
        │                            └───────────────────┘
POTENTIAL ──► OPEN ──► IN_PROGRESS ──► DONE ──► DONE (residual)
        │                                          │
        └────────────► RETIRED ◄────────── (any) ──┘
```

| Transition | When |
|---|---|
| `POTENTIAL → OPEN` | First observed at runtime. Often during an incident. |
| `OPEN → IN_PROGRESS` | A PR or branch is open with a candidate fix. |
| `IN_PROGRESS → DONE` | Fix merged + verified (test or production observation). |
| `DONE → DONE (residual)` | Post-fix audit found a remaining edge case that's acceptable. |
| `OPEN → OPEN (by design)` | Explicit decision to accept the risk. **Always cite the rationale** in the detailed section. |
| any → `RETIRED` | The relevant code path was removed. Entry kept for archaeology. |

Never delete an entry. Mark it `RETIRED` and keep it. Future readers benefit from "we used to have this risk, here's why we don't anymore."

## Retirement criteria

Mark an entry `RETIRED` when:

- The cited code path no longer exists (file deleted, function removed).
- The architectural decision that created the risk has been reversed.
- The external system that caused the risk is no longer used (e.g., switched exchanges).

Do NOT mark `RETIRED` just because:

- The risk hasn't fired in a while (silence ≠ absence).
- A different team owns it now (write down the handoff instead).
- The fix is in place (that's `DONE`, not `RETIRED` — the risk class still exists).

## Last reviewed dating

Every row has a `Last reviewed` column. Bump it whenever the entry is touched, even for trivial wording changes. The date answers a critical reader question: "is this entry still trustworthy?"

A row whose `Last reviewed` is 6 months stale is a yellow flag. A row 12 months stale is red — re-verify the file:line citation, the severity, the status before relying on it.

## Changelog discipline

The Changelog at the bottom of the register is the meta-history: who touched the register, when, why. A row per review session, not per individual entry change.

| Date | Reviewer | Risks added | Risks updated | Notes |
|---|---|---|---|---|
| 2026-04-24 | nam | R-HL1 R-HL2 R-HL3 R-I1 R-L2 (... 20 total) | R-A1 → DONE (residual) | Review #2 — added 3-source dimension (HL/I/L) |

Why bother:
- Tells a future reader "this register has been actively maintained" (or hasn't).
- Lets you reconstruct review patterns over time — too long since last full review = warning sign.
- Names the responsible person — if the register is wrong, there's a clear path to ask.

## Cross-references

- `methodology.md` — why "living" matters
- `structure.md` — status taxonomy
- `anti_patterns.md` — what stale registers look like
