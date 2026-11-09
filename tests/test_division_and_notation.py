"""9 Nov 2026: every line is written in both prosodic writings with a separator between feet; the longer foot of a pair is tried
first (Bu Nasser rule 5). Symbol strings only, no verse."""
from emirati_poetry.wazn import engine, match, notation, schema, tafilat
from test_wazn_engine import line


def test_both_writings_carry_the_separator_between_every_two_feet():
    assert notation.divided("/0/0//0/0//0", [[0, 6], [7, 11]]) == "/0/0//0 | /0//0"
    assert notation.syllabic("/0/0//0/0//0", [[0, 6], [7, 11]]) == "– – ب – | – ب –"
    assert notation.complete("/0/0//0 | /0//0", 2) and not notation.complete("/0/0//0/0//0", 2) and notation.complete("/0//0", 1)
    assert notation.to_khalili("/0/0//0 | /0//0") == "/0/0//0/0//0"


def test_every_line_is_divided_whatever_its_verdict():
    """a fitting line, a kasr line one sabab long, a line no feet tile and a flagged line: all four carry separators"""
    ref = "/0/0//0" * 3                                                     # مستفعلن × 3
    ls = [line(i, "sadr", ref, i) for i in range(1, 4)]
    ls.append(line(4, "sadr", "/0/0//0" * 3 + "/0", 4))                    # a sabab too long: not سليم, its own string still tiles into feet
    ls.append({"id": "X", "position": "sadr", "bayt_no": 5, "reading": "بْبَبَبْ بَبْبَبْ بَبْ", "original": "بببب بببب بب", "source": "owner", "status": "confirmed"})   # R3
    res = engine.scan_poem("P", ls, "shatrayn")
    by = {l["hemistich_id"]: l for l in res["lines"]}
    assert by["L1"]["division"]["origin"] == "form" and by["L1"]["khalili_divided"] == " | ".join(["/0/0//0"] * 3)
    assert by["L1"]["khalili_syllabic"] == " | ".join(["– – ب –"] * 3)
    assert by["L4"]["verdict"]["wazn"] != "salim" and by["L4"]["division"]["origin"] == "line" and by["L4"]["khalili_divided"].count("|") >= 2
    assert by["X"]["rule_flags"][0]["rule"] == "R3" and by["X"]["khalili_divided"].count("|") >= 1
    assert all(l["division"]["complete"] for l in res["lines"])
    assert res["poem"]["division_check"] == {"lines": 5, "complete": 5, "origins": res["poem"]["division_check"]["origins"]}
    assert res["poem"]["references_divided"]["sadr"] == " | ".join(["/0/0//0"] * 3)
    assert not schema.validate_all(res["lines"])


def test_reference_aligned_division_marks_a_piece_that_is_no_foot():
    ref = "/0/0//0" * 3
    # a line that ends on a moving letter (F1): no listed feet tile a string ending in `/`
    bad = {"id": "L4", "position": "sadr", "bayt_no": 4, "reading": "بَبْبَبْبَبَبْ بَبْبَبْبَبَبْ بَبْبَبَبْبَ", "original": "ببببببب ببببببب بببببب", "source": "owner", "status": "confirmed"}
    ls = [line(i, "sadr", ref, i) for i in range(1, 4)] + [bad]
    res = engine.scan_poem("P", ls, "shatrayn")
    bad = next(l for l in res["lines"] if l["hemistich_id"] == "L4")
    assert bad["division"]["origin"] == "reference_aligned" and bad["division"]["complete"] and "؟" in bad["division"]["labels"]
    assert len(bad["division"]["labels"]) == len(bad["division"]["spans"]) == bad["khalili_divided"].count("|") + 1


def test_the_longer_foot_of_a_pair_is_tried_first_and_the_shorter_is_the_fallback():
    """Bu Nasser 6 Nov 2026, rule 5: فاعلاتن over فاعلن, مفاعيلن over فعولن, most of the time, not always"""
    assert tafilat.PREFER_LONGER == {"فاعلن": "فاعلاتن", "فعولن": "مفاعيلن"}
    assert match.segment("/0//0/0") == ("فاعلاتن",)                              # not فاعلن + فا
    assert match.segment("//0/0/0//0/0") == ("مفاعيلن", "فعولن")                  # the longer first when both tile
    assert match.segment("/0//0/0/0//0") == ("فاعلاتن", "فاعلن")                   # فاعلن only where فاعلاتن does not tile
    assert tafilat.division_key(["فاعلاتن", "فاعلن"]) < tafilat.division_key(["فاعلن", "فاعلن", "فا"])
