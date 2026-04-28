# Examples — Real Entries from a Production Register

These are abridged from the grid-bot project's `docs/grid_refresh_risks.md`, which has been actively maintained across multiple incidents. Each example illustrates a specific pattern; comments call out the design choice.

## Example 1: HIGH severity, OPEN, with citation

Master row:

```markdown
| R-L2 | Telegram alert in `_on_fill` not wrapped → Telegram down → exception propagates → `TPManager.on_fill` doesn't run → cooldown not set + TP state stale | [bot_runner.py:927-946](../src/bot/bot_runner.py#L927-L946) | HIGH | OPEN | 2026-04-24 |
```

Detailed section:

```markdown
**R-L2 — Telegram alert in `_on_fill` not wrapped in try/except**

When Telegram is unreachable, `send_alert` raises in the middle of `_on_fill`. The exception propagates up before `TPManager.on_fill` is invoked, leaving the cooldown timer not extended and the TP state cache stale. The next fill processes against bad cached state.

Mitigation hiện tại: none — Telegram outages are observed monthly but the failure mode hasn't tripped a critical loss yet.

Ý tưởng cải thiện: wrap the Telegram call in try/except inside `_on_fill`, logging at WARNING but never raising. Telegram failure should never block business logic.
```

What this shows:
- HIGH because the failure cascades into stale state, not just a missed alert.
- One-line title is descriptive enough to scan: keywords "Telegram", "_on_fill", "TPManager".
- Citation pinpoints the exact lines.
- "Mitigation hiện tại: none" honestly admits no guard — don't pretend.
- Improvement idea is concrete (wrap in try/except), not vague ("improve error handling").

## Example 2: Sub-letter variants

Three related risks, all under root `B2`:

```markdown
| R-B2a | TPManager.get_position_state() return None → cap check skip silently | [grid_manager.py:203-208](...) | LOW | OPEN | 2026-04-24 |
| R-B2b | Position CAPPED + TP `reduce_only` reject → CAPPED indefinitely | [grid_manager.py:201-228](...) | HIGH | OPEN | 2026-04-24 |
| R-B2c | CAPPED state has no timeout / auto-exit | [grid_manager.py:201-228](...) | LOW | OPEN | 2026-04-24 |
```

What this shows:
- Same root concern (cap behavior at Layer 2, item 2) — three concrete variants.
- Severities differ: B2b is HIGH (deadlock-class), B2a/B2c are LOW (observability/UX).
- Sub-letters cluster the related risks visually in the master table and in the detailed section.
- They likely get fixed together (one PR addresses cap state machine), justifying the shared root.

## Example 3: DONE entry showing fix history

```markdown
| R-D2 | Partial apply (C2) reconcile | [grid_manager.py:690-735](...) | — | DONE (F19 MUST) | 2026-04-24 |
```

```markdown
**R-D2 — Partial-apply reconcile under bulk_modify**

Background: when `bulk_modify_orders` partially succeeds, server state and client state diverge until the next event. Without explicit reconciliation, `_active_orders` accumulates ghost entries.

Status: DONE in F19 (`_reconcile_partial_apply` in `grid_manager.py:690-735`). Verified by F19 acceptance criteria C2; covered by integration test `test_partial_apply_reconcile`.
```

What this shows:
- Severity blanked out (`—`) once DONE — the rubric isn't load-bearing once fixed.
- Status field carries the *reference* to where the fix lives (`DONE (F19 MUST)`) — operator can find context.
- Detailed section becomes a small archaeological record: what was wrong, where the fix is, how it's tested.
- Don't delete DONE entries — future readers benefit from "we used to have this and here's how it's prevented."

## Example 4: OPEN by design

```markdown
| R-F1 | `replace_cancelled_level` skip when state ≠ ACTIVE/PLACING → drift tạm thời | [grid_manager.py:904-916](...) | LOW | OPEN (by design) | 2026-04-24 |
```

```markdown
**R-F1 — replace_cancelled_level skip when state ≠ ACTIVE/PLACING**

If a level cancellation arrives during MODIFYING / FALLBACK / IDLE state, the auto-replace path skips it to avoid racing the in-flight transaction. Result: temporary grid drift until the next rebalance cycle.

Status: OPEN (by design). The race-avoidance is more important than the brief drift. Tradeoff documented; an explicit re-replace path is unnecessary complexity.

Mitigation: rebalance cycle (~60s) catches the gap. Drift window bounded by rebalance interval.
```

What this shows:
- "OPEN (by design)" with explicit rationale. Future reader doesn't waste time "fixing" what was deliberately accepted.
- The mitigation paragraph names the safety net (rebalance cycle).
- Severity LOW because the bounded drift is acceptable; if the rebalance interval grew to hours this would need re-evaluation.

## Example 5: POTENTIAL — speculation worth tracking

```markdown
| R-HL5 | Post-only price band / crossing reject: modify with price near mid may be rejected silently → fallback loop | N/A | MEDIUM | POTENTIAL | 2026-04-24 |
```

```markdown
**R-HL5 — Post-only crossing reject under modify**

Speculative: HL's post-only ALO orders can be rejected when the modified price crosses the live book. Under high-volatility moments the modify path may repeatedly hit this and fall back to cancel+place, burning rate limit.

Mitigation hiện tại: not yet observed runtime. Code path doesn't currently inspect the rejection reason; falls through to fallback.

Ý tưởng cải thiện: classify modify reject errors; on "would-cross" specifically, sleep one tick and retry the modify with re-quoted price rather than falling back to cancel+place.
```

What this shows:
- POTENTIAL — clearly marked as speculative, not yet observed.
- File:line is `N/A` honestly — the failure is at the boundary, not in a specific line.
- Improvement idea is hypothetical but concrete enough to act on if observed.
- Will be promoted to OPEN when first observed (review trigger #1).

## What good entries have in common

- One-line title that survives without context.
- Concrete trigger conditions and downstream impact.
- Honest "Mitigation hiện tại" — including "none" when none exists.
- Concrete improvement idea (or explicit "no clean fix" rationale).
- File:line citations OR honest `N/A`.
- Severity that reflects the rubric, not optimism.
- Status that's accurate as of `Last reviewed`.

## Cross-references

- `templates/risk_entry_short.md` — short row template
- `templates/risk_entry_detail.md` — detailed block template
- `anti_patterns.md` — what bad entries look like
