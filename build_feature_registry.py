#!/usr/bin/env python3
"""
build_feature_registry.py - turn the owner's needs workbook into the interface's feature registry, so the
interface shows every audience segment and every need from ONE source (docs/inputs/Nabati_All_Needs.xlsx).

Output: docs/interface/feature_registry.json (no verse, no book text: titles and needs only)
  segments: [{id, name_en, name_ar, features: [{row, title_en, title_ar, need_en, need_ar, component,
                                                  phase, status}]}]
status:
  phase1        - Nov 2026, approved by the professor: the interface runs it
  placeholder   - shown with a "coming later" note: May 2027 capstone, or Nov 2026 but marked Delay
  deprioritised - shown greyed
  not_planned   - owner marked "no" / "no value": hidden
Usage: python build_feature_registry.py
"""
import json, os, re

import openpyxl

SRC = "docs/inputs/Nabati_All_Needs.xlsx"
# rows the professor approved for Phase 1 (3 Oct 2026) even where the include column says "Maybe Delay":
# 61 = orthography normaliser = approved item 3, spelling normalisation
PROFESSOR_ROWS = {61}
OUT = "docs/interface/feature_registry.json"


def two(cell):
    """'English\\nالعربية' -> (en, ar)"""
    parts = [x.strip() for x in str(cell or "").split("\n") if x.strip()]
    ar = next((x for x in parts if re.search(r"[؀-ۿ]", x)), "")
    en = next((x for x in parts if not re.search(r"[؀-ۿ]", x)), "")
    return en, ar


def status_of(include, phase):
    inc, ph = str(include or "").strip().lower(), str(phase or "")
    if inc in ("no", "no value"):
        return "not_planned"
    if ph.startswith("Deprioritised"):
        return "deprioritised"
    if ph.startswith("Nov 2026") and not inc.startswith(("delay", "maybe delay")):
        return "phase1"
    return "placeholder"


def main():
    rows = list(openpyxl.load_workbook(SRC, read_only=True)["All needs"].iter_rows(values_only=True))
    segs = {}
    for n, r in enumerate(rows, 1):
        if n <= 5 or not r[1]:
            continue
        seg = str(r[0] or "").strip()
        m = re.match(r"(\d+)\.\s*(.+?)\s*(?:/|\n)\s*(.*)", seg.replace("\n", " / ", 1)) or None
        sid = int(m.group(1)) if m else 99
        s_en, s_ar = (m.group(2).strip(), m.group(3).strip()) if m else (seg, "")
        t_en, t_ar = two(r[1])
        segs.setdefault(sid, {"id": sid, "name_en": s_en, "name_ar": s_ar, "features": []})["features"].append({
            "row": n, "title_en": t_en, "title_ar": t_ar,
            "need_en": str(r[4] or "").strip(), "need_ar": str(r[5] or "").strip(),
            "component": str(r[12] or "").strip() or None,
            "phase": str(r[14] or "").split("\n")[0].strip(),
            "status": "phase1" if n in PROFESSOR_ROWS else status_of(r[8], r[14])})
    out = {"source": SRC, "segments": [segs[k] for k in sorted(segs)]}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    for s in out["segments"]:
        c = {}
        for x in s["features"]:
            c[x["status"]] = c.get(x["status"], 0) + 1
        print(f"{s['id']}. {s['name_en']} / {s['name_ar']}: {c}")


if __name__ == "__main__":
    main()
