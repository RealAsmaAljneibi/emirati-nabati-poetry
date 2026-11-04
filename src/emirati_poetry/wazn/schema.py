"""schema.py - validator for the DS03-v3 scan rows (v3 §12). Returns a list of problems; empty = valid."""
from . import khalili as kh, tafilat as tf

FORBIDDEN_FIELDS = {"numeric_2_3", "sounds_2_3", "pattern", "fits_blueprint", "blueprint"}


def validate_line(row):
    p = []
    k = row.get("khalili")
    for f in FORBIDDEN_FIELDS & set(row):
        p.append(f"forbidden field {f}")
    if k is not None:
        m = row.get("khalili_map") or []
        if "".join(x["state"] for x in m) != k:
            p.append("khalili does not match its map")
        pos = 0
        for u in row.get("units") or []:
            a, b = u["span"]
            if a != pos:
                p.append("units do not tile the string")
                break
            pos = b + 1
            if u["unit"] == "fasila":
                p.append("fasila unit")
        else:
            if row.get("units") and pos != len(k):
                p.append("units do not cover the string")
        flags = {f["rule"] for f in row.get("rule_flags") or []}
        v = row.get("verdict") or {}
        if v.get("wazn") == "salim" and flags & {"R1", "R2", "F1"}:
            p.append("salim line carries a rule flag")
    for t in row.get("tafilat") or []:
        if tf.is_removed(t["label"]):
            p.append(f"removed label {t['label']}")
    return p


def validate_all(rows):
    return {r.get("hemistich_id"): pr for r in rows if (pr := validate_line(r))}
