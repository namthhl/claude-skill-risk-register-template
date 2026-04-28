# Extraction — How to Populate the Register

A register is only as useful as the risks in it. Five complementary methods for finding entries worth adding. Use all of them; they catch different things.

## 1. Post-incident review

Every incident generates at least one entry. Often more — the proximate cause is one risk; the missing guard that let it happen is another; the adjacent code paths with the same gap are more.

After resolution, ask:
- **What is the failure mode?** Phrase it as a one-line risk title.
- **Could it recur in the same place?** That's the primary entry.
- **Could it recur in adjacent code?** Same pattern, different file? That's a sibling entry.
- **Was there a guard that should have caught this?** Missing-guard is its own risk class.
- **What signal would have warned us earlier?** Observability gap is its own risk.

Mark new entries with `First observed: YYYY-MM-DD` so the register doubles as a slow-motion timeline.

## 2. Code review prompts

When reviewing a PR, scan for these patterns. Each has a likely matching risk:

| Pattern in code | Likely risk |
|---|---|
| `try / except Exception:` (broad catch) | What's swallowed? Will the failure be invisible? |
| Unbounded `asyncio.gather` | Concurrency burst, rate limits, nonce collisions |
| `await` inside a lock | Deadlock under reentrancy |
| Network call without timeout | Hang propagates to event loop |
| Mutable default argument | Cross-call state leak |
| `time.time()` for monotonic logic | NTP / clock jump |
| Retry loop without backoff | Thundering herd, IP ban |
| State machine with no terminal-error path | Stuck state |
| Read-then-write without lock | Race window |
| `assert` in production code | Disabled in `python -O` mode |

A reviewer who knows the register can call out "this looks like R-L2 — please add try/except." A reviewer who doesn't can still surface candidates by walking this checklist.

## 3. Brainstorm checklists ("what if X")

For each external dependency or boundary, walk through:

- **What if it dies?** (process, port, host, region)
- **What if it lags?** (slow but alive — often worse than dead)
- **What if it lies?** (returns malformed data, wrong values, success codes for failed operations)
- **What if it duplicates?** (same event delivered twice, same write applied twice)
- **What if it reorders?** (events arrive out of sequence)
- **What if it's slow on subscribe / fast on subscribe?** (initial-snapshot replay floods)
- **What if it restarts?** (state reset, in-flight requests lost)
- **What if it scales horizontally?** (multiple instances, partitioned state)

Run this checklist for every: external API, message broker, database, cache, file system, OS service, supervisor, monitoring agent, alerting backend.

## 4. Adjacent system audit

Each external dependency is a source of risks. Inventory them:

```
Tier 1 (direct):    HL exchange API
                    HL WebSocket
                    Telegram Bot API
                    SQLite / disk
                    OS / network

Tier 2 (indirect):  HL infrastructure provider
                    DNS resolver
                    Time source (NTP)
                    The supervisor that restarts the bot
                    The monitoring tool that pages the operator
```

For each, ask:
- What if this is unreachable for 1 second / 1 minute / 1 hour?
- What if it returns wrong data?
- What's the manual fallback if it stays broken?

## 5. Operator interview ("3 AM scenarios")

Ask the on-call: "What would you not want to be paged for at 3 AM, and why?"

Their fears point at risks that haven't been written down. Common categories:

- "I wouldn't know how to recover from X" — operational risk + missing runbook
- "I'd have to ssh in and grep logs to even diagnose Y" — observability gap
- "If Z fires, I'd panic and probably make it worse" — playbook gap

Convert each fear to a register entry with status `OPEN`, severity per the rubric, and a fix path that may include "write a runbook for this" or "add a dashboard for this."

## Capturing each entry

When a method surfaces a candidate risk, fill the short form first (master-table row), then the detailed block:

- One-line title that makes sense without context
- File:line citation (use `N/A` honestly if the risk is at a system boundary, not in a specific file)
- Severity per the rubric
- Status (`POTENTIAL` if speculative; `OPEN` if observed)
- A 1-paragraph detailed description with: trigger conditions, downstream impact, mitigation idea

Resist the urge to defer the detailed block "I'll write it later." The context is freshest right now. Even a rough paragraph is more useful than a clean nothing.

## Cross-references

- `structure.md` — what fields each entry has
- `templates/risk_entry_short.md`, `templates/risk_entry_detail.md` — scaffolds
- `lifecycle.md` — what happens to entries over time
