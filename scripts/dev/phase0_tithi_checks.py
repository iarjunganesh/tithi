"""Consistency checks for privately transcribed Tithi rows (Phase 0, offline).

Reads the per-page CSVs in ``.local/tithis/pages/`` and writes, under ``.local/tithis/`` only:

- ``tithi-rows.csv``: every row with candidate IST end times and the sunrise each ghaṭi value implies;
- ``check-report.md``: rows that need the owner's review.

The checks only flag rows; they never change a transcribed value. The time rules are R-01, R-02 and
R-04…R-06 v1 in docs/SOURCE.md B.5 (approved 2026-11-30). R-07's derivation isn't implemented, so an unmarked
bracket needs an owner decision. The transcribed values and derived times stay candidates until review.

    python scripts/dev/phase0_tithi_checks.py
"""
from __future__ import annotations

import csv
import statistics
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from phase0_inventory import ROOT, ensure_private_path  # noqa: E402

DEFAULT_IN = ROOT / ".local" / "tithis" / "pages"
DEFAULT_OUT = ROOT / ".local" / "tithis"

KANNADA_DIGITS = str.maketrans("೦೧೨೩೪೫೬೭೮೯", "0123456789")
FULL_DAY = {"ದಿನಪೂರ್ತಿ", "ದಿನಪೂರ‍್ತಿ"}

# Printed short forms -> position 1..15 within a paksha (ಪೂರ್ಣಿ and ಅಮಾ are both 15).
TITHI_INDEX = {
    "ಪ್ರತಿ": 1, "ದ್ವಿತೀ": 2, "ದ್ವಿತಿ": 2, "ತೃತೀ": 3, "ಚತುರ್ಥೀ": 4, "ಚತುರ್ಥಿ": 4, "ಪಂಚ": 5,
    "ಷಷ್ಠೀ": 6, "ಷಷ್ಠಿ": 6, "ಸಪ್ತ": 7, "ಅಷ್ಟ": 8, "ನವ": 9, "ದಶ": 10, "ಏಕಾ": 11, "ದ್ವಾದ": 12,
    "ದ್ವಾ": 12, "ತ್ರಯೋ": 13, "ಚತುರ್ದ": 14, "ಪೂರ್ಣಿ": 15, "ಅಮಾ": 15,
}
WEEKDAY = {"ಸೋ": 0, "ಮಂ": 1, "ಬು": 2, "ಗು": 3, "ಶು": 4, "ಶನಿ": 5, "ಭಾ": 6}

# Hours (printed 12-hour clock) seen with each marker on printed pp. 16–41; owner-confirmed as bands.
BANDS = {
    "ಬೆ.": {5, 6, 7, 8, 9, 10},
    "ಹ.": {10, 11, 12, 1, 2, 3, 4, 5},
    "ಸಾ.": {5, 6, 7},
    "ರಾ.": {7, 8, 9, 10, 11, 12, 1, 2, 3, 4, 5},
    "ಬೆ.ಝಾ": {4, 5, 6},
}
MARKERS = ("ಬೆ.ಝಾ", "ಬೆ.", "ಹ.", "ಸಾ.", "ರಾ.")

SUNRISE_TOLERANCE_MIN = 4.0
TITHI_HOURS = (19.5, 27.0)


def parse_number(text: str) -> int:
    return int(text.strip().translate(KANNADA_DIGITS))


def parse_ghati(text: str) -> float:
    """``೧೯-೨೦`` -> minutes after sunrise (1 ghaṭi = 24 min, 1 vighaṭi = 24 s)."""
    ghati, vighati = text.split("-")
    return parse_number(ghati) * 24 + parse_number(vighati) * 0.4


def parse_clock(token: str):
    """``ಹ.2-14`` -> (marker, hour, minute); ``None`` for a whole-day entry."""
    token = token.strip()
    if token in FULL_DAY:
        return None
    marker = ""
    for candidate in MARKERS:
        if token.startswith(candidate):
            marker = candidate
            token = token[len(candidate):]
            break
    token = token.lstrip(". ")
    hour, minute = token.split("-")
    return marker, parse_number(hour), parse_number(minute)


def civil_end(row_date: date, marker: str, hour: int, minute: int):
    """IST civil end time for a printed marker time on the row dated ``row_date`` (R-04 v1)."""
    day = datetime(row_date.year, row_date.month, row_date.day)
    if marker == "ಬೆ.":
        return day.replace(hour=hour, minute=minute)
    if marker == "ಹ.":
        h = hour if hour >= 10 else hour + 12
        return day.replace(hour=h, minute=minute)
    if marker == "ಸಾ.":
        return day.replace(hour=hour + 12, minute=minute)
    if marker == "ರಾ.":
        if hour == 12:
            return day + timedelta(days=1, minutes=minute)
        if hour <= 5:
            return day + timedelta(days=1, hours=hour, minutes=minute)
        return day.replace(hour=hour + 12, minute=minute)
    if marker == "ಬೆ.ಝಾ":
        return day + timedelta(days=1, hours=hour, minutes=minute)
    return None


def in_band(marker: str, hour: int) -> bool:
    return hour in BANDS.get(marker, set())


def _tithi(name: str):
    # ZWJ only changes how ರ್ is drawn (docs/LEXICON.md, spelling variants); ○/● mark the row.
    for mark in ("‍", "○", "●"):
        name = name.replace(mark, "")
    return TITHI_INDEX.get(name.strip())


def _flag(flags, row, kind, detail):
    slot = detail.split(" ", 1)[0] if detail[:2] in ("t1", "t2") else ""
    flags.append({"pdf": row["pdf"], "row_date": row["row_date"], "kind": kind, "slot": slot,
                  "detail": detail})


def check_rows(rows: list[dict], decisions: list[dict] | None = None) -> dict:
    """Flag inconsistencies. ``decisions`` are the owner's recorded rulings (row_date, slot, kind,
    marker, decision): a matching flag moves to ``resolved``, and a decision's ``marker`` is used for
    a bracket printed without one. Printed values are never changed."""
    decisions = decisions or []
    supplied = {(d["row_date"], d["slot"]): d["marker"] for d in decisions
                if d.get("kind") == "no_marker" and d.get("marker")}
    flags: list[dict] = []
    events = []  # (row, slot, end datetime, implied sunrise minutes)
    expected = None
    previous_date = None
    for row in rows:
        d = date.fromisoformat(row["row_date"])
        if previous_date and d != previous_date + timedelta(days=1):
            _flag(flags, row, "date_sequence", f"follows {previous_date.isoformat()}")
        previous_date = d
        wd = WEEKDAY.get(row["weekday"].replace(".", "").strip())
        if wd != d.weekday():
            _flag(flags, row, "weekday", f"printed {row['weekday']}")

        cumulative = 0.0
        for slot in ("t1", "t2"):
            name = row[f"{slot}_name"].strip()
            if not name:
                continue
            index = _tithi(name)
            if index is None:
                _flag(flags, row, "tithi_name", f"{slot} {name!r} not in the lexicon")
            elif expected is not None and index != expected:
                _flag(flags, row, "tithi_sequence", f"{slot} {name}, expected position {expected}")
            clock = parse_clock(row[f"{slot}_time"])
            ghati = row[f"{slot}_ghati"].strip()
            cumulative += parse_ghati(ghati) if ghati else 0.0
            if clock is None:
                expected = index
                continue
            expected = None if index is None else index % 15 + 1
            marker, hour, minute = clock
            if not marker:
                _flag(flags, row, "no_marker", f"{slot} bracket has no marker")
                marker = supplied.get((row["row_date"], slot), "")
                if not marker:
                    events.append((row, slot, None, None))  # breaks the length chain
                    continue
                row[f"{slot}_marker_decided"] = marker
            valid_hour = in_band(marker, hour)
            valid_minute = 0 <= minute <= 59
            if not valid_hour:
                _flag(flags, row, "band", f"{slot} {marker}{hour}-{minute:02d} outside the band")
            if not valid_minute:
                _flag(flags, row, "clock_minute", f"{slot} {marker}{hour}-{minute:02d} minute outside 0–59")
            if not (valid_hour and valid_minute):
                events.append((row, slot, None, None))
                continue
            end = civil_end(d, marker, hour, minute)
            row[f"{slot}_end_ist"] = end.isoformat(timespec="minutes")
            sunrise = None
            if ghati:
                sunrise = (end - datetime(d.year, d.month, d.day)).total_seconds() / 60 - cumulative
                row[f"{slot}_implied_sunrise"] = f"{int(sunrise // 60):02d}:{int(sunrise % 60):02d}"
            events.append((row, slot, end, sunrise))

    # Tithi length between consecutive end times.
    for (_, _, prev_end, _), (row, slot, end, _) in zip(events, events[1:]):
        if prev_end is None or end is None:
            continue
        hours = (end - prev_end).total_seconds() / 3600
        if not TITHI_HOURS[0] <= hours <= TITHI_HOURS[1]:
            _flag(flags, row, "tithi_length", f"{slot} lasts {hours:.1f} h")

    # Ghaṭi vs clock: the implied sunrise must sit on a smooth curve.
    series = [(row, slot, s) for row, slot, _, s in events if s is not None]
    for i, (row, slot, s) in enumerate(series):
        window = [v for _, _, v in series[max(0, i - 3): i + 4]]
        median = statistics.median(window)
        if abs(s - median) > SUNRISE_TOLERANCE_MIN:
            _flag(flags, row, "ghati_clock", f"{slot} implies sunrise {s - median:+.0f} min off its neighbours")

    rulings = {(d["row_date"], d["slot"], d["kind"]): d["decision"] for d in decisions}
    open_flags, resolved = [], []
    for f in flags:
        decision = rulings.get((f["row_date"], f["slot"], f["kind"]))
        if decision:
            resolved.append({**f, "decision": decision})
        else:
            open_flags.append(f)
    return {"rows": rows, "flags": open_flags, "resolved": resolved}


def read_pages(in_dir: Path) -> list[dict]:
    rows = []
    for path in sorted(Path(in_dir).glob("p*.csv")):
        with open(path, encoding="utf-8", newline="") as handle:
            rows.extend(csv.DictReader(handle))
    return rows


def read_decisions(path: Path) -> list[dict]:
    if not Path(path).exists():
        return []
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_outputs(result: dict, out_dir: Path, root: Path = ROOT) -> Path:
    out = ensure_private_path(out_dir, root)
    out.mkdir(parents=True, exist_ok=True)
    rows = result["rows"]
    fields = list(rows[0].keys()) if rows else []
    for extra in ("t1_end_ist", "t1_implied_sunrise", "t1_marker_decided", "t2_end_ist",
                  "t2_implied_sunrise", "t2_marker_decided"):
        if extra not in fields:
            fields.append(extra)
    with open(out / "tithi-rows.csv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    resolved = result.get("resolved", [])
    lines = ["# Tithi-row checks (private)", "",
             f"Rows: {len(rows)}. Open flags: {len(result['flags'])}. Resolved by owner decision: {len(resolved)}.",
             "", "## Open", "", "| PDF | Row date | Check | Detail |", "|---|---|---|---|"]
    lines += [f"| {f['pdf']} | {f['row_date']} | {f['kind']} | {f['detail']} |" for f in result["flags"]]
    lines += ["", "## Resolved (printed values unchanged)", "",
              "| PDF | Row date | Check | Detail | Owner decision |", "|---|---|---|---|---|"]
    lines += [f"| {f['pdf']} | {f['row_date']} | {f['kind']} | {f['detail']} | {f['decision']} |"
              for f in resolved]
    (out / "check-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def main(argv: list[str] | None = None) -> int:
    rows = read_pages(DEFAULT_IN)
    if not rows:
        print(f"BLOCKED: no Tithi rows found in {DEFAULT_IN}. Expected p*.csv files with data rows.",
              file=sys.stderr)
        return 3
    result = check_rows(rows, read_decisions(DEFAULT_OUT / "decisions.csv"))
    out = write_outputs(result, DEFAULT_OUT)
    kinds: dict[str, int] = {}
    for f in result["flags"]:
        kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
    print(f"rows={len(result['rows'])} flags={len(result['flags'])} resolved={len(result['resolved'])} {kinds}")
    print(f"written to ignored path: {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
