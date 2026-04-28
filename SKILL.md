---
name: risk-register-template
description: Production-tested methodology, scaffolds, and lint helpers for building and maintaining a living risk register — a document that tracks known and speculated failure modes for a long-running system, with status, severity, code citations, and review cadence. Use whenever the user is building a risk register, doing risk analysis, asking "what could go wrong with X", running a postmortem follow-up, doing pre-launch / pre-merge readiness checks, or working on any markdown file ending in `_risks.md` / `risk_register.md`. Also trigger when the user describes symptoms of an unmaintained register: "register is stale", "we keep hitting the same incidents", "no one knows what's documented", "every incident is a surprise". Bundles: a 7-layer + 3-source taxonomy, status state machine (DONE/OPEN/POTENTIAL/RETIRED/by-design), severity rubric distinct from priority, a master-table + detailed-section two-tier format, ID scheme with sub-letter convention for variants, review cadence rules, brainstorm extraction prompts, an anti-patterns checklist, plus three drop-in markdown templates and Python lint helpers (validate, count, generate-id, sync-master-with-detail). Bilingual heading conventions (Layer N / Tầng N) so the same register reads naturally in both English and Vietnamese contexts. Trigger this skill even when the user only says "tôi muốn track risks" or "let's audit risks for X" without explicitly naming "register" — the methodology applies the moment a system has known failure modes worth documenting.
---

# Risk Register Template

Methodology + scaffolds for living risk registers. Domain-agnostic — applies to any long-running system with known failure modes (trading bots, payment systems, infra services, exchange clients). Bilingual headings supported.

## How to use this skill

1. Decide what the user is doing — **building**, **adding to**, **reviewing**, or **understanding** a risk register. Each path loads different references.
2. For new register: load `methodology.md` + `structure.md` + `templates/risk_register.md`.
3. For new entries: load `extraction.md` + `templates/risk_entry_short.md` + `templates/risk_entry_detail.md`.
4. For periodic review: load `lifecycle.md` + run `scripts/risk_helpers.py::validate_register`.
5. For "what's wrong with X" exploration: load `extraction.md` brainstorm prompts.
6. Always cross-check work against `references/anti_patterns.md`.

## Workflow index

| User intent | Read first | Helper |
|---|---|---|
| "I want to start tracking risks for X" | `methodology.md` + `structure.md` | `templates/risk_register.md` |
| "Add a risk I just found" | `templates/risk_entry_short.md` + `templates/risk_entry_detail.md` | `next_risk_id`, `sync_master_with_detail` |
| "Review the existing register" | `lifecycle.md` | `validate_register`, `count_by_*`, `mark_review` |
| "We had an incident, what now?" | `extraction.md` § post-incident | — |
| "Brainstorm failure modes" | `extraction.md` § brainstorm | — |
| "Is this register healthy?" | `anti_patterns.md` + `lifecycle.md` | `validate_register`, `count_by_severity` |

## Reference modules

- `references/methodology.md` — what a risk register IS (and isn't), 3 audiences, vs. issue tracker / postmortem / tech-debt list.
- `references/structure.md` — layer/source taxonomy, ID scheme with sub-letter convention, status state machine, severity rubric (severity ≠ priority).
- `references/extraction.md` — 5 ways to populate the register (post-incident, code review prompts, brainstorm checklists, adjacent system audit, operator interview).
- `references/lifecycle.md` — review cadence (per-incident / per-PR / quarterly), status transitions, retirement criteria, changelog discipline.
- `references/two_tier_format.md` — master table + grouped detailed sections; why both tiers; sync rules.
- `references/examples.md` — abridged real entries showing each pattern (DONE, OPEN, OPEN by design, POTENTIAL, with sub-letter variants).
- `references/anti_patterns.md` — 15+ common mistakes that cause registers to rot or mislead.

## Templates

- `templates/risk_register.md` — full file scaffold (frontmatter, master table, layer sections, changelog).
- `templates/risk_entry_short.md` — one row for the master table.
- `templates/risk_entry_detail.md` — detailed grouped-section block.

All templates use `<placeholder>` markers and bilingual headings (`Layer N / Tầng N — <Name>`) so registers read naturally in both English and Vietnamese contexts.

## Helpers

`scripts/risk_helpers.py` — stdlib-only Python. Drop into any project's `scripts/` or `tools/` directory. Functions:

- `parse_register(path)` — markdown → structured `RegisterDoc`
- `validate_register(doc)` — lint: ID uniqueness, status valid, severity valid, file:line format, master↔detail consistency
- `count_by_status(doc)` / `count_by_layer(doc)` / `count_by_severity(doc)` — distribution stats
- `next_risk_id(doc, layer)` — generate next ID following the project's scheme (handles sub-letter logic)
- `sync_master_with_detail(doc)` — verify every master row has a matching detailed section
- `mark_review(path, reviewer, summary)` — append a Changelog entry dated today
- `dump_summary(doc)` — markdown summary of distributions

`scripts/verify_template_completeness.py` — self-test: fills the templates with sample data, parses, validates, asserts round-trip works. Run this after editing templates.

## Boundaries with related skills

- `engineering:incident-response` (built-in) — single-incident postmortem; this skill handles the multi-incident living register that postmortems feed into.
- `engineering:tech-debt` (built-in) — code-quality backlog; this skill handles failure-mode tracking, which is orthogonal.
- `hl-perps-primitives` / `ws-resilience-pattern` (sibling skills) — domain knowledge content; this skill is the meta-tool used to *document* such risks for any domain.

## When NOT to trigger this skill

- One-off bug discussion → use the issue tracker.
- A specific incident in progress → use `engineering:incident-response` first; this skill comes after.
- Library / one-shot script with no runtime state → not enough surface area to need a register.
- Threat modeling for security (STRIDE, PASTA) → different methodology with different artifacts.

## Bilingual conventions

Templates and examples use both English and Vietnamese heading forms where helpful:

- `## Layer 1 / Tầng 1 — <name>` (heading)
- `Status: DONE (đã xử lý) / OPEN (chưa fix) / POTENTIAL (chưa quan sát)` (taxonomy with hints)

The validator accepts either form. Pick one in your project and stay consistent — mixing within a single register confuses readers more than it helps.
