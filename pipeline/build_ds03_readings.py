#!/usr/bin/env python3
"""
build_ds03_readings.py - create the DS03 reading workbook: whole poems from the DS01 val and test
splits (Zayed + Bin Mitrif, phase1_use), one row per hemistich, for the owner to type the phonetic
reading (ADR-0003). It never overwrites an existing workbook: the owner's typing is the gold.

Writes (git-ignored): data/manual/DS03_readings.xlsx
  sheets: اقرأني (how to type) | poems (selection + progress) | val | test | encoding
The poem selection is a PROPOSAL: Bu Nasser may swap poems (change the poems sheet, delete the
workbook only if nothing has been typed yet, and rebuild with --poems).
Sheet names avoid "review" on purpose: manual_review.load() reads every data/manual/*.xlsx "review" sheet.
Usage: python build_ds03_readings.py [--val-target 250] [--test-target 560] [--seed 2026] [--poems ID,ID,...]
"""
import argparse, os, random

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill, Protection
from openpyxl.worksheet.datavalidation import DataValidation

import manual_review

BOOKS = ("ZAY", "MIT")
MIN_ABYAT, MAX_ABYAT = 5, 30          # whole poems short enough to finish in one sitting
COLS = ["hemistich_id", "poem_id", "bayt_no", "position", "original_text", "reading", "disputed",
        "owner_note", "expert_note", "states", "check", "edits"]
WIDTH = {"hemistich_id": 16, "poem_id": 10, "bayt_no": 6, "position": 7, "original_text": 42,
         "reading": 48, "disputed": 8, "owner_note": 24, "expert_note": 30, "states": 34, "check": 12, "edits": 40}
POS_AR = {"sadr": "صدر", "ajuz": "عجز"}
YOU, LOCKED, SCRIPT = (PatternFill("solid", fgColor=c) for c in ("FFF4CC", "EDEDED", "E6F0FA"))

README = [
    ("ملف القراءة الصوتية — DS03", True),
    ("", False),
    ("ما المطلوب؟", True),
    ("في عمود reading اكتب الشطر كما يُلقى بالضبط باللهجة الإماراتية، لا كما هو مكتوب في الكتاب.", False),
    ("عمود original_text هو نص الكتاب (الكتابة الإملائية) ومقفل؛ لا يُعدَّل هنا أبداً.", False),
    ("", False),
    ("قواعد الكتابة الصوتية", True),
    ("١. اكتب ما يُنطق فقط: الحرف الذي لا يُنطق في الدرج (مثل همزة الوصل الساقطة) لا تكتبه.", False),
    ("٢. اكتب ما يُنطق ولو لم يُكتب في الكتاب: الإشباع والمد المنطوق تكتبه حرفاً.", False),
    ("٣. شكّل كل حرف منطوق: فتحة أو ضمة أو كسرة أو سكون. السكون يُكتب صراحة، لا يُترك الحرف بلا علامة.", False),
    ("٤. الشدة تُكتب مع حركتها. حروف المد (ا و ي) بعد حركتها تُترك بلا علامة.", False),
    ("٥. لا إعراب فصيح: اكتب الحركة التي تُقال في اللهجة.", False),
    ("٦. اكتب الشطر كما يُقرأ متصلاً، بالكلمات مفصولة بمسافات كما تُسمع.", False),
    ("", False),
    ("متى أضع «نعم» في disputed؟", True),
    ("إذا لم تكوني متأكدة من النطق، أو اختلفت قراءة الإنشاد عن قراءة الإلقاء. الخبير يحكم على هذه فقط، ويُكتب حكمه في expert_note.", False),
    ("", False),
    ("الأعمدة الزرقاء (states, check, edits) يملؤها السكربت: python ds03_states.py", False),
    ("check = ok يعني أن كل حرف منطوق مشكول. incomplete يعني أن حرفاً بلا علامة. invalid يعني رمزاً غير عربي.", False),
    ("", False),
    ("English summary", True),
    ("Type in `reading` exactly how the hemistich is recited in connected speech, with every pronounced letter "
     "marked (sukūn explicit, shadda with its vowel, long-vowel letters unmarked). Leave out letters that are not "
     "pronounced; write in sounds the spelling lacks. Never edit `original_text`. Mark `disputed` when unsure; "
     "Bu Nasser rules only on those. Then run `python ds03_states.py` (close Excel first).", False),
    ("Start with the val sheet; test is labelled after the rules are tuned on val.", False),
]

ENCODING = [
    ("written in reading", "states", "status"),
    ("letter + fatha / damma / kasra", "1", "Khalīlī convention"),
    ("letter + sukūn", "0", "Khalīlī convention"),
    ("letter + shadda + vowel", "0 1", "Khalīlī convention"),
    ("letter + tanween", "1 0", "TODO(expert)"),
    ("ا after fatha, و after damma, ي / ى after kasra (unmarked)", "0", "Khalīlī convention"),
    ("آ unmarked", "1 0", "TODO(expert)"),
    ("dagger alif ٰ on a letter", "adds 0", "TODO(expert)"),
    ("any other unmarked letter", "?", "the reading is incomplete"),
]


def load_ds01(path):
    wb = load_workbook(path, read_only=True)
    rows = list(wb["poems"].values)
    poems = [dict(zip(rows[0], r)) for r in rows[1:]]
    hs = {}
    rows = list(wb["hemistichs"].values)
    for r in rows[1:]:
        d = dict(zip(rows[0], r))
        hs.setdefault(d["poem_id"], []).append(d)
    return poems, hs


def select(poems, hs, split, target, seed):
    pool = [p for p in poems if p["split"] == split and p["phase1_use"] in (True, 1, "True")
            and p["poem_id"][:3] in BOOKS and MIN_ABYAT <= (p["n_abyat"] or 0) <= MAX_ABYAT
            and p["poem_id"] not in manual_review.EXTRA_FLAGS]
    random.Random(f"{seed}-{split}").shuffle(pool)
    chosen, per_book = [], {b: 0 for b in BOOKS}
    for p in pool:
        b = p["poem_id"][:3]
        if per_book[b] < target / len(BOOKS):
            chosen.append(p)
            per_book[b] += len(hs.get(p["poem_id"], []))
    return sorted(chosen, key=lambda p: p["poem_id"])


def write_sheet(ws, poems, hs):
    ws.append(COLS)
    for p in poems:
        for h in sorted(hs[p["poem_id"]], key=lambda d: (d["bayt_no"], d["position"] != "sadr")):
            ws.append([h["hemistich_id"], h["poem_id"], h["bayt_no"], POS_AR.get(h["position"], h["position"]),
                       h["original_text"]] + [None] * (len(COLS) - 5))
    ws.sheet_view.rightToLeft = True
    ws.freeze_panes = "F2"
    for k, name in enumerate(COLS, start=1):
        letter = ws.cell(1, k).column_letter
        ws.column_dimensions[letter].width = WIDTH[name]
        ws.cell(1, k).font = Font(bold=True)
        fill = YOU if name in ("reading", "disputed", "owner_note", "expert_note") else \
            SCRIPT if name in ("states", "check", "edits") else LOCKED
        for row in ws.iter_rows(min_row=1, min_col=k, max_col=k):
            c = row[0]
            c.fill = fill
            c.protection = Protection(locked=name not in ("reading", "disputed", "owner_note", "expert_note"))
            if name in ("original_text", "reading"):
                c.font = Font(name="Arial", size=14, bold=c.row == 1)
                c.alignment = Alignment(horizontal="right", vertical="center")
    dv = DataValidation(type="list", formula1='"نعم"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"G2:G{ws.max_row}")
    ws.protection.sheet = True               # no password: it only guards original_text against slips
    ws.protection.formatColumns = ws.protection.formatRows = False
    ws.protection.autoFilter = ws.protection.sort = False
    ws.auto_filter.ref = f"A1:{ws.cell(1, len(COLS)).column_letter}{ws.max_row}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds01", default="data/processed/DS01_poems.xlsx")
    ap.add_argument("--out", default="data/manual/DS03_readings.xlsx")
    ap.add_argument("--val-target", type=int, default=250, help="hemistichs")
    ap.add_argument("--test-target", type=int, default=560, help="hemistichs")
    ap.add_argument("--seed", default="2026")
    ap.add_argument("--poems", help="comma-separated poem_ids to use instead of the seeded selection")
    a = ap.parse_args()
    if os.path.exists(a.out):
        raise SystemExit(f"{a.out} exists and may hold your typing; it is never overwritten.")
    poems, hs = load_ds01(a.ds01)
    if a.poems:
        ids = set(a.poems.split(","))
        chosen = {s: sorted([p for p in poems if p["poem_id"] in ids and p["split"] == s], key=lambda p: p["poem_id"])
                  for s in ("val", "test")}
    else:
        chosen = {"val": select(poems, hs, "val", a.val_target, a.seed),
                  "test": select(poems, hs, "test", a.test_target, a.seed)}
    wb = Workbook()
    ws = wb.active
    ws.title = "اقرأني"
    ws.sheet_view.rightToLeft = True
    ws.column_dimensions["A"].width = 120
    for text, bold in README:
        ws.append([text])
        ws.cell(ws.max_row, 1).font = Font(bold=bold, size=13 if bold else 12)
        ws.cell(ws.max_row, 1).alignment = Alignment(wrap_text=True, horizontal="right")
    wp = wb.create_sheet("poems")
    wp.append(["poem_id", "split", "title", "poet", "source_ref", "n_abyat", "hemistichs", "typed", "ok"])
    for s in ("val", "test"):
        for p in chosen[s]:
            n = len(hs[p["poem_id"]])
            r = wp.max_row + 1
            wp.append([p["poem_id"], s, p["title"], p["poet"], p["source_ref"], p["n_abyat"], n,
                       f'=COUNTIFS({s}!B:B,A{r},{s}!F:F,"<>")', f'=COUNTIFS({s}!B:B,A{r},{s}!K:K,"ok")'])
    wp.sheet_view.rightToLeft = True
    for col, w in zip("ABCDEFGHI", (10, 6, 34, 26, 12, 8, 10, 8, 8)):
        wp.column_dimensions[col].width = w
    for s in ("val", "test"):
        write_sheet(wb.create_sheet(s), chosen[s], hs)
    we = wb.create_sheet("encoding")
    for r in ENCODING:
        we.append(list(r))
    for col, w in zip("ABC", (55, 10, 22)):
        we.column_dimensions[col].width = w
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    wb.save(a.out)
    for s in ("val", "test"):
        n = sum(len(hs[p["poem_id"]]) for p in chosen[s])
        by = {b: sum(1 for p in chosen[s] if p["poem_id"][:3] == b) for b in BOOKS}
        print(f"{s}: {len(chosen[s])} poems ({by}), {n} hemistichs")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
