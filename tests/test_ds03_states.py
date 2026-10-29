"""ds03_states: Khalīlī encoding of a typed reading, and its alignment to the orthography.
Inputs are bare letter strings, not verse (no verse in fixtures)."""
import shutil
from pathlib import Path

import openpyxl
import pytest

import ds03_states as d

F, D, K, S, SH, TN = "\u064E", "\u064F", "\u0650", "\u0652", "\u0651", "\u064C"
B = "\u0628"
ROOT = Path(__file__).resolve().parents[1]
WB = ROOT / "data/manual/DS03_readings.xlsx"


@pytest.mark.parametrize("reading,states", [
    (B + F + B + S, "10"),                 # vowel, sukūn
    (B + F + "\u0627", "10"),              # alif after fatha = long vowel
    (B + D + "\u0648", "10"),              # wāw after damma
    (B + K + "\u064A", "10"),              # yāʾ after kasra
    (B + SH + F, "01"),                    # shadda + vowel = sākin + mutaḥarrik
    (B + TN, "10"),                        # tanween: nūn sākin  (TODO(expert) convention)
    (B, "?"),                              # unmarked consonant: incomplete
    (B + S + " " + B + F, "01"),           # spaces do not break the sequence; initial sākin allowed
])
def test_encoding(reading, states):
    assert "".join(s for s, _ in d.letter_states(reading)) == states


def test_long_vowel_needs_matching_vowel():
    assert "".join(s for s, _ in d.letter_states(B + D + "\u0627")) == "1?"


def test_analyse_status():
    assert d.analyse("x", "")["check"] == "empty"
    assert d.analyse("x", B + F + "a")["check"] == "invalid"
    assert d.analyse(B, B)["check"] == "incomplete"
    assert d.analyse(B, B + F)["check"] == "ok"


def test_align_drop_and_add_spans_point_into_original():
    original = "\u0627" + B + B          # alif written, not pronounced
    e = d.align(original, B + F + B + S)
    assert e == [{"op": "drop", "span": [0, 1], "written": "\u0627", "spoken": ""}]
    e = d.align(B + B, B + F + "\u0627" + B + S)   # long vowel pronounced, not written
    assert e[0]["op"] == "add" and e[0]["spoken"] == "\u0627"


def test_hamza_forms_are_not_reported_as_edits():
    assert d.align("\u0623" + B, "\u0627" + F + B + S) == []


def test_word_pairs_only_when_word_counts_match():
    assert d.word_pairs(B + " " + B, B) == []
    assert d.word_pairs("\u0627" + B, B + S) == [("\u0627" + B, B + S)]


@pytest.mark.skipif(not WB.exists(), reason="run pipeline/build_ds03_readings.py first")
def test_workbook_shape_and_roundtrip(tmp_path, monkeypatch):
    wb = openpyxl.load_workbook(WB, read_only=True)
    assert {"val", "test", "poems", "encoding"} <= set(wb.sheetnames)
    assert "review" not in wb.sheetnames          # manual_review must not pick it up
    for s in ("val", "test"):
        head = [c.value for c in next(wb[s].iter_rows(max_row=1))]
        assert head[:6] == ["hemistich_id", "poem_id", "bayt_no", "position", "original_text", "reading"]
    val_poems = {r[0] for r in wb["poems"].iter_rows(min_row=2, values_only=True) if r[1] == "val"}
    test_poems = {r[0] for r in wb["poems"].iter_rows(min_row=2, values_only=True) if r[1] == "test"}
    assert val_poems and test_poems and not (val_poems & test_poems)
    wb.close()
    copy = tmp_path / "DS03.xlsx"
    shutil.copy2(WB, copy)
    monkeypatch.chdir(tmp_path)
    d.run(str(copy), str(tmp_path / "out.jsonl"), str(tmp_path / "lex.csv"))
    assert (tmp_path / "out.jsonl").exists()
