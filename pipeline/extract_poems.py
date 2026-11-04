#!/usr/bin/env python3
"""
extract_poems.py  -  Emirati poetry corpus builder (DS01 structure)

Reads the permitted books and writes ONE Excel workbook with the DS01 columns:
  sheet "poems"     : poem_id, group_id, title, poet, era, region, source_type,
                      source_ref, permission, raw_text, n_abyat, split
  sheet "hemistichs": hemistich_id, poem_id, bayt_no, position(sadr|ajuz|mashtour), original_text
  sheet "extraction_log": informational notes per poem; status = owner reviewed / TODO expert / automatic note

Sources (one folder per book ID under --src, default ./docs/diwans):
  zayed   -> BK-001/BK001_dirasa-tahliliya-vol2.docx (Zayed vol.2 - real 3-cell tables, exact)   [no OCR]
  mitrif  -> BK-007/BK007_bin-mitrif-poetry.pdf  (text layer, reversed - repaired) [no OCR]
  tannaf  -> BK-006/BK006_bin-tannaf-poetry.pdf  (broken fonts -> OCR)
  majidi  -> BK-005/BK005_poems-of-al-majidi.pdf (broken fonts -> OCR)

Usage:
  python3 extract_poems.py --src docs/diwans --out data/ds01/DS01_poems.xlsx
  python3 extract_poems.py --only zayed mitrif          # skip the OCR books
  python3 extract_poems.py --pages tannaf=17-40         # test a page range

Needs: pip install pdfplumber python-docx openpyxl pytesseract pillow
       brew install tesseract tesseract-lang poppler      (Mac)
"""
import argparse, collections, difflib, hashlib, os, pickle, re, subprocess, tempfile, unicodedata

import pdfplumber
from docx import Document
from openpyxl import Workbook

# ------------------------------------------------------------------ config
# Paths are relative to --src (default docs/diwans), one folder per book ID.
SOURCES = {
    "zayed":  dict(file="BK-001/BK001_dirasa-tahliliya-vol2.docx", prefix="ZAY", poet="زايد بن سلطان آل نهيان",
                   region="Abu Dhabi", era="modern", ref="BK-001 (vol. 2)",
                   permission="cleared"),
    "mitrif": dict(file="BK-007/BK007_bin-mitrif-poetry.pdf", prefix="MIT", poet="خليفة بن مترف",
                   region="Abu Dhabi", era="19th-20th c.", ref="BK-007",
                   permission="cleared"),
    "tannaf": dict(file="BK-006/BK006_bin-tannaf-poetry.pdf", prefix="TAN", poet="راشد بن طناف",
                   region="Ajman", era="19th-20th c.", ref="BK-006",
                   permission="cleared",
                   phase1_use=False),
    "majidi": dict(file="BK-005/BK005_poems-of-al-majidi.pdf", prefix="MAJ", poet="ابن ظاهر (الماجدي)",
                   region="", era="", ref="BK-005",
                   permission="cleared",
                   phase1_use=False),
}
DPI = 200
TASHKEEL = re.compile(r"[ً-ٰٟـ]")


def nfkc(s):
    return unicodedata.normalize("NFKC", s)


def clean_line(s):
    """light repair only"""
    s = nfkc(s).replace("�", "").replace("‏", "").replace("‎", "")
    s = s.replace("اهلل", "الله")          # ligature bug in some PDFs
    return re.sub(r"\s+", " ", s).strip()


def norm_key(s):
    s = TASHKEEL.sub("", nfkc(s))
    s = re.sub("[إأآا]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    return re.sub(r"[^ء-ي ]", "", s)


from measure_joined import long_tokens
import fix_text, footnotes, khaleeji, manual_review, mashtour, text_fixes, zayed_pages


def normalise_hemistich(s):
    """normalised_text: ONLY strips tatweel (kashida, U+0640). original_text is never touched, because
    kasr spans index into it."""
    return s.replace("\u0640", "")


def page_cols(ref, first, last):
    """book_id, page_start, page_end (1-based pdf pages; empty for the Word and recorded sources)"""
    book = re.match(r"(BK-\d+|PUB-\d+)", ref)
    return [book.group(1) if book else None,
            first + 1 if first is not None else None, last + 1 if last is not None else None]


def page_of(ref):
    m = re.search(r"p\.(\d+)", ref or "")
    return int(m.group(1)) if m else None


def page_range(spec, n):
    if not spec:
        return range(n)
    a, _, b = spec.partition("-")
    return range(int(a) - 1, min(int(b or a), n))


class Poem:
    bpg = ()          # defaults so poems cached by an older run still load
    pe = None         # last pdf page (0-based) of the poem when bpg is not kept (Al-Majidi)
    fnrefs = ()
    one_column = False
    mashtour = False
    def __init__(self, title, poet, source):
        self.title, self.poet, self.source = title, poet, source
        self.bayts = []
        self.notes = []
        self.flags = []
        self.loose = []
        self.pg = None
        self.bpg = []        # pdf page (0-based) of each bayt (Bin Mitrif)
        self.fnrefs = []     # (footnote id, bayt index or None, "title"|"verse"|"commentary") (Zayed)


COMMENTARY_DOCX = [          # volumes with no poems extracted: only their footnotes are collected
    ("BK-001 (vol. 1)", "BK-001/BK001_dirasa-tahliliya-vol1.docx", "ZV1"),
    ("BK-002 (part 1)", "BK-002/BK002_zayed-trilogy-part1.docx", "TR1"),
    ("BK-002 (part 2)", "BK-002/BK002_zayed-trilogy-part2.docx", "TR2"),
    ("BK-002 (part 3)", "BK-002/BK002_zayed-trilogy-part3.docx", "TR3"),
]


def docx_footnotes(path):
    """{footnote id: text} from a .docx (word/footnotes.xml)"""
    from lxml import etree
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    try:
        blob = Document(path).part.part_related_by(
            "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footnotes").blob
    except KeyError:
        return {}
    out = {}
    for f in etree.fromstring(blob).findall(w + "footnote"):
        i = int(f.get(w + "id"))
        if i > 0:
            t = " ".join("".join(x.text or "" for x in f.iter(w + "t")).split())
            if t:
                out[i] = t
    return out


EXTRA = {}                   # per book: footnote texts the reader collected (cached together with the poems)


# ------------------------------------------------------------------ ZAYED (docx)
def read_zayed(path, pages=None):
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    doc = Document(path)
    body = list(doc.element.body.iterchildren())

    def lines_of(p):
        return [x.strip() for x in p.text.split("\n") if x.strip()]

    def is_h3(p):
        return p.style.name.lower().startswith("heading 3") and p.text.strip()

    # Poet-attribution lines seen under real Heading 3 titles. A "title \n poet" paragraph in ANY
    # style whose second line is one of these is a poem heading too (the book misses the style on a few).
    poet_lines = set()
    for el in body:
        if el.tag.endswith("}p"):
            p = Paragraph(el, doc)
            if is_h3(p) and len(lines_of(p)) > 1:
                poet_lines.add(" ".join(clean_line(lines_of(p)[1]).split()))

    def heading_parts(p):
        ls = lines_of(p)
        if is_h3(p):
            return ls
        if p.style.name.lower().startswith("heading"):
            return None                                   # chapter / section headings are not poems
        if len(ls) == 2 and " ".join(clean_line(ls[1]).split()) in poet_lines:
            return ls
        return None

    def fn_ids(par):
        return [int(i) for i in par._p.xpath(".//w:footnoteReference/@w:id")]

    fn_text = {}
    try:
        fx = doc.part.part_related_by("http://schemas.openxmlformats.org/officeDocument/2006/relationships/footnotes")
        from lxml import etree
        root = etree.fromstring(fx.blob)
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        for f in root.findall("w:footnote", ns):
            i = int(f.get("{%s}id" % ns["w"]))
            if i > 0:
                fn_text[i] = " ".join("".join(t.text or "" for t in f.iter("{%s}t" % ns["w"])).split())
    except KeyError:
        pass
    EXTRA["zayed"] = {"fn_text": fn_text, "unlinked": []}

    poems, cur = [], None
    for el in body:
        tag = el.tag.split("}")[1]
        if tag == "p":
            p = Paragraph(el, doc)
            parts = heading_parts(p)
            if parts:
                # a poem whose title and poet name were typed as two separate Heading 3 paragraphs:
                # title only, nothing under it yet, followed by a one-line heading -> that is the poet
                if (len(parts) == 1 and cur is not None and not cur.poet and not cur.bayts
                        and not cur.loose and is_h3(p)):
                    cur.poet = clean_line(parts[0])
                    cur.flags.append("title and poet were separate headings (merged)")
                    continue
                cur = Poem(clean_line(parts[0]), clean_line(parts[1]) if len(parts) > 1 else "", "zayed")
                cur.loose = []
                poems.append(cur)
                cur.fnrefs += [(i, None, "title") for i in fn_ids(p)]
            elif cur is not None and fn_ids(p):
                cur.fnrefs += [(i, None, "commentary") for i in fn_ids(p)]
            if parts:
                pass
            elif cur is not None and not cur.bayts and p.text.strip():
                # some poems are plain paragraphs: "sadr \n      ajuz"
                cur.loose += [clean_line(x) for x in p.text.split("\n") if len(clean_line(x)) > 8]
        elif tag == "tbl" and cur is not None:
            t = Table(el, doc)
            for row in t.rows:
                cells = row.cells
                if len(cells) < 2:
                    # one-column piece (4 short replies in vol. 2): every line ends in the same rhyme and
                    # the count is odd, so the book gives no sadr/ajuz split. Each line is kept as one line
                    # (sadr), nothing is paired or guessed.
                    lines = [clean_line(x) for x in cells[0].text.split("\n") if x.strip()]
                    cur.bayts += [(x, "") for x in lines]
                    cur.flags.append("one-column layout: each line kept whole, sadr/ajuz split not in "
                                     "the book (TODO expert: Bu Nasser)")
                    cur.one_column = True
                    continue
                # 3-cell tables: [sadr | gap | ajuz]; 2-cell tables: [sadr | ajuz]
                sad = [clean_line(x) for x in cells[0].text.split("\n") if x.strip()]
                aju = [clean_line(x) for x in cells[-1].text.split("\n") if x.strip()]
                if len(sad) != len(aju):
                    cur.flags.append(f"sadr/ajuz mismatch {len(sad)}/{len(aju)}")
                base = len(cur.bayts)
                for cell, side in ((cells[0], "sadr"), (cells[-1], "ajuz")):
                    k = 0
                    for par in cell.paragraphs:
                        n = len([x for x in par.text.split("\n") if x.strip()])
                        if n:
                            k += n
                        for i in fn_ids(par):
                            cur.fnrefs.append((i, base + max(k - 1, 0), side))
                for i in range(max(len(sad), len(aju))):
                    cur.bayts.append((sad[i] if i < len(sad) else "", aju[i] if i < len(aju) else ""))
    for p in poems:
        if not p.bayts and p.loose:
            L = p.loose
            if len(L) % 2:
                p.flags.append("paragraph layout, odd line count")
            p.bayts = [(L[i], L[i + 1] if i + 1 < len(L) else "") for i in range(0, len(L), 2)]
            p.flags.append("paragraph layout (not a table)")
    return poems


# ------------------------------------------------------------------ MITRIF (text layer, reversed)
def row_text(chars):
    cs = sorted(chars, key=lambda c: c["x0"], reverse=True)   # multi-letter glyphs (لج, لله) stay intact
    out = []
    for i, c in enumerate(cs):
        # some word gaps exist only as empty space between glyphs (no space character in the text
        # layer): restore a space where the visual gap is wider than ~half the font size
        if i and c["text"] != " " and cs[i - 1]["text"] != " " and \
                cs[i - 1]["x0"] - c["x1"] > 0.5 * c["size"]:
            out.append(" ")
        out.append(c["text"])
    return clean_line("".join(out))


def _digits_fix(t):
    """the reversed text layer also reverses numbers: '0991' -> '1990', '21' -> '12'"""
    return re.sub(r"\d{2,}", lambda m: m.group()[::-1], t)


def _mitrif_raw(path, pages=None):
    poems, cur = [], None
    last_fn = None
    fns = {}                                       # (pdf page 0-based, number) -> footnote text
    marks = []                                     # (pdf page, number, poem, bayt index) from marker-only rows
    EXTRA["mitrif"] = {"fn": fns, "marks": marks}
    with pdfplumber.open(path) as pdf:
        for pn in page_range(pages, len(pdf.pages)):
            pg = pdf.pages[pn]
            rows = collections.defaultdict(list)
            for c in pg.chars:
                rows[round(c["top"] / 4)].append(c)
            page_marks, verse_rows = [], []
            for k in sorted(rows):
                cs = rows[k]
                size = collections.Counter(round(c["size"]) for c in cs).most_common(1)[0][0]
                if size >= 20:                                   # poem title
                    t = row_text(cs)
                    if norm_key(t).replace(" ", "") in ("المحتويات", "احملتويات", "الفهرس"):
                        return poems                         # reached the contents page
                    if cur is not None and not cur.bayts and cur.pg == pn:
                        cur.title += " " + t
                    else:
                        cur = Poem(t, "", "mitrif"); cur.pg = pn; poems.append(cur)
                elif 16 <= size <= 19 and cur is not None and len(cs) >= 6:   # verse row
                    x0, x1 = min(c["x0"] for c in cs), max(c["x1"] for c in cs)
                    if x1 - x0 > 300:                                    # whole bayt on one row
                        srt = sorted(cs, key=lambda c: c["x0"])
                        gaps = [(srt[i + 1]["x0"] - srt[i]["x1"], i) for i in range(len(srt) - 1)
                                if 200 < srt[i]["x1"] < 320]
                        if gaps and max(gaps)[0] > 8:
                            mx = max(gaps)[0]
                            ties = [g for g in gaps if mx - g[0] <= 1.5]
                            i = min(ties, key=lambda g: g[1])[1]     # equal gaps (4-column rows): left one splits
                            if len(ties) > 1:
                                cur.flags.append(f"4-column layout, split at left gap p{pn+1}")
                            cur.bayts.append((row_text(srt[i + 1:]), row_text(srt[:i + 1])))
                        else:
                            cur.bayts.append((row_text(cs), ""))
                            cur.flags.append(f"single-column row p{pn+1}")
                    elif (x0 + x1) / 2 > 262:                            # staggered: sadr row
                        cur.bayts.append((row_text(cs), ""))
                    elif cur.bayts and not cur.bayts[-1][1]:             # staggered: ajuz row
                        cur.bayts[-1] = (cur.bayts[-1][0], row_text(cs))
                    else:
                        cur.bayts.append(("", row_text(cs)))
                        cur.flags.append(f"orphan ajuz p{pn+1}")
                elif size == 15 and cur is not None and len(cs) > 8:
                    cur.notes.append(row_text(cs))               # occasion / intro prose
                elif size <= 12 and min(c["top"] for c in cs) <= 450 and cur is not None:
                    # marker-only row: the footnote number printed above its verse row
                    for mm in re.finditer(r"\(\s*(\d{1,2})\s*[()]|\(\(\(", _digits_fix(row_text(cs))):
                        page_marks.append((cs[0]["top"], int(mm.group(1)) if mm.group(1) else 0))
                elif size <= 13 and min(c["top"] for c in cs) > 450 and len(cs) > 6:
                    t = _digits_fix(row_text(cs))               # footnote block at the foot of the page
                    m = re.match(r"^\(\s*(\d{1,2})\s*[()]\s*(.*)$", t) or re.match(r"^\(\(\(\s*(.*)$", t)
                    if m:
                        num = int(m.group(1)) if m.re.groups == 2 else 0     # '(((' = number lost in the PDF
                        fns[(pn, num)] = (m.group(m.re.groups)).strip()
                        last_fn = (pn, num)
                    elif last_fn and last_fn[0] == pn and last_fn in fns:
                        fns[last_fn] += " " + t                  # continuation line
                if cur is not None:
                    while len(cur.bpg) < len(cur.bayts):
                        cur.bpg.append(pn)
                    if 16 <= size <= 19 and len(cs) >= 6 and cur.bayts:
                        verse_rows.append((sum(c["top"] for c in cs) / len(cs), cur, len(cur.bayts) - 1))
            for top_, num_ in page_marks:                       # nearest verse row on the page
                if verse_rows:
                    _, poem_, bi_ = min(verse_rows, key=lambda v: abs(v[0] - top_))
                    marks.append((pn, num_, poem_, bi_))
    return poems


def read_mitrif(path, pages=None):
    SECTION = re.compile(r"^(اولا|ثانيا|ثالثا|رابعا|خامسا|سادسا)")
    FRONT = ("ديوان", "تقديم", "مقدمه", "الشاعر", "المحتويات")
    return [p for p in _mitrif_raw(path, pages) if p.pg >= 19 and not SECTION.match(norm_key(p.title))
            and not norm_key(p.title).startswith(FRONT)]


# ------------------------------------------------------------------ OCR helpers
def ocr_page(pdf_path, pn, psm=6):
    import pytesseract
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-r", str(DPI), "-f", str(pn + 1), "-l", str(pn + 1),
                        "-png", pdf_path, os.path.join(d, "p")], check=True)
        img = Image.open(os.path.join(d, sorted(os.listdir(d))[0]))
        img.load()
        data = pytesseract.image_to_data(img, lang="ara", config=f"--psm {psm}",
                                         output_type=pytesseract.Output.DICT)
    return img, data


def _line_size(pg, top_pt):
    """font size (pt) the PDF itself reports for the line at this height: the OCR books have broken
    glyph maps but their character boxes and sizes are fine"""
    sz = [round(c["size"]) for c in pg.chars if abs(c["top"] - top_pt) < 4]
    return collections.Counter(sz).most_common(1)[0][0] if sz else None


def ocr_lines(data):
    """tesseract words -> visual lines [(top, [(left, width, top, text)] right-to-left)]"""
    L = collections.defaultdict(list)
    for i, t in enumerate(data["text"]):
        if t.strip() and float(data["conf"][i]) > 0:
            L[(data["block_num"][i], data["par_num"][i], data["line_num"][i])].append(
                (data["left"][i], data["width"][i], data["top"][i], t))
    out = []
    for ws in L.values():
        top = sum(w[2] for w in ws) / len(ws)
        out.append((top, sorted(ws, key=lambda w: -w[0])))
    return sorted(out, key=lambda x: x[0])


def join(ws):
    return clean_line(" ".join(w[3] for w in ws))


# ------------------------------------------------------------------ TANNAF (OCR, 2 columns per line)
FN_START = re.compile(r"^\s*\(?\s*(\d{1,2})\s*[).\]]\s*(.*)$")


def read_tannaf(path, pages=None):
    poems, cur = [], None
    fns, owner = {}, {}                                 # (pdf page, number) -> text / poem it belongs to
    EXTRA["tannaf"] = {"fn": fns, "owner": owner}
    with pdfplumber.open(path) as pdf:
        for pn in page_range(pages, len(pdf.pages)):
            pg = pdf.pages[pn]
            sizes = collections.Counter(round(c["size"]) for c in pg.chars)
            titles = [c for c in pg.chars if round(c["size"]) >= 21]
            if not titles and sizes.get(18, 0) < 40:
                continue                                        # cover / prose / blank
            img, data = ocr_page(path, pn)
            W, sc = img.width, img.height / pg.height
            lines = ocr_lines(data)
            if titles:
                tt, tb = min(c["top"] for c in titles) * sc, max(c["bottom"] for c in titles) * sc
                tl = [l for l in lines if tt - 15 <= l[0] <= tb + 15]
                cur = Poem(clean_line(" ".join(join(ws) for _, ws in tl)), "", "tannaf")
                cur.pg = pn; poems.append(cur)
                lines = [l for l in lines if l[0] > tb + 15]
            if cur is None:
                continue
            last_fn = None
            for top, ws in lines:
                if sum(len(w[3]) for w in ws) < 6:
                    continue
                fs = _line_size(pg, top / sc)
                if fs is not None and fs <= 14:                 # small print: footnote, or the editor's context line
                    m = FN_START.match(join(ws))
                    if m:
                        last_fn = (pn, int(m.group(1)))
                        fns[last_fn] = m.group(2).strip(); owner[last_fn] = cur
                    elif last_fn:
                        fns[last_fn] += " " + join(ws)
                    else:
                        cur.notes.append(join(ws))              # context line, not verse
                    continue
                if re.match(r"^\(?\d+\)?\s", join(ws)) and ":" in join(ws):
                    continue                                    # numbered footnote glossing a word
                split = _tannaf_split(ws)
                if split:
                    cur.bayts.append((join(split[0]), join(split[1])))
                else:
                    cur.bayts.append((join(ws), ""))
                    cur.flags.append(f"no column gap p{pn+1}")
            while len(cur.bpg) < len(cur.bayts):
                cur.bpg.append(pn)
    poems = [p for p in poems if not norm_key(p.title).startswith("فهرس")]     # the book's own index page
    return _tannaf_drop_repeats(poems)


def _tannaf_split(ws):
    """Split an OCR line (words right-to-left) into (sadr words, ajuz words) at the widest gap in its
    middle half, if that gap is clearly wider than the normal word gap; else None."""
    if len(ws) < 4:
        return None
    right, left = ws[0][0] + ws[0][1], ws[-1][0]
    ext = right - left
    gaps = [(ws[i][0] - (ws[i + 1][0] + ws[i + 1][1]), i) for i in range(len(ws) - 1)]
    cand = [g for g in gaps if 0.25 * ext <= right - ws[g[1]][0] <= 0.75 * ext]
    if not cand:
        return None
    g, i = max(cand)
    rest = sorted(x for x, j in gaps if j != i)
    typical = rest[len(rest) // 2] if rest else 0
    if g < max(25, 1.8 * typical):
        return None
    return ws[:i + 1], ws[i + 1:]


def _tannaf_drop_repeats(poems):
    """The book prints some poems twice (near the end). Keep the first printing: a later poem is a
    repeat if an earlier one has the same title AND an almost identical opening."""
    def opening(p):
        return norm_key(" ".join(s + j for s, j in p.bayts[:3]))
    kept = []
    for p in poems:
        t = norm_key(p.title)
        dup = any(norm_key(q.title) == t and
                  difflib.SequenceMatcher(None, opening(q), opening(p)).ratio() >= 0.6 for q in kept)
        if dup:
            continue
        kept.append(p)
    return kept
    return poems


# ------------------------------------------------------------------ MAJIDI (OCR, hemistichs one per line)
# Only the numbered poems ("القصيدة الأولى" ...) are poems. Other bold headings (chapters, forewords,
# lists of incomplete poems) only END the previous poem; their prose is not collected.
ORDINALS = ["الأولى", "الثانية", "الثالثة", "الرابعة", "الخامسة", "السادسة", "السابعة", "الثامنة",
            "التاسعة", "العاشرة", "الحادية عشرة", "الثانية عشرة", "الثالثة عشرة", "الرابعة عشرة",
            "الخامسة عشرة", "السادسة عشرة"]
_ORD_KEYS = sorted(((norm_key(o), i + 1) for i, o in enumerate(ORDINALS)), key=lambda x: -len(x[0]))


def _ordinal_of(title):
    """ordinal number named in an OCR'd 'القصيدة <ordinal>' title, or None if lost/damaged"""
    k = norm_key(title).strip()
    k = re.sub(r"^القصيده\s*", "", k)
    for key, n in _ORD_KEYS:
        if k.startswith(key):
            return n
    return None


def _is_majidi_poem(title):
    k = norm_key(title).strip()
    return k.startswith("القصيده") or k.startswith("قصيده بنت")


_MAJ_PROSE = re.compile("|".join([
    "قصيد", "ابياتها", "مخطو", "الخطوط", "وردت", "ديوان", "عدد", "البحر", "القارئ", "الاشباع", "تراثنا",
    "نونيه", "لاميه", "ميميه", "هائيه", "بائيه", "داليه", "سينيه", "عينيه", "مقارن", "الهاشمي", "حافظ",
    "بيتا", "فقط", "انتباه", "المزروعي", "بدون"]))
_MAJ_MARKER = re.compile(r"(يقول|تقول)\s*(ال?فهيم|ال?ايدي|ال?اجدي|فتاه|ابن ظاهر|بن ظاهر)")


def _majidi_strip_intro(p):
    """Each poem opens with the editor's prose about manuscripts and verse counts. The verse begins at
    the poet's own opening line («يقول الفهيم ...»); without such a line, only leading lines that use
    editorial vocabulary are dropped. Anything not certain is flagged for the review sheet."""
    h = p.hem
    marker = next((i for i, t in enumerate(h[:14]) if _MAJ_MARKER.search(norm_key(t))), None)
    if marker is not None and sum(1 for t in h[:marker] if not _MAJ_PROSE.search(norm_key(t))) > 2:
        marker = None                      # too many non-editorial lines before it: it is not the opening
    if marker is not None:
        dropped = h[:marker]
        if any(not _MAJ_PROSE.search(norm_key(t)) for t in dropped):
            p.flags.append("editor's prose stripped up to the opening line; some dropped lines had no "
                           "editorial wording - check")
        return h[marker:]
    n = 0
    while n < min(len(h), 8) and _MAJ_PROSE.search(norm_key(h[n])):
        n += 1
    if n:
        p.flags.append(f"editor's prose stripped by vocabulary only ({n} lines; no opening line found) - check")
    return h[n:]


def read_majidi(path, pages=None):
    poems, cur = [], None
    fns, owner = {}, {}
    EXTRA["majidi"] = {"fn": fns, "owner": owner}
    with pdfplumber.open(path) as pdf:
        for pn in page_range(pages, len(pdf.pages)):
            pg = pdf.pages[pn]
            bold = [c for c in pg.chars if "Bold" in c["fontname"] and round(c["size"]) == 11]
            body = [c for c in pg.chars if "Light" in c["fontname"] and round(c["size"]) >= 10]
            if any(round(c["size"]) >= 14 for c in pg.chars):
                cur = None                                   # big chapter/appendix title: verse is over
            if (not body and not bold) or (not bold and cur is None):
                continue                                     # nothing to read, or prose outside any poem
            img, data = ocr_page(path, pn, psm=4)
            sc = img.height / pg.height
            lines = ocr_lines(data)
            if bold:
                bt, bb = min(c["top"] for c in bold) * sc, max(c["bottom"] for c in bold) * sc
                tl = [l for l in lines if bt - 12 <= l[0] <= bb + 12]
                title = clean_line(" ".join(join(ws) for _, ws in tl))
                lines = [l for l in lines if l[0] > bb + 12]
                if _is_majidi_poem(title):
                    cur = Poem(title, "", "majidi")
                    cur.pg = pn; cur.hem = []; poems.append(cur)
                else:
                    cur = None
            if cur is None:
                continue
            last_fn = None
            for top, ws in lines:
                txt = join(ws)
                if _line_size(pg, top / sc) is not None and _line_size(pg, top / sc) <= 9 and len(txt) > 3:
                    m = FN_START.match(txt)                     # small print: the book's notes, not verse
                    if m:
                        last_fn = (pn, int(m.group(1)))
                        fns[last_fn] = m.group(2).strip(); owner[last_fn] = cur
                    elif last_fn:
                        fns[last_fn] += " " + txt
                    continue
                if len(txt) > 5 and not re.fullmatch(r"[\d\s]+", txt):
                    cur.hem.append(txt)
                    cur.pe = pn                                  # last page that carries verse
    # repair damaged titles from position: numbered poems run 1..n inside a section
    prev = 0
    for p in poems:
        if norm_key(p.title).startswith("قصيده بنت"):
            p.title = "قصيدة بنت ابن ظاهر"
            continue
        n = _ordinal_of(p.title)
        if n is None or not (n == 1 or n > prev):
            inferred = prev + 1
            p.flags.append(f"title repaired from position (OCR read {p.title!r})")
            n = inferred
        elif p.title != "القصيدة " + ORDINALS[n - 1]:
            p.flags.append(f"title cleaned (OCR read {p.title!r})")
        p.title = "القصيدة " + ORDINALS[n - 1]
        prev = n
    for p in poems:
        p.hem = _majidi_strip_intro(p)
        h = p.hem
        if len(h) % 2:
            p.flags.append("odd number of hemistichs")
        p.bayts = [(h[i], h[i + 1] if i + 1 < len(h) else "") for i in range(0, len(h), 2)]
    return poems


READERS = dict(zayed=read_zayed, mitrif=read_mitrif, tannaf=read_tannaf, majidi=read_majidi)


def assign_split(key):
    h = int(hashlib.sha1(key.encode()).hexdigest(), 16) % 100
    return "val" if h < 10 else "test" if h < 30 else "train"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="docs/diwans")
    ap.add_argument("--out", default="data/ds01/DS01_poems.xlsx")
    ap.add_argument("--only", nargs="*", choices=list(SOURCES))
    ap.add_argument("--pages", nargs="*", default=[], help="e.g. tannaf=17-40")
    ap.add_argument("--khaleeji", default=None,
                    help="the DL project's data/processed folder: its UAE recited poems join DS01 (KHA-xxxx)")
    ap.add_argument("--cache", action="store_true",
                    help="reuse data/interim/raw_<book>.pkl (raw reader output) instead of re-reading/OCR-ing")
    a = ap.parse_args()
    pages = dict(x.split("=") for x in a.pages)

    wb = Workbook()
    ws_p = wb.active; ws_p.title = "poems"
    ws_h = wb.create_sheet("hemistichs"); ws_r = wb.create_sheet("extraction_log")
    ws_p.append(["poem_id", "group_id", "title", "poet", "era", "region", "source_type", "source_ref",
                 "permission", "raw_text", "n_abyat", "split", "phase1_use", "book_id", "page_start", "page_end", "link_type"])
    ws_h.append(["hemistich_id", "poem_id", "bayt_no", "position", "original_text", "normalised_text"])
    ws_r.append(["poem_id", "title", "n_abyat", "note", "status"])   # informational, not a to-do list
    ws_m = wb.create_sheet("manual_applied"); ws_m.append(["poem_id", "what", "note"])
    ws_f = wb.create_sheet("footnote_refs"); ws_f.append(["hemistich_id", "marker"])
    ws_n = wb.create_sheet("footnotes")
    ws_n.append(["footnote_id", "poem_id", "bayt_no", "position", "kind", "text", "source_ref", "note",
                 "book_id", "page"])
    ws_g = wb.create_sheet("glossary")
    ws_g.append(["term_id", "term", "meaning", "poem_id", "bayt_no", "hemistich_id", "term_in_bayt",
                 "source_ref", "status", "book_id", "page"])
    zay_done = set()
    poem_page = {}          # Zayed: printed page of each poem; its footnotes take the page where the poem starts
    final_bayts, ws_g_ids = {}, []
    mit_links = {}          # (pdf page, number) -> [(poem_id, bayt_no, position, hemistichs)]
    mit_poem_pages = {}
    manual = manual_review.load()
    reviewed = manual_review.reviewed()            # every poem the owner looked at (text or remark)
    vocab = fix_text.Vocab()
    for m in manual.values():                      # the owner's own transcriptions are clean vocabulary
        if m["text"]:
            vocab.add(m["text"])
    seen = {}
    for name in (a.only or SOURCES):
        cfg = SOURCES[name]
        path = os.path.join(a.src, cfg["file"])
        if not os.path.exists(path):
            print(f"[skip] {path} not found"); continue
        cache = f"data/interim/raw_{name}.pkl"
        if a.cache and os.path.exists(cache):
            got = pickle.load(open(cache, "rb"))
            poems, EXTRA[name] = got if isinstance(got, tuple) else (got, {})
            print(f"[{name}] cached", flush=True)
        else:
            print(f"[{name}] reading ...", flush=True)
            poems = READERS[name](path, pages.get(name))
            os.makedirs("data/interim", exist_ok=True)
            pickle.dump((poems, EXTRA.get(name, {})), open(cache, "wb"))
        if name == "zayed":                  # printed page only where the owner has checked it (pg is 0-based)
            known = zayed_pages.anchors()
            for i_, q in enumerate(poems, 1):
                first, last = known.get(f"{cfg['prefix']}-{i_:04d}", (None, None))
                if first:
                    q.pg, q.pe = first - 1, (last - 1 if last else None)
        ocr_book = name in ("tannaf", "majidi")
        if ocr_book:        # words this OCR book prints 3+ times are real words, usable as segmentation pieces
            own = collections.Counter(fix_text.base(t) for q in poems for s_, j_ in q.bayts
                                      for h in (s_, j_) for t in fix_text.ocr_clean(h).split())
            for w, n in own.items():
                if n >= 3 and 1 < len(w) < fix_text.MIN_LONG:
                    vocab.n[w] += n
        kept = 0
        for i, p in enumerate(poems, 1):
            pid = f"{cfg['prefix']}-{i:04d}"            # id = position in the automatic reading: stable
            m = manual.get(pid)
            if m and m["drop"]:
                ws_m.append([pid, "dropped", "owner: not a poem / printed under another poem"]); continue
            kept += 1
            has_letters = lambda t: bool(re.search("[\u0621-\u064a]", t or ""))        # stray diacritics only = no bayt (owner, 1 Nov 2026: MIT-0119)
            keep = [i for i, (s_, j_) in enumerate(p.bayts) if has_letters(s_) or has_letters(j_)]
            p.fn_map = {old: new + 1 for new, old in enumerate(keep)}          # raw bayt index -> bayt_no
            p.bpg = [p.bpg[i] for i in keep] if len(p.bpg) == len(p.bayts) else []
            p.bayts = [p.bayts[i] for i in keep]
            extracted = list(p.bayts)
            pages_ext = sorted(set(p.bpg))
            pg_last = (max(pages_ext + [p.pg or 0, p.pe or 0]) if name != "zayed" else p.pe) if p.pg is not None else None   # 0-based
            if name == "tannaf":                         # editor's context line printed in the title font
                mt = re.search(r"\s(وهذه|هذه القصيدة|قالها|بمناسبة)\b", " " + p.title)
                if mt and mt.start() > 0:
                    p.flags.append("context line removed from title: " + p.title[max(mt.start() - 1, 0):][:80])
                    p.title = p.title[:max(mt.start() - 1, 0)].strip()
            if pid in mashtour.MASHTOUR_POEMS and p.one_column:
                # owner's ruling (30 Oct 2026): every printed line is a full bayt (mashtour); it replaces the 27 Oct pairing
                p.bayts = [(x, "") for x, _ in p.bayts]
                p.mashtour = True
                p.flags = ["mashtour: each printed line is a full bayt (owner ruling, 30 Oct 2026)"]
                ws_m.append([pid, "owner ruling", "mashtour: one bayt per printed line"])
            elif m and m.get("ruling") and p.one_column and "hemistich" in m["ruling"].lower():
                # owner's ruling (27 Oct 2026): each line of a one-column piece is a hemistich -> pair in order
                lines = [x for x, _ in p.bayts]
                p.bayts = [(lines[i], lines[i + 1] if i + 1 < len(lines) else "") for i in range(0, len(lines), 2)]
                p.flags = ["one-column layout paired line by line (owner ruling: each line is a hemistich)"] + \
                    (["odd number of lines: the last hemistich has no partner in the book"] if len(lines) % 2 else [])
                ws_m.append([pid, "owner ruling", m["ruling"]])
            elif m and m.get("text"):
                p.bayts, fl, _ = manual_review.parse(m["text"], extracted)
                p.flags = [f for f in p.flags if f.startswith("context line")] + fl
                ws_m.append([pid, "owner transcription", f"{len(extracted)} -> {len(p.bayts)} abyat"])
            elif ocr_book:
                p.bayts = [(fix_text.ocr_clean(s), fix_text.ocr_clean(j)) for s, j in p.bayts]
                fixed, nsplit = [], 0
                for s, j in p.bayts:
                    s2, _l1 = vocab.fix(s); j2, _l2 = vocab.fix(j)
                    nsplit += (s2 != s) + (j2 != j)
                    fixed.append((s2, j2))
                p.bayts = fixed
                if nsplit:
                    p.flags.append(f"joined words split by vocabulary in {nsplit} hemistichs (verify)")
            if pid in manual_review.POET_FIX:
                p.poet = manual_review.POET_FIX[pid]
            p.poet = manual_review.POET_SAME.get(p.poet, p.poet)
            if pid in manual_review.EXTRA_FLAGS:
                p.flags.append(manual_review.EXTRA_FLAGS[pid])
            # footnote markers ((1), (((, ))) ) are not verse
            clean_b, refs = [], []
            for b, (s, j) in enumerate(p.bayts, 1):
                s, ms = manual_review.split_marks(s); j, mj = manual_review.split_marks(j)
                clean_b.append((s, j))
                refs += [(f"{pid}_{b}_S", x) for x in ms] + [(f"{pid}_{b}_A", x) for x in mj]
                if name == "mitrif":                      # remember which bayt carries which footnote marker
                    auto_pg = None if m or len(p.bpg) != len(p.bayts) else p.bpg[b - 1]
                    for pos, mk in [("S", x) for x in ms] + [("A", x) for x in mj]:
                        mk = mk[::-1] if (mk != "?" and not m) else mk       # reversed 2-digit numbers
                        for page in ([auto_pg] if auto_pg is not None else pages_ext):
                            key = (page, 0 if mk == "?" else int(mk))
                            if key in EXTRA.get("mitrif", {}).get("fn", {}):
                                mit_links.setdefault(key, []).append((pid, b, pos, (s, j)))
                                break
            p.bayts = clean_b
            p.bayts_final = list(clean_b)
            final_bayts[pid] = p.bayts_final
            for pg_ in set(p.bpg):
                mit_poem_pages.setdefault(pg_, pid)
            if name in ("zayed", "mitrif") or m:
                for s, j in p.bayts:
                    vocab.add(s); vocab.add(j)
            raw = "\n".join(f"{s}    {j}".rstrip() for s, j in p.bayts)
            key = norm_key(" ".join(s + j for s, j in p.bayts))[:120]
            gid = seen.setdefault(key, pid) if key else pid
            sref = cfg["ref"] + (f", {'p.' if name == 'zayed' else 'pdf p.'}{p.pg + 1}" if p.pg is not None else "")
            if name == "zayed" and p.pg is not None:
                poem_page[pid] = p.pg + 1
            ws_p.append([pid, gid, p.title, p.poet or cfg["poet"], cfg["era"], cfg["region"], "book",
                         sref, cfg["permission"], raw, len(p.bayts), assign_split(gid),
                         cfg.get("phase1_use", True) and not p.one_column,
                         *page_cols(sref, p.pg, pg_last), None])
            for b, (s, j) in enumerate(p.bayts, 1):
                if p.mashtour:
                    ws_h.append([mashtour.new_id(pid, b), pid, b, mashtour.POSITION, s, normalise_hemistich(s)])
                    continue
                ws_h.append([f"{pid}_{b}_S", pid, b, "sadr", s, normalise_hemistich(s)])
                ws_h.append([f"{pid}_{b}_A", pid, b, "ajuz", j, normalise_hemistich(j)])
            for r in refs:
                ws_f.append(list(r))
            if name == "zayed":
                for fid, idx, side in p.fnrefs:
                    txt = EXTRA["zayed"]["fn_text"].get(fid, "")
                    zay_done.add(fid)
                    ws_n.append([f"ZAY-fn-{fid}", pid, p.fn_map.get(idx) if idx is not None else None,
                                 side if idx is not None else None, footnotes.classify(txt), txt, cfg["ref"],
                                 "" if idx is not None else ("on the poem title" if side == "title"
                                                             else "in the commentary of the poem")])
                    b_ = p.fn_map.get(idx) if idx is not None else None
                    for term, meaning in footnotes.ay_terms(txt):
                        ws_g_ids.append(1)
                        hem = p.bayts_final[b_ - 1] if b_ else [h for pair in p.bayts_final for h in pair]
                        hit = footnotes.term_in(term, hem)
                        ws_g.append([f"ZAY-g-{len(ws_g_ids):04d}", term, meaning, pid, b_,
                                     f"{pid}_{b_}_{'S' if side == 'sadr' else 'A'}" if b_ else None, hit,
                                     cfg["ref"], "auto, verify (TODO expert)" + ("" if hit else "; term not found in the poem")])
            issues = list(dict.fromkeys(p.flags))
            if not p.title: issues.append("empty title")
            if len(p.bayts) < 2: issues.append("fewer than 2 abyat")
            if any(not j for _, j in p.bayts) and not p.mashtour: issues.append("missing ajuz")
            joined = [t for pair in p.bayts for h in pair for t in long_tokens(h)]
            if joined:                       # cannot tell where the spaces go: do not guess, flag
                issues.append(f"possible joined words ({len(joined)} tokens, e.g. {joined[0]})")
            if issues:
                status = ("TODO expert" if any("TODO expert" in x for x in issues)
                          else "owner reviewed" if pid in reviewed else "automatic note")
                ws_r.append([pid, p.title, len(p.bayts), "; ".join(issues), status])
        if name == "zayed":
            for fid, txt in sorted(EXTRA["zayed"]["fn_text"].items()):
                if fid not in zay_done:
                    ws_n.append([f"ZAY-fn-{fid}", None, None, None, footnotes.classify(txt), txt, cfg["ref"],
                                 "outside the poems (introduction / commentary)"])
        if name in ("tannaf", "majidi"):
            pid_of = {id(q): f"{cfg['prefix']}-{i:04d}" for i, q in enumerate(poems, 1)}
            for (pn, num), txt in sorted(EXTRA[name]["fn"].items()):
                pid_ = pid_of.get(id(EXTRA[name]["owner"].get((pn, num))))
                bay = final_bayts.get(pid_)
                if bay is None:
                    continue                          # printed under a poem that was dropped or is a repeat
                txt = " ".join(txt.split())
                if name == "tannaf":                  # stray OCR marks (digits, #, |, ©) after the last word
                    txt = re.sub(r"(\s+[\d#|©*]+)+\s*$", "", txt)
                terms = footnotes.split_terms(txt) if name == "tannaf" else []
                is_gl = bool(terms) and all(t for t, _ in terms)
                ws_n.append([f"{cfg['prefix']}-p{pn + 1}-{num}", pid_, None, None,
                             ("glossary" if is_gl else "note") if name == "tannaf" else footnotes.classify_majidi(txt),
                             txt, f"{cfg['ref']}, pdf p.{pn + 1}", "OCR text: check against the page"])
                if is_gl:
                    for term, meaning in terms:
                        nterm = len(ws_g_ids) + 1
                        ws_g_ids.append(1)
                        hit = next(((b, pos) for b, (s_, j_) in enumerate(bay, 1)
                                    for pos, h in (("S", s_), ("A", j_)) if footnotes.term_in(term, [h])), None)
                        joined_ = any(long_tokens(x) for x in (term, meaning))
                        ws_g.append([f"{cfg['prefix']}-g-{nterm:04d}", term, meaning, pid_,
                                     hit[0] if hit else None, f"{pid_}_{hit[0]}_{hit[1]}" if hit else None,
                                     True if hit else None, f"{cfg['ref']}, pdf p.{pn + 1}",
                                     "OCR, verify (TODO expert)" + ("" if hit else "; term not found in the poem")
                                     + ("; possible joined words" if joined_ else "")
                                     + ("" if meaning else "; meaning missing (OCR)")])
        if name == "mitrif":
            nterm = 0
            pid_of = {id(q): f"{cfg['prefix']}-{i:04d}" for i, q in enumerate(poems, 1)}
            for pn_, num_, poem_, bi_ in EXTRA["mitrif"]["marks"]:     # markers printed on their own row
                pid_ = pid_of[id(poem_)]
                if pid_ not in manual and (pn_, num_) in EXTRA["mitrif"]["fn"] and bi_ in poem_.fn_map:
                    b_ = poem_.fn_map[bi_]
                    mit_links.setdefault((pn_, num_), []).append((pid_, b_, None, poem_.bayts_final[b_ - 1]))
            for (pn, num), txt in sorted(EXTRA["mitrif"]["fn"].items()):
                links = mit_links.get((pn, num), [])
                terms = footnotes.split_terms(txt)
                lid = f"MIT-p{pn + 1}-{num or 'x'}"
                first = links[0] if links else (mit_poem_pages.get(pn), None, None, None)
                ws_n.append([lid, first[0], first[1], {"S": "sadr", "A": "ajuz"}.get(first[2]),
                             "glossary" if all(t for t, _ in terms) else "note", txt, f"BK-007, pdf p.{pn + 1}",
                             "" if links else "no marker found in the verse"])
                for term, meaning in terms:
                    for pid_, b_, pos_, hem in (links or [(first[0], None, None, None)]):
                        nterm += 1
                        ws_g.append([f"MIT-g-{nterm:04d}", term, meaning, pid_, b_,
                                     f"{pid_}_{b_}_{pos_}" if (b_ and pos_) else None,
                                     footnotes.term_in(term, hem) if hem else None, f"BK-007, pdf p.{pn + 1}",
                                     "auto, verify (TODO expert)" + ("" if links else "; no marker in verse")])
        print(f"[{name}] {kept} poems kept of {len(poems)} read")
    # Every footnote in the books, also in the volumes that hold no extracted poems (study / commentary).
    for ref, rel, pfx in COMMENTARY_DOCX:
        path = os.path.join(a.src, rel)
        if not os.path.exists(path):
            continue
        n_ = 0
        for fid, txt in docx_footnotes(path).items():
            n_ += 1
            ws_n.append([f"{pfx}-fn-{fid}", None, None, None, footnotes.classify(txt), txt, ref,
                         "commentary volume: no poems are extracted from it"])
            for term, meaning in (footnotes.ay_terms(txt) if ref.startswith("BK-001") else []):   # dialect
                ws_g_ids.append(1)                                    # glosses; BK-002 notes are encyclopaedic
                ws_g.append([f"{pfx}-g-{len(ws_g_ids):04d}", term, meaning, None, None, None, None, ref,
                             "auto, verify (TODO expert); from a commentary footnote, not linked to a poem"])
        print(f"[{pfx}] {n_} footnotes from {ref}")
    if a.khaleeji and os.path.isdir(a.khaleeji):
        # Emirati recited poems (public recordings, PUB-001). The other Khaleeji poems are NOT DS01: they go to
        # the originality database (build_khaleeji.py).
        book = khaleeji.BookIndex(final_bayts)
        kept = 0
        for q in khaleeji.load(a.khaleeji):
            if q["country"] != "UAE":
                continue
            pid, m = q["pid"], manual.get(q["pid"])
            same = book.same_poem(q["clips"])            # a recording of a poem printed in a book
            if m and m.get("dup"):
                ws_m.append([pid, "dropped", f"owner: same poem as {same or '?'} (already transcribed from the "
                                              f"book); recording kept as a cross-source example only"]); continue
            if m and m["drop"]:
                ws_m.append([pid, "dropped", "owner: not a poem"]); continue
            if m and m.get("text"):
                parts = manual_review.split_exchange(m["text"])   # an opening poem and its reply -> 2 poems
            else:
                parts = [("", None)]
            for k_, (label, text) in enumerate(parts):
                pid_ = pid if k_ == 0 else f"{pid}-R"
                kept += 1
                if text is not None:
                    bayts, issues, _ = manual_review.parse_recited(text, q["bayts"])
                    raw = text                                # the owner's text exactly as typed
                    ws_m.append([pid_, "owner transcription" + (f" ({label})" if label else ""),
                                 f"{len(q['bayts'])} -> {len(bayts)} abyat"])
                else:
                    bayts, issues = q["bayts"], list(q["notes"])
                    raw = q["full_text"]                      # every clip of this source_poem, in order
                if label == "radd":
                    issues.append(f"reply (الرد) to {pid}; its poet is not known: kept as the recording's poet "
                                  f"(owner, 28 Oct 2026)")
                elif label:
                    issues.append(f"opening poem (البدع); its reply is {pid}-R")
                if same:
                    issues.append(f"recording of {same} (same verse in the book)")
                key = norm_key(" ".join(s + j for s, j in bayts))[:120]
                gid = same or (pid if label else (seen.setdefault(key, pid) if key else pid))
                poet = q["poet"]
                title = q["title"] if label != "radd" else (bayts[0][0] if bayts else "")
                ws_p.append([pid_, gid, title, poet, "modern", "UAE", "recording",
                             f"{khaleeji.SRC_ID} Khaleeji recited poems, {q['source_poem']}", "public", raw,
                             len(bayts), assign_split(gid), False,
                             *page_cols(f"{khaleeji.SRC_ID} Khaleeji recited poems, {q['source_poem']}", None, None), None])
                for b, (s, j) in enumerate(bayts, 1):
                    ws_h.append([f"{pid_}_{b}_S", pid_, b, "sadr", s, normalise_hemistich(s)])
                    ws_h.append([f"{pid_}_{b}_A", pid_, b, "ajuz", j, normalise_hemistich(j)])
                if any(not j for _, j in bayts):
                    issues.append("missing ajuz")
                st = "owner reviewed" if text is not None else f"automatic ({q['status']})"
                ws_r.append([pid_, title, len(bayts), "; ".join(issues), st])
        print(f"[khaleeji] {kept} Emirati recited poems added")
    for ws, ref_i, pid_i in ((ws_n, 6, 1), (ws_g, 7, 3)):        # book and page of every footnote / term
        for row in ws.iter_rows(min_row=2):
            ref = row[ref_i].value
            row[ref_i + 2].value = page_cols(ref, None, None)[0]
            row[ref_i + 3].value = page_of(ref) or poem_page.get(row[pid_i].value)
    text_fixes.apply_workbook(wb, normalise_hemistich)      # the owner's word corrections (config/text_corrections.tsv)
    for ws in (ws_p, ws_h, ws_r, ws_m, ws_f, ws_n, ws_g):
        ws.sheet_view.rightToLeft = True
    wb.save(a.out)
    print("saved", a.out)


if __name__ == "__main__":
    main()
