#!/usr/bin/env python3
"""
learn_from_anchors3.py - patterns learned from Asma's anchor-sheet edits of 4 Nov 2026 (evening), applied only where they turn a
non-fitting line into one that fits its class reference (strict, licence or listed zihāf), with a whole-corpus check that no line
which fitted stops fitting. Patterns (word junctions, so they could not be learned from single words):
  J1  «…Xْ بِC…» → «…Xِ بْC…»   the preposition ب loses its vowel and leans on the previous word, whose last letter takes a kasra
      (3 of her 6 edits). Also for وِ / لِ / فِ one-letter particles (same move), tried separately.
  J2  «…Xْ اِC…» → «…Xِ C…»     hamzat al-waṣl after a sākin: the alif goes, the vowel moves back (1 edit; her rule «ما لا يُنطق لا يُكتب»)
  J3  «…Xَ اَC…» → «…Xَ C…»     an alif al-waṣl written after a vowel is dropped (1 edit)
  J4  «…Cْ وُC…» → «…CُوْC…»    the conjunction و merges with the previous word as a madd (1 edit)
Output: changes written to the golden workbook with marks_source owner-learned3-<date>, plus a review file for Asma.
"""
import json, os, re, sys, unicodedata, collections, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "src")); os.chdir(os.path.dirname(HERE))
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import ds03_sync as sync, ds03_scan_v3 as v3

N = lambda s: unicodedata.normalize("NFC", str(s).strip()) if s is not None else ""
SUK, KAS, FAT, DAM = "ْ", "ِ", "َ", "ُ"
C = "[ب-ي]"                          # a consonant letter (no hamza forms, no alif)
MADD = "اويى"

def gen(text):
    """-> [(pattern, new_text)] every single application of a learned junction pattern"""
    out = []
    for name, rx, rep in (
        ("J1 ب", re.compile(f"({C}){SUK} ب{KAS}({C})"), lambda m: f"{m.group(1)}{KAS} ب{SUK}{m.group(2)}"),
        ("J1 و/ل/ف", re.compile(f"({C}){SUK} ([ولف]){KAS}({C})"), lambda m: f"{m.group(1)}{KAS} {m.group(2)}{SUK}{m.group(3)}"),
        ("J2 ا after sākin", re.compile(f"({C}){SUK} [اأ]([{KAS}{FAT}{DAM}])({C}){SUK}"), lambda m: f"{m.group(1)}{m.group(2)} {m.group(3)}{SUK}"),
        ("J3 ا after vowel", re.compile(f"([{KAS}{FAT}{DAM}]) [اأ][{KAS}{FAT}{DAM}]({C})"), lambda m: f"{m.group(1)} {m.group(2)}"),
        ("J4 و merges", re.compile(f"({C}){SUK} و{DAM}({C})"), lambda m: f"{m.group(1)}{DAM}و{SUK}{m.group(2)}"),
    ):
        for m in rx.finditer(text):
            if m.group(1) in MADD and name.startswith("J1"):      # a madd letter cannot take the kasra; the ه/ي cases she edited are consonants here
                continue
            out.append((name, text[:m.start()] + rep(m) + text[m.end():]))
    return out

def main():
    date = datetime.date.today().isoformat()
    hem, poems = sync.load_corpus("data/ds01/export")
    rd = {r["hemistich_id"]: r for r in sync.read_jsonl("data/ds03/tables/readings.jsonl") if r["source"] == "owner"}
    anch, _ = v3.load_anchors()
    def verdicts(readings):
        res = v3.scan_poems(readings, hem, poems, set(), anch)
        return {L["hemistich_id"]: (L["verdict"]["wazn"], L["verdict"].get("reason")) for r in res.values() for L in r["lines"]}
    base = verdicts(rd)
    # candidates: per non-fitting line, every single pattern application; keep those whose line becomes salim when applied alone
    cands = []
    for hid, r in rd.items():
        if base[hid][0] == "salim": continue
        for name, new in gen(N(r["text"])):
            cands.append((hid, name, new))
    print("candidates:", len(cands), collections.Counter(c[1] for c in cands))
    # evaluate each candidate alone (poem-level rescan is cheap: scan only that poem)
    accepted = {}
    by_poem = collections.defaultdict(list)
    for hid, name, new in cands: by_poem[hem[hid]["poem_id"]].append((hid, name, new))
    for pid, items in by_poem.items():
        sub = {h: r for h, r in rd.items() if hem[h]["poem_id"] == pid}
        for hid, name, new in items:
            if hid in accepted: continue
            trial = dict(sub); trial[hid] = dict(sub[hid], text=new)
            v = verdicts(trial)
            if v[hid][0] == "salim" and all(v[h][0] == "salim" for h in sub if base[h][0] == "salim"):
                accepted[hid] = (name, new, v[hid][1])
    print("accepted alone:", len(accepted), collections.Counter(a[0] for a in accepted.values()))
    # whole-corpus check with all accepted together
    trial = {h: (dict(r, text=accepted[h][1]) if h in accepted else r) for h, r in rd.items()}
    after = verdicts(trial)
    broke = [h for h in rd if base[h][0] == "salim" and after[h][0] != "salim"]
    notfit = [h for h in accepted if after[h][0] != "salim"]
    for h in broke + notfit:                                       # drop the whole poem's accepted set if interactions appear
        pid = hem[h]["poem_id"]
        for k in [k for k in accepted if hem[k]["poem_id"] == pid]: accepted.pop(k, None)
    if broke or notfit:
        trial = {h: (dict(r, text=accepted[h][1]) if h in accepted else r) for h, r in rd.items()}; after = verdicts(trial)
        assert not [h for h in rd if base[h][0] == "salim" and after[h][0] != "salim"]
    print("final accepted:", len(accepted), "| dropped for interactions:", len(broke) + len(notfit))
    # write golden
    sync.lock_check(sync.XLSX); wb = load_workbook(sync.XLSX); n = 0
    for sheet in sync.SHEETS:
        w = wb[sheet]; head = {c.value: c.column for c in w[1] if c.value}
        for row in range(2, w.max_row + 1):
            hid = w.cell(row, head["hemistich_id"]).value
            if hid in accepted: w.cell(row, head["reading"]).value = accepted[hid][1]; w.cell(row, head["marks_source"]).value = f"owner-learned3-{date}"; n += 1
    wb.save(sync.XLSX); print("written:", n)
    # review file
    out = Workbook(); ws = out.active; ws.title = "ما طُبّق"; ws.sheet_view.rightToLeft = True
    ws.append(["poem_id", "hemistich_id", "القاعدة المتعلَّمة", "القراءة قبل", "القراءة بعد", "الحكم بعد", "ملاحظة أسماء"])
    for hid in sorted(accepted, key=lambda h: (hem[h]["poem_id"], h)):
        name, new, reason = accepted[hid]; ws.append([hem[hid]["poem_id"], hid, name, N(rd[hid]["text"]), new, {"strict": "سليم", None: "سليم", "licence": "سليم برخصة", "zihaf": "سليم بزحاف"}.get(reason, reason), ""])
    for c in ws[1]: c.font, c.fill, c.alignment = Font(bold=True), PatternFill("solid", fgColor="D9E2F3"), Alignment(horizontal="center", wrap_text=True)
    for i, wd in enumerate([11, 15, 18, 42, 42, 12, 24], 1): ws.column_dimensions[get_column_letter(i)].width = wd
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top", horizontal="right")
        row[6].fill = PatternFill("solid", fgColor="FFF4CC")
    ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
    s2 = out.create_sheet("القواعد"); s2.sheet_view.rightToLeft = True
    for t in ["المتعلَّم من تعديلات أسماء في ورقة المرجع (4 نوفمبر، مساءً)، ولم يُطبَّق إلا حيث يجعل شطرًا غير موافق موافقًا لمرجع صفّه، مع التحقق أن أي شطر كان موافقًا بقي موافقًا:",
              "J1: الباء (ومثلها و/ل/ف) تفقد حركتها وتتكئ على الكلمة قبلها، وآخر حرف في تلك الكلمة يأخذ كسرة.",
              "J2: ألف الوصل بعد ساكن تسقط وتنتقل حركتها إلى الحرف الساكن قبلها.",
              "J3: ألف الوصل المكتوبة بعد حركة تسقط.",
              "J4: واو العطف المضمومة بعد ساكن تندمج مدًّا في الكلمة قبلها."]: s2.append([t])
    s2.column_dimensions["A"].width = 120
    out.save(f"data/ds03/owner/DS03_learned3_applied_{date}.xlsx")

if __name__ == "__main__":
    main()
