"""Shared loaders for the evaluation scripts. Read-only on the owner's workbook (Rule zero)."""
import csv, hashlib, json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GOLD = os.path.join(ROOT, "data/ds03/owner/prosodic_emirati_pronunciation.xlsx")
CLEAN = os.path.join(ROOT, "data/splits/clean_eval_subset.txt")
sys.path.insert(0, os.path.join(ROOT, "src"))

# marks_source tags that mean "no template was in view when this reading was last changed" (datasheet, 4 Nov 2026)
CLEAN_PREFIXES = ("hand", "owner-corrected", "llm-fewshot", "owner-rules-", "reviewer-accepted-")


def is_clean(tag):
    return str(tag or "").startswith(CLEAN_PREFIXES)


def load_gold(path=GOLD):
    """-> list of dict rows (hemistich_id, poem_id, bayt_no, position, original_text, reading, marks_source, split, ...)"""
    if os.path.basename(path).startswith("~$") or os.path.exists(os.path.join(os.path.dirname(path), "~$" + os.path.basename(path))):
        raise SystemExit("lock file present: close Excel first")
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True)
    out = []
    for sp in ("train", "val", "test"):
        rows = list(wb[sp].iter_rows(values_only=True))
        h = rows[0]
        for r in rows[1:]:
            d = dict(zip(h, r))
            if d.get("reading") and str(d.get("reading_status")) == "confirmed":
                d["split"] = sp
                out.append(d)
    return out


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def clean_ids():
    return {l.strip() for l in open(CLEAN, encoding="utf-8") if l.strip()}
