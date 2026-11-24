#!/usr/bin/env python3
"""
classical_bohour.py - the classical (Khalīlī, Fuṣḥā) prosody step of `classical_tools.py`, run in its own environment because Bohour needs
pyarabic, which the project environment does not carry. Bohour (github.com/MagedSaeed/Bohour, MIT; the rule library inside Ashaar) lists
every hemistich pattern of the 16 classical meters with their classical deviations; this script matches strings against that list and,
for diacritized text, writes Bohour's own prosodic string. 1 = moving letter, 0 = still letter (the same as / and 0).
Input JSON: {"patterns": {id: "1010..."}, "texts": {id: diacritized text}}. Output JSON: {"meters": {id: [meter, ...]},
"meters_relaxed": {id: [...]}, "arudi": {id: "1010..."}, "n_patterns": int}. No text is written to the output.
Usage: data/external/classical_env/bin/python pipeline/eval/classical_bohour.py IN.json OUT.json [BOHOUR_DIR]
"""
import json, sys

src, dst = sys.argv[1], sys.argv[2]
sys.path.insert(0, sys.argv[3] if len(sys.argv) > 3 else "data/external/Bohour")
import bohour
from bohour.arudi_style import get_arudi_style

LIB = {}
for B in bohour.bohours_list:
    for p in B().all_shatr_combinations_patterns:
        LIB.setdefault(p, set()).add(B.__name__)


def near(a, b):
    """equal up to the last letter of the hemistich (classical writing lengthens or stills the final letter)"""
    return a == b or a[:-1] == b or a == b[:-1] or a[:-1] == b[:-1]


def match(bits):
    exact = sorted(LIB.get(bits, ()))
    relaxed = sorted({m for p, ms in LIB.items() if near(bits, p) for m in ms})
    return exact, relaxed


req = json.load(open(src, encoding="utf-8"))
out = {"meters": {}, "meters_relaxed": {}, "arudi": {}, "n_patterns": len(LIB)}
for k, bits in req.get("patterns", {}).items():
    out["meters"][k], out["meters_relaxed"][k] = match(bits)
for k, txt in req.get("texts", {}).items():
    try:
        bits = get_arudi_style(txt)[0][1]
    except Exception:
        bits = ""
    out["arudi"][k] = bits
    out["meters"]["arudi:" + k], out["meters_relaxed"]["arudi:" + k] = match(bits) if bits else ([], [])
json.dump(out, open(dst, "w", encoding="utf-8"))
print("wrote", dst, len(out["meters"]), "items")
