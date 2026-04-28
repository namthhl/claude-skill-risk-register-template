# What a Risk Register Is

## Definition

A **risk register** is a living document that catalogues known and speculated failure modes of a long-running system, with their current status, severity, and a fix path (concrete or speculative). It is *not* a bug tracker. It is *not* a postmortem. It is *not* a tech-debt list. Confusing it with any of those defeats the purpose.

## The three documents

| Tool | What it tracks | Update rhythm | Lifespan of an entry |
|---|---|---|---|
| **Issue tracker** (GitHub Issues, Linear) | actionable bugs and features | opened/closed per piece of work | days to weeks |
| **Postmortem** | one specific incident | written once, archived | indefinite, rarely revised |
| **Risk register** | the system's known + speculated failure landscape | continuously, post-incident, per PR, on cadence | persists until the failure mode is irrelevant (code retired) |

A bug becomes an issue when someone is fixing it. A risk lives in the register from "we know this could happen" through "we observed it and decided not to fix" to "the relevant code is gone, retire it." A single failure mode might generate multiple issues over time but stays as one entry in the register.

## Why "living"

Two failure modes for the document itself:

- **Static document rot**: the register was written once, six months ago. The system has changed five times since. No one knows which entries are still real. Every reader treats it as historical curiosity, not a tool. The register is dead.
- **Issue-tracker reincarnation**: the register is just a list of bugs you happened to write down somewhere else. Once the bug is fixed, the entry vanishes. The register loses its memory of "we used to have this problem and here's why it can't recur." New team members hit the same trap.

A living register is reviewed on cadence, statuses transition explicitly, retired entries leave breadcrumbs, and the changelog records who reviewed what when. See `lifecycle.md`.

## The three audiences

A good register serves three readers; if it fails any of them, it's only doing a third of its job.

1. **The developer mid-task.** They search the register before writing risky code: "has anyone documented what happens when the network partitions during a rebalance?" The register pays back the time spent maintaining it by warning people away from known minefields.
2. **The reviewer on a PR.** They scan related risk IDs cited in the PR description, verify the code change accounts for them, and surface any new risks the change introduces.
3. **The on-call operator at 3 AM.** They grep the register for the symptom they're seeing right now: "drawdown guard tripped on a vault wallet." A matching entry tells them whether this is known, what the workaround is, and whether to wake the dev.

A register that only serves audience 1 (devs reading at write-time) misses the operational value. One that only logs incidents (audience 3) becomes a postmortem archive without forward guidance.

## When a register is worth the effort

Build one when:

- The system runs continuously (bot, service, daemon — not a script).
- It has stateful interactions with external systems whose failure modes you don't fully control (exchanges, payment networks, blockchains, third-party APIs).
- Multiple people work on it, or one person works on it across enough time that they'll forget context.
- An incident has real cost — financial loss, data loss, regulatory exposure, customer-visible breakage.

Skip it when:

- The code is a one-shot script that runs and exits.
- The system has no stateful long-running interactions.
- You're prototyping and the architecture will change next week.
- The team is one person who deeply remembers everything (this never lasts).

## Cross-references

- `structure.md` — the format the register uses
- `lifecycle.md` — how to keep it alive
- `extraction.md` — how to fill it
