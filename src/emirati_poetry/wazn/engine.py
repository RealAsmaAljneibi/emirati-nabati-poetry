"""
engine.py - the poem scan of Expert Rules v3.2 (METHODOLOGY §9, v3 §11 S0-S10). Output = DS03-v3 (v3 §12).
Rule zero: readings are only read. No pattern field and no 2/3 field exists anywhere in the output.
Verdict vocabulary: wazn "salim" | "kasr" | "review" | None (no reading); status "ok" | "review".
Two sākins (owner, 4 Nov 2026; licence two_sukun, book S1:2586): the owner's readings are phonetic, so a word like /00 ends in two
sākins; the metre hears the second as moving. The fold is applied BEFORE the class reference is chosen (otherwise the same foot
splits into several strings and no string wins). `khalili` stays the raw string; `metrical` is the folded one; a line whose raw
string differs from its metrical string and fits only through the fold is سليم with licences_used two_sukun (strict fit = raw).
"""
import collections
from collections import Counter

from . import bahr_library as lib, consistency, kasr as kasr_mod, khalili, licences as lic, match, notation, phonotactics, qafiya as qf, tafilat as tf, units, zihaf

# The zihāf layer (§11.2, video-source rules). Bu Nasser (6 Nov 2026) does not agree with it; whether it stays is Asma's decision.
# False = a line that fits only through a zihāf is a kasr candidate; the layer still runs and reports `zihaf_candidate` for the record.
ZIHAF_LAYER = True


def fold(khalili, symbols):
    """-> (metrical string, [indices folded]). The second of two sākins inside one word becomes moving, never at the line end."""
    out, idx = list(khalili), []
    for i in range(1, len(khalili) - 1):
        if khalili[i] == "0" and khalili[i - 1] == "0" and symbols[i]["word"] == symbols[i - 1]["word"]:
            out[i] = "/"
            idx.append(i)
    return "".join(out), idx


def scan_line(line):
    """line: {"id", "hemistich_id"?, "position", "bayt_no"?, "reading", "original"?, "source", "status"?} -> dict (per-shatr part of v3 §12)"""
    r = khalili.scan_symbols(line.get("reading"), line.get("original"), "expert" if line.get("source") == "expert" else "owner")
    base = {"hemistich_id": line.get("hemistich_id") or line["id"], "position": line["position"], "bayt_no": line.get("bayt_no"),
            "class": consistency.class_of(line["position"]), "reading_source": line.get("source", "owner"),
            "reading_status": line.get("status"), "original": line.get("original")}
    if r is None:
        return {**base, "khalili": None, "metrical": None, "fold": [], "symbols": [], "rule_flags": [], "units": [], "variants": []}
    flags = phonotactics.check(r["khalili"], r["symbols"])
    metrical, folded = fold(r["khalili"], r["symbols"])
    for f in flags:
        a, b = f["symbol_span"]
        f["L0_span"] = khalili.l0_spans(r["symbols"], a, b, line.get("original"))
    return {**base, "khalili": r["khalili"], "metrical": metrical, "fold": folded, "symbols": r["symbols"], "dropped_letters": r["dropped"],
            "rule_flags": flags, "units": units.parse(metrical) if not any(f["rule"] == "R1" for f in flags) else [],
            "variants": lic.variants(metrical, r["symbols"])}


def _darb(variants, ref, ref_form):
    """poem licence (book S1:2694): the line matches the reference up to its last taf'ila and ends on another taf'ila"""
    if not ref_form:
        return None
    keep = len(ref) - len(tf.khalili_of(ref_form["tafilat"][-1]))
    for s, used in variants:
        if s != ref and s[:keep] == ref[:keep] and s[keep:] in tf.BY_KHALILI and keep > 0:
            return used + [{"licence": "darb", "index": None, "source": lic.LICENCES["darb"]["source"]}]
    return None


def verdict(line, ref, ref_form, allowed=None, bahr=None, zihaf_layer=None):
    """-> (verdict dict, licences_used list). `ref` is the class reference (a metrical string); `allowed` the set of strings the
    class accepts (the owner's anchors may list more than one, e.g. two ḍarb forms); default {ref}.
    `zihaf_layer` None -> the module default ZIHAF_LAYER."""
    zihaf_layer = ZIHAF_LAYER if zihaf_layer is None else zihaf_layer
    k = line["metrical"]
    allowed = set(allowed or ()) | ({ref} if ref else set())
    two_sukun = [{"licence": "two_sukun", "index": i, "source": lic.LICENCES["two_sukun"]["source"]} for i in line.get("fold", [])]
    if k is None:
        return {"wazn": None, "status": "review", "reason": "no_reading", "fit_strict": None, "fit_with_licences": None}, []
    if line["rule_flags"]:
        v = {"wazn": "review", "status": "review", "reason": "rule_flag:" + ",".join(sorted({f["rule"] for f in line["rule_flags"]})),
             "fit_strict": None, "fit_with_licences": None}
        if ref and k != ref:
            v["kasr_hint"] = kasr_mod.kasr_report(k, ref, line["symbols"], line.get("original"))
        return v, []
    if not ref:
        return {"wazn": "review", "status": "review", "reason": "no_reference", "fit_strict": None, "fit_with_licences": None}, []
    if k in allowed:
        if line["khalili"] in allowed:
            return {"wazn": "salim", "status": "ok", "reason": None, "fit_strict": True, "fit_with_licences": True}, []
        return {"wazn": "salim", "status": "ok", "reason": "licence", "fit_strict": False, "fit_with_licences": True}, two_sukun
    used = next((u for s, u in line["variants"] if s in allowed), None) or _darb(line["variants"], ref, ref_form)
    if used is not None:
        return {"wazn": "salim", "status": "ok", "reason": "licence", "fit_strict": False, "fit_with_licences": True}, two_sukun + used
    # zihāf layer (§11.2): foot by foot against each allowed string; a zihāf in the last foot acts like an ʿilla -> review
    labels = ref_form["tafilat"] if ref_form and ref_form["khalili"] == ref else None
    best = None
    for a in sorted(allowed, key=lambda x: x != ref):
        z = zihaf.fit(k, a, labels if a == ref else None, bahr)
        if z and (best is None or len(z) < len(best)):
            best = z
    if best and zihaf_layer:
        if any(u["at_end"] for u in best):
            return {"wazn": "review", "status": "review", "reason": "zihaf_at_end", "fit_strict": False, "fit_with_licences": False,
                    "fit_with_zihaf": False, "zihaf_used": best}, two_sukun
        return {"wazn": "salim", "status": "ok", "reason": "zihaf", "fit_strict": False, "fit_with_licences": False,
                "fit_with_zihaf": True, "zihaf_used": best}, two_sukun
    mine = lib.forms_for(k)
    if mine and ref_form and any(lib.same_bahr(ref_form, f) for f in mine):
        return {"wazn": "review", "status": "review", "reason": "tarooq_mix", "fit_strict": False, "fit_with_licences": False}, []
    rep = kasr_mod.kasr_report(k, ref, line["symbols"], line.get("original"))
    v = {"wazn": "kasr", "status": "review", "reason": "kasr_in_wazn", "fit_strict": False, "fit_with_licences": False,
         "typo_candidate": rep["typo_candidate"], "single_symbol_fix": rep["single_symbol_fix"], "kasr_spans_L0": rep["kasr_spans_L0"],
         "differences": rep["differences"]}
    if best:                                       # layer off: recorded, not accepted
        v["zihaf_candidate"] = best
    return v, []


def scan_poem(poem_id, lines, verse_structure="shatrayn", anchors=None, zihaf_layer=None):
    """lines: [{"id","position","bayt_no","reading","original","source","status"}]; anchors: {class: [metrical strings]} written by
    the owner (DS03_reference_anchors.xlsx) - when given for a class they ARE the reference and the vote is kept only as a check.
    zihaf_layer: None -> ZIHAF_LAYER. -> {"poem": {...}, "lines": [...]}"""
    scanned = [scan_line(l) for l in lines]
    classes = {}
    for s in scanned:
        classes.setdefault(s["class"], []).append(s)
    refs = {c: consistency.reference([{"khalili": s["metrical"], "flags": s["rule_flags"], "source": s["reading_source"]} for s in ls])
            for c, ls in classes.items()}
    vote = {c: r["khalili"] for c, r in refs.items()}
    for c in refs:
        refs[c]["source"] = "vote"
        if anchors and anchors.get(c):
            refs[c] = {"khalili": anchors[c][0], "support": None, "n": len(classes[c]), "tie": [], "source": "owner_anchor",
                       "allowed": list(anchors[c]), "vote": vote[c]}
    # qafiya first: rhyme_structure decides the shared templates
    feats = {c: [qf.features(s["symbols"]) for s in ls] for c, ls in classes.items()}
    for c, fs in feats.items():
        mode = qf.rawi_choice(fs)
        for f in fs:
            if f:
                qf.with_letters(f, mode)
    qres, shares = {}, {}
    for c, fs in feats.items():
        ref, share, per = qf.analyse_class(fs)
        qres[c], shares[c] = (ref, per), share
    rhyme = qf.structure(verse_structure, shares.get("sadr", 0), shares.get("ajuz", shares.get("line", 0)))
    bayt_form = "mashtour" if verse_structure == "mashtour" else "shatrayn"
    # naming: when the owner's anchor allows several strings, name the poem by the first that is a listed form
    naming = match.name_poem({c: next((x for x in r.get("allowed", [r["khalili"]]) if lib.forms_for(x)), r["khalili"]) for c, r in refs.items()}, rhyme, bayt_form)
    dous = qf.possible_dous([(s["bayt_no"], c, f["word"]) for c, ls in classes.items() for s, f in zip(ls, feats[c]) if f and s["bayt_no"] is not None])
    out_lines, fit = [], Counter()
    nbayts = len({s["bayt_no"] for s in scanned if s["bayt_no"] is not None})
    for c, ls in classes.items():
        ref = refs[c]["khalili"]
        form = lib.BY_ID.get(naming["form_ids"].get(c)) if naming["form_ids"] else None
        qref, per = qres[c]
        for s, f, q in zip(ls, feats[c], per):
            v, used = verdict(s, ref, form, refs[c].get("allowed"), naming["bahr"], zihaf_layer)
            v.setdefault("fit_with_zihaf", bool(v.get("fit_with_licences")))
            qv = _qafiya_verdict(q, rhyme, c, s, dous)
            labels = _labels(s, form, ref)
            div = _division(s, form, ref, labels)
            out_lines.append({
                "hemistich_id": s["hemistich_id"], "position": s["position"], "class": c, "bayt_no": s["bayt_no"],
                "reading_source": s["reading_source"], "reading_status": s["reading_status"],
                "khalili": s["khalili"], "khalili_metrical": s["metrical"], "fold_indices": s["fold"],
                "khalili_divided": div["divided"], "khalili_syllabic": div["syllabic"],
                "division": {"labels": div["labels"], "spans": div["spans"], "origin": div["origin"], "complete": div["complete"]},
                "khalili_map": [{k: x[k] for k in ("letter", "state", "word", "idx", "l0")} for x in s["symbols"]],
                "rule_flags": s["rule_flags"], "units": s["units"], "units_ar": units.arabic(s["units"]),
                "tafilat": labels, "match": {"form_id": naming["form_ids"].get(c), "bahr": naming["bahr"], "tarooq": naming["tarooq"].get(c)},
                "verdict": {**v, "qafiya": qv["verdict"], "qafiya_reason": qv["reason"], "label_origin": labels[0]["origin"] if labels else None},
                "licences_used": used, "zihaf_used": v.get("zihaf_used", []), "kasr_spans_L0": v.get("kasr_spans_L0", []),
                "rhyme": {k: f[k] for k in ("word", "tail", "rawi", "radf", "wasl", "tasis", "dakhil")} if f else None,
            })
            fit[(c, "read")] += s["khalili"] is not None
            fit[(c, "strict")] += bool(v.get("fit_strict"))
            fit[(c, "licences")] += bool(v.get("fit_with_licences"))
            fit[(c, "zihaf")] += bool(v.get("fit_with_zihaf"))
    ref_div = {c: _ref_division(r["khalili"], lib.BY_ID.get(naming["form_ids"].get(c)) if naming["form_ids"] else None) for c, r in refs.items()}
    # poem balance (Asma, 4 Nov 2026): the size of the error instead of dropping the poem. A bayt is clean when every line of it is سليم.
    by_bayt = collections.defaultdict(list)
    for L in out_lines:
        by_bayt[L["bayt_no"]].append(L["verdict"]["wazn"] == "salim")
    n_salim = sum(1 for L in out_lines if L["verdict"]["wazn"] == "salim")
    broken = sorted(b for b, oks in by_bayt.items() if not all(oks))
    balance = {"lines": len(out_lines), "lines_salim": n_salim, "pct_lines": round(100 * n_salim / len(out_lines), 1) if out_lines else None,
               "bayts": len(by_bayt), "bayts_clean": len(by_bayt) - len(broken), "pct_bayts": round(100 * (len(by_bayt) - len(broken)) / len(by_bayt), 1) if by_bayt else None,
               "broken_bayts": broken,
               "band": None if not out_lines else "balanced" if n_salim == len(out_lines) else "minor" if n_salim / len(out_lines) >= .9 else "partial" if n_salim / len(out_lines) >= .7 else "weak"}
    poem = {"poem_id": poem_id, "bahr": naming["bahr"], "balance": balance, "alternatives": naming["alternatives"], "naming_status": naming["status"],
            "naming_reason": naming["reason"], "tarooq_sadr": naming["tarooq"].get("sadr"), "tarooq_ajuz": naming["tarooq"].get("ajuz"),
            "tarooq_line": naming["tarooq"].get("line"), "meter_category": naming["meter_category"], "custom": naming["custom"],
            "bayt_form": bayt_form, "rhyme_structure": rhyme, "poem_kind": "qasida" if nbayts >= 7 else "qita",
            "references": {c: r["khalili"] for c, r in refs.items()}, "reference_source": {c: r["source"] for c, r in refs.items()},
            "references_syllabic": {c: d["syllabic"] for c, d in ref_div.items()},
            "references_divided": {c: d["divided"] for c, d in ref_div.items()},
            "reference_feet": {c: d["labels"] for c, d in ref_div.items()},
            # Bu Nasser (9 Nov 2026): the separator is essential; every line's two writings must carry one between every two feet
            "division_check": {"lines": len(out_lines), "complete": sum(1 for L in out_lines if L["division"]["complete"]),
                               "origins": dict(Counter(L["division"]["origin"] or "none" for L in out_lines))},
            "zihaf_layer": ZIHAF_LAYER if zihaf_layer is None else zihaf_layer,
            "reference_allowed": {c: r.get("allowed", [r["khalili"]]) for c, r in refs.items()}, "vote": vote, "reference_ties": {c: r["tie"] for c, r in refs.items() if r["tie"]},
            "fit_by_class": {c: {"read": fit[(c, "read")], "strict": fit[(c, "strict")], "with_licences": fit[(c, "licences")],
                                 "with_zihaf": fit[(c, "zihaf")], "total": len(ls)} for c, ls in classes.items()},
            "n_lines": len(scanned), "possible_dous_count": len(dous)}
    return {"poem": poem, "lines": out_lines}


def _qafiya_verdict(q, rhyme, cls, s, dous):
    if q in ("unknown",):
        return {"verdict": None, "reason": "no_rhyme_info"}
    if q == "ok":
        v = {"verdict": "ok", "reason": None}
    elif rhyme == "muhmala" and cls == "sadr":
        v = {"verdict": "ok", "reason": "sadr_free_in_muhmala"}                    # not a qafiya kasr (BN-N p.6)
    else:
        v = {"verdict": "review", "reason": q}
    if s["bayt_no"] is not None and (s["bayt_no"], cls) in dous:
        v["reason"] = (v["reason"] + "; " if v["reason"] else "") + "possible_dous"
    return v


def _ref_feet(ref, form):
    """the feet of a class reference: the matched form's, else the free division (match.segment). -> list of labels"""
    if not ref:
        return []
    if form and form["khalili"] == ref:
        return list(form["tafilat"])
    return list(match.segment(ref) or [])


def _ref_division(ref, form):
    """the class reference in both writings, divided: {"divided": '/0/0//0 | …', "syllabic": '– – ب – | …', "labels": [...]}"""
    if not ref:
        return {"divided": None, "syllabic": None, "labels": []}
    names = _ref_feet(ref, form)
    spans = tf.tile(ref, names) if names else None
    return {"divided": notation.divided(ref, spans), "syllabic": notation.syllabic(ref, spans), "labels": names}


def _division(s, form, ref, labels):
    """Every line gets a division into feet, so that both prosodic writings carry the separator (Bu Nasser: essential; 9 Nov 2026).
    origin: "form" (the line equals the matched baḥr form), "reference" (equals the class reference; free division), "line" (the
    line's own string tiled into listed feet: licence, zihāf and kasr lines), "reference_aligned" (no listed feet tile it: cut at the
    reference's foot lengths, a piece that is no listed foot is labelled '؟'), "undivided" (no reference either), None (no string).
    The division of a line that is not its reference is a display, not a verdict."""
    k = s["metrical"]
    if not k:
        return {"labels": [], "spans": [], "origin": None, "divided": "", "syllabic": "", "complete": True}
    if labels:
        names, origin = [t["label"] for t in labels], "form" if form and k == form["khalili"] else "reference"
    elif form and k == form["khalili"]:
        names, origin = list(form["tafilat"]), "form"
    else:
        names, origin = list(match.segment(k) or []), "reference" if k == ref else "line"
    spans = tf.tile(k, names) if names else None
    if not spans:
        ref_names = _ref_feet(ref, form)
        spans, names, pos = [], [], 0
        for n in ref_names:
            if pos >= len(k):
                break
            piece = k[pos:pos + len(tf.khalili_of(n))]
            spans.append([pos, pos + len(piece) - 1]); names.append(tf.default_label(piece) or "؟"); pos += len(piece)
        if pos < len(k):
            spans.append([pos, len(k) - 1]); names.append(tf.default_label(k[pos:]) or "؟")
        origin = "reference_aligned" if ref_names else "undivided"
    divided = notation.divided(k, spans)
    return {"labels": names, "spans": spans, "origin": origin, "divided": divided, "syllabic": notation.syllabic(k, spans),
            "complete": notation.complete(divided, len(spans))}


def _labels(s, form, ref):
    """taf'ila labels with spans for a line that equals the class reference (the matched form); else the custom division."""
    k = s["metrical"]
    if not k or s["rule_flags"]:
        return []
    names = None
    if form and k == form["khalili"]:
        names = form["tafilat"]
    elif k == ref and not form:
        names = list(match.segment(k) or [])
    if not names:
        return []
    spans = tf.tile(k, names)
    if not spans:
        return []
    out = []
    for lab, (a, b) in zip(names, spans):
        label, origin = tf.resolve_label(lab, s["symbols"][a:b + 1])
        out.append({"label": label, "khalili": k[a:b + 1], "symbol_span": [a, b], "origin": origin,
                    "L0_span": khalili.l0_spans(s["symbols"], a, b, s.get("original"))})
    return out
