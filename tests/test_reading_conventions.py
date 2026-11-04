"""check_reading_conventions: flags a consonant with no mark and forbidden characters, nothing else.
Inputs are bare letter strings, not verse (no verse in fixtures)."""
import pytest

import check_reading_conventions as c

F, D, K, S, SH, TN = "َ", "ُ", "ِ", "ْ", "ّ", "ٌ"
B, L, ALIF, WAW, YAA, MAKSURA = "ب", "ل", "ا", "و", "ي", "ى"


@pytest.mark.parametrize("reading", [
    B + F + B + S,                          # vowel, sukun
    B + F + ALIF + B + K,                   # long-vowel letter unmarked
    B + F + B,                              # the last letter of a word is sākin by default (owner)
    B + F + B + " " + B + F + B,
    B + F + ALIF + S + B + K,               # ... or with a sukun: both are correct
    B + D + WAW + S + B + S,
    B + K + YAA + B + S,
    B + F + MAKSURA,
    B + SH + F + B + K,                     # shadda + vowel
    B + TN,                                 # tanween
    '"' + B + F + B + S + '"',              # names keep quotation marks
    "«" + B + F + "»",
    B + F + " " + B + S,                    # spaces
    "",                                     # nothing typed is not a slip
])
def test_follows_conventions(reading):
    assert c.check(reading) == []


@pytest.mark.parametrize("reading,word", [
    (B + B + F, "no mark"),                 # a consonant inside a word has no mark
    (B + B + " " + B + F + B, "no mark"),
    (B + SH + B + F, "shadda without a vowel"),
    (B + F + "ـ" + B + S, "tatweel"),
    (B + F + "-" + B + S, "hyphen"),
    (B + F + "–" + B + S, "hyphen"),
    (B + F + "a" + B + S, "Latin"),
    (B + F + "7" + B + S, "digit"),
    (B + F + "٣" + B + S, "digit"),
])
def test_flags_slips_and_forbidden_characters(reading, word):
    assert any(word in p for p in c.check(reading))


def test_it_never_judges_a_pronunciation_choice():
    # a silent / pronounced alef, an added nun, a joined lam: all fine as long as the marks are there
    assert c.check(ALIF + K + L + S + B + F) == []
    assert c.check(B + F + B + S + K + "ن" + S) == []
