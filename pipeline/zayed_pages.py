"""Printed page of every Zayed vol. 2 poem (BK-001), from the book's own contents list.

The Word file holds a contents list (title + page, saved as Word PAGEREF fields). Those pages count from 1;
the owner numbered the file so that vol. 2 continues vol. 1 (one printed book): the section's
`pgNumType start` (163) is the printed number of the file's first page, so printed = listed + start - 1.
"""
import re
import zipfile

from lxml import etree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _key(s):
    s = re.sub(r"[ً-ْـٰ]", "", s)
    s = re.sub("[إأآ]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    return re.sub(r"[^ء-ي]", "", s)


def contents(path):
    """([(title + poet, listed page)], printed number of the file's first page)"""
    z = zipfile.ZipFile(path)
    root = etree.fromstring(z.read("word/document.xml"))
    start = re.search(r'<w:pgNumType[^>]*w:start="(\d+)"', z.read("word/document.xml").decode())
    rows = []
    for p in root.iter(W + "p"):
        if any("PAGEREF" in (i.text or "") for i in p.iter(W + "instrText")):
            m = re.match(r"(.*?)\s*(\d{1,3})$", "".join(t.text or "" for t in p.iter(W + "t")).strip())
            if m:
                rows.append((m.group(1).strip(), int(m.group(2))))
    return rows, int(start.group(1)) if start else 1


def poem_pages(path, titles):
    """[(first printed page, last printed page) or None] for each poem title, in book order.
    The last page is the page before the next poem starts, or the same page when they share one; a poem that
    ends on the page where the next one begins is therefore shown one page short."""
    rows, first = contents(path)
    shift = first - 1
    keys = [_key(t) for t, _ in rows]
    found, at = [], 0
    for t in titles:
        k = _key(t)
        j = next((i for i in range(at, len(rows)) if k and keys[i].startswith(k)), None)
        found.append(j)
        if j is not None:
            at = j + 1
    out = []
    for n, j in enumerate(found):
        if j is None:
            out.append(None); continue
        nxt = rows[j + 1][1] if j + 1 < len(rows) else rows[j][1]
        out.append((rows[j][1] + shift, max(rows[j][1], nxt - 1) + shift))
    return out
