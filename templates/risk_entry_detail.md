<!--
Detailed-section template. Each entry in the master table needs a matching
detailed block somewhere under the appropriate "Layer N / Tầng N" heading.

Three labeled paragraphs in this order:
  1. Failure mode (what happens in production)
  2. Mitigation hiện tại / Current mitigation (existing guards, or "none")
  3. Ý tưởng cải thiện / Improvement ideas (concrete proposals, or accepted-as-is rationale)

Bilingual labels are optional. Pick one form per project; mixing within a single
register is fine if the team is bilingual.

The validator (sync_master_with_detail) checks that every master row has a
detailed block whose heading starts with the same ID.
-->

**<ID> — <Title — should match the master row title closely>**

<Failure mode paragraph: 1-2 sentences. What does it look like in production?
Concrete trigger conditions. Observable symptoms. Downstream impact. Be specific
enough that the operator at 3 AM can recognize the symptom.>

Mitigation hiện tại: <existing guards in place. Or "none" honestly. Don't pretend
a guard exists when it doesn't. If a partial guard exists, describe its limits.>

Ý tưởng cải thiện: <concrete fix proposal, may reference PR numbers, design docs,
or pseudocode. For OPEN (by design) entries: explicit rationale for accepting
the risk. For DONE entries: cite where the fix lives and how it's verified.>

<!-- Examples (delete after copying):

**R-L2 — Telegram alert in `_on_fill` not wrapped in try/except**

When Telegram is unreachable, `send_alert` raises in the middle of `_on_fill`.
The exception propagates up before `TPManager.on_fill` is invoked, leaving the
cooldown timer not extended and the TP state cache stale. The next fill processes
against bad cached state.

Mitigation hiện tại: none — Telegram outages are observed monthly but the
failure mode hasn't tripped a critical loss yet.

Ý tưởng cải thiện: wrap the Telegram call in try/except inside `_on_fill`, logging
at WARNING but never raising. Telegram failure should never block business logic.

---

**R-F1 — replace_cancelled_level skip when state ≠ ACTIVE/PLACING**

If a level cancellation arrives during MODIFYING / FALLBACK / IDLE state, the
auto-replace path skips it to avoid racing the in-flight transaction. Result:
temporary grid drift until the next rebalance cycle.

Status: OPEN (by design). The race-avoidance is more important than the brief
drift. Tradeoff documented; an explicit re-replace path is unnecessary complexity.

Mitigation: rebalance cycle (~60s) catches the gap. Drift window bounded by
rebalance interval.

---

**R-D2 — Partial-apply reconcile under bulk_modify**

Background: when `bulk_modify_orders` partially succeeds, server state and client
state diverge until the next event. Without explicit reconciliation, `_active_orders`
accumulates ghost entries.

Status: DONE in F19 (`_reconcile_partial_apply` in `grid_manager.py:690-735`).
Verified by F19 acceptance criterion C2; covered by integration test
`test_partial_apply_reconcile`.
-->
