"""Synthetic-only tests for the Tithi-row consistency checks (scripts/dev/phase0_tithi_checks.py).

Every row here is invented to exercise one rule; none is copied from the source.
"""
import csv
import sys
from datetime import date, datetime
from functools import partial
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts" / "dev"
sys.path.insert(0, str(SCRIPTS))

import phase0_tithi_checks as tc  # noqa: E402


def row(d, wd, name, ghati, time, t2=("", "", ""), notes=""):
    return {
        "pdf": "99", "printed": "97", "row_date": d, "weekday": wd,
        "t1_name": name, "t1_ghati": ghati, "t1_time": time,
        "t2_name": t2[0], "t2_ghati": t2[1], "t2_time": t2[2],
        "va_raw": "", "notes": notes,
    }


def test_kannada_and_arabic_digits_parse():
    assert tc.parse_number("೫೬") == 56
    assert tc.parse_number("60") == 60
    assert tc.parse_ghati("೧೯-೨೦") == pytest.approx(19 * 24 + 20 * 0.4)


@pytest.mark.parametrize("token, expected", [
    ("ಬೆ.7-22", ("ಬೆ.", 7, 22)),
    ("ಬೆ.ಝಾ.5-29", ("ಬೆ.ಝಾ", 5, 29)),
    ("ಬೆ.ಝಾ 5-29", ("ಬೆ.ಝಾ", 5, 29)),
    ("ಹ. 11-01", ("ಹ.", 11, 1)),
    ("ರಾ.3-51", ("ರಾ.", 3, 51)),
    ("8-41", ("", 8, 41)),
])
def test_clock_tokens_parse(token, expected):
    assert tc.parse_clock(token) == expected


def test_full_day_is_not_a_time():
    assert tc.parse_clock("ದಿನಪೂರ್ತಿ") is None


ZWJ = "‍"  # ರ + ZWJ + ್ draws a visible ರ್ instead of the arkavattu: same word (LEXICON appendix)


def test_full_day_with_a_visible_ra_is_not_a_time():
    assert tc.parse_clock("ದಿನಪೂರ" + ZWJ + "್ತಿ") is None


def test_tithi_name_with_a_visible_ra_is_the_same_tithi():
    rows = [
        row("2030-01-10", "ಗು.", "ತ್ರಯೋ", "೨೦-೦", "ಹ.2-30"),
        row("2030-01-11", "ಶು.", "ಚತುರ" + ZWJ + "್ದ", "೨೦-೦", "ಹ.2-30"),
        row("2030-01-12", "ಶನಿ.", "○ ಪೂರ" + ZWJ + "್ಣಿ", "೨೦-೦", "ಹ.2-30"),
    ]
    kinds = [f["kind"] for f in tc.check_rows(rows)["flags"]]
    assert "tithi_name" not in kinds
    assert "tithi_sequence" not in kinds


@pytest.mark.parametrize("marker, h, m, expected", [
    ("ಬೆ.", 6, 41, datetime(2030, 1, 10, 6, 41)),
    ("ಹ.", 11, 1, datetime(2030, 1, 10, 11, 1)),
    ("ಹ.", 12, 5, datetime(2030, 1, 10, 12, 5)),
    ("ಹ.", 2, 47, datetime(2030, 1, 10, 14, 47)),
    ("ಸಾ.", 6, 48, datetime(2030, 1, 10, 18, 48)),
    ("ರಾ.", 8, 13, datetime(2030, 1, 10, 20, 13)),
    ("ರಾ.", 12, 10, datetime(2030, 1, 11, 0, 10)),   # just after midnight: next civil date
    ("ರಾ.", 3, 51, datetime(2030, 1, 11, 3, 51)),    # owner-confirmed pattern
    ("ಬೆ.ಝಾ", 5, 29, datetime(2030, 1, 11, 5, 29)),  # owner-confirmed pattern
])
def test_marker_times_map_to_civil_ist(marker, h, m, expected):
    assert tc.civil_end(date(2030, 1, 10), marker, h, m) == expected


def test_unmarked_time_has_no_civil_mapping():
    assert tc.civil_end(date(2030, 1, 10), "", 8, 41) is None


@pytest.mark.parametrize("marker, h", [("ಬೆ.", 2), ("ಹ.", 8), ("ಸಾ.", 9), ("ರಾ.", 6), ("ಬೆ.ಝಾ", 9)])
def test_out_of_band_hours_are_flagged(marker, h):
    assert not tc.in_band(marker, h)


# Synthetic world: sunrise is always 06:30, so ghaṭi = minutes after 06:30 / 24.

def test_clean_sequence_has_no_flags():
    rows = [
        row("2030-01-10", "ಗು.", "ಪ್ರತಿ", "೨೦-೦", "ಹ.2-30"),     # 14:30
        row("2030-01-11", "ಶು.", "ದ್ವಿತೀ", "೩೦-೦", "ಸಾ.6-30"),   # 18:30 (28h later)
        row("2030-01-12", "ಶನಿ.", "ತೃತೀ", "೬೦-೦", "ದಿನಪೂರ್ತಿ"),
        row("2030-01-13", "ಭಾ.", "ತೃತೀ", "೧-೦", "ಬೆ.6-54"),      # 06:54 next day
        row("2030-01-14", "ಸೋ.", "ಚತುರ್ಥೀ", "೫೫-೦", "ರಾ.4-30",  # 04:30 on the 15th
            t2=("", "", "")),
    ]
    result = tc.check_rows(rows)
    kinds = {f["kind"] for f in result["flags"]}
    # 18:30 -> 06:54 next-next day is 36h: a long-Tithi flag is expected; nothing else.
    assert kinds <= {"tithi_length"}


def test_wrong_weekday_is_flagged():
    rows = [row("2030-01-10", "ಶು.", "ಪ್ರತಿ", "೨೦-೦", "ಹ.2-30")]  # 10 Jan 2030 is a Thursday
    kinds = [f["kind"] for f in tc.check_rows(rows)["flags"]]
    assert "weekday" in kinds


def test_date_gap_is_flagged():
    rows = [
        row("2030-01-10", "ಗು.", "ಪ್ರತಿ", "೨೦-೦", "ಹ.2-30"),
        row("2030-01-12", "ಶನಿ.", "ದ್ವಿತೀ", "೨೦-೦", "ಹ.2-30"),
    ]
    kinds = [f["kind"] for f in tc.check_rows(rows)["flags"]]
    assert "date_sequence" in kinds


def test_skipped_tithi_is_flagged():
    rows = [
        row("2030-01-10", "ಗು.", "ಪ್ರತಿ", "೨೦-೦", "ಹ.2-30"),
        row("2030-01-11", "ಶು.", "ತೃತೀ", "೨೦-೦", "ಹ.2-30"),
    ]
    kinds = [f["kind"] for f in tc.check_rows(rows)["flags"]]
    assert "tithi_sequence" in kinds


def test_upari_second_tithi_continues_the_sequence():
    rows = [
        row("2030-01-10", "ಗು.", "ಪ್ರತಿ", "೧-೦", "ಬೆ.6-54",
            t2=("ದ್ವಿತೀ", "೫೫-೦", "ಬೆ.ಝಾ.4-54")),            # 1-0 + 55-0 = 56 ghaṭi -> 04:54 next day
        row("2030-01-11", "ಶು.", "ತೃತೀ", "೫೦-೦", "ರಾ.2-30"),
    ]
    flags = tc.check_rows(rows)["flags"]
    assert not [f for f in flags if f["kind"] in {"tithi_sequence", "ghati_clock"}]


def test_purnima_then_krishna_pratipada_is_in_sequence():
    rows = [
        row("2030-01-10", "ಗು.", "○ ಪೂರ್ಣಿ", "೨೦-೦", "ಹ.2-30"),
        row("2030-01-11", "ಶು.", "ಪ್ರತಿ", "೨೦-೦", "ಹ.2-30"),
    ]
    kinds = [f["kind"] for f in tc.check_rows(rows)["flags"]]
    assert "tithi_sequence" not in kinds


def test_ghati_clock_mismatch_is_flagged():
    rows = [
        row(f"2030-01-{d}", wd, n, "೨೦-೦", "ಹ.2-30")
        for d, wd, n in [("10", "ಗು.", "ಪ್ರತಿ"), ("11", "ಶು.", "ದ್ವಿತೀ"), ("12", "ಶನಿ.", "ತೃತೀ"),
                         ("13", "ಭಾ.", "ಚತುರ್ಥೀ"), ("14", "ಸೋ.", "ಪಂಚ")]
    ]
    rows[2]["t1_ghati"] = "೨೫-೦"  # implies a sunrise two hours early
    flagged = [f for f in tc.check_rows(rows)["flags"] if f["kind"] == "ghati_clock"]
    assert [f["row_date"] for f in flagged] == ["2030-01-12"]


def test_unmarked_time_is_flagged_for_review():
    rows = [row("2030-01-10", "ಗು.", "ಪ್ರತಿ", "೩೬-೦", "8-41")]
    kinds = [f["kind"] for f in tc.check_rows(rows)["flags"]]
    assert "no_marker" in kinds


def test_unmarked_time_does_not_cause_a_false_length_flag():
    rows = [
        row("2030-01-10", "ಗು.", "ಪ್ರತಿ", "೨೦-೦", "ಹ.2-30"),
        row("2030-01-11", "ಶು.", "ದ್ವಿತೀ", "೨೦-೦", "2-30"),       # no marker: no end time known
        row("2030-01-12", "ಶನಿ.", "ತೃತೀ", "೨೦-೦", "ಹ.2-30"),
    ]
    kinds = [f["kind"] for f in tc.check_rows(rows)["flags"]]
    assert "tithi_length" not in kinds


def test_owner_decision_supplies_a_missing_marker():
    rows = [row("2030-01-10", "ಗು.", "ಪ್ರತಿ", "೩೬-೦", "8-41")]
    decisions = [{"row_date": "2030-01-10", "slot": "t1", "kind": "no_marker",
                  "marker": "ರಾ.", "decision": "read as ರಾ."}]
    result = tc.check_rows(rows, decisions)
    assert rows[0]["t1_time"] == "8-41"                      # printed value untouched
    assert rows[0]["t1_end_ist"] == "2030-01-10T20:41"
    assert [f["kind"] for f in result["flags"]] == []
    assert [f["kind"] for f in result["resolved"]] == ["no_marker"]


def test_owner_decision_resolves_a_flag_without_changing_the_print():
    rows = [
        row(f"2030-01-{d}", wd, n, "೨೦-೦", "ಹ.2-30")
        for d, wd, n in [("10", "ಗು.", "ಪ್ರತಿ"), ("11", "ಶು.", "ದ್ವಿತೀ"), ("12", "ಶನಿ.", "ತೃತೀ"),
                         ("13", "ಭಾ.", "ಚತುರ್ಥೀ"), ("14", "ಸೋ.", "ಪಂಚ")]
    ]
    rows[2]["t1_ghati"] = "೨೫-೦"
    decisions = [{"row_date": "2030-01-12", "slot": "t1", "kind": "ghati_clock",
                  "marker": "", "decision": "follow the bracket"}]
    result = tc.check_rows(rows, decisions)
    assert rows[2]["t1_end_ist"] == "2030-01-12T14:30"
    assert not [f for f in result["flags"] if f["kind"] == "ghati_clock"]
    assert result["resolved"][0]["decision"] == "follow the bracket"


def test_output_refuses_tracked_paths(tmp_path):
    with pytest.raises(ValueError):
        tc.write_outputs({"rows": [], "flags": []}, tmp_path / "out", root=tmp_path / "repo")


@pytest.fixture
def checker_paths(tmp_path, monkeypatch):
    out_dir = tmp_path / ".local" / "tithis"
    out_dir.mkdir(parents=True)
    in_dir = out_dir / "pages"
    monkeypatch.setattr(tc, "ROOT", tmp_path)
    monkeypatch.setattr(tc, "DEFAULT_IN", in_dir)
    monkeypatch.setattr(tc, "DEFAULT_OUT", out_dir)
    monkeypatch.setattr(tc, "write_outputs", partial(tc.write_outputs, root=tmp_path))
    return in_dir, out_dir


@pytest.mark.parametrize("input_state", ["missing", "empty", "header_only"])
def test_missing_rows_preserve_review_outputs(checker_paths, capsys, input_state):
    in_dir, out_dir = checker_paths
    if input_state != "missing":
        in_dir.mkdir()
    if input_state == "header_only":
        (in_dir / "p999.csv").write_text("pdf,row_date\n", encoding="utf-8")
    outputs = {"tithi-rows.csv": b"existing rows\n", "check-report.md": b"existing report\n"}
    for filename, contents in outputs.items():
        (out_dir / filename).write_bytes(contents)

    assert tc.main() == 3

    error = capsys.readouterr().err
    assert "BLOCKED: no Tithi rows" in error
    assert str(in_dir) in error
    for filename, contents in outputs.items():
        assert (out_dir / filename).read_bytes() == contents


@pytest.mark.parametrize("bracket, kind", [
    ("ಸಾ.12-30", "band"),
    ("ಸಾ.9-30", "band"),
    ("ಬೆ.6-60", "clock_minute"),
])
def test_invalid_bracket_preserves_batch_report(checker_paths, bracket, kind):
    in_dir, out_dir = checker_paths
    in_dir.mkdir()
    rows = [
        row("2030-01-10", "ಗು.", "ಪ್ರತಿ", "೨೦-೦", "ಹ.2-30"),
        row("2030-01-11", "ಶು.", "ದ್ವಿತೀ", "೨೦-೦", bracket),
        row("2030-01-12", "ಶನಿ.", "ತೃತೀ", "೨೦-೦", "ಹ.2-30"),
    ]
    with (in_dir / "p999.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    assert tc.main() == 0

    report = (out_dir / "check-report.md").read_text(encoding="utf-8")
    assert f"| 2030-01-11 | {kind} | t1 {bracket}" in report
    assert "Open flags: 1." in report
    with (out_dir / "tithi-rows.csv").open(encoding="utf-8", newline="") as stream:
        output = list(csv.DictReader(stream))
    assert output[1]["t1_time"] == bracket
    assert [r["t1_end_ist"] for r in output] == ["2030-01-10T14:30", "", "2030-01-12T14:30"]
    assert [r["t1_implied_sunrise"] for r in output] == ["06:30", "", "06:30"]
