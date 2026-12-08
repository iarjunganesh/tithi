# Tithi — specification

Source: Ontikoppal Mysore Panchanga (ಒಂಟಿಕೊಪ್ಪಲ್ ಮೈಸೂರು ಪಂಚಾಂಗ), traditional Chaitradi section; first edition Parabhava 2026–27 ([SOURCE](SOURCE.md)). For the owner and invited family in Mysuru, Dubai, Stockholm and elsewhere, in Kannada and English, at `tithi.arjunganesh.dev`. Phase 0 gate pending; Phase 3 data core in progress on synthetic data.

**Principle: preserve the tradition, modernise the delivery.** Show what the almanac prints, labelled with its source date; never substitute another calendar or a recalculated value.

## 1. Releases

- **v1** (ADR-001, ADR-002): each paksha's header (samvatsara, ayana, ṛtu, month, paksha) and the owner's curated ಪಕ್ಷ ವಿಶೇಷ list; each source date's printed Tithi. Printed IST times are shown as printed plus the reader's clock, labelled Mysuru. No festival concept; other printed items are parked.
- **v2:** exact Tithi end times (R-01…R-07): UTC instants, local times, current Tithi, next transition, countdown, calendar alerts.
- **Later, each approved separately:** Nakshatra, Yoga, Karana; Drigganita; local observances; feeds, push, native apps.

**Not goals:** replacing the publisher's method; deciding a local Vrata, Parana or Muhurtha; publishing the PDF or data; astrology; a public service; runtime AI.

**Open v1 questions (owner):**

- How `ಉಪರಿ` and `ದಿನಪೂರ್ತಿ` rows are shown.
- Which source date is "today" in each zone (proposal: the one equal to the reader's local date).
- Whether v1 exports paksha items to a calendar.
- Items timed after midnight, and the date rule for ಪಕ್ಷ ವಿಶೇಷ times (SOURCE B.6).
- Showing each paksha's Purnima or Amavasya from the Tithi rows (proposed).

## 2. Pages

| Route | Purpose |
|---|---|
| `/` | Today: source date, printed Tithi, current paksha and its next items |
| `/paksha` | The 26 pakshas, each with header and items |
| `/calendar` | Browse source dates |
| `/settings` | Language, timezone, 12/24-hour |
| `/about` | Source, method, privacy, limits |
| `/api/v1/…` | Authenticated read-only data (v2 adds transitions and `calendar.ics`) |

## 3. Display

- Every value shows its source date, edition and coverage; missing or unverified means "unavailable", never a guess.
- Kannada, English or both; the printed Kannada stays in the provenance.
- Device timezone with manual override; label the zone and its actual offset; never a hardcoded offset.
- A moonrise or sunset-based time is never presented as the reader's own; its reader-clock equivalent is labelled Mysuru.
- Where the ghaṭi disagrees with the bracket, show the bracket with a "print conflict" note (R-01).
- Accessible, mobile-first, Kannada-capable fonts; never colour alone.

## 4. Time

Published value, normalised UTC instant (by an approved rule, v2) and local observance (out of scope) are never mixed.

- Printed times are IST (R-03). Store UTC; display with IANA zones.
- Keep printed date, source date, UTC instant, local date and an item's published date apart.
- Half-open intervals. A local day runs midnight to midnight (23 or 25 h on DST days).
- Never assume one Tithi per day. Starts come only from verified previous ends; gaps stay explicit; no precision beyond the printed minute.
- The traditional stream and Drigganita never merge; `ವಾ.` and `ಸಿ.` values stay separate.

## 5. Architecture

- **Ingestion** (owner, once a year): Python, Pydantic, uv. Crop, read twice independently, reconcile, owner-review every released value, write an immutable versioned JSON release with a manifest. Processing path: ADR-003 (open).
- **Runtime:** private Next.js app (TypeScript, pnpm) on Vercel Hobby (ADR-004, proposed), reading the release server-side. Deterministic, no database, no AI.
- **Release (proposed, ADR-005):** `<edition>/<revision>/` with `manifest.json`, `tithis.json`, `pakshas.json` (schemas `schemas/release_*.schema.json`, draft 0.1), later `lexicon.json`, and `transitions.json` from v2. The manifest records coverage, gaps, hashes, rule versions and approval.
- **Records:** stable IDs (`TITHI:SHUKLA:11`) with raw printed text, PDF and printed page, source date, rule IDs and review status. Only owner-reviewed records are released; corrections keep the ID and bump the revision.
- JSON Schemas and synthetic fixtures (`schemas/`, `data/fixtures/`) are validated in Python and TypeScript.

## 6. Calendar (v2)

- RFC 5545 with UTC times, stable UIDs and `SEQUENCE`, in a dedicated "Tithi — ತಿಥಿ" calendar marked free. One event per transition, no duplicate alarms, no alerts from unverified coverage.
- Phones raise the alerts. Test on real devices: import vs subscription, travel, DST, midnight, reimport after a correction. Per-person links later (O-12).

## 7. Security and privacy

- PDF, crops, rows and releases stay in `.local/`, never in Git, client bundles, CI or logs.
- Google sign-in with a server-side allowlist on every request (ADR-004); no self-registration; private, no-store responses; test direct routes and revoked users.
- Rights are not established (O-01): processing off the owner's machine, family sharing and deployment each need approval.
- Unofficial; attribute the publisher; no identities or keys in examples.

## 8. Hosting

- `tithi.arjunganesh.dev` on the Vercel account that owns `arjunganesh.dev` (no DNS change); `thithi.arjunganesh.dev` redirects permanently. Don't touch the apex or the portfolio.
- Hosting 0 SEK/month (`docs/PLAN.md`). CI from Phase 6, synthetic data only.

## 9. Done and verification

- **v1:** paksha list and printed Tithi owner-reviewed with provenance; paksha view and date browser in both languages with coverage states; IST times with the Mysuru-labelled reader time; auth and privacy tests pass before family is invited; deployed with the redirect.
- **v2:** verified Tithi end-time timeline; current Tithi, next transition and countdown correct in Stockholm, Dubai and Mysuru, including DST and midnight; calendar export with one real-device alert test.
- **Release gates:** every released value owner-reviewed; schema and time checks pass; no masked gaps; hashes and approval recorded; previous release kept for rollback.
- **Tests:** Kannada digits; marker rollover; zero or two transitions in a day; Stockholm DST (29 Mar 2026: 23 h; 25 Oct 2026: 25 h); Kolkata, Dubai and a +05:45 zone; invalid input; revoked access; calendar syntax.
- Two agreeing transcriptions are a signal, not proof.

## 10. Each new edition

Hash the PDF; check the page mapping and notation; re-approve the rules; read, reconcile, review; check continuity with the previous edition; release, keeping the old one. If no edition arrives, coverage expires and alerts stop. Never extrapolate.
