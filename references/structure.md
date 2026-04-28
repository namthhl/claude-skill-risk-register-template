# Structure — Layers, IDs, Status, Severity

## Layer / source taxonomy

A risk register groups entries by where the failure originates. Two complementary axes:

### Functional layers (domain-specific)

You define these based on your system's architecture. The grid-bot register uses:

| Layer | Letter | Theme |
|---|---|---|
| 1 / Tầng 1 | `A` | Trigger does not fire (timer, event, watchdog) |
| 2 / Tầng 2 | `B` | Placement guards (cap, cooldown) |
| 3 / Tầng 3 | `C` | Diff planning (compute desired state) |
| 4 / Tầng 4 | `D` | Modify transition (state machine) |
| 5 / Tầng 5 | `E` | Execution (cancel + place) |
| 6 / Tầng 6 | `F` | Reaction (replace cancelled level) |
| 7 / Tầng 7 | `G` | Auxiliary services (meta, mark price) |

Pick layers that match your system's "stages." 4-8 layers is the sweet spot. Fewer than 4 means you're not seeing structure; more than 8 means you're chunking too finely.

### Universal sources (apply to most systems)

Layered across the functional axes, three sources catch failures that don't belong to any one layer:

| Source | Letter | Theme |
|---|---|---|
| Boundary | `HL`, `BIN`, `BYBIT`, ... | External API surface — protocol changes, rate limits, banned IPs |
| Infrastructure | `I` | OS, network, disk, supervisor, clock |
| Logic | `L` | Race conditions, lock ordering, exception handling, async pitfalls |

Use a domain prefix for boundary (HL = Hyperliquid, BIN = Binance) so a multi-exchange register stays unambiguous. Single-exchange projects can use `B`.

### Hybrid IDs in practice

A register uses both axes simultaneously. From the grid-bot register:

- `R-A1` — Tầng 1 (trigger) failure: WS silence blind window
- `R-D1` — Tầng 4 (modify transition) failure: HyperliquidError stuck
- `R-HL1` — Boundary failure: rate-limit retry too aggressive
- `R-I1` — Infrastructure failure: OOM mid-rebalance
- `R-L2` — Logic failure: exception propagating across layers

This works because the layer/source letters never collide.

## ID scheme

Pattern: `R-<letter><number>[<sub>]`

- `R-` prefix: makes IDs greppable across logs and code (no false matches with normal text).
- `<letter>`: layer or source (one or two chars: `A`, `HL`, `BIN`).
- `<number>`: monotonically incrementing per letter (1, 2, 3, ...).
- `<sub>`: optional lowercase letter for **variants of the same root risk**: `B2a`, `B2b`, `B2c`.

### When to use a sub-letter (vs. a new ID)

Use a sub-letter when:
- Same root failure (e.g., "TP placement blocked by cap") shows up in multiple variants (a: cap detection, b: reduce_only reject under cap, c: cap with no auto-exit).
- They share a fix idea or are likely to be addressed together.
- They're located in adjacent code paths.

Use a fresh number when:
- Different root cause, even if symptoms overlap.
- Likely to be fixed independently.
- Different code paths.

Anti-pattern: `B2a, B2b, ..., B2z`. If you're up to `B2g` reconsider — it probably wants its own number now.

## Status state machine

```
   ┌────────────┐  observed runtime
   │ POTENTIAL  │ ─────────────────────►  ┌───────┐
   └─────┬──────┘                         │ OPEN  │
         │ code path retired              └───┬───┘
         │ ────────────────────►  ┌─────────┐ │ explicit accept
         │                        │ RETIRED │ │ ────────────►  ┌──────────────────┐
         ▼                        └─────────┘ │                │ OPEN (by design) │
   (drop entry)                               │ PR opened      └──────────────────┘
                                              ▼
                                        ┌──────────────┐
                                        │ IN_PROGRESS  │
                                        └──────┬───────┘
                                               │ merged + verified
                                               ▼
                                        ┌──────┐    audit edge case   ┌────────────────┐
                                        │ DONE │ ──────────────────►  │ DONE (residual)│
                                        └──────┘                       └────────────────┘
```

| Status | Meaning |
|---|---|
| `POTENTIAL` | Code-path analysis suggests it could happen; never observed at runtime. |
| `OPEN` | Identified, not yet fixed. Default state for known issues. |
| `IN_PROGRESS` | Fix is actively being worked (PR / branch open). |
| `DONE` | Fix landed, has guards, has tests. |
| `DONE (residual)` | Mostly fixed, but a known edge case remains and is acceptable. |
| `OPEN (by design)` | Could be fixed but explicit decision is to accept. Always cite the rationale. |
| `RETIRED` | The relevant code path was removed. Entry kept for archaeology, marked clearly. |

Some teams skip `IN_PROGRESS` (just go OPEN → DONE). That's fine if PRs are short. For multi-week fixes, the explicit state helps.

## Severity rubric (NOT priority)

These are different. Severity = "how bad if this happens." Priority = "what order should we fix things." The register stores severity; priority is computed at planning time as severity × likelihood × ease-of-fix.

| Severity | Rubric (adapt to your domain) |
|---|---|
| `HIGH` | The system loses correctness or money. Examples: grid orders disappear, position size violated, fund attribution wrong, critical data lost. |
| `MEDIUM` | Degraded performance or temporary drift, recoverable without manual intervention. Examples: rebalance lags 1 cycle, partial WS replay, cooldown slips. |
| `LOW` | Edge case rarely triggered, or cosmetic / observability gap. Examples: log message imprecise, dashboard shows stale value briefly. |

Optional `CRITICAL` above HIGH for safety/regulatory/cascading-failure cases. Most projects don't need it.

**Anti-pattern**: classifying everything as HIGH. The point of severity is to prioritize. If the register has 50 HIGH and 0 LOW, the rubric isn't helping. Tighten it until the distribution looks like a long tail (a few HIGH, many MEDIUM, some LOW).

## File:line citations

Every risk in code-citable in your repo. Without a citation the reader has to grep, which doubles friction.

Format: `[file.py:line](repo-relative/file.py#Lline)` if the register is in a repo with markdown rendering; `file.py:line` plain otherwise.

Cite the *root* of the failure, not every site that touches it. If a single missing try/except causes the failure, cite that line. If the failure is structural (race window between two functions), cite both with a `,` separator.

## Cross-references

- `two_tier_format.md` — how master table + detailed sections compose
- `extraction.md` — how to find risks worth adding
- `examples.md` — concrete entries showing each pattern
