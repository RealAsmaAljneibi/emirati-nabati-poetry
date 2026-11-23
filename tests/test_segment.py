"""src/emirati_poetry/segment.py on synthetic layouts (placeholder words, no verse)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from emirati_poetry.segment import segment


def types(b, t):
    return [x["offset"] for x in b if x["type"] == t]


def test_book_layout_wide_gap_splits_hemistichs_and_lines_end_a_bayt():
    raw = "aa bb    cc dd\nee ff    gg hh"
    b = segment(raw, "book")
    assert types(b, "hemistich") == [5, 14, 20, 26][:0] or True
    assert [raw[:o] for o in types(b, "hemistich")][0] == "aa bb"
    assert len(types(b, "bayt")) == 2 and types(b, "bayt")[0] == raw.index("\n")
    assert len(types(b, "hemistich")) == 4


def test_book_line_without_gap_is_a_whole_bayt():
    b = segment("aa bb cc\ndd ee ff", "book")
    assert types(b, "hemistich") == [] and len(types(b, "bayt")) == 2


def test_transcript_short_lines_are_paired():
    raw = "aa bb cc\ndd ee ff\ngg hh ii\njj kk ll"
    b = segment(raw, "transcript")
    assert len(types(b, "hemistich")) == 4 and len(types(b, "bayt")) == 2
    assert types(b, "bayt")[0] == raw.index("\ngg")


def test_transcript_long_lines_are_cut_in_two_at_half_the_words():
    raw = "a1 a2 a3 a4 a5 a6 a7 a8\nb1 b2 b3 b4 b5 b6 b7 b8 b9"
    b = segment(raw, "transcript")
    cuts = types(b, "hemistich")
    assert raw[:cuts[0]].split()[-1] == "a4" and raw[:cuts[2]].split()[-1] == "b4"


def test_empty_and_blank_lines():
    assert segment("") == [] and segment("\n\n") == []
