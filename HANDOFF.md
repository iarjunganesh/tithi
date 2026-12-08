# Tithi handoff

Read [AGENTS.md](AGENTS.md), then this file. Run the check below and continue from **Next step**. Before stopping, update Current state, Next step and Session log: replace, don't append (Git keeps history). Public-safe state only.

Prompt for any assistant:

```text
Read AGENTS.md and HANDOFF.md. Run the start-of-session check, report and fix any doc that no longer matches, then continue from Next step. Before stopping, update Current state, Next step and the Session log.
```

## Start-of-session check

1. `git status --short --branch`, `git log --oneline -5`, `git fetch --prune`, `gh pr list --state all --limit 5`; compare with Current state.
2. `CHANGELOG.md` since the last session-log entry; nothing older contradicts it.
3. `python scripts/ci/check_docs.py`; `python -m pytest tests -q -p no:cacheprovider --basetemp .tmp/pytest`.
4. Source work only: `python scripts/dev/phase0_inventory.py` → `hash_match: true`.

## Current state — 9 December 2026

- **Phase 0 gate** pending; no app yet ([PLAN](docs/PLAN.md#task-ledger)). Scope: ADR-001, ADR-002.
- **Paksha list (private):** done for v1. The owner's 189 lines (`.local/manually-written-tithis.txt`, the master) are synced to `.local/pakshas/pakshas.csv`; 93 AI table entries are parked (`parked.md`).
- **Tithi rows (private):** 385 rows, two passes, in `.local/tithis/`. Rules R-01…R-07 approved. Checker clean (`rows=385 flags=0 resolved=8`); 70 pass differences open (O-14).
- **Repository:** public `iarjunganesh/tithi` (MIT), restarted on 9 Dec as one commit under the owner's GitHub noreply email. The earlier history, PRs #1–#6 and their reviews were deleted with the private archive repo (owner, 9 Dec). GitHub allows only squash and rebase merges; branches auto-delete on merge.

## Next step

**Owner:**

1. **Processing path for next year (ADR-003):** keep the cloud proposal, or switch to local open-source models with in-session reading as the fallback (needs lifting the "no Tesseract or local GPU" rule for ingestion).
2. **Phase 3:** confirm the v1 data core (source-date and paksha lookups with coverage states) and install Node 24 LTS and pnpm, or let the assistant (O-08).
3. **Family elder (N-13).** Later: O-14 print review, O-12, O-13, the v1 questions in SPEC §1.

**Assistant:** after 2, start Phase 3 on synthetic data; after 1, if local, test open models on this year's pages against the reviewed rows; add English names for the owner's list to `docs/LEXICON.md`. Stop at the Phase 0 gate.

## Decisions

| ID | Status | Decision |
|---|---|---|
| ADR-001 | Accepted | v1: printed values by source date. v2: exact Tithi end times and alerts. Phases 3–4 may start on synthetic data |
| ADR-002 | Accepted | v1 per paksha: header and the owner's curated list; other printed items parked. IST times as printed plus the reader's clock (Mysuru). No festival concept |
| ADR-003 | Proposed | Processing: two cloud passes on existing credits (Azure OpenAI, Bedrock). Owner wants no spend; local open-source alternative proposed 8 Dec |
| ADR-004 | Proposed | Vercel Hobby; Google sign-in with a server-side allowlist; no database |

Renumbered on 8 Dec (were ADR-016, -017, -009, -010). The earlier ADRs became AGENTS rules, were done or were superseded; their text was deleted with the old history.

## Approval ledger

- **Scans:** assistants never open scans or crops, except these finished tasks: name survey of PDF 18–43 and p. 93 (29 Nov); Tithi rows of PDF 18–43, plus a blind Codex second pass (30 Nov); ಪಕ್ಷ ವಿಶೇಷ names and dates (1 Dec; Copilot 18–25, Anthropic 26–43).
- **Done:** repository made public (owner, 9 Dec): code and docs only, no source data.
- **Pending:** any cloud upload; sharing with family; publishing data; deploying.
- **Git:** each commit and push on the owner's ask; owner authorship only, with the GitHub noreply email.

## Open items

- **O-01** Rights for cloud processing and family sharing.
- **O-02** Rules still open: the `ವಾ.` value; dates for ಪಕ್ಷ ವಿಶೇಷ times (SOURCE B.2, B.6).
- **O-03** Measured accuracy on a reviewed sample.
- **O-04** Credit eligibility unverified (only matters if ADR-003 stays).
- **O-08** Node is v27 alpha; Phase 3 needs Node 24 LTS and pnpm.
- **O-10** PyMuPDF (AGPL; local Phase 0 tools only) or `pypdf` (BSD). The owner wants everything MIT; confirm the swap in Phase 1.
- **O-11** README verse only from a cited source.
- **O-12** Phone delivery. Proposal: home-screen web app, then per-person calendar links.
- **O-13** The 7 Apr 2027 row (next year's first day): how to show it. The owner reads it as Pratipada and Ugadi.
- **O-14** 70 differences between the two Tithi passes (10 ghaṭi, 60 `ವಾ.`).
- **O-15** Checker: rulings keyed by date, slot and kind rather than value; no page-set or date-bound check; exits 0 with open flags. Fix before it gates a release.

## Session log

### 9 December 2026 (Claude)

- Codex review on PR #5 (P1, valid): the compression had marked the SOURCE B.1 weekday row `confirmed`; the abbreviations were only `seen`. Restored `confirmed (meaning), seen (abbreviations)`; no other B.1 or B.3 status had changed. Merged as PR #6.
- Made public on the owner's ask. Audit of the whole history and every PR head: no secrets, source files, extracted rows, family names or billing; the owner's personal email was on every commit. So the old repo was renamed `tithi-archive` (private) and a new public `tithi` holds one commit under the GitHub noreply email (also set as this checkout's `user.email`). Merge commits off; branches auto-delete. The archive was then deleted on the owner's ask.
- Checks: `check_docs.py` exit 0; pytest 67 passed.

### 8 December 2026 (Claude)

- Festivals dropped for pakshas (ADR-002). The owner's list was reviewed against the AI readings and synced; nothing open on it.
- `.local/` trimmed to essentials; Tithi files now in `.local/tithis/`. Docs cut short; PR #4 merged; merged branches auto-delete. ADRs compressed to the four that still stand and renumbered ADR-001…004; SOURCE, SPEC and AGENTS compressed (same rules, section numbers kept); `assets/` cut to one banner, now a Tithi phase wheel (30 moons, Kannada names, a black-and-white centre moon cycling its phases with a highlight stepping one Tithi every 1.5 s; still for reduced motion). Everything in the repository is MIT (owner, 8 Dec).
- Checks: `check_docs.py` exit 0; pytest 67 passed; checker outputs byte-identical after the folder move. Markdownlint NOT_RUN (O-08).
