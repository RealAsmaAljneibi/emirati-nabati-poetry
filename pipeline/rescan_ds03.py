#!/usr/bin/env python3
"""
rescan_ds03.py - Step 4 of the 3 Nov 2026 session: re-scan every owner-confirmed reading with the DS03-v3 engine and write the
review package to data/reports/rescan_<date>/ (rescan.jsonl, poems.jsonl, an Arabic review workbook, summary.md).
Rule zero: the owner's workbook and readings.jsonl are hashed before and after; any difference aborts. Nothing is written to
the owner's workbook or to the DS03 tables. The "previous verdict" comes from the backed-up tables of the retired 2s/3s scan
(data/backup/ds03_tables_2s3s_20261103/scans.jsonl); the 2/3 code itself is not run.
Usage: python pipeline/rescan_ds03.py [--date 2026-11-03]
"""
import argparse, collections, csv, hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.chdir(ROOT)
import ds03_scan_v3 as v3          # noqa: E402
import ds03_sync as sync           # noqa: E402
from emirati_poetry.wazn import schema   # noqa: E402

WORKBOOK = sync.XLSX
READINGS = "data/ds03/tables/readings.jsonl"
OLD_SCANS = "data/backup/ds03_tables_2s3s_20261103/scans.jsonl"
OLD_POEMS = "data/backup/ds03_tables_2s3s_20261103/poem_labels.csv"
WAZN_AR = {"salim": "سليم", "kasr": "كسر محتمل", "review": "للمراجعة", None: "بلا قراءة"}
QAFIYA_AR = {"ok": "سليمة", "review": "للمراجعة", None: ""}
REASON_AR = {"licence": "سليم برخصة", "zihaf": "سليم بزحاف", "zihaf_at_end": "زحاف في آخر الشطر: يلزم تكراره في كل الأبيات", "tarooq_mix": "اختلاف طاروق في بحر واحد", "kasr_in_wazn": "خروج عن مرجع الصف",
             "no_reference": "لا مرجع للصف", "no_reading": "لا قراءة", "owner_recheck": "في قائمة إعادة التدقيق"}


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def owner_hash():
    """hash of the files that hold the owner's fields; the reading text itself is hashed row by row too"""
    rs = [r for r in sync.read_jsonl(READINGS) if r["source"] in ("owner", "expert")]
    cells = hashlib.sha256("\n".join(f"{r['reading_id']}|{r['text']}" for r in sorted(rs, key=lambda r: r["reading_id"])).encode()).hexdigest()
    return {"workbook": sha(WORKBOOK) if os.path.exists(WORKBOOK) else None, "readings_file": sha(READINGS), "owner_reading_text": cells}


def prev_verdict(old):
    if old is None or old.get("fits_blueprint") is None:
        return "بلا حكم"
    return "سليم" if old["fits_blueprint"] else "خارج النمط"


def reason_ar(v):
    parts = []
    for x in (v.get("reason") or "").replace(";", ",").split(","):
        x = x.strip()
        if x:
            parts.append(REASON_AR.get(x, x.replace("rule_flag:", "تنبيه ")))
    return "؛ ".join(parts)


def fit_text(pc, key):
    c = pc.get(key)
    return f"{c['strict']}/{c['total']}" if c else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=__import__("datetime").date.today().isoformat())   # never the date of an older report: it would overwrite it
    a = ap.parse_args()
    out = f"data/reports/rescan_{a.date}"
    os.makedirs(out, exist_ok=True)
    sync.lock_check(WORKBOOK)
    before = owner_hash()

    hem, poems = sync.load_corpus("data/ds01/export")
    readings = sync.read_jsonl(READINGS)
    chosen = sync.chosen_readings([r for r in readings if sync.is_gold(r)])
    anchors, bad_anchor_rows = v3.load_anchors()
    results = v3.scan_poems(chosen, hem, poems, sync.recheck_ids(), anchors)
    old = {r["hemistich_id"]: r for r in sync.read_jsonl(OLD_SCANS) if r.get("basis") == "owner"}
    old_poems = {r["poem_id"]: r for r in csv.DictReader(open(OLD_POEMS, encoding="utf-8"))}

    lines = [dict(L, poem_id=pid) for pid, res in results.items() for L in res["lines"]]
    problems = schema.validate_all(lines)
    for L in lines:
        o = old.get(L["hemistich_id"])
        L["previous"] = {"fits_blueprint": None if o is None else o.get("fits_blueprint"), "with_licences": bool(o and o.get("licences"))}
        L["changed"] = (prev_verdict(o) == "سليم") != (L["verdict"]["wazn"] == "salim")
    with open(f"{out}/rescan.jsonl", "w", encoding="utf-8") as f:
        for L in lines:
            f.write(json.dumps(L, ensure_ascii=False) + "\n")
    with open(f"{out}/poems.jsonl", "w", encoding="utf-8") as f:
        for pid, res in sorted(results.items()):
            f.write(json.dumps(res["poem"], ensure_ascii=False) + "\n")

    write_workbook(f"{out}/DS03_rescan_review_{a.date}.xlsx", results, lines, hem, old, old_poems)
    write_summary(f"{out}/summary.md", results, lines, old, old_poems, problems)

    after = owner_hash()
    if before != after:
        sys.exit(f"ABORT (rule zero): an owner field changed during the re-scan\nbefore {before}\nafter  {after}")
    json.dump({"before": before, "after": after, "identical": True}, open(f"{out}/owner_hash_check.json", "w"), indent=1)
    strict = sum(1 for L in lines if L["verdict"].get("fit_strict"))
    lic = sum(1 for L in lines if L["verdict"].get("fit_with_licences"))
    print(f"re-scan: {len(lines)} lines, {len(results)} poems; strict fit {strict}, with licences {lic} (old 2/3 method: "
          f"{sum(1 for o in old.values() if o.get('fits_blueprint'))}); schema problems: {len(problems)}; owner hash identical -> {out}")


def write_workbook(path, results, lines, hem, old, old_poems):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    wb = Workbook()

    def sheet(title, head, rows, widths, first=False):
        ws = wb.active if first else wb.create_sheet()
        ws.title = title
        ws.sheet_view.rightToLeft = True
        ws.append(head)
        for r in rows:
            ws.append(r)
        for c in ws[1]:
            c.font, c.fill = Font(bold=True), PatternFill("solid", fgColor="D9E2F3")
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top", horizontal="right")
        return ws

    prow = []
    for pid, res in sorted(results.items()):
        p, fc = res["poem"], res["poem"]["fit_by_class"]
        ol = [o for hid, o in old.items() if hid.startswith(pid + "_")]
        old_fit = f"{sum(1 for o in ol if o.get('fits_blueprint'))}/{len(ol)}"
        changed = sum(1 for L in lines if L["poem_id"] == pid and L["changed"])
        prow.append([pid, len({L['bayt_no'] for L in res["lines"]}), "مشطور" if p["bayt_form"] == "mashtour" else "شطران",
                     p["bahr"] or ("مخصص: " + ("، ".join(p["alternatives"]) or "بلا اسم")), p["tarooq_sadr"] or "", p["tarooq_ajuz"] or "",
                     p["references"].get("sadr") or p["references"].get("line") or "", p["references"].get("ajuz") or "",
                     p["rhyme_structure"], fit_text(fc, "sadr") or fit_text(fc, "line"), fit_text(fc, "ajuz"), old_fit, changed])
    sheet("ملخص القصائد", ["poem_id", "عدد الأبيات", "شكل البيت", "البحر", "طاروق الصدور", "طاروق الأعجاز", "مرجع الصدور (/0 بعد الطيّ)",
                          "مرجع الأعجاز (/0 بعد الطيّ)", "بنية القافية", "الصدور السليمة/المجموع", "الأعجاز السليمة/المجموع",
                          "السليم/المجموع (الطريقة السابقة)", "أشطر تغيّر حكمها"], prow, [12, 9, 9, 18, 14, 14, 30, 30, 12, 12, 12, 16, 10], first=True)

    srows, review, ar = [], [], {"sadr": "صدر", "ajuz": "عجز", "line": "بيت مشطور"}
    for L in sorted(lines, key=lambda L: (L["poem_id"], L["bayt_no"] or 0, L["position"] != "sadr")):
        v, o = L["verdict"], old.get(L["hemistich_id"])
        r = hem[L["hemistich_id"]]
        kasr_txt = "؛ ".join(f"{r['original_text'][a:b]}" for a, b in L["kasr_spans_L0"]) if L["kasr_spans_L0"] else ""
        flags = "، ".join(f"{f['rule']}@{f['symbol_span'][0]}-{f['symbol_span'][1]}" for f in L["rule_flags"])
        div = L.get("division") or {}
        feet = " ".join(t["label"] for t in L["tafilat"]) or (" ".join(div.get("labels") or []) + (" (تقسيم للعرض)" if div.get("labels") else ""))
        row = [L["poem_id"], L["hemistich_id"], ar[L["class"]], None, f"{L['reading_source']}/{L['reading_status']}", L["khalili"] or "", L.get("khalili_divided") or L.get("khalili_metrical") or "",
               L.get("khalili_syllabic") or "", " ".join(L["units_ar"]) if L["units_ar"] else "", feet, flags,
               WAZN_AR[v["wazn"]] + (f" — {reason_ar(v)}" if v.get("reason") else ""),
               QAFIYA_AR[v["qafiya"]] + (f" ({v['qafiya_reason']})" if v.get("qafiya_reason") else ""), kasr_txt, prev_verdict(o),
               "نعم" if L["changed"] else "", ""]
        srows.append(row)
        if v["status"] == "review" or L["rule_flags"] or v.get("qafiya") == "review":
            review.append([row[0], row[1], row[2], None, row[6], row[10], row[11], row[12], row[13], row[14]])
    # the reading text: read straight from the chosen readings so it is the owner's text, unchanged
    texts = {x["reading_id"]: x["text"] for x in sync.read_jsonl(READINGS)}
    rid = {L["hemistich_id"]: L["reading_id"] for L in lines}
    for row in srows:
        row[3] = texts.get(rid[row[1]], "")
    for row in review:
        row[3] = texts.get(rid[row[1]], "")
    sheet("الأشطر", ["poem_id", "hemistich_id", "الموقع", "القراءة", "المصدر/الحالة", "الرموز (/0)", "الرموز بعد الطيّ، مقسّمة |", "المقاطع (ب – 0)، مقسّمة |", "الأسباب والأوتاد", "التفاعيل",
                    "التنبيهات (R1/R2/R3/F1)", "حكم الوزن", "حكم القافية", "موضع الكسر", "الحكم السابق", "تغيّر؟", "ملاحظة أسماء"],
          srows, [11, 15, 9, 38, 14, 30, 30, 30, 34, 26, 16, 26, 16, 20, 12, 7, 24])
    sheet("للمراجعة", ["poem_id", "hemistich_id", "الموقع", "القراءة", "الرموز بعد الطيّ، مقسّمة |", "التنبيهات", "حكم الوزن", "حكم القافية", "موضع الكسر",
                      "الحكم السابق"], review, [11, 15, 9, 38, 30, 16, 28, 16, 20, 12])
    c = collections.Counter((L["verdict"].get("reason") or "").split(";")[0] for L in lines)
    qs = [
        ["Q3", "التغرودة / الحدا / الونّة و«مثناية»: أي اسم يُعتمد؟ (يُسجَّل الاسمان إلى أن يُحسم)", "مؤجَّل", ""],
        ["رخصة", "الساكنان المتجاوران (two_sukun): هل تُقبل داخل الشطر؟", "مقبولة بقرار أسماء 3 نوفمبر", f"{sum(1 for L in lines if any(u['licence']=='two_sukun' for u in L['licences_used']))} شطرًا"],
        ["رخصة", "التنوين (tanwin)", "مقبولة", f"{sum(1 for L in lines if any(u['licence']=='tanwin' for u in L['licences_used']))} شطرًا"],
        ["رخصة", "الخزم (khazm)", "مقبولة", f"{sum(1 for L in lines if any(u['licence']=='khazm' for u in L['licences_used']))} شطرًا"],
        ["رخصة", "تغيّر الضرب (darb)", "مقبولة", f"{sum(1 for L in lines if any(u['licence']=='darb' for u in L['licences_used']))} شطرًا"],
        ["رخصة", "السجع (meter row)", "مقبولة", ""],
        ["عام", "اختلاف الطاروق داخل البحر الواحد (tarooq_mix): هل هو كسر أم تنويع جائز؟", "للخبير", f"{c.get('tarooq_mix', 0)} شطرًا"],
        ["عام", "أشطر تحمل تنبيه R1 (ثلاث حركات متتالية) أو R2: هل هي أخطاء كتابة في القراءة أم لهجة؟", "للخبير", f"{sum(1 for L in lines if L['rule_flags'])} شطرًا"],
    ]
    sheet("أسئلة للخبير", ["البند", "السؤال", "الحالة", "العدد"], qs, [10, 70, 24, 14])
    wb.save(path)


def write_summary(path, results, lines, old, old_poems, problems):
    strict = sum(1 for L in lines if L["verdict"].get("fit_strict"))
    lic = sum(1 for L in lines if L["verdict"].get("fit_with_licences"))
    old_fit = sum(1 for o in old.values() if o.get("fits_blueprint"))
    flags = collections.Counter(f["rule"] for L in lines for f in L["rule_flags"])
    flagged_lines = sum(1 for L in lines if L["rule_flags"])
    wz = collections.Counter(L["verdict"]["wazn"] for L in lines)
    rsn = collections.Counter((L["verdict"].get("reason") or "").split(";")[0] for L in lines)
    dev = collections.Counter()
    for L in lines:
        if L["verdict"]["wazn"] == "kasr":
            for d in L["verdict"].get("differences", [])[:1]:
                dev[f"{d['op']}: expected {d['expected'] or '-'} / found {d['found'] or '-'}"] += 1
    chg_in = sum(1 for L in lines if L["changed"] and L["verdict"]["wazn"] == "salim")
    chg_out = sum(1 for L in lines if L["changed"] and L["verdict"]["wazn"] != "salim")
    mit = results.get("MIT-0016")
    o_mit = [o for hid, o in old.items() if hid.startswith("MIT-0016_")]
    names = collections.Counter(res["poem"]["bahr"] or "custom" for res in results.values())
    with open(path, "w", encoding="utf-8") as f:
        w = lambda s="": f.write(s + "\n")
        w(f"# DS03 re-scan, {os.path.basename(os.path.dirname(path)).replace('rescan_', '')} (Expert Rules v3.2, ADR-0007; METHODOLOGY is the rule source)")
        w()
        w(f"{len(lines)} owner-confirmed readings in {len(results)} poems, scanned with the DS03-v3 engine. The owner's workbook and readings were hashed before and after: identical (`owner_hash_check.json`). Schema problems: {len(problems)}.")
        w()
        w("## Headline numbers")
        w()
        w("| Method | Lines that fit | Share |")
        w("|---|---|---|")
        w(f"| Strict fit (Expert Rules v3 only, no licence) | {strict} of {len(lines)} | {strict/len(lines):.1%} |")
        w(f"| Fit with the allowed licences (two sukūns, tanwīn, khazm, ḍarb) | {lic} of {len(lines)} | {lic/len(lines):.1%} |")
        zi = sum(1 for L in lines if L["verdict"].get("fit_with_zihaf"))
        w(f"| Fit with licences + listed zihāfāt (§11.2: خبن of مستفعلن, قبض of مفاعيلن in the hashw, كف of فاعلاتن, خبب variants) | {zi} of {len(lines)} | {zi/len(lines):.1%} |")
        zc = collections.Counter((u["label"], u["name"]) for L in lines for u in L["verdict"].get("zihaf_used", []) if L["verdict"]["wazn"] == "salim")
        w(f"| …zihāfāt used: {', '.join(f'{l} {n}: {c}' for (l, n), c in zc.most_common())} | | |")
        w(f"| Previous method (2s and 3s, Pattern A/B, with licences) | {old_fit} of {len(lines)} | {old_fit/len(lines):.1%} |")
        w()
        w("The two methods are not the same measure: the old one fitted each line to its poem's Pattern, the new one fits each ṣadr to the ṣadrs and each ʿajuz to the ʿajuz of its poem. Neither number says a line is wrong; a line outside the reference is a kasr *candidate* for the owner's review.")
        w()
        dc = collections.Counter((L.get("division") or {}).get("origin") or "none" for L in lines)
        incomplete = [L["hemistich_id"] for L in lines if not (L.get("division") or {}).get("complete", True)]
        w("## Separator check (Bu Nasser, 9 Nov 2026: the separator between feet is essential to prosodic writing)")
        w()
        w(f"Every line is written twice, `/0` and `ب – 0`, both divided with ` | `. Lines with a separator between every two feet: "
          f"{len(lines) - len(incomplete)} of {len(lines)}" + (f"; incomplete: {', '.join(incomplete)}" if incomplete else "") + ".")
        w("Where the division comes from: " + ", ".join(f"{k} {n}" for k, n in dc.most_common()) +
          " (form = the line equals the matched baḥr form; reference = equals the class reference; line = its own string tiled into listed feet, "
          "for licence, zihāf and kasr lines; reference_aligned = no listed feet tile it, cut at the reference's foot lengths, '؟' marks a piece that is no foot).")
        w()
        w("## Verdicts")
        w()
        for k, n in wz.most_common():
            w(f"- {k}: {n}")
        w()
        w("Reasons: " + ", ".join(f"{k or 'none'} {n}" for k, n in rsn.most_common()))
        w()
        w(f"Changed against the previous method: {chg_in} lines became سليم, {chg_out} lines stopped being سليم.")
        w()
        w("## R1 / R2 / F1 flags (for the owner, never edits)")
        w()
        w(f"{flagged_lines} lines carry at least one flag. " + ", ".join(f"{k}: {n}" for k, n in sorted(flags.items())) + ". A flagged line is never سليم; it goes to review.")
        w()
        w("## Most frequent first deviations (kasr candidates)")
        w()
        for k, n in dev.most_common(8):
            w(f"- {k}: {n}")
        w()
        w("## Baḥr names")
        w()
        for k, n in names.most_common():
            w(f"- {k}: {n} poems")
        w()
        w("## MIT-0016, old vs new")
        w()
        if mit:
            p = mit["poem"]
            ol = old_poems.get("MIT-0016", {})
            w(f"- Old: Pattern {ol.get('pattern', '?')}, {ol.get('bahr_name', '?')}, {sum(1 for o in o_mit if o.get('fits_blueprint'))}/{len(o_mit)} lines fit with licences, {sum(1 for o in o_mit if o.get('fits_blueprint') and not o.get('licences'))}/{len(o_mit)} without (the session prompt quoted 9/28; the backed-up tables of the last 2/3 run say this).")
            w(f"- New: baḥr {p['bahr'] or 'custom'}, ṭarooq ṣadr {p['tarooq_sadr']}, ṭarooq ʿajuz {p['tarooq_ajuz']}, rhyme structure {p['rhyme_structure']}, fit by class {p['fit_by_class']}.")
        w()
        anchored = [(pid, c, res["poem"]) for pid, res in sorted(results.items()) for c in res["poem"]["references"] if res["poem"]["reference_source"][c] == "owner_anchor"]
        w("## Owner anchors (DS03_reference_anchors.xlsx)")
        w()
        w(f"{len(anchored)} classes in {len({a[0] for a in anchored})} poems take the owner's anchor as reference; the vote is kept as a check.")
        w()
        w("| poem | class | anchor (allowed) | vote | agree |")
        w("|---|---|---|---|---|")
        for pid, c, p in anchored:
            w(f"| {pid} | {c} | `{'`, `'.join(p['reference_allowed'][c])}` | `{p['vote'].get(c)}` | {'yes' if p['vote'].get(c) in p['reference_allowed'][c] else 'no'} |")
        w()
        w("## Poems with no matching template (custom)")
        w()
        w("Ruling Q11: the 32 blueprints that were one final element short of a named meter are forms of that meter and are re-derived in Khalīlī. These poems still match no template of v3 §8; each is listed with its old label and its class references (strings of `/` and `0`) for Bu Nasser.")
        w()
        w("| poem | old label (2/3 method) | old fit | reference ṣadr | reference ʿajuz |")
        w("|---|---|---|---|---|")
        for pid, res in sorted(results.items()):
            p = res["poem"]
            if p["bahr"]:
                continue
            o = old_poems.get(pid, {})
            w(f"| {pid} | {o.get('bahr_name') or o.get('bahr_category') or '-'} | {o.get('coverage', '-')} | `{p['references'].get('sadr') or p['references'].get('line') or ''}` | `{p['references'].get('ajuz') or ''}` |")
        w()
        w("## What changed and why")
        w()
        w("- The 2s and 3s, divider rules, group exclusivity and Pattern A/B are gone (owner decision, 3 Nov 2026). A line is scanned as letter states → Khalīlī string → R1/R2/F1 → asbāb and awtād → baḥr templates.")
        w("- Consistency is ṣadr with ṣadrs and ʿajuz with ʿajuz; the reference is the most frequent unflagged Khalīlī string of the class.")
        w("- The allowed licences make a line سليم with `licences_used`; both strict and with-licence numbers are reported.")
        w("- Rhyme (BN notes): rhyme structure, rawī/radf/taʾsīs, `possible_dous` within 7 abyat as evidence only, and a ṣadr mismatch in a muhmala poem is not a qāfiya kasr.")
        w()
        w("## Per-poem table")
        w()
        w("| poem | baḥr | ṭarooq ṣadr | ṭarooq ʿajuz | rhyme | strict | with licences | lines |")
        w("|---|---|---|---|---|---|---|---|")
        for pid, res in sorted(results.items()):
            p = res["poem"]
            s = sum(c["strict"] for c in p["fit_by_class"].values())
            l = sum(c["with_licences"] for c in p["fit_by_class"].values())
            n = sum(c["total"] for c in p["fit_by_class"].values())
            w(f"| {pid} | {p['bahr'] or 'custom'} | {p['tarooq_sadr'] or ''} | {p['tarooq_ajuz'] or ''} | {p['rhyme_structure']} | {s} | {l} | {n} |")


if __name__ == "__main__":
    main()
