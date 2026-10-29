"""Read DS01 (read-only) into Doc objects. DS01 and its normalised_text column are never modified."""
from pathlib import Path

from .config import ROOT
from .normalise.document import Doc, Hemistich

DS01 = ROOT / "data" / "processed" / "DS01_poems.xlsx"


def ds01_available(path=DS01):
    return Path(path).exists()


def load_docs(path=DS01, splits=None, poem_ids=None):
    """{poem_id: Doc} with meta = poet, title, group_id, link_type, split, book_id. `splits` filters by split."""
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    hs = {}
    for hid, pid, _, pos, orig, _n in list(wb["hemistichs"].iter_rows(min_row=2, values_only=True)):
        hs.setdefault(pid, []).append(Hemistich(hid, orig or "", pos or ""))
    ws = wb["poems"]
    rows = ws.iter_rows(values_only=True)
    cols = next(rows)
    docs = {}
    for r in rows:
        m = dict(zip(cols, r))
        pid = m["poem_id"]
        if not pid or (splits and m["split"] not in splits) or (poem_ids and pid not in poem_ids):
            continue
        if pid in hs:
            docs[pid] = Doc(pid, hs[pid], {k: m[k] for k in ("poet", "title", "group_id", "link_type", "split", "book_id")})
    return docs
