"""pipeline/eval/letters.py: spaces and marks ignored, licensed edge vowels free, mid-word vowels not. Letter strings only (no verse)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline", "eval"))
import letters as L

LIC = {("ا", "start"), ("ي", "end")}


def test_spaces_and_marks_do_not_count():
    assert L.distance("بجد هز", "بجدهز", LIC) == (0, 5)
    assert L.distance("بَجْد", "بجد", LIC) == (0, 3)


def test_licensed_edge_vowel_is_free_but_other_edits_cost_one():
    assert L.distance("ابج", "بج", LIC)[0] == 0                    # dropped word-initial vowel letter: licensed
    assert L.distance("بجي", "بج", LIC)[0] == 0                    # dropped word-final ي: licensed
    assert L.distance("بجو", "بج", LIC)[0] == 1                    # و at the end is not licensed
    assert L.distance("بجاد", "بجد", LIC)[0] == 1                  # mid-word vowel: never free
    assert L.distance("بجد", "بحد", LIC)[0] == 1                   # a consonant substitution


def test_learn_counts_edge_vowels_only():
    pairs = [("ابج", "بج")] * 12 + [("بجاد", "بجد")] * 12
    cnt, lic = L.learn(pairs, min_count=10)
    assert ("ا", "start") in lic and ("ا", "mid") not in lic


def test_mark_errors_vowel_type_free_missed_sukun_costs_most():
    sk, fa, ka = "ْ", "َ", "ِ"
    assert L.mark_errors("ب" + fa + "ج" + sk, "ب" + ka + "ج" + sk)[0] == 0          # fatha vs kasra: free
    assert L.mark_errors("ب" + fa + "ج" + sk, "ب" + fa + "ج")[0] == 1.0               # missed sukun: full cost
    assert L.mark_errors("ب" + fa + "ج", "ب" + fa + "ج" + sk)[0] == 0.5               # extra sukun: half


def test_pattern_costs():
    lic = {("ا", "start")}
    # a doubled letter (shadda written out) is free; a different inner letter costs 1; a tanwin nun is a symbol and costs 1
    assert L.distance("كتب", "كتتب", lic)[0] == 0
    assert L.distance("كتب", "كتمب", lic)[0] == 1
    assert L.distance("كتب", "كتبن", lic)[0] == 1
    # the article lam before a moon letter is a symbol (cost 1); before a sun letter it is the same sound as the doubled letter (free)
    assert L.distance("الكتب", "اكتب", lic)[0] == 1
    assert L.distance("الشمس", "اششمس", lic)[0] == 0
    assert L.distance("الشمس", "اشمس", lic)[0] == 0        # the letter metric cannot see a missed gemination; the metrical edit distance does
