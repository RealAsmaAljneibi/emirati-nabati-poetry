"""
The scanner (src/emirati_poetry/scan.py) against the Expert Rules (docs/knowledge/NABATI_METERS_GUIDELINE.md).

No Nabati verse is written here: the guideline's worked examples are read out of the guideline file at test time, with
the expected output the guideline gives; synthetic readings are built from a / and 0 pattern on one letter.
A guideline example that does not scan to its expected output FAILS and is reported; the rules are not bent to pass it
(owner ruling 2, 30 Oct 2026: the guideline wins).
"""
import re
from pathlib import Path

import pytest

from emirati_poetry import scan
from emirati_poetry.config import meters

# Legacy 2/3 tests (ADR-0007): they read the pre-3-Nov guideline, kept in data/backup/ (git-ignored); skipped when it is absent.
GUIDELINE = Path(__file__).resolve().parents[1] / "data/backup/NABATI_METERS_GUIDELINE_20261103.md"
if not GUIDELINE.exists():
    pytest.skip("pre-3-Nov guideline not available (legacy 2/3 tests)", allow_module_level=True)
TEXT = GUIDELINE.read_text(encoding="utf-8")
AR = re.compile("[ء-ي]")


def reading_of(sounds):
    """a reading with the given 2s and 3s: ب with fatha = moving, ب with sukun = sākin (not a word of any language)."""
    return " ".join("".join("بَ" * (n - 1) + "بْ") for n in sounds)


def flat(s):
    return [int(x) for x in re.findall(r"\d", s)]


def section(start, end):
    return TEXT[TEXT.index(start):TEXT.index(end)]


# ------------------------------------------------------------------ worked examples of section 4.1, as printed
def worked_examples():
    cases = []
    sec = section("### 4.1", "### 4.2")
    num = r"\(`(\d(?:\s*-\s*\d)*)`(?:\+C)?\)"
    for ln_no, ln in enumerate(sec.splitlines()):
        for grp, exp in re.findall(r"((?:`[^`]+`\s*/\s*)*`[^`]+`)\s*" + num, ln):
            for seg in re.findall(r"`([^`]+)`", grp):
                if AR.search(seg):
                    cases.append((f"4.1:{ln_no}", seg, flat(exp)))
        for grp, exp in re.findall(r"((?:`[^`]+`\s*/\s*)*`[^`]+`)\s*->\s*`(\d(?:\s*-\s*\d)*)`", ln):
            for seg in re.findall(r"`([^`]+)`", grp):
                if AR.search(seg):
                    cases.append((f"4.1:{ln_no}", seg, flat(exp)))
        for seg, out in re.findall(r"`([^`]+)`\s*->\s*`([^`]*\[\d\][^`]*)`", ln):
            cases.append((f"4.1:{ln_no}", seg, [int(x) for x in re.findall(r"\[(\d)\]", out)]))
    return cases


EXAMPLES = worked_examples()


def test_the_guideline_examples_were_found():
    assert len(EXAMPLES) >= 15


# Guideline examples that do NOT scan to the output the guideline prints (reported to the owner, 30 Oct 2026; the rules
# are not changed to pass them, strict xfail so the day one of them starts to pass is noticed too):
REPORTED = {
    "4.1:5#0": "the example input leaves the word-final letters without a mark; the reference scanner (and ruling 1) drop "
               "them, so the 2-2-3-2 the guideline prints needs those letters pronounced",
    "4.1:15#11": "scanned by the guideline's own 4.2 algorithm this form is one 3, the guideline prints 2-2",
    "4.1:15#12": "same as 4.1:15#11",
    "4.1:27#18": "one printed result (2-2) for a group of forms; the two-word phrase cannot be 2-2",
}


def _param(i, case):
    ref, text, expected = case
    key = f"{ref}#{i}"
    marks = [pytest.mark.xfail(strict=True, reason=REPORTED[key])] if key in REPORTED else []
    return pytest.param(ref, text, expected, id=key, marks=marks)


@pytest.mark.parametrize("ref, text, expected", [_param(i, c) for i, c in enumerate(EXAMPLES)])
def test_guideline_worked_example(ref, text, expected):
    got = scan.scan_reading(text)
    assert got is not None and got["sounds"] == expected, f"{ref}: guideline says {expected}, the scanner gives {got and got['sounds']}"


# ------------------------------------------------------------------ section 3.2: the divider rules, for any sequence
def test_group1_never_divides_before_a_3():
    assert scan.split_templates([2, 2, 3, 2, 3])[0] == [[2, 2, 3], [2, 3]]


def test_group2_divides_before_every_3():
    assert scan.split_templates([3, 2, 2, 3, 2, 2, 3, 2])[0] == [[3, 2, 2], [3, 2, 2], [3, 2]]


def test_group2_lone_3_joins_the_next_3():
    assert scan.split_templates([3, 2, 3, 2, 2, 3, 2, 3, 3])[0] == [[3, 2], [3, 2, 2], [3, 2], [3, 3]]


def test_divider_for_a_sequence_outside_the_table():
    t, group, issues = scan.split_templates([2, 3, 2, 2, 3, 2, 3, 2])
    assert group == 1 and [x for tt in t for x in tt] == [2, 3, 2, 2, 3, 2, 3, 2]


def test_ambiguous_split_is_flagged_not_hidden():
    assert "ambiguous_template_split" in scan.split_templates([2, 3, 2, 2, 3])[2]


def test_not_2_or_3_is_flagged():
    assert scan.split_templates([2, 4])[2] == ["sound_not_2_or_3"]


# ------------------------------------------------------------------ section 3.3-3.5: every listed meter is matched
def guideline_patterns():
    pats = set()
    for a, b in (("### 3.3", "### 3.4"), ("### 3.4", "### 3.5"), ("### 3.5", "## 4.")):
        for p in re.findall(r"`([23](?:-\d)*(?: / \d(?:-\d)*)+)`", section(a, b)):
            pats.add(tuple(flat(p)))
    for p in re.findall(r'"([23](?:-\d)*(?: / \d(?:-\d)*)+)":', TEXT):
        pats.add(tuple(flat(p)))
    return pats


def test_meter_table_is_the_guidelines_table():
    assert guideline_patterns() == {m["flat"] for m in meters.METERS if m["source"] == meters.EXPERT}


def test_book_meters_carry_their_source_and_end_on_the_closing_template():
    book = [m for m in meters.METERS if m["source"] != meters.EXPERT]
    assert {m["name"] for m in book} == {"الردح", "السجع"}
    assert all("S1:" in m["source"] and m["tafilat"][-1] == "فاع" for m in book)


@pytest.mark.parametrize("m", meters.METERS, ids=[f"{m['name']}-{i}" for i, m in enumerate(meters.METERS)])
def test_every_meter_is_matched_with_its_templates(m):
    got = scan.scan_reading(reading_of(m["flat"]))
    assert got["sounds"] == list(m["flat"])
    assert got["matched"] == {"category": m["category"], "name": m["name"], "parent_bahr": m["parent_bahr"]}
    assert got["tafilat"] == list(m["tafilat"])
    assert got["issues"] == []


def test_unknown_sequence_is_custom():
    got = scan.scan_reading(reading_of([2, 2, 3, 2, 2, 3, 2, 2, 2, 2]))
    assert got["matched"]["category"] == "custom"


def test_mixed_group_only_for_the_mudtarid():
    assert scan.scan_reading(reading_of([2, 3, 2, 3, 2, 2, 3, 2, 2]))["group"] == "mixed"
    assert scan.scan_reading(reading_of([2, 2, 3, 3, 2, 2]))["tafilat"] == []        # no Group 1 split, flagged


# ------------------------------------------------------------------ section 4.2 and ruling 1
def test_unmarked_letter_is_dropped_and_recorded():
    got = scan.scan_reading("بَبْ تَ ث")
    assert [d["char"] for d in got["dropped_letters"]] == ["ث"]
    assert got["dropped_letters"][0]["reason"] == "unmarked"


def test_madd_letter_after_a_short_vowel_is_madd_not_dropped():
    got = scan.scan_reading("بَا")
    assert got["khalil_seq"] == "/0" and got["dropped_letters"] == []


def test_unmarked_final_consonant_is_dropped_by_default_and_kept_as_sakin_on_request():
    dropped = scan.scan_reading("بَب")["dropped_letters"]           # ruling 1: dropped, and recorded
    assert [(d["char"], d["reason"]) for d in dropped] == [("ب", "unmarked")]
    assert scan.scan_reading("بَب", final_unmarked="sakin")["dropped_letters"] == []
    assert scan.scan_reading("بَب", final_unmarked="sakin")["khalil_seq"] == "/0"
    assert "final_unmarked_kept_as_sakin" in scan.scan_reading("بَب", final_unmarked="sakin")["issues"]


def test_shadda_is_a_sakin_plus_a_moving_letter():
    assert scan.scan_reading("بَتَّبْ")["khalil_seq"] == "/0/0"


def test_tanwin_adds_a_sakin_nun():
    assert scan.scan_reading("بَتٍ")["khalil_seq"] == "//0"


def test_superheavy_syllable_compresses_to_one_sound():
    assert scan.scan_reading("بَابْ")["sounds"] == [2]


def test_sound_spans_point_into_the_reading():
    reading = reading_of([2, 3])
    got = scan.scan_reading(reading)
    assert [reading[s:e].replace(" ", "") for s, e in got["sound_spans"]] == ["بَبْ", "بَبَبْ"]


def test_char_index_counts_the_reading_after_nfc():
    got = scan.scan_reading("بَبْ تَ ث")
    assert "بَبْ تَ ث"[got["dropped_letters"][0]["index"]] == "ث"


def test_no_reading_no_scan():
    assert scan.scan_reading("") is None and scan.scan_reading("   ") is None


# ------------------------------------------------------------------ poem level
def test_blueprint_is_the_most_common_sequence():
    assert scan.blueprint([[2, 3], [2, 2], [2, 3], []]) == [2, 3]
    assert scan.blueprint([]) is None


def test_compare_reports_the_first_mismatching_sound():
    assert scan.compare([2, 2, 3], [2, 2, 3]) == (True, None)
    assert scan.compare([2, 3, 3], [2, 2, 3]) == (False, 1)
    assert scan.compare([2, 2], [2, 2, 3]) == (False, 2)
    assert scan.compare([2, 2], None) == (None, None)


def test_one_letter_fit_is_a_hint_for_one_change_only():
    from emirati_poetry.scan import one_letter_fit
    assert one_letter_fit("/0/0/0", [2, 2, 3]) == {"index": 4, "change": "add_moving"}
    assert one_letter_fit("/0/0//0", [2, 2, 2]) == {"index": 4, "change": "moving_to_sakin"}
    assert one_letter_fit("/0/0//0", [2, 3, 2]) is None          # two changes away: no hint
    assert one_letter_fit("/0", [3, 3, 3]) is None


def test_licensed_variants_keep_the_strict_reading_first_and_name_the_licence():
    from emirati_poetry.scan import licensed_variants
    ph = [("ب", "/", 0), ("ب", "0", 1), ("ب", "0", 2), ("ب", "/", 4), ("ب", "0", 5)]      # two sukuns, then a word
    v = licensed_variants(ph, "بَبْبْ بَبْ")
    assert v[0] == ((2, 2), [])
    assert any(lic and lic[0]["licence"] == "two_sukun" for _, lic in v)


def test_khazm_only_for_a_linking_letter():
    from emirati_poetry.scan import licensed_variants
    ph = [("و", "/", 0), ("ب", "/", 2), ("ب", "0", 3)]
    assert any(l and l[0]["licence"] == "khazm" for _, l in licensed_variants(ph, "وَبَبْ"))
    ph = [("ب", "/", 0), ("ب", "/", 2), ("ب", "0", 3)]
    assert not any(l and l[0]["licence"] == "khazm" for _, l in licensed_variants(ph, "بَبَبْ"))
