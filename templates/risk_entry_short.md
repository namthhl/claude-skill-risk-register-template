<!--
Master-table row template. Copy-paste this row into the master table of your
risk register. Fill placeholders. The row format is:

| ID | Risk | File:line | Severity | Status | Last reviewed |

Rules:
- ID:           R-<letter><number>[<sub>], e.g. R-A1, R-HL3, R-B2b. See structure.md.
- Risk title:   one line, "X causes Y → Z" form. Survives without context.
- File:line:    [file.py:line](repo-relative-path#Lline). Use N/A honestly for
                boundary failures with no in-code root.
- Severity:     HIGH | MEDIUM | LOW (or — for DONE entries where severity no
                longer load-bearing).
- Status:       DONE | DONE (residual) | OPEN | OPEN (by design) | IN_PROGRESS |
                POTENTIAL | RETIRED
- Last reviewed: YYYY-MM-DD of the most recent touch (even cosmetic edits).
-->

| <ID> | <one-line risk title> | [<file>:<line>](../<repo-relative-path>#L<line>) | <SEVERITY> | <STATUS> | <YYYY-MM-DD> |

<!-- Examples (delete after copying):

| R-D1 | HyperliquidError in modify path not caught → snapshot stuck `MODIFYING` | [grid_manager.py:560-579](../src/bot/grid_manager.py#L560-L579) | HIGH | OPEN | 2026-04-24 |
| R-HL1 | Rate limit 429 / IP ban: backoff 1/2/4s too short | [order_executor.py:418-450](../src/exchange/order_executor.py#L418-L450) | HIGH | OPEN | 2026-04-24 |
| R-D2 | Partial apply (C2) reconcile | [grid_manager.py:690-735](../src/bot/grid_manager.py#L690-L735) | — | DONE (F19 MUST) | 2026-04-24 |
| R-F1 | replace_cancelled_level skip when state ≠ ACTIVE/PLACING → drift tạm thời | [grid_manager.py:904-916](../src/bot/grid_manager.py#L904-L916) | LOW | OPEN (by design) | 2026-04-24 |
| R-HL5 | Post-only price band crossing reject — modify near mid silently rejected | N/A | MEDIUM | POTENTIAL | 2026-04-24 |
-->
