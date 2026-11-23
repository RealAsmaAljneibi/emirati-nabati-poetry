"""pipeline/eval/poem_metrics.py: the tolerant metrical distance and the rhyme-sound tail, on symbol strings and made-up marked words (no verse)."""
import os, sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline", "eval"))
import poem_metrics as pm


def test_class_distance_takes_the_nearest_allowed_string():
    assert pm.class_distance("//0/0", ["//0/0"]) == 0
    assert pm.class_distance("//0/0", ["//0//", "/0/0/0/0"]) == pytest.approx(1 / 5)
    assert pm.class_distance("//0/0", []) is None and pm.class_distance(None, ["//0/0"]) is None


def test_tolerant_distance_is_free_when_the_prediction_fits_the_class_or_the_gold():
    # gold line broken (its string is not the class reference); the prediction equals the reference -> no charge
    assert pm.tolerant_med("//0/0//0", "//0//0", ["//0/0//0"]) == 0
    # the prediction equals the gold string, not the reference -> no charge either
    assert pm.tolerant_med("//0//0", "//0//0", ["//0/0//0"]) == 0
    # neither: the smaller of the two distances
    d = pm.tolerant_med("//0///", "//0//0", ["//0/0//0"])
    assert 0 < d <= 1 / 6 + 1e-9
    assert pm.tolerant_med(None, "//0", ["//0"]) is None


def test_sound_tail_keeps_short_vowels_and_letters_tail_does_not():
    # made-up words, not verse: ...كَتَبْ ends in b still; the tail runs back to the previous still letter
    a = "مَرْ كَتَبْ"
    b = "مَرْ كَتُبْ"      # same letters, other short vowel before the rhyme letter
    assert pm.letters_tail(a) == pm.letters_tail(b) != ""
    assert pm.sound_tail(a) != pm.sound_tail(b)
    assert pm.sound_tail(a).endswith("ب0") and "a" in pm.sound_tail(a)
    assert pm.sound_tail("") == "" and pm.letters_tail("   ") == ""


def test_long_vowel_is_a_still_letter_in_the_tail():
    s = pm.sound_tail("مَرْ سَلَامْ")
    assert "ا0" in s and s.endswith("م0")


def test_beat_distance_counts_syllables_not_symbols():
    # one moved still letter: two symbols differ, but the ear hears long+short against short+long
    assert pm.beats("/0//0") == ["–", "ب", "–"]
    assert pm.beat_distance("/0//0", "/0//0") == 0
    assert pm.beat_distance("//0/0", "/0//0") == pytest.approx(2 / 3)
    assert pm.beat_distance("/0/0", "/0/00") == pytest.approx(1 / 3)       # a lone still letter at the end is one extra beat
    assert pm.beat_distance(None, "/0") is None
    assert pm.show_tail("تaب0") == "ت·a ب·0"


def test_beat_recall_counts_long_and_short_beats_separately():
    r = pm.beat_recall("/0//0/0", "/0//0/0")                 # – ب – –
    assert r == {"long_gold": 3, "long_hit": 3, "short_gold": 1, "short_hit": 1}
    r = pm.beat_recall("/0/0/0", "/0//0/0")                  # the short beat is lost, the long ones kept
    assert (r["long_hit"], r["short_hit"]) == (3, 0)
    r = pm.beat_recall("/0///0", "/0//0/0")                  # a long beat broken into shorts: one long lost
    assert r["long_hit"] == 2 and r["short_hit"] == 1
    assert pm.beat_recall(None, "/0") is None
