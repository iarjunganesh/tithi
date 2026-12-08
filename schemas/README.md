# Data contract (v0.1 draft)

`observation.schema.json` and `transition.schema.json` are Draft 2020-12 starter schemas, not production interfaces. Schema validity never proves source correctness. Any schema change needs a decision in `HANDOFF.md`, a version bump and fixtures in both Python and TypeScript. The v1 release schemas (`release_manifest`, `release_pakshas`, `release_tithis`, draft 0.1, ADR-005 proposed) hold the manifest, the pakshas with their items, and the printed Tithi per source date. The edition and interval schemas wait; the starter observation schema still names the paksha items `OBSERVANCE`.

## Entities

- **Edition:** source ID, SHA-256, pages, coverage, method and notation versions, provenance and rights status.
- **Raw observation:** source row date and context, stream, optional method qualifier (`ವಾ.`, `ಸಿ.`), the literal printed text, PDF and printed page, crop box and hashes, pass and reader. No UTC.
- **Reviewed observation:** an append-only approval or correction linked to raw IDs, with reviewer, evidence and reason. Agreement between passes is not approval.
- **Paksha:** edition, sequence (1–26), the printed header (samvatsara, ayana, ṛtu, month with any ಅಧಿಕ/ನಿಜ label, paksha) and its source dates.
- **Paksha item (ಪಕ್ಷ ವಿಶೇಷ):** paksha, source date, where printed (table or row), literal text, any printed time as written (IST) and its approved interpretation, review status. Never moved to another civil date implicitly.
- **Transition (v2):** stable ID that survives corrections, stream, dimension, from/to IDs (`TITHI:SHUKLA:11`), UTC instant and printed precision, source observation IDs, rule ID and version, verification status, revision.
- **Interval (v2):** `[start, end)` derived from adjacent verified transitions; gaps and open ends explicit.
- **Release:** manifest with release ID, hashes, schema, rule and lexicon versions, coverage per stream and dimension, gaps, approval and limitations.

## Invariants

- `../data/fixtures/` holds synthetic records only; the release builder rejects `synthetic` status.
- A released record needs approved rules, review proof, a resolved source date and timezone, correct precision and declared coverage. Unresolved candidates stay in review data.
- A Tithi's end is its successor's start, at the same instant. A local-day query converts both local midnights to UTC separately and filters `start <= instant < end`.
- Calendar UIDs are stable per logical event, never per timestamp; corrections bump `SEQUENCE`.
- The runtime refuses a v1 release unless every covered date has exactly one Tithi record and one paksha, nothing sits in a declared gap or outside coverage, items lie inside their paksha, and the status isn't `synthetic` (tests may allow it). A printed time reaches the reader's clock only through its approved `ist` reading.
- The API returns only approved fields, with coverage and warnings, and "unavailable" for unknown state. Never raw images, extraction responses or reviewer identities.
