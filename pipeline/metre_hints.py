#!/usr/bin/env python3
"""
metre_hints.py - Asma's idea (4 Nov 2026): in a poem whose class reference is known (her anchor, or a vote that equals a listed
template), a line that does not fit is most often one or two harakāt away from it. For such lines this script proposes the
smallest harakāt change that makes the line equal an allowed reference string, as a PROPOSAL only:
  * sākin -> moving: the sukūn becomes a kasra (Asma's helping-vowel rule); a madd letter in that place is only a hint ("the
    madd is heard short") because the letter itself would have to change;
  * moving -> sākin: the vowel becomes a sukūn;
  * a missing sākin after a vowel: the madd letter of that vowel is inserted (fatḥa->ا, ḍamma->و, kasra->ي), marked as a letter change;
  * at most 2 edits; 3+ = "no proposal" (likely a real kasr or another ṭārūq).
Rule zero: nothing is written to `reading`; output data/ds03/owner/DS03_metre_hints.xlsx. Accepted lines are later tagged
marks_source = metre-guided-<date> so the datasheet can count them.
"""
import json, os, sys, unicodedata, collections

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "src"))
os.chdir(os.path.dirname(HERE))
import ds03_sync as sync
from emirati_poetry.wazn import khalili, kasr as kasr_mod, letter_states as ls

SUKUN, KASRA = "ْ", "ِ"
MADD = {"ا", "و", "ي", "ى"}
VOWEL_MADD = {"َ": "ا", "ُ": "و", "ِ": "ي"}
MARKS = set("ًٌٍَُِّْ")


def marks_span(text, idx):
    """(start, end) of the combining marks right after the base letter at idx"""
    j = idx + 1
    while j < len(text) and text[j] in MARKS:
        j += 1
    return idx + 1, j


def propose(text, symbols, line_k, ref):
    """-> (new text, [descriptions], n_edits, letter_change) or None"""
    rep = kasr_mod.kasr_report(line_k, ref, symbols, None)
    ops = rep["differences"]
    if not ops or len(ops) > 2:
        return None
    edits, letter_change = [], False
    for op in ops:
        a = op["line_span"][0]
        if op["op"] == "replace" and len(op["expected"]) == len(op["found"]) == 1:
            s = symbols[min(a, len(symbols) - 1)]
            if op["expected"] == "/":
                if s["letter"] in MADD:
                    edits.append(("hint", s, "حرف مدّ يُسمع قصيرًا: يحتاج تغيير الحرف لا الحركة")); letter_change = True
                else:
                    edits.append(("mark", s, KASRA, f"{s['letter']}ْ ← {s['letter']}ِ"))
            else:
                edits.append(("mark", s, SUKUN, f"{s['letter']}َ/ِ/ُ ← {s['letter']}ْ"))
        elif op["op"] == "delete" and op["expected"] == "0" and a > 0:        # the line lacks a sākin: a madd after the previous vowel
            s = symbols[a - 1]
            edits.append(("madd", s, f"مدّ بعد {s['letter']}")); letter_change = True
        elif op["op"] == "insert" and op["found"] == "0":                      # the line has an extra sākin: a madd heard short / an extra letter
            s = symbols[a]
            edits.append(("hint", s, f"حرف زائد في الوزن: {s['letter']}")); letter_change = True
        else:
            return None
    # apply mark edits (and madd insertions) from the end of the text backwards
    chars = list(text); desc = []
    for e in sorted(edits, key=lambda e: -e[1]["idx"]):
        kind, s = e[0], e[1]
        st, en = marks_span(text, s["idx"])
        if kind == "mark":
            keep = [c for c in chars[st:en] if c == "ّ"]
            chars[st:en] = keep + [e[2]]; desc.append(e[3])
        elif kind == "madd":
            v = next((c for c in chars[st:en] if c in VOWEL_MADD), None)
            if not v:
                return None
            chars[en:en] = [VOWEL_MADD[v], SUKUN]; desc.append(e[2] + f" ({VOWEL_MADD[v]})")
        else:
            desc.append(e[2])
    return "".join(chars), desc, len(ops), letter_change


def main():
    date = sys.argv[1] if len(sys.argv) > 1 else "2026-11-04"
    hem, poems = sync.load_corpus("data/ds01/export")
    readings = {r["hemistich_id"]: r for r in sync.read_jsonl("data/ds03/tables/readings.jsonl") if r["source"] == "owner"}
    P = {p["poem_id"]: p for p in sync.read_jsonl("data/ds03/tables/poem_analysis.jsonl")}
    S = {s["hemistich_id"]: s for s in sync.read_jsonl("data/ds03/tables/scans.jsonl")}
    rows, stat = [], collections.Counter()
    for hid, s in S.items():
        v = s["verdict"]
        if v["wazn"] == "salim":
            continue
        pid = hem[hid]["poem_id"]; p = P[pid]; cls = s["class"]
        allowed = p["reference_allowed"].get(cls) or ([p["references"].get(cls)] if p["references"].get(cls) else [])
        if not allowed or not s["khalili"]:
            stat["no reference"] += 1; continue
        if not s["match"].get("form_id") and p["reference_source"].get(cls) != "owner_anchor":
            stat["reference is not a template nor an anchor"] += 1; continue
        text = unicodedata.normalize("NFC", readings[hid]["text"])
        r = khalili.scan_symbols(text); symbols = r["symbols"]
        best = None
        for ref in allowed:
            got = propose(text, symbols, s["khalili"], ref)
            if got and (best is None or got[2] < best[2]):
                best = got + (ref,)
        if not best:
            stat["3+ edits or a letter change: no proposal"] += 1
            rows.append([pid, hid, text, "", "", "", s["khalili"], "", " / ".join(allowed), "—", p["reference_source"][cls], "لا اقتراح (٣ تعديلات فأكثر)", ""]); continue
        new, desc, n, letter_change = best[:4]
        k_new = khalili.scan_symbols(new)["khalili"]
        ok = k_new in allowed
        stat[f"{n} edit(s)" + (" + letter change" if letter_change else "")] += 1
        rows.append([pid, hid, text, new if not letter_change else "", "؛ ".join(desc), n, s["khalili"], k_new if not letter_change else "", " / ".join(allowed),
                     "نعم" if ok and not letter_change else ("تلميح فقط" if letter_change else "لا"), p["reference_source"][cls],
                     "عالية" if n == 1 and not letter_change else ("متوسطة" if not letter_change else "تلميح"), ""])
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    wb = Workbook(); ws = wb.active; ws.title = "اقتراحات الوزن"; ws.sheet_view.rightToLeft = True
    ws.append(["poem_id", "hemistich_id", "القراءة الحالية", "المقترح", "التعديل", "عدد التعديلات", "الرموز الآن", "الرموز بعد", "مرجع الصف (المسموح)", "يطابق بعد؟", "مصدر المرجع", "الثقة", "أقبل؟"])
    for r in sorted(rows, key=lambda r: (r[0], r[1])): ws.append(r)
    for c in ws[1]: c.font, c.fill, c.alignment = Font(bold=True), PatternFill("solid", fgColor="D9E2F3"), Alignment(horizontal="center", wrap_text=True)
    for i, w in enumerate([11, 15, 40, 40, 30, 8, 24, 24, 30, 10, 12, 9, 10], 1): ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top", horizontal="right")
        row[12].fill = PatternFill("solid", fgColor="FFF4CC")
    ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
    s2 = wb.create_sheet("الفكرة"); s2.sheet_view.rightToLeft = True
    for t in ["فكرة أسماء (4 نوفمبر): إذا عُرف مرجع الصف (من ورقة المرجع أو من قالب مطابق) فالشطر الذي لا يوافقه غالبًا يبعد عنه حركة أو حركتين.",
              "المقترح هنا هو أصغر تغيير في الحركات يجعل الشطر يساوي المرجع: ساكن ← كسرة (قاعدة الحركة المساعدة)، حركة ← سكون، أو مدّ ناقص.",
              "ثلاثة تعديلات فأكثر = لا اقتراح؛ الأرجح كسر حقيقي أو طاروق آخر. تغيير الحروف = تلميح فقط.",
              "اقتراحات لا غير؛ لا شيء كُتب في القراءات. ما تقبلينه يُوسَم metre-guided ليُحصى في ورقة البيانات."]: s2.append([t])
    s2.column_dimensions["A"].width = 130
    wb.save("data/ds03/owner/DS03_metre_hints.xlsx")
    print(len(rows), "non-fitting lines considered;", dict(stat))


if __name__ == "__main__":
    main()
