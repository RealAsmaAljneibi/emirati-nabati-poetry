"""load_expert_marks: aligning an expert table to DS01 bayts. Bare synthetic letters only, no verse."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import load_expert_marks as L

BAYTS = {1: ("ابجد", "هوزح"), 2: ("طيكل", "منسع"), 3: ("فصقر", "شتثخ"), 4: ("ذضظغ", "ابتث")}


def test_missing_bayt_does_not_shift_the_rest():
    rows = [BAYTS[1], BAYTS[2], BAYTS[4]]
    assert L.align(rows, BAYTS) == {0: 1, 1: 2, 2: 4}


def test_marks_and_small_spelling_changes_still_align():
    rows = [("اَبْجَدْ", "هَوزحْ"), ("طيكلْ", "مُنسَع")]
    assert L.align(rows, BAYTS) == {0: 1, 1: 2}


def test_extra_expert_row_is_skipped():
    rows = [BAYTS[1], ("ضضضض", "ظظظظ"), BAYTS[2]]
    assert L.align(rows, BAYTS) == {0: 1, 2: 2}
