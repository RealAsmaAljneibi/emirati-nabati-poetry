import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline"))
import ds03_charmodel as C


def test_units_and_labels():
    assert C.units("مَاْ") == [("م", "َ"), ("ا", "ْ")]
    assert C.label_of("ُ") == "u" and C.label_of("") == "-"


def test_form_never_leaves_a_letter_unmarked():
    m = C.CharModel()                                  # untrained: every letter falls back to fatha, madd letters to sukūn
    f = m.form("بجا")
    assert all(mk for _, mk in C.units(f))
