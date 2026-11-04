"""prefill_reading: the guards around a model's draft. Inputs are bare letters, not verse (no verse in fixtures)."""
import argparse

import pytest

import prefill_reading as p

F, K, S, SH = "َ", "ِ", "ْ", "ّ"
B, L, M = "ب", "ل", "م"


def row(src, mode="full", typed=None):
    return {"original_text": src, "mode": mode, "typed_letters": typed}


def test_test_split_is_refused_with_a_hard_error():
    with pytest.raises(SystemExit, match="REFUSED"):
        p.prepare(argparse.Namespace(sheet="test", xlsx="x", limit=None))


def test_a_good_full_row_passes():
    assert p.validate(row(B + L + M), B + F + L + K + M + S, 4) == (None, None)


def test_more_words_than_input_plus_two_is_rejected_as_a_verse_leak():
    bad, _ = p.validate(row(B), " ".join([B + F] * 4), 4)
    assert "verse-leak" in bad


def test_a_second_line_is_rejected():
    bad, _ = p.validate(row(B + L), B + F + L + S + "\n" + B + F + L + S, 4)
    assert "single line" in bad


def test_an_unmarked_consonant_is_rejected_by_the_checker():
    bad, _ = p.validate(row(B + L + M), B + L + F + M + S, 4)
    assert "checker" in bad


def test_marks_only_must_keep_the_owners_letters():
    ok = p.validate(row(B + L + M, "marks-only", B + L + M), B + F + L + K + M + S, 4)
    assert ok == (None, None)
    bad, _ = p.validate(row(B + L + M, "marks-only", B + L + M), B + F + L + K + B + S, 4)
    assert "letters differ" in bad


def test_more_changes_than_any_example_is_a_warning_not_a_rejection():
    bad, warn = p.validate(row(B + L + M + B + L + M), B + F + M + S + L + K + B + S, 0)
    assert bad is None and "changes against the book" in warn


def test_edit_split_counts_letters_and_marks_apart():
    base = B + F + L + K + M + S
    assert p.edit_split(base, base) == (0, 0, 3)
    assert p.edit_split(B + F + L + F + M + S, base) == (0, 1, 3)          # one mark differs
    assert p.edit_split(B + F + L + K, base)[0] == 1                       # one letter missing
