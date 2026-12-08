<h1><img width="100%" src="assets/tithi_banner.svg" alt="Tithi · ತಿಥಿ. Our family's Chaitradi Panchanga."></h1>

Private and source-faithful, Tithi takes one trusted traditional almanac and makes it readable in any timezone.

## Why it matters

**What Tithi is it today, where I am?** That is the question this project answers.

For our family the Panchanga is a tradition carried across generations, not just a reference. Each year the Ontikoppal Mysore Panchanga says when a Tithi begins and ends, which Chaitradi month and paksha it is, and which days in each paksha are special (ಪಕ್ಷ ವಿಶೇಷ): Ekadashi, Pradosha, Sankashti, Vratas and the rest. Shraddha and most of these are fixed by month, paksha and Tithi, so the Tithi is the thread that ties them together.

The family is now spread across Mysuru, Dubai and Stockholm. The almanac still arrives as a scanned Kannada PDF, with times in Indian reckoning. Reading its abbreviations and converting each transition to local time by hand is slow and error-prone. It's hardest when a Tithi changes mid-day, or twice on one date.

This project keeps the publisher's values exactly as printed. It then delivers them to each of us in our own time zone, in Kannada and English, with reminders on our phones. The principle: **preserve the tradition, modernise the delivery.**

## ಚೈತ್ರಾದಿ ಮಾಸಗಳು — the Chaitradi months

The traditional section of the Ontikoppal Panchanga follows the Chaitradi reckoning: a lunar (chāndramāna) year of twelve months that begins with Chaitra at Yugadi. Some years add an intercalary (adhika) month, so the app identifies each month instance individually, never by its bare name.

The twelve months, with the Tithis, Nakshatras and other calendar names in Kannada and English, are listed in [`docs/LEXICON.md`](docs/LEXICON.md). The app's own names come from that list once it has been checked against the source.

## How it works

1. **Ingestion (owner, once a year):** compare two independent transcriptions from bounded crops of the native page images. A person reviews every released transition. Cloud processing requires owner approval.
2. **Release:** a verified, versioned JSON dataset with full source provenance. From v2, transitions are stored as UTC instants.
3. **Runtime:** a private bilingual web app with deterministic queries. From v2, a calendar (ICS) export lets phones raise the alerts. No AI at runtime.

The first release (v1) shows each paksha with its ಪಕ್ಷ ವಿಶೇಷ days (Ekadashi, Pradosha, Sankashti with its moonrise, and the rest of the printed list) and each date's printed Tithi, labelled with the printed date. v2 adds the exact Tithi end times in each reader's time zone. The traditional Chaitradi section is the primary stream; Drigganita stays separate. Details are in [`docs/SPEC.md`](docs/SPEC.md).

## Current status

Phase 0 has offline PDF verification, synthetic tests, two private candidate transcriptions of all 385 daily rows and a private paksha list. Owner review is pending. The Phase 3 data core (TypeScript, synthetic data only) is in progress. The verified dataset, web app, calendar export and deployment are planned. Follow the [current review and next steps](HANDOFF.md#next-step) in the handoff.

The planned address is `tithi.arjunganesh.dev`, with `thithi.arjunganesh.dev` redirecting to it.

## Quick start

On Windows use `python`; `python3` may be the Store alias.

```bash
python scripts/ci/check_docs.py
python -m pytest tests -q -p no:cacheprovider --basetemp .tmp/pytest
python scripts/dev/phase0_inventory.py     # needs the private PDF in .local/source/
python scripts/dev/phase0_crops.py         # writes .local/crops/index.html for the owner (rebuild before a print review)
pnpm -C web install && pnpm -C web test    # TypeScript data core (pnpm fetches the pinned Node 26 LTS)
```

## Documentation

| File | Purpose |
|---|---|
| [`HANDOFF.md`](HANDOFF.md) | Current state, next step, decisions, open items, session log |
| [`AGENTS.md`](AGENTS.md) | Rules for every assistant and contributor, commands, repository map |
| [`CHANGELOG.md`](CHANGELOG.md) | What became true and how it was checked |
| [`docs/SPEC.md`](docs/SPEC.md) | Product and system specification |
| [`docs/PLAN.md`](docs/PLAN.md) | Phase gates, task ledger, cost |
| [`docs/SOURCE.md`](docs/SOURCE.md) | Source facts, notation and the approved Tithi time rules |
| [`docs/LEXICON.md`](docs/LEXICON.md) | Calendar names in Kannada and English |
| [`schemas/README.md`](schemas/README.md) | Data contract |

## Limits and disclaimer

- Independent and unofficial; not affiliated with or endorsed by the publisher.
- The source PDF and any extracted data are private and never committed.
- Candidate readings are not religious guidance. Locally correct observances (Vrata, Parana, Muhurtha) are out of scope until their rules are validated.
- Everything in this repository is under the [MIT License](LICENSE). The Panchanga is the publisher's work; it isn't in this repository and isn't covered.
