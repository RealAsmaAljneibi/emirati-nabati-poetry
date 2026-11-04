#!/usr/bin/env python3
"""
learn_from_anchors4.py - round 4 (4 Nov 2026, night): patterns learned from Asma's 38 anchor-sheet edits, applied only where a change
turns a non-fitting line into one that fits its class reference (strict / licence / listed zihāf), one or two edits per line, with a
whole-corpus check that no fitting line stops fitting. Patterns (names in the review file):
  D   a word Asma doubles (final CC + kasra: كَمْمِ عَدْدِ خِطْطِ عِزْزِ …) - list built from every word she doubled today
  S→  «Cْ CِC» → «Cِ CْC»  the vowel moves back across the junction (J1 generalised to any initial consonant)
  S←  «Cِ CْC» → «Cْ CِC»  the reverse (لَاْزِمْ تِكَدْ… → لَاْزِمِ تْكَدْ…, and مَاْ تْطَاْ… → مَاْ تِطَاْ…)
  Y   a final madd يْ/وْ before a word starting with a sākin takes a kasra (يَاْنِيْ لْعِيْدْ → يَاْنِيِ لْعِيْدْ)
  F   a lone sākin particle فْ/وْ → فِ/وِ
  H   «أْأَ» written for a long vowel → «اْ»
  W   madd + alif al-waṣl: «ِيْ اِC» → «ِ C»; J2 «ْ اِC» → «ِ C»; J3 «َ اَC» → «َ C»; J4 «Cْ وُC» → «CُوْC»
  P   a line-initial word that starts with a sākin gets «اِ» (اِمْنِلْ, اِبْيَاْهِنْ)
  A   an unmarked alif after a fatḥa gets its sukūn (بَلا → بَلَاْ)
  V   «يَاْ » → «يَ » (vocative shortened)
"""
import json, os, re, sys, unicodedata, collections, datetime, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "src")); os.chdir(os.path.dirname(HERE))
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import ds03_sync as sync, ds03_scan_v3 as v3

N = lambda s: unicodedata.normalize("NFC", str(s).strip()) if s is not None else ""
SUK, KAS, FAT, DAM = "ْ", "ِ", "َ", "ُ"
V = f"[{KAS}{FAT}{DAM}]"; M = "[ً-ْ]"
C = "[ب-نه-ي]"            # consonant letters incl. ه ي و (madd handled by rule)
CONS = "[ب-نه]"                 # consonants without و ي
MADD = "اويى"
bare = lambda w: re.sub(M, "", w).replace("ـ", "")

def doubled_words():
    """words Asma turned into final-doubled today: compare the morning readings with the current ones"""
    morning = sorted(glob.glob("data/backup/readings_before_merge_*.jsonl"))[0]
    old = {r["hemistich_id"]: r["text"] for r in map(json.loads, open(morning, encoding="utf-8")) if r["source"] == "owner"}
    now = {r["hemistich_id"]: r["text"] for r in map(json.loads, open("data/ds03/tables/readings.jsonl", encoding="utf-8")) if r["source"] == "owner"}
    out = set()
    for h in now:
        a, b = N(old.get(h, "")).split(), N(now[h]).split()
        if len(a) != len(b): continue
        for x, y in zip(a, b):
            bx, by = bare(x), bare(y)
            if x != y and len(by) == len(bx) + 1 and by[:-1] == bx and by[-1] == by[-2] and y.endswith(by[-1] + KAS):
                out.add(bx)
    return out

DOUBLE = None
def gen(text):
    global DOUBLE
    if DOUBLE is None: DOUBLE = doubled_words()
    out = []
    words = text.split()
    for i, w in enumerate(words):                                  # D
        b = bare(w)
        if b in DOUBLE and re.fullmatch(f".*{C}{SUK}", w) and w[-2] not in MADD:
            out.append(("D", " ".join(words[:i] + [w + w[-2] + KAS] + words[i + 1:])))
    rules = (
        ("S→", re.compile(f"({CONS}){SUK} ({C}){KAS}({C})"), lambda m: f"{m.group(1)}{KAS} {m.group(2)}{SUK}{m.group(3)}"),
        ("S←", re.compile(f"({CONS}){KAS} ({C}){SUK}({C})"), lambda m: f"{m.group(1)}{SUK} {m.group(2)}{KAS}{m.group(3)}"),
        ("Y", re.compile(f"([{KAS}{DAM}])([يو]){SUK} ({C}){SUK}"), lambda m: f"{m.group(1)}{m.group(2)}{KAS} {m.group(3)}{SUK}"),
        ("F", re.compile(f"(^| )([فو]){SUK} "), lambda m: f"{m.group(1)}{m.group(2)}{KAS} "),
        ("H", re.compile(f"أ{SUK}أ{FAT}"), lambda m: f"ا{SUK}"),
        ("W", re.compile(f"{KAS}ي{SUK} [اأ]{KAS}({C}){SUK}"), lambda m: f"{KAS} {m.group(1)}{SUK}"),
        ("J2", re.compile(f"({C}){SUK} [اأ]({V})({C}){SUK}"), lambda m: f"{m.group(1)}{m.group(2)} {m.group(3)}{SUK}"),
        ("J3", re.compile(f"({V}) [اأ]{V}({C})"), lambda m: f"{m.group(1)} {m.group(2)}"),
        ("J4", re.compile(f"({CONS}){SUK} و{DAM}({C})"), lambda m: f"{m.group(1)}{DAM}و{SUK}{m.group(2)}"),
        ("P", re.compile(f"^({C}){SUK}"), lambda m: f"ا{KAS}{m.group(1)}{SUK}"),
        ("A", re.compile(f"{FAT}ا(?![ً-ْ])"), lambda m: f"{FAT}ا{SUK}"),
        ("A", re.compile(f"(^| )لا(?![ً-ْ])"), lambda m: f"{m.group(1)}ل{FAT}ا{SUK}"),
        ("V", re.compile(f"(^| )ي{FAT}ا{SUK} "), lambda m: f"{m.group(1)}ي{FAT} "),
    )
    for name, rx, rep in rules:
        for m in rx.finditer(text):
            out.append((name, text[:m.start()] + rep(m) + text[m.end():]))
    return [(n, t) for n, t in out if t != text]

def main():
    date = datetime.date.today().isoformat()
    hem, poems = sync.load_corpus("data/ds01/export")
    rd = {r["hemistich_id"]: r for r in sync.read_jsonl("data/ds03/tables/readings.jsonl") if r["source"] == "owner"}
    excl = v3.load_exclusions(); rd = {h: r for h, r in rd.items() if h not in excl}
    anch, _ = v3.load_anchors()
    def verdicts(readings):
        res = v3.scan_poems(readings, hem, poems, set(), anch)
        return {L["hemistich_id"]: (L["verdict"]["wazn"], L["verdict"].get("reason")) for r in res.values() for L in r["lines"]}
    base = verdicts(rd)
    poem_lines = collections.defaultdict(dict)
    for h, r in rd.items(): poem_lines[hem[h]["poem_id"]][h] = r
    accepted, tried = {}, collections.Counter()
    for pid, sub in poem_lines.items():
        fitted = [h for h in sub if base[h][0] == "salim"]
        def ok(trial, hid):
            v = verdicts(trial); return v[hid][0] == "salim" and all(v[h][0] == "salim" for h in fitted), v[hid][1]
        for hid in sub:
            if base[hid][0] == "salim": continue
            text = N(sub[hid]["text"]); firsts = gen(text); tried[hid] += len(firsts); found = None
            for name, new in firsts:
                trial = dict(sub); trial[hid] = dict(sub[hid], text=new); good, reason = ok(trial, hid)
                if good: found = (name, new, reason, 1); break
            if not found:
                for name, new in firsts[:25]:
                    for name2, new2 in gen(new)[:25]:
                        trial = dict(sub); trial[hid] = dict(sub[hid], text=new2); good, reason = ok(trial, hid)
                        if good: found = (f"{name} + {name2}", new2, reason, 2); break
                    if found: break
            if found: accepted[hid] = found
    print("non-fitting lines:", sum(1 for h in rd if base[h][0] != "salim"), "| accepted:", len(accepted), collections.Counter(a[0] for a in accepted.values()).most_common())
    trial = {h: (dict(r, text=accepted[h][1]) if h in accepted else r) for h, r in rd.items()}; after = verdicts(trial)
    bad = {hem[h]["poem_id"] for h in rd if (base[h][0] == "salim" and after[h][0] != "salim") or (h in accepted and after[h][0] != "salim")}
    for h in [h for h in accepted if hem[h]["poem_id"] in bad]: accepted.pop(h)
    trial = {h: (dict(r, text=accepted[h][1]) if h in accepted else r) for h, r in rd.items()}; after = verdicts(trial)
    assert not [h for h in rd if base[h][0] == "salim" and after[h][0] != "salim"]
    print("final accepted:", len(accepted), "| poems dropped for interactions:", len(bad))
    sync.lock_check(sync.XLSX); wb = load_workbook(sync.XLSX); n = 0
    for sheet in sync.SHEETS:
        w = wb[sheet]; head = {c.value: c.column for c in w[1] if c.value}
        for row in range(2, w.max_row + 1):
            hid = w.cell(row, head["hemistich_id"]).value
            if hid in accepted: w.cell(row, head["reading"]).value = accepted[hid][1]; w.cell(row, head["marks_source"]).value = f"owner-learned4-{date}"; n += 1
    wb.save(sync.XLSX); print("written:", n)
    out = Workbook(); ws = out.active; ws.title = "ما طُبّق"; ws.sheet_view.rightToLeft = True
    ws.append(["poem_id", "hemistich_id", "القاعدة", "عدد التعديلات", "القراءة قبل", "القراءة بعد", "الحكم بعد", "ملاحظة أسماء"])
    AR = {"strict": "سليم", None: "سليم", "licence": "سليم برخصة", "zihaf": "سليم بزحاف"}
    for hid in sorted(accepted, key=lambda h: (hem[h]["poem_id"], h)):
        name, new, reason, k = accepted[hid]; ws.append([hem[hid]["poem_id"], hid, name, k, N(rd[hid]["text"]), new, AR.get(reason, reason), ""])
    for c in ws[1]: c.font, c.fill, c.alignment = Font(bold=True), PatternFill("solid", fgColor="D9E2F3"), Alignment(horizontal="center", wrap_text=True)
    for i, wd in enumerate([11, 15, 14, 7, 42, 42, 12, 24], 1): ws.column_dimensions[get_column_letter(i)].width = wd
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top", horizontal="right")
        row[7].fill = PatternFill("solid", fgColor="FFF4CC")
    ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
    s2 = out.create_sheet("القواعد"); s2.sheet_view.rightToLeft = True
    for t in ["المتعلَّم من 38 تعديلًا لأسماء في ورقة المرجع (4 نوفمبر ليلًا). طُبّق فقط حيث يجعل شطرًا غير موافق موافقًا، مع التحقق أن كل شطر كان موافقًا بقي موافقًا.",
              "D: الكلمات التي تضاعف أسماء آخرها (كَمْمِ، عَدْدِ، خِطْطِ، عِزْزِ…): " + "، ".join(sorted(DOUBLE or [])),
              "S→ / S←: الحركة تنتقل عبر الفاصل بين الكلمتين في الاتجاهين (لَاْزِمْ تِكَدْ ← لَاْزِمِ تْكَدْ، ومَاْ تْطَاْ ← مَاْ تِطَاْ).",
              "Y: ياء/واو المدّ في آخر الكلمة قبل كلمة تبدأ بساكن تأخذ كسرة. F: فْ/وْ المنفردة تأخذ كسرة. H: أْأَ ← اْ.",
              "W/J2/J3/J4: ألف الوصل تسقط (بعد مدّ، بعد ساكن، بعد حركة)؛ واو العطف تندمج مدًّا. P: اِ في أول الشطر قبل كلمة تبدأ بساكن.",
              "A: ألف غير مشكولة بعد فتحة تأخذ سكونًا (بَلا ← بَلَاْ). V: يَاْ ← يَ."]: s2.append([t])
    s2.column_dimensions["A"].width = 130
    out.save(f"data/ds03/owner/DS03_learned4_applied_{date}.xlsx")

if __name__ == "__main__":
    main()
