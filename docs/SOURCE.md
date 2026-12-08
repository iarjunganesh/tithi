# Source: Parabhava 2026–27

Facts about the source, the approved rules for reading it, and open questions. Not a dataset or religious guidance.

## A. Facts

Private file `.local/source/parabhava-2026-27.pdf`, from family circulation. Rights not established (O-01).

| | |
|---|---|
| Edition | Ontikoppal Mysore Panchanga, Sri Parabhava Nama Samvatsara, 19 Mar 2026–6 Apr 2027 |
| SHA-256 | `b0dcfd3c8bd8a5c7fd837a91f4d95a69e88b213e4c45d3cea2a2df14708c46d4` |
| File | 96,624,309 bytes; 116 pages; one JPEG per page; no text layer |
| Daily pages | Printed pp. 16–41 = PDF 18–43 (PDF = printed + 2; check each edition): 26 pages, one paksha each. Drigganita (from p. 44) is separate |
| Note, p. 2 | Traditional pages for ಹಬ್ಬ, ವ್ರತ, ಶ್ರಾದ್ಧ (Surya Siddhanta, Vakya, Aryabhatiya); Drigganita for jataka and muhurtha |
| Clock | IST (R-03); p. 93 lists IST-to-local-mean-time corrections for towns |
| Place | Mysuru (owner assumption; the implied sunrise fits within 0.9 min) |
| Other pages | p. 15 sankramana; pp. 42–43 shraddha; pp. 91–95 coordinates; pp. 96–99 sunrise and sunset |

**Daily page:** a header (samvatsara, ayana, ṛtu, month, paksha, date range; the range is misprinted on pp. 29 and 41, and the rows win). Columns: planet notes; `ತಾ.` date; `ತೇ.`; row text (weekday, Tithi with ghaṭi and bracket, Nakshatra, `ವಾ.`, yoga, karana, items). Right: planet chart, ಪಕ್ಷ ವಿಶೇಷ table, note box. `ಅಧಿಕ ಜ್ಯೇಷ್ಠ` pp. 20–21, `ನಿಜ ಜ್ಯೇಷ್ಠ` pp. 22–23. The last row (7 Apr 2027) is the next year's first day (O-13).

## B. Notation

### B.1 Known notation

**confirmed** = owner or family elder; **seen** = assistant reading, not owner-checked.

| Token | Meaning | Status |
|---|---|---|
| `ತಾ.` | Date column; rows start with the weekday (`ಭಾ.` Sunday, `ಸೋ.`, `ಮಂ.`, `ಬು.`, `ಗು.`, `ಶು.`, `ಶನಿ.`); all 385 match | confirmed (meaning), seen (abbreviations) |
| Tithi names | Short forms `ಪ್ರತಿ`, `ತೃತೀ`, `ಪಂಚ` … (LEXICON); the paksha is only in the header | confirmed |
| `ಬೆ.` / `ಹ.` / `ಸಾ.` / `ರಾ.` | Morning to ~10 a.m. / ~10 a.m.–5 p.m. (`ಹ.12-…` = noon hour) / ~5–6:59 p.m. / 7 p.m.–~4:59 a.m. on the evening's row | confirmed |
| `ಬೆ.ಝಾ` | ~5 a.m. to sunrise, on the previous evening's row | confirmed |
| `( … )` | Marker + clock time in Western digits, `7-22` = 7:22 | confirmed |
| `೧೯-೨೦` before a bracket | Ghaṭi–vighaṭi from sunrise; checks the bracket (R-01) | seen; fits all rows |
| `ಉಪರಿ` | Tithi A until its time, then Tithi B with its own time | confirmed |
| `ದಿನಪೂರ್ತಿ` | Lasts the whole day; ends on the next row. Two spellings (arkavattu, or ರ್ with U+200D) | confirmed |
| `ವಾ.`, `ಸಿ.` | ವಾಕ್ಯ and ಸಿದ್ಧಾಂತ method values; which the family follows is open (N-13) | seen |
| `●`, `○` | Before `ಅಮಾ`, `ಪೂರ್ಣಿ` | seen |
| `[A` … `[E` | The row continues after the same letter elsewhere, often the row above | seen |
| `ವಸಂತರ್ತೌ` … | Header ṛtu in guṇa sandhi (ṛtu + `ಋತೌ`). `ಹಿಮಂತರ್ತೌ` = `ಹೇಮಂತ`; keep as printed | confirmed |

### B.2 Open questions

Answer with `crop_id, <date> row, <column>`.

- **Owner checks:** title-page publisher and dates (C-01); page mapping (C-02); whether p. 96 states IST (C-04); ghaṭi counted from Mysuru sunrise (N-09); adhika-month reading (N-12); the layout above (N-15); reference place in print (N-18).
- **Family elder (N-10, N-13):** which value the family follows (first or `ವಾ.`); what `ಸಿ.-ವಾ. N ತಿಥಿಃ` is for; whether an unqualified item (`ಚಾಂದ್ರ ನೃಸಿಂಹ ಜಯಂತಿ`) is the Smarta one.
- **Notation:** American edition's time basis (C-03); sample tokens `ಹ.2-14`, `ರಾ.8-13` (C-05); repeated, merged or blank rows (N-01, N-11); a marked time over 12 (N-05, none seen); several `ಉಪರಿ` in a row (N-06, seen); which fields have brackets (N-08); seconds, and 24-hour brackets in sankranti notes (N-14); other Tithi abbreviations (N-16); what red marks mean (N-17); LEXICON spellings, `ರಾ`/`ಕೇ` in planet notes (N-19).

### B.3 New tokens

Tokens only, no full rows.

| Token | Where | Best guess | Status |
|---|---|---|---|
| `ತೇ.` | Third column | Day of the solar month | seen |
| `ಸಿ.-ವಾ.` N `ತಿಥಿಃ` (`ತಿಥಿದ್ವಯಂ`, `ಸೌರೇ`) | Row end | Shraddha Tithi by each method (N-13) | seen |
| `ಭು` + pair + bracket | Row end | Astronomical value; not needed | seen |
| `ವಿ.ಶೇ.`, `ಅಮೃ`, `ಪುನರ್ವಿ`, `ಪುನರಮೃ`, `ಅಹಃ` | Mid-row | Day periods; `ಅಹಃ` probably day length | seen |
| `ಅ.ಶೇ.`, `ಆ.ಶೇ.`, `ಅ.ಪ್ರ`, `ಆ.ಪ್ರ`, `ತ್ಯಾಪ್ರ`, `ತ್ಯಾ` | Mid-row | Unknown | seen |
| `ಋ.`, `ವ.` before a planet | Chart | Direct again, retrograde | seen |
| `ತ್ರಿದಿನಸ್ಪೃಕ್`, `ಅವಮಾಹಃ` | Row text | Tithi touching three days; skipped Tithi | seen |
| `ಹರಿವಾಸರ` (… `ರವರೆಗೆ`), `ಏಕಾ-ದ್ವಾದ ಹರಿವಾಸರವಿಲ್ಲ` | Table | Harivasara window; "none this time" | seen |

### B.4 Raw-record rules

- Keep literal Unicode; normalised forms (NFC, digits) are separate fields.
- A parenthesis isn't always a time (`(೪೩)` pontiff numbers); no fixed token count.
- Source date, date anchor, marker, units and precision are separate fields; `null` means unknown, never midnight.
- Arkavattu and visible-ರ್ (U+200D) spellings are one LEXICON entry; matching strips U+200D from name tokens only, never from raw records.

### B.5 Tithi time rules

Approved by the owner 2026-11-30, v1, for this edition's daily pages only; re-check each edition. Main bracket only, not `ವಾ.`.

| Rule | Says | Tests |
|---|---|---|
| R-01 Bracket is the time | The ghaṭi only checks it; on disagreement use the bracket with a "print conflict" note (5 rows, confirmed in print) | `test_ghati_clock_mismatch_is_flagged`, `test_owner_decision_resolves_a_flag_without_changing_the_print` |
| R-02 End time | The printed time is when the Tithi ends | `test_marker_times_map_to_civil_ist` |
| R-03 IST | All printed times are `Asia/Kolkata`; stored UTC, shown in the reader's zone | With the time engine |
| R-04 Marker → date | On row D: `ಬೆ.`, `ಹ.`, `ಸಾ.` on D; `ರಾ.` 7–11 on D, 12 or 1–5 on D+1; `ಬೆ.ಝಾ` on D+1 | `test_marker_times_map_to_civil_ist`, `test_out_of_band_hours_are_flagged` |
| R-05 Whole day | `ದಿನಪೂರ್ತಿ`: ends at the next row's time | Sequence and length checks |
| R-06 Second Tithi | After `ಉಪರಿ`, a second Tithi ends on that row (R-04); after `ಪೂರ್ಣಿ`/`ಅಮಾ`, `ಪ್ರತಿ` starts the new paksha | `test_upari_second_tithi_continues_the_sequence`, `test_purnima_then_krishna_pratipada_is_in_sequence` |
| R-07 Missing marker | A print slip: derive the marker whose band fits (Tithi 19.5–27 h, ghaṭi in line); else the owner decides. Stored as derived (12 Oct 2026 → `ರಾ.`) | `test_unmarked_time_is_flagged_for_review`, `test_owner_decision_supplies_a_missing_marker` |

Not covered: `ವಾ.`, the `ಸಿ.-ವಾ.` Tithi, Nakshatra times, ಪಕ್ಷ ವಿಶೇಷ times (B.6). A new rule needs an ID and version, private evidence, edge-case tests and the owner's approval.

### B.6 Paksha list (ಪಕ್ಷ ವಿಶೇಷ)

- The table is a summary: some items are only in the row text. v1 is the owner's curated list from either place (ADR-002).
- Every paksha has an Ekadashi and a Pradosha; every Krishna paksha a `ಸಂಕಷ್ಟಹರ ಚತುರ್ಥೀ` with moonrise.
- Some items are printed once per tradition, on different days or the same day (30 Apr 2026: `ಚಾಂದ್ರ ನೃಸಿಂಹ ಜಯಂತಿ` and `ಚಾಂದ್ರ ಶ್ರೀ ವೈಷ್ಣವ ನೃಸಿಂಹ ಜಯಂತಿ`). Keep each with its qualifier; never merge by name.
- Times in words are Mysuru IST values: moonrise (`ಚಂದ್ರೋದಯ ರಾತ್ರಿ 9-21 ಘಂ.`), tarpana windows (`ಹಗಲು 3-31 ಘಂಟೆವರೆಗೆ`), Harivasara limits; some have no clock time (`ಸೂರ್ಯಾಸ್ತದ ವರೆಗೆ`, `ಮಧ್ಯಾಹ್ನಾತ್ಪರ`).
- Open: their date rule (proposed as R-04: `ರಾತ್ರಿ 12-00` on row D is 00:00 on D+1).
- Common names can differ from the print (Ganesha Chaturthi = `ವರಸಿದ್ಧಿ ವಿನಾಯಕ ವ್ರತ`); LEXICON maps them.
