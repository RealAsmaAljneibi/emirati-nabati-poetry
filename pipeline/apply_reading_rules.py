#!/usr/bin/env python3
"""
apply_reading_rules.py - apply the owner-approved writing rules of the expert's notes («ما يُنطق يُكتب / ما لا يُنطق لا يُكتب»,
BN-N pp.9-10) and the owner's own conventions to the confirmed readings, as PROPOSALS. Rule zero: `reading` is never written;
output = data/ds03/owner/DS03_readings_rules_proposal.xlsx (+ .jsonl next to the tables). The owner accepts line by line; a second
script applies the accepted lines with a backup. Only mechanical rules are applied; the helping vowel between two sākins, the R1
places and the pronoun ه (به/بهي) are left to the owner (reading_checks workbook).
Rules (each change is listed per line):
  A hidden alif: هاذا هاذي هاذه ذالك لاكن اللاه الرحمان إلاه       (ما يُنطق يُكتب)
  B shadda -> two letters, first sakin (owner rule F, 31 Oct 2026)
  C tanwin mark -> vowel + نْ (owner convention P4)
  D alif of ال after a word ending in a vowel: not written (ما لا يُنطق لا يُكتب); an unmarked lam before a doubled sun letter: not written
  E silent alif after واو الجماعة (قالوا -> قالو): not written
  F tatweel removed
"""
import json, os, re, sys, unicodedata, collections

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "src"))
os.chdir(os.path.dirname(HERE))
import ds03_sync as sync
from emirati_poetry.wazn import khalili, engine

V = "[َُِ]"; M = "[ً-ْ]"; SUK = "ْ"
HIDDEN = [("A هاذا", re.compile("(هَ)(ذ)"), lambda m: m.group(1) + "ا" + m.group(2), lambda bare: bare.startswith("هذ") and not bare.startswith("هاذ")),
          ("A ذالك", re.compile("(ذَ)(ل)"), lambda m: m.group(1) + "ا" + m.group(2), lambda bare: bare in ("ذلك", "ذلكم", "كذلك")),
          ("A لاكن", re.compile("(لَ)(ك)"), lambda m: m.group(1) + "ا" + m.group(2), lambda bare: bare.startswith("لكن") or bare in ("ولكن", "ولكنه")),
          ("A اللاه", re.compile(f"(ل{M}*ل{M}*)(ه)"), lambda m: m.group(1) + "ا" + m.group(2), lambda bare: bare in ("الله", "والله", "بالله", "تالله", "لله", "فالله", "يالله", "ياالله")),
          ("A الرحمان", re.compile(f"(مَ)(ن{M}*)$"), lambda m: m.group(1) + "ا" + m.group(2), lambda bare: bare in ("الرحمن", "رحمن", "والرحمن")),
          ("A إلاه", re.compile("(لَ)(ه)"), lambda m: m.group(1) + "ا" + m.group(2), lambda bare: bare in ("إله", "اله", "الإله", "الاله"))]
TANWIN = {"ً": "َ" + "ن" + SUK, "ٌ": "ُ" + "ن" + SUK, "ٍ": "ِ" + "ن" + SUK}
bare = lambda w: re.sub(M, "", w)


def apply(text):
    t = unicodedata.normalize("NFC", text); changes = []
    if "ـ" in t: t = t.replace("ـ", ""); changes.append("F تطويل")
    words = t.split(" "); out = []
    for i, w in enumerate(words):
        b = bare(w); prev = out[-1] if out else ""
        for name, rx, rep, cond in HIDDEN:
            if cond(b) and rx.search(w):
                w2 = rx.sub(rep, w, count=1)
                if w2 != w: changes.append(name); w = w2; b = bare(w)
        if re.search("[ً-ٍ]", w):
            w = re.sub("[ً-ٍ]", lambda m: TANWIN[m.group(0)], w); changes.append("C تنوين ← نْ")
        if "ّ" in w:
            w = sync.split_shadda(w); changes.append("B شدّة ← حرفان")
        # D: alif of ال / unmarked lam before a doubled sun letter, after a word ending in a vowel (not at the line start)
        if prev and re.search(f"{V}$|{V}[اوي]$|{V}ى$", prev) and re.match("^ا(?![ً-ْ])ل", w):
            if re.match("^ال(?![ً-ْ])(.)ْ\\1", w):      # sun letter already split: اشْشَ -> شْشَ
                w = w[2:]; changes.append("D ألف الوصل واللام الشمسية")
            elif re.match("^الْ", w):
                w = w[1:]; changes.append("D ألف الوصل")
        # E: silent alif after waw al-jama'a
        if re.search("وْا$", w):
            w = w[:-1]; changes.append("E ألف بعد واو الجماعة")
        out.append(w)
    return " ".join(out), changes


def main():
    sync.lock_check(sync.XLSX)
    hem, poems = sync.load_corpus("data/ds01/export")
    readings = sync.read_jsonl("data/ds03/tables/readings.jsonl")
    chosen = sync.chosen_readings([r for r in readings if r["source"] == "owner"])
    rows, stat = [], collections.Counter()
    for hid, r in sorted(chosen.items(), key=lambda kv: (hem[kv[0]]["poem_id"], hem[kv[0]]["bayt_no"], hem[kv[0]]["position"] != "sadr")):
        new, ch = apply(r["text"])
        if not ch: continue
        for c in ch: stat[c] += 1
        k0 = khalili.scan_symbols(unicodedata.normalize("NFC", r["text"]))["khalili"]; k1 = khalili.scan_symbols(new)["khalili"]
        rows.append({"hemistich_id": hid, "poem_id": hem[hid]["poem_id"], "reading": r["text"], "proposed": new, "changes": ch,
                     "khalili_before": k0, "khalili_after": k1, "metre_changes": k0 != k1})
    os.makedirs("data/ds03/owner", exist_ok=True)
    with open("data/ds03/tables/readings_rules_proposal.jsonl", "w", encoding="utf-8") as f:
        for x in rows: f.write(json.dumps(x, ensure_ascii=False) + "\n")
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    wb = Workbook(); ws = wb.active; ws.title = "اقتراحات"; ws.sheet_view.rightToLeft = True
    ws.append(["poem_id", "hemistich_id", "القراءة الحالية", "القراءة بعد القواعد", "القواعد المطبَّقة", "الرموز قبل", "الرموز بعد", "الوزن يتغيّر؟", "أقبل؟ (نعم/لا)", "ملاحظة"])
    for x in rows:
        ws.append([x["poem_id"], x["hemistich_id"], x["reading"], x["proposed"], "؛ ".join(x["changes"]), x["khalili_before"], x["khalili_after"], "نعم" if x["metre_changes"] else "لا", "", ""])
    for c in ws[1]: c.font, c.fill, c.alignment = Font(bold=True), PatternFill("solid", fgColor="D9E2F3"), Alignment(horizontal="center", wrap_text=True)
    for i, w in enumerate([11, 15, 42, 42, 30, 24, 24, 9, 10, 24], 1): ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top", horizontal="right")
        row[8].fill = PatternFill("solid", fgColor="FFF4CC")
    ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
    s2 = wb.create_sheet("القواعد"); s2.sheet_view.rightToLeft = True
    for line in __doc__.split("Rules")[1].strip().split("\n"): s2.append([line.strip()])
    s2.append([]); s2.append(["العدد لكل قاعدة:"])
    for k, n in stat.most_common(): s2.append([k, n])
    s2.column_dimensions["A"].width = 90
    wb.save("data/ds03/owner/DS03_readings_rules_proposal.xlsx")
    print(len(rows), "lines with a proposal;", sum(1 for x in rows if x["metre_changes"]), "where the metre string changes;", dict(stat))


if __name__ == "__main__":
    main()
