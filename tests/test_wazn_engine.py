"""DS03-v3 engine: Khalili string, R1/R2/F1, units, labels, consistency, licences, qafiya, schema. Synthetic letters only
(no verse): a reading is built from the letter ب with marks, so its Khalili string is known."""
import pytest

from emirati_poetry.wazn import bahr_library as lib, consistency, engine, khalili, licences, phonotactics, qafiya, schema, tafilat, units


def reading(khalili_string):
    """a synthetic reading whose Khalili string is `khalili_string` ('/0' pairs, '//0', and a final '/00'), one word per 2-3 symbols"""
    out, i = [], 0
    while i < len(khalili_string):
        if khalili_string.startswith("//00", i) and i + 4 == len(khalili_string):
            out.append("بَبَبْبْ"); i += 4
        elif khalili_string.startswith("//0", i):
            out.append("بَبَبْ"); i += 3
        elif khalili_string.startswith("/00", i) and i + 3 == len(khalili_string):
            out.append("بَبْبْ"); i += 3
        elif khalili_string.startswith("/0", i):
            out.append("بَبْ"); i += 2
        else:
            raise ValueError
    return " ".join(out)


def line(i, pos, k, bayt=None):
    r = reading(k)
    return {"id": f"L{i}", "position": pos, "bayt_no": bayt or i, "reading": r, "original": "".join(c for c in r if c not in "\u064e\u0652"), "source": "owner", "status": "confirmed"}


def test_words_scan_to_known_strings():
    assert khalili.scan_symbols("يَا حَبِيْبِيْ")["khalili"] == "/0//0/0"
    assert khalili.scan_symbols("فَاتْ")["khalili"] == "/00"


def test_rules_r1_r2_f1_are_flags_on_symbol_strings():
    assert [f["rule"] for f in phonotactics.check("/0///0")] == ["R1"]
    assert [f["rule"] for f in phonotactics.check("/0/")] == ["F1"]
    assert phonotactics.check("/00") == []                      # two sakins at the end of a word are allowed


def test_removed_labels_are_rejected_and_label_follows_tashkeel():
    assert tafilat.is_removed("مفاعي") and tafilat.is_removed("مستف")
    assert tafilat.default_label("/0//0") == "فاعلن"


def test_every_library_form_is_r1_r2_clean():
    for f in lib.FORMS:
        assert not phonotactics.check(f["khalili"]), f["form_id"]


def test_units_tile_the_string():
    us = units.parse("/0/0//00")
    assert [u["unit"] for u in us] == ["sabab_khafif", "sabab_khafif", "watad_majmu", "extra_sakin"]
    assert units.tile_check("/0/0//00", us)


def test_reference_is_the_most_frequent_unflagged_string():
    ref = consistency.reference([{"khalili": "/0/0", "flags": [], "source": "owner"}] * 3 +
                                [{"khalili": "/0//0", "flags": [], "source": "owner"},
                                 {"khalili": "/0///0", "flags": [{"rule": "R1"}], "source": "owner"}])
    assert ref["khalili"] == "/0/0" and ref["support"] == 3


def test_class_of_is_per_position():
    assert consistency.class_of("sadr") == "sadr" and consistency.class_of("ajuz") == "ajuz" and consistency.class_of("mashtour") == "line"


def test_poem_scan_salim_kasr_and_class_split():
    ls = []
    for n in range(1, 8):
        ls.append(line(2 * n, "sadr", "/0//0/0//0", n))
        ls.append(line(2 * n + 1, "ajuz", "/0//0/0", n))
    ls[4] = line(99, "sadr", "/0//0//0//0", 3)                     # one sadr off its class reference
    res = engine.scan_poem("P", ls, "shatrayn")
    by = {l["hemistich_id"]: l for l in res["lines"]}
    assert by["L99"]["verdict"]["wazn"] == "kasr" and by["L99"]["kasr_spans_L0"]
    assert by["L4"]["verdict"]["wazn"] == "salim"
    assert res["poem"]["references"]["sadr"] == "/0//0/0//0" and res["poem"]["references"]["ajuz"] == "/0//0/0"
    assert res["poem"]["poem_kind"] == "qasida"
    assert not schema.validate_all([{**l} for l in res["lines"]])


def test_fewer_than_seven_abyat_is_a_qita():
    res = engine.scan_poem("P", [line(1, "sadr", "/0/0", 1), line(2, "ajuz", "/0/0", 1)], "shatrayn")
    assert res["poem"]["poem_kind"] == "qita"


def test_flagged_line_is_review_never_salim():
    bad = {"id": "X", "position": "sadr", "bayt_no": 1, "reading": "بَبَبَبْ", "original": "ببب", "source": "owner", "status": "confirmed"}
    res = engine.scan_poem("P", [bad], "shatrayn")
    v = res["lines"][0]["verdict"]
    assert v["wazn"] == "review" and v["reason"].startswith("rule_flag")


def test_licence_fit_counts_in_with_licences_but_not_in_strict():
    vs = licences.variants("/0/0//0", [{"letter": "ب", "state": s, "idx": i, "word": 0} for i, s in enumerate("/0/0//0")])
    assert vs[0][0] == "/0/0//0" and vs[0][1] == []              # strict first


def test_schema_rejects_forbidden_fields_and_removed_labels():
    row = {"hemistich_id": "h", "khalili": None, "numeric_2_3": "2-3", "tafilat": [{"label": "مفاعي"}]}
    p = schema.validate_line(row)
    assert any("numeric_2_3" in x for x in p) and any("removed label" in x for x in p)


def test_qafiya_dous_flags_only_within_seven_abyat():
    got = qafiya.possible_dous([(1, "ajuz", "w"), (5, "ajuz", "w"), (20, "ajuz", "w")])
    assert got == {(1, "ajuz"), (5, "ajuz")}


def test_muhmala_sadr_mismatch_is_not_a_qafiya_break():
    assert engine._qafiya_verdict("rawi_differs", "muhmala", "sadr", {"bayt_no": 1}, set())["verdict"] == "ok"
    assert engine._qafiya_verdict("rawi_differs", "madmouma", "sadr", {"bayt_no": 1}, set())["verdict"] == "review"


# ---- SKILL evals 4, 6, 9, 12, 13, 14 and the label-follows-tashkeel rule (Q1, 3 Nov 2026)
from emirati_poetry.wazn import match, kasr


def test_eval4_no_removed_label_for_any_string():
    assert tafilat.default_label("//0/0") == "فعولن" and tafilat.default_label("/0") != "مستف"
    assert all(not tafilat.is_removed(f["label"]) for f in tafilat.FORMS)


def test_eval13_double_zero_after_watad_is_watad_plus_sakin_without_a_new_name():
    us = units.parse("//00")
    assert [u["unit"] for u in us] == ["watad_majmu", "extra_sakin"]
    assert all(u["unit"] != "fasila" for u in units.parse("//0/0//00"))


def test_eval9_shared_template_decided_by_rhyme_structure():
    hil = next(f for f in lib.FORMS if f["form_id"] == "1a")
    ref = {"sadr": hil["khalili"], "ajuz": hil["khalili"]}
    a = match.name_poem(ref, "muhmala", "shatrayn")
    b = match.name_poem(ref, "madmouma", "shatrayn")
    assert a["bahr"] != b["bahr"] or a["alternatives"] != b["alternatives"] or a["status"] != b["status"]


def test_eval12_single_symbol_difference_is_a_typo_candidate_not_an_edit():
    ref = "/0/0//0/0/0"
    syms = [{"letter": "ب", "state": s, "idx": i, "word": 0, "l0": i} for i, s in enumerate("/0/0//0/0/")]
    rep = kasr.kasr_report("/0/0//0/0/", ref, syms, "ببببببببب")
    assert rep["single_symbol_fix"] and rep["typo_candidate"] is not None


def test_eval14_engine_never_changes_the_readings_it_reads():
    import copy
    ls = [line(1, "sadr", "/0//0/0", 1), line(2, "ajuz", "/0//0/0", 1)]
    before = copy.deepcopy(ls)
    engine.scan_poem("P", ls, "shatrayn")
    assert ls == before


def test_label_follows_the_tashkeel_of_the_last_letter():
    """6 Nov 2026: فاعلا is cancelled (covered by فاعلن); the مستفع / فعلان pair still follows the tashkeel"""
    sym = lambda *chs: [{"letter": c, "state": "/" if i == 0 else "0", "idx": i, "word": 0} for i, c in enumerate(chs)]
    assert tafilat.is_removed("فاعلا") and "فاعلا" not in tafilat.BY_LABEL
    assert tafilat.resolve_label("فاعلن", sym("ب", "ا"))[0] == "فاعلن" and tafilat.resolve_label("فاعلن", sym("ب", "ن"))[0] == "فاعلن"
    assert tafilat.resolve_label("مستفع", sym("ب", "ا", "ن"))[0] == "فعلان" and tafilat.resolve_label("فعلان", sym("ب", "ب", "ع"))[0] == "مستفع"


from emirati_poetry.wazn import notation


def test_syllable_notation_round_trips_and_marks_the_lone_sakin():
    """Bu Nasser 6 Nov 2026 (rule 1 and 4): ب = moving, – = moving + sākin, 0 = the sākin left alone; | between taf'īlāt"""
    assert notation.syllabic("//0/0/0") == "ب – – –" and notation.syllabic("/00") == "– 0"
    assert notation.syllabic("//0/0/0//0//0", [[0, 6], [7, 12]]) == "ب – – – | ب – ب –"
    assert notation.to_khalili("ب – – – | ب – ب –") == "//0/0/0//0//0" and notation.to_khalili("ب — 0") == "//00"
    assert tafilat.syllabic_of("مستفعلن") == "– – ب –" and tafilat.syllabic_of("مستفعلان") == "– – ب – 0"
    for f in tafilat.FORMS:
        assert notation.to_khalili(f["syllabic"]) == f["khalili"], f["label"]


def test_r3_first_letter_of_a_shatr_must_be_moving():
    """Bu Nasser 6 Nov 2026 (rule 2): a shaṭr never starts on a sākin; a flag for the owner, never an edit"""
    assert [f["rule"] for f in phonotactics.check("0/0//0")] == ["R3"]
    assert phonotactics.check("/0/0//0") == []
    bad = {"id": "X", "position": "sadr", "bayt_no": 1, "reading": "بْبَ بَبْ", "original": "بب بب", "source": "owner", "status": "confirmed"}
    v = engine.scan_poem("P", [bad, line(2, "sadr", "/0/0", 2), line(3, "sadr", "/0/0", 3)], "shatrayn")["lines"]
    x = next(l for l in v if l["hemistich_id"] == "X")
    assert x["rule_flags"][0]["rule"] == "R3" and x["verdict"]["wazn"] == "review" and "R3" in x["verdict"]["reason"]


def test_two_sakin_ending_points_to_an_an_at_tafila():
    """Bu Nasser 6 Nov 2026 (rule 4): every listed form has a مذال twin ending in ان / ات; the twin names the same baḥr"""
    assert tafilat.mudhal_of("مستفعلن") == "مستفعلان" and tafilat.mudhal_of("فاعلاتن") == "فاعلاتان" and tafilat.mudhal_of("فا") == "فاع"
    plain, twin = lib.BY_ID["3"], lib.BY_ID["3+"]
    assert twin["khalili"] == plain["khalili"] + "0" and twin["tafilat"][-1] == "فاعلاتان" and twin["mudhal"] and lib.same_bahr(plain, twin)
    assert "7a+" not in lib.BY_ID                                   # فا + sākin is already 7b (فاع)
    res = engine.scan_poem("P", [line(i, "sadr", "/0/0//0/0/0//0/0//0/0" + "0", i) for i in range(1, 4)], "shatrayn")
    assert res["poem"]["bahr"] == "المسحوب" and res["lines"][0]["tafilat"][-1]["label"] == "فاعلاتان"
    assert res["poem"]["references_syllabic"]["sadr"] == "– – ب – | – – ب – | – ب – – 0"


def test_three_foot_hajini_is_named():
    """6 Nov 2026 (Asma's note on MIT-0090): مستفعلن فاعلن مستفعلن and مستفعلن فاعل مستفعلن are الهجيني; with the extra sākin too"""
    sadr = [line(i, "sadr", "/0/0//0" + "/0//0" + "/0/0//0" + "0", i) for i in range(1, 4)]
    ajuz = [line(10 + i, "ajuz", "/0/0//0" + "/0/0" + "/0/0//0" + "0", i) for i in range(1, 4)]
    p = engine.scan_poem("P", sadr + ajuz, "shatrayn")["poem"]
    assert p["bahr"] == "الهجيني" and p["naming_status"] == "ok"


def test_zihaf_layer_switch_keeps_the_candidate_on_record():
    r = engine.scan_line(line(8, "sadr", "//0//0/0/0//0", 8)); r["variants"] = [(r["metrical"], [])]
    on, _ = engine.verdict(r, "/0/0//0/0/0//0", None, zihaf_layer=True)
    off, _ = engine.verdict(r, "/0/0//0/0/0//0", None, zihaf_layer=False)
    assert on["wazn"] == "salim" and on["reason"] == "zihaf"
    assert off["wazn"] == "kasr" and off["zihaf_candidate"][0]["name"] == "خبن" and not off.get("fit_with_zihaf")


def test_eval17_flagged_line_equal_to_reference_is_still_review():
    bad = {"id": "X", "position": "sadr", "bayt_no": 1, "reading": "بَبْبْ", "original": "ببب", "source": "owner", "status": "confirmed"}
    v = engine.scan_poem("P", [bad, {**bad, "id": "Y", "bayt_no": 2}], "shatrayn")["lines"]
    assert all(l["verdict"]["wazn"] != "salim" for l in v if l["rule_flags"])


def test_two_sukun_fold_happens_before_the_reference_is_chosen():
    """owner 4 Nov 2026: /00 inside a word is heard as /0/; lines that differ only by this share one reference"""
    folded = {"id": "F", "position": "sadr", "bayt_no": 1, "reading": "بَبْ بَابْ بَبْ", "original": "بب باب بب", "source": "owner", "status": "confirmed"}
    plain = {"id": "P", "position": "sadr", "bayt_no": 2, "reading": "بَبْ بَبْ بَبَبْ", "original": "بب بب ببب", "source": "owner", "status": "confirmed"}
    res = engine.scan_poem("P", [folded, plain, {**plain, "id": "Q", "bayt_no": 3}], "shatrayn")
    by = {l["hemistich_id"]: l for l in res["lines"]}
    assert by["F"]["khalili"] == "/0/00/0" and by["F"]["khalili_metrical"] == "/0/0//0"
    assert res["poem"]["references"]["sadr"] == "/0/0//0"
    assert by["F"]["verdict"]["wazn"] == "salim" and by["F"]["verdict"]["fit_strict"] is False and by["F"]["licences_used"][0]["licence"] == "two_sukun"
    assert by["P"]["verdict"]["fit_strict"] is True
    assert res["poem"]["fit_by_class"]["sadr"] == {"read": 3, "strict": 2, "with_licences": 3, "with_zihaf": 3, "total": 3}


def test_line_end_two_sukun_is_not_folded():
    r = engine.scan_line({"id": "X", "position": "sadr", "bayt_no": 1, "reading": "بَبْ بَابْ", "original": "بب باب", "source": "owner", "status": "confirmed"})
    assert r["khalili"] == "/0/00" and r["metrical"] == "/0/00"


def test_owner_anchor_replaces_the_vote_and_keeps_it_as_a_check():
    ls = [line(i, "sadr", "/0//0/0", i) for i in range(1, 6)] + [line(9, "sadr", "/0/0//0", 9)]
    res = engine.scan_poem("P", ls, "shatrayn", anchors={"sadr": ["/0/0//0"]})
    p = res["poem"]
    assert p["references"]["sadr"] == "/0/0//0" and p["reference_source"]["sadr"] == "owner_anchor" and p["vote"]["sadr"] == "/0//0/0"
    by = {l["hemistich_id"]: l for l in res["lines"]}
    assert by["L9"]["verdict"]["wazn"] == "salim" and by["L9"]["verdict"]["fit_strict"] is True
    assert by["L1"]["verdict"]["wazn"] == "kasr"


def test_anchor_with_two_allowed_forms():
    ls = [line(1, "ajuz", "/0//0/0", 1), line(2, "ajuz", "/0//0", 2)]
    res = engine.scan_poem("P", ls, "shatrayn", anchors={"ajuz": ["/0//0/0", "/0//0"]})
    assert all(l["verdict"]["wazn"] == "salim" for l in res["lines"])


from emirati_poetry.wazn import zihaf


def test_zihaf_khabn_of_mustafilun_is_salim_in_the_hashw():
    ref = "/0/0//0" * 3
    assert zihaf.fit("//0//0" + "/0/0//0" * 2, ref, ["مستفعلن"] * 3) == [{"foot": 1, "label": "مستفعلن", "variant": "مفاعلن", "name": "خبن", "at_end": False, "scope": "any"}]
    assert zihaf.fit(ref, ref, ["مستفعلن"] * 3) == []
    assert zihaf.fit("/0///0" + "/0/0//0" * 2, ref, ["مستفعلن"] * 3) is None          # طي: rejected (///)


def test_zihaf_in_the_last_foot_is_review_not_salim():
    r = engine.scan_line(line(9, "sadr", "/0/0//0//0//0", 9))
    r["variants"] = [(r["metrical"], [])]                                   # no licence path: isolate the zihāf layer
    v, _ = engine.verdict(r, "/0/0//0/0/0//0", None)
    assert v["wazn"] == "review" and v["reason"] == "zihaf_at_end" and v["zihaf_used"][0]["at_end"]
    r = engine.scan_line(line(8, "sadr", "//0//0/0/0//0", 8)); r["variants"] = [(r["metrical"], [])]
    v, _ = engine.verdict(r, "/0/0//0/0/0//0", None)
    assert v["wazn"] == "salim" and v["reason"] == "zihaf" and v["fit_with_zihaf"] is True


def test_khabab_variants_only_in_khabab():
    assert zihaf.fit("//0/0/0", "/0/0/0/0", ["فعلن", "فعلن"], bahr="الخبب") is not None
    assert zihaf.fit("//0/0/0", "/0/0/0/0", ["فعلن", "فعلن"], bahr="الردح") is None


def test_poem_balance_counts_lines_and_bayts():
    ls = [line(i, "sadr", "/0/0//0/0/0//0", i) for i in range(1, 6)] + [line(10 + i, "ajuz", "/0/0//0/0/0//0", i) for i in range(1, 6)]
    ls.append(line(99, "sadr", "/0/0//0/0/0/0/0", 6))                       # a 6th bayt whose sadr differs from the reference -> kasr
    ls.append(line(98, "ajuz", "/0/0//0/0/0//0", 6))
    b = engine.scan_poem("P", ls, "shatrayn")["poem"]["balance"]
    assert b["lines"] == 12 and b["lines_salim"] == 11 and b["bayts"] == 6 and b["bayts_clean"] == 5 and b["broken_bayts"] == [6] and b["band"] == "minor"
