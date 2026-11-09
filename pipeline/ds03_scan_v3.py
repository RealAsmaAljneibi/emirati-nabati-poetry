#!/usr/bin/env python3
"""
ds03_scan_v3.py - the DS03-v3 scan (ADR-0007, Expert Rules v3.2): readings -> Khalili string -> R1/R2/F1 -> units -> baḥr
templates -> per-class consistency -> verdicts. Called by ds03_sync.py (`scan`) and by rescan_ds03.py. Reads
readings.jsonl and the DS01 export; writes ONLY derived tables (delete and rebuild any time). No 2s/3s, no pattern field.
Rule zero: the readings are never edited.
"""
import collections, csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from emirati_poetry.wazn import engine, khalili as kh, tafilat as tf        # noqa: E402

ANCHORS = "data/ds03/owner/DS03_reference_anchors.xlsx"
AR_CLASS = {"صدر": "sadr", "عجز": "ajuz", "مشطور": "line"}


def load_anchors(path=ANCHORS):
    """the owner's reference sheet -> {poem_id: {class: [metrical strings]}}, most frequent first. A row counts when the owner
    filled her /0 string or her taf'ilat (labels -> string via tafilat_v3). Unknown labels are returned in the problems list."""
    import collections, re, unicodedata
    if not os.path.exists(path):
        return {}, []
    from openpyxl import load_workbook
    ws = load_workbook(path, read_only=True)["المرجع"]
    rows = list(ws.iter_rows(values_only=True)); head = {str(h or "").strip(): i for i, h in enumerate(rows[0])}
    pick = lambda *words: max(i for h, i in head.items() if all(w in h for w in words))     # the owner's columns come last
    K, T, C, P = pick("الرموز"), pick("التفاعيل"), pick("الموقع"), pick("poem_id")
    got, problems = collections.defaultdict(lambda: collections.defaultdict(collections.Counter)), []
    for r in rows[1:]:
        k = str(r[K] or "").strip(); t = str(r[T] or "").strip()
        if not k and not t:
            continue
        if not k:
            labels = [re.sub("[\u064b-\u0652]", "", unicodedata.normalize("NFC", x)) for x in t.split()]
            bad = [x for x in labels if x not in tf.BY_LABEL]
            if bad:
                problems.append((r[head["hemistich_id"]], bad)); continue
            k = "".join(tf.khalili_of(x) for x in labels)
        got[r[P]][AR_CLASS.get(str(r[C]).strip(), r[C])][k] += 1
    return {pid: {c: [s for s, _ in cnt.most_common()] for c, cnt in by.items()} for pid, by in got.items()}, problems



def rj(path):
    if not os.path.exists(path) or not os.path.getsize(path):
        return []
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def wj(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


EXCLUSIONS = os.path.join(os.path.dirname(__file__), "..", "src", "emirati_poetry", "config", "bayt_exclusions.tsv")


def load_exclusions(path=EXCLUSIONS):
    """-> {hemistich_id: reason}: lines Asma excluded from a poem's metre (e.g. an epigraph bayt by another poet). They are not scanned."""
    if not os.path.exists(path):
        return {}
    rows = [l.rstrip("\n").split("\t") for l in open(path, encoding="utf-8")][1:]
    return {r[0]: r[1] for r in rows if r and r[0]}


BAHR_RULINGS = os.path.join(os.path.dirname(__file__), "..", "src", "emirati_poetry", "config", "poem_bahr_rulings.tsv")


def load_bahr_rulings(path=BAHR_RULINGS):
    """-> {poem_id: {"bahr", "source", "date", "note"}}: the expert's naming of a poem's baḥr (docs/expert-rulings.md). It is reported
    beside the engine's name (`bahr_expert`), never used by the scan."""
    if not os.path.exists(path):
        return {}
    rows = [l.rstrip("\n").split("\t") for l in open(path, encoding="utf-8")]
    head = rows[0]
    return {r[0]: dict(zip(head[1:], r[1:])) for r in rows[1:] if r and r[0]}


def scan_poems(chosen, hem, poems, recheck=frozenset(), anchors=None, zihaf_layer=None):
    """chosen: {hemistich_id: reading row}. -> {poem_id: engine result}; lines of the owner's list get the extra reason owner_recheck"""
    excluded = load_exclusions()
    rulings = load_bahr_rulings()
    by_poem = collections.defaultdict(list)
    for hid, r in chosen.items():
        h = hem.get(hid)
        if h and (r.get("text") or "").strip() and hid not in excluded:
            by_poem[h["poem_id"]].append({"id": hid, "hemistich_id": hid, "position": h["position"], "bayt_no": h["bayt_no"],
                                          "reading": r["text"], "original": h["original_text"],
                                          "source": "expert" if r["source"] == "expert" else "owner", "status": r["status"],
                                          "reading_id": r["reading_id"]})
    out = {}
    for pid, ls in by_poem.items():
        ls.sort(key=lambda l: (l["bayt_no"], l["position"] != "sadr"))
        res = engine.scan_poem(pid, ls, poems[pid]["verse_structure"], (anchors or {}).get(pid), zihaf_layer)
        res["poem"]["bahr_expert"] = (rulings.get(pid) or {}).get("bahr")
        rid = {l["hemistich_id"]: l["reading_id"] for l in ls}
        for row in res["lines"]:
            row["reading_id"] = rid[row["hemistich_id"]]
            if row["hemistich_id"] in recheck:
                row["verdict"]["status"] = "review"
                row["verdict"]["reason"] = ((row["verdict"].get("reason") or "") + "; owner_recheck").lstrip("; ")
        out[pid] = res
    return out


def write_tables(out, hem, poems, results, links=None):
    scans, verdicts, labels, letters = [], [], [], []
    poem_json, poem_rows = [], []
    for pid, res in sorted(results.items()):
        p = res["poem"]
        for L in res["lines"]:
            hid = L["hemistich_id"]
            original = hem[hid]["original_text"]
            scans.append({k: L[k] for k in ("reading_id", "hemistich_id", "class", "reading_source", "reading_status", "khalili", "khalili_metrical", "fold_indices",
                                           "khalili_divided", "khalili_syllabic", "division", "khalili_map", "rule_flags", "units", "units_ar", "tafilat", "match", "licences_used", "zihaf_used",
                                           "kasr_spans_L0", "rhyme")} | {"basis": "owner", "verdict": L["verdict"]})
            v = L["verdict"]
            verdicts.append({"hemistich_id": hid, "reading_id": L["reading_id"], "wazn": v["wazn"], "qafiya": v["qafiya"],
                             "status": v["status"], "reason": v.get("reason"), "qafiya_reason": v.get("qafiya_reason"),
                             "kasr_spans": L["kasr_spans_L0"], "fit_strict": v.get("fit_strict"),
                             "fit_with_licences": v.get("fit_with_licences"), "fit_with_zihaf": v.get("fit_with_zihaf"), "zihaf_used": v.get("zihaf_used", []), "typo_candidate": v.get("typo_candidate"),
                             "origin": "engine"})
            labels.append({"hemistich_id": hid, "khalili": L["khalili"], "reference": p["references"].get(L["class"]),
                           "tafilat": [t["label"] for t in L["tafilat"]], "matched_form": L["match"]["form_id"],
                           "unresolved": v["status"] == "review", "rawi": (L["rhyme"] or {}).get("rawi")})
            by_idx = collections.defaultdict(list)
            for s in L["khalili_map"]:
                if s["l0"] is not None:
                    by_idx[s["l0"]].append(s["state"])
            for i, ch in enumerate(original):
                if "ء" <= ch <= "ي":
                    states = by_idx.get(i, [])
                    state = "silent" if not states else "doubled" if len(states) > 1 else "moving" if states[0] == "/" else "sakin"
                    letters.append({"hemistich_id": hid, "char_index": i, "letter": ch, "state": state, "label_source": "silver"})
        poem_json.append(p)
        fc = p["fit_by_class"]
        n = sum(c["total"] for c in fc.values())
        poem_rows.append({
            "poem_id": pid, "bahr": p["bahr"] or "", "bahr_expert": p.get("bahr_expert") or "", "alternatives": " / ".join(p["alternatives"]), "naming_status": p["naming_status"],
            "meter_category": p["meter_category"] or "", "tarooq_sadr": p["tarooq_sadr"] or "", "tarooq_ajuz": p["tarooq_ajuz"] or "",
            "tarooq_line": p["tarooq_line"] or "", "bayt_form": p["bayt_form"], "rhyme_structure": p["rhyme_structure"],
            "poem_kind": p["poem_kind"], "reference_sadr": p["references"].get("sadr") or "", "reference_ajuz": p["references"].get("ajuz") or "",
            "reference_line": p["references"].get("line") or "",
            "reference_sadr_syllabic": p["references_syllabic"].get("sadr") or "", "reference_ajuz_syllabic": p["references_syllabic"].get("ajuz") or "",
            "reference_line_syllabic": p["references_syllabic"].get("line") or "",
            "reference_sadr_divided": p["references_divided"].get("sadr") or "", "reference_ajuz_divided": p["references_divided"].get("ajuz") or "",
            "reference_line_divided": p["references_divided"].get("line") or "",
            "division_complete": p["division_check"]["complete"], "division_lines": p["division_check"]["lines"],
            "reference_source": "/".join(sorted(set(p["reference_source"].values()))),
            "fit_strict": sum(c["strict"] for c in fc.values()), "fit_with_licences": sum(c["with_licences"] for c in fc.values()), "fit_with_zihaf": sum(c.get("with_zihaf", 0) for c in fc.values()),
            "lines_read": sum(c["read"] for c in fc.values()), "lines": n, "verse_structure": poems[pid]["verse_structure"],
            "balance_pct_lines": p["balance"]["pct_lines"], "balance_pct_bayts": p["balance"]["pct_bayts"], "bayts": p["balance"]["bayts"],
            "bayts_clean": p["balance"]["bayts_clean"], "broken_bayts": " ".join(map(str, p["balance"]["broken_bayts"])), "balance_band": p["balance"]["band"]})
    wj(os.path.join(out, "scans.jsonl"), scans)
    wj(os.path.join(out, "verdicts.jsonl"), verdicts)
    wj(os.path.join(out, "hemistich_labels.jsonl"), labels)
    wj(os.path.join(out, "letters.jsonl"), letters)
    wj(os.path.join(out, "poem_analysis.jsonl"), poem_json)
    if not os.path.exists(os.path.join(out, "injected_errors.jsonl")):
        open(os.path.join(out, "injected_errors.jsonl"), "w").close()
    with open(os.path.join(out, "poem_labels.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(poem_rows[0]) if poem_rows else ["poem_id"])
        w.writeheader()
        w.writerows(poem_rows)
    return scans, verdicts, poem_rows
