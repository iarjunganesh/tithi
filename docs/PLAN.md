# Tithi plan

Phase 0, gate not approved. Phases 3–4 may begin on synthetic data (ADR-001). Live state and next step: `HANDOFF.md`.

**Rules:** one task at a time; the owner approves every phase boundary; no real cloud or API calls, publishing or deployment without the owner's approval; if blocked, record it and do only safe in-phase work. Real source data reaches the app only through an approved Phase 2 release. Statuses: TODO, IN_PROGRESS, BLOCKED, DONE (DONE needs evidence in `CHANGELOG.md`).

## Phases

| Phase | Work | Exit gate (owner) |
|---|---|---|
| 0 Source | Inventory and hash; notation rules (`docs/SOURCE.md`); rights, provider and budget decision; reviewed sample | Rules verified for the declared scope; accuracy, coverage and effort measured |
| 1 Extraction | Reproducible Python intake (uv), crops with provenance, strict raw schema, two independent passes; cloud off by default | Every row accounted for; raw readings saved privately; failure cases tested |
| 2 Validation | Reconciliation, owner review with an append-only audit, approved parsers, immutable release and manifest | Every released value owner-approved; no masked gaps; rollback works |
| 3 Data core | TypeScript queries: source-date and paksha lookup, coverage and unavailable states; for v2, intervals, local-day bounds, DST | Synthetic fixtures pass, including DST, midnight, gaps and no stream mixing |
| 4 Web | Next.js, Kannada/English, paksha view, date browser, timezone handling, Google allowlist, server-only data | Local end-to-end incl. auth and revocation, direct routes, cache headers, mobile layout |
| 5 Calendar (v2) | RFC 5545 export, stable UIDs, opt-in alarms, real-device tests | Device results recorded; no unverified alerts |
| 6 Deployment | Rights and hosting review, CI, private release injection, auth on all domains, DNS and rollback | Owner approves production; smoke tests pass |

For v1, Phase 3 needs only the source-date and paksha lookups with coverage states (proposed, to confirm). Nakshatra, Drigganita, local observances and push each need separate approval. If a gate fails, narrow coverage or stop; never invent data.

## Task ledger

| ID | Task | Status | Notes |
|---|---|---|---|
| P0-01 | Source inventory and hash | DONE (2026-11-28) | Hash matched |
| P0-02 | Notation ledger | BLOCKED (owner) | R-01…R-07 approved 2026-11-30. Open: SOURCE B.2 questions, N-13 (family elder) |
| P0-03 | Rights, provider, budget | BLOCKED (owner) | Approval, or the offline-only path (ADR-003/004 proposed) |
| P0-04 | Reviewed sample | IN_PROGRESS (owner) | Two passes of all 385 Tithi rows; 70 differences to settle (O-14). Paksha list in review (`.local/pakshas/`). Owner decides whether the offline work replaces the cloud pilot |
| P1-01 | Python intake, crops, cache | TODO | |
| P1-02 | Independent passes | TODO | |
| P2-01 | Review workflow and parsers | TODO | |
| P2-02 | Release manifest and gates | TODO | |
| P3-01 | TypeScript data core | IN_PROGRESS | v1 on synthetic data in `web/`: release loader, date and paksha lookups, reader clock (ADR-005 proposed) |
| P4-01 | Local web app and family auth | TODO | |
| P5-01 | Calendar export and device tests | TODO | v2 |
| P6-01 | Private deployment | TODO | |

## Cost

Funding: existing cloud credits, no new spend (owner decision); details in private `.local/billing.md`.

- Hosting: 0 SEK/month (Vercel Hobby, Google sign-in, public GitHub repo without data, JSON without a database, calendar files with phone alerts, existing subdomain).
- Cloud extraction, if approved: about 25 SEK for a 4-page pilot (cap 50 SEK) and 60–95 SEK for a full edition with two passes (prices fetched 2026-11-28; recheck before any run). Watch reasoning tokens.
- Offline path: 0 SEK, about 6–10 owner-hours a year.
