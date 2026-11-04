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
WB = ROOT / "data/ds03/owner/prosodic_emirati_pronunciation.xlsx"


@pytest.mark.parametrize("reading,states", [
    (B + F + B + S, "10"),                 # vowel, sukūn
    (B + F + "\u0627", "10"),              # alif after fatha = long vowel
    (B + D + "\u0648", "10"),              # wāw after damma
    (B + K + "\u064A", "10"),              # yāʾ after kasra
    (B + SH + F, "01"),                    # shadda + vowel = sākin + mutaḥarrik
    (B + TN, "10"),                        # tanween: nūn sākin  (TODO(expert) convention)
    (B + B, "?0"),                         # unmarked consonant inside a word: incomplete; the final one is sākin
    (B + F + B, "10"),                     # a word-final consonant without a mark is sākin by default (owner)
    (B + F + B + " " + B + F + B, "1010"), # ... at the end of every word
    (B + S + " " + B + F, "01"),           # spaces do not break the sequence; initial sākin allowed
])
def test_encoding(reading, states):
    assert "".join(s for s, _ in d.letter_states(reading)) == states


@pytest.mark.parametrize("letter", ["\u0627", "\u0648", "\u064A", "\u0649"])
def test_unmarked_long_vowel_letters_are_sakin_by_default(letter):
    # owner, 29 Oct 2026: ا و ي ى unmarked = sākin whatever the vowel before; a sukūn on them gives the same state
    for vowel in (F, D, K):
        assert "".join(s for s, _ in d.letter_states(B + vowel + letter)) == "10"
        assert "".join(s for s, _ in d.letter_states(B + vowel + letter + S)) == "10"


def test_quotation_marks_are_ignored_like_spaces():
    plain = "".join(s for s, _ in d.letter_states(B + F + B + S))
    for q in ('"', "\u00AB", "\u00BB", "\u201C", "\u201D"):
        assert "".join(s for s, _ in d.letter_states(q + B + F + B + S + q)) == plain
        assert d.analyse(B + B, q + B + F + B + S + q)["edits"] == []


def test_alef_maksura_matches_alif_or_yaa_whichever_needs_fewer_edits():
    alif, yaa, maksura = "\u0627", "\u064A", "\u0649"
    ayn, lam = "\u0639", "\u0644"
    assert d.align(ayn + lam + maksura, ayn + F + lam + F + alif) == []      # written ى, pronounced ا (علا)
    assert d.align(ayn + lam + maksura, ayn + F + lam + K + yaa) == []      # written ى, pronounced ي
    assert d.align(ayn + lam + alif, ayn + lam + yaa) != []                # but ا and ي stay different letters


def test_analyse_status():
    assert d.analyse("x", "")["check"] == "empty"
    assert d.analyse("x", B + F + "a")["check"] == "invalid"
    assert d.analyse(B + B, B + B)["check"] == "incomplete"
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


def test_expert_unmarked_letter_is_kept_with_its_own_state():
    # bare letters only: the first letter has no mark and is not word-final
    a = d.analyse("بتث", "بتَ", expert=True)
    assert a["states"] == "u1" and a["check"] == "unmarked_expert"
    b = d.analyse("بتث", "بتَ")
    assert b["states"] == "?1" and b["check"] == "incomplete"
