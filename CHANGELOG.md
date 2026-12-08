# Changelog

What became true each day and how it was checked. Product tests haven't run yet; checks are repository and Phase 0 tooling checks. Entries and PR numbers before 9 Dec refer to the earlier history, deleted on 9 Dec.

## Unreleased

### 2026-12-09 — Phase 3 started: v1 data core (synthetic)

- `web/`: TypeScript data core for v1. The release loader validates the three files against their schemas and refuses synthetic data (unless allowed), a released manifest without approval, mixed editions or streams, impossible dates (the approval date too), covered dates without exactly one Tithi record and one paksha, records in declared gaps or outside coverage, overlapping pakshas or sequence numbers out of date order, and items outside their paksha. Lookups by source date and paksha return a reason when data is unavailable; upcoming items also list every unknown stretch passed on the way (before coverage, or a declared gap). Printed IST times convert to the reader's clock through IANA zone names only (fixed offsets such as `+04:00` are refused), labelled Mysuru, only from an approved reading. Codex review findings on PR #1 fixed test-first.
- Release schemas draft 0.1 (`schemas/release_*.schema.json`, ADR-005 proposed) and a synthetic fixture, validated in TypeScript and by `check_docs.py`.
- pnpm 12.26.0 installed; Node 26.14.0 LTS pinned per project (the system Node swap is blocked, O-08).
- Checked: `pnpm -C web test` 66 passed (DST in Stockholm both ways, midnight, +05:45, +14:00, gaps, stream mixing); `pnpm -C web typecheck` exit 0; pytest 70 passed; `check_docs.py` exit 0.

### 2026-12-09 — public repository; weekday status restored

- The repository is public under MIT, restarted as one commit under the owner's GitHub noreply email; the earlier history was moved to a private archive repo, then deleted on the owner's ask. Checked before publishing: the whole history and every PR head had no secrets, source files, extracted rows, family names or billing details.
- GitHub merge commits off (squash and rebase only; AGENTS Git rule).
- SOURCE B.1: the weekday row is again `confirmed (meaning), seen (abbreviations)`; the 8 Dec compression had marked it `confirmed` (Codex review). No other B.1 or B.3 status had changed.
- Checked: `check_docs.py` exit 0; pytest 67 passed.

### 2026-12-08 — pakshas instead of festivals; lean docs

- ADR-002: v1 per paksha with the owner's curated list; no festival concept.
- The owner's list reviewed and synced to the private `pakshas.csv` (189 lines; 93 AI entries parked). SOURCE records `ಹಿಮಂತರ್ತೌ` and items printed once per tradition.
- `.local/` trimmed (636 → 93 MB); Tithi files moved to `.local/tithis/`.
- Docs rewritten short (SPEC 835 → 119 lines, SOURCE 566 → 123), then compressed again with AGENTS and HANDOFF; ADRs cut to the four that stand and renumbered ADR-001…004; `assets/` cut to one banner, redrawn as an animated Tithi phase wheel (checked by rendering it in light and dark mode and at set animation times); merged branches auto-delete.
- MIT License for everything in the repository (AGENTS rule; `check_docs.py` requires `LICENSE`). The publisher's Panchanga isn't in the repository and isn't covered.
- Checked: `check_docs.py` exit 0; pytest 67 passed; checker outputs byte-identical after the move. Markdownlint not run (O-08).

### 2026-12-01 — release split; ಪಕ್ಷ ವಿಶೇಷ candidates; checker fixes

- ADR-001: v1 printed values by source date, v2 exact Tithi end times; Phases 3–4 may start on synthetic data.
- Owner-approved candidate read of every daily page's ಪಕ್ಷ ವಿಶೇಷ table and row items (Copilot PDF 18–25, Claude PDF 26–43), names and dates only, kept privately.
- PR #3: the checker refuses zero-row input and keeps invalid bracket times flagged without deriving them (6 regressions failed first). PR #2 merged with the README banner and architecture diagram.
- Checked: pytest 67 passed; `check_docs.py` exit 0.

### 2026-11-30 — Tithi rows transcribed; rules approved; second pass

- All 385 Tithi rows transcribed privately; `phase0_tithi_checks.py` built test-first checks dates, weekdays, Tithi sequence, marker bands and ghaṭi against brackets. Owner print checks and decisions closed every flag.
- Tithi time rules R-01…R-07 approved by the owner (family elder for R-02, R-03, R-05).
- Independent Codex transcription and local comparison: 71 differences across 67 rows, one settled.
- Checked: pytest 61 passed; offline hash and crop manifest matched.

### 2026-11-29 — name Tithi; notation ledger; lexicon; Git

- Name Tithi chosen; `docs/LEXICON.md` created. Notation ledger rebuilt as a known-vs-confirm checklist; owner answers recorded. Name survey of all 26 daily pages (owner-approved).
- Crops of every daily page for owner review. Folder renamed to `c:\ws\tithi`; legacy `private/` removed.
- Git initialised; private repository `iarjunganesh/tithi` created and pushed (owner-approved).
- Checked: pytest 24 passed; `check_docs.py` PASS including the private-folder check.

### 2026-11-28 — Phase 0 tools; repository layout

- P0-01 done: PDF hash and structure verified offline; inventory and crop tools built test-first on synthetic PDFs.
- Docs consolidated; layout set (root HANDOFF and CHANGELOG, `docs/`, `.local/`, `.tmp/`, `scripts/`, `tests/`). README purpose and Chaitradi months.
- Checked: pytest 18 passed.

## 2.0.0-bootstrap — 2026-11-27

Source-informed specification v2.0, prompt templates, handoff protocol, starter schemas and synthetic fixtures (ChatGPT). No application code or external actions.

## 1.0.0 — conceptual specification

Initial concept.
