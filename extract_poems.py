#!/usr/bin/env python3
"""
extract_poems.py  -  Emirati poetry corpus builder (DS01 structure)

Reads the permitted books and writes ONE Excel workbook with the DS01 columns:
  sheet "poems"     : poem_id, group_id, title, poet, era, region, source_type,
                      source_ref, permission, raw_text, n_abyat, split
  sheet "hemistichs": hemistich_id, poem_id, bayt_no, position(sadr|ajuz), original_text
  sheet "review"    : poems that need a human look (odd line count, empty title...)

Sources (one folder per book ID under --src, default ./docs/diwans):
  zayed   -> BK-001/BK001_dirasa-tahliliya-vol2.docx (Zayed vol.2 - real 3-cell tables, exact)   [no OCR]
  mitrif  -> BK-007/BK007_bin-mitrif-poetry.pdf  (text layer, reversed - repaired) [no OCR]
  tannaf  -> BK-006/BK006_bin-tannaf-poetry.pdf  (broken fonts -> OCR)
  majidi  -> BK-005/BK005_poems-of-al-majidi.pdf (broken fonts -> OCR)

Usage:
  python3 extract_poems.py --src docs/diwans --out data/processed/DS01_poems.xlsx
  python3 extract_poems.py --only zayed mitrif          # skip the OCR books
  python3 extract_poems.py --pages tannaf=17-40         # test a page range

Needs: pip install pdfplumber python-docx openpyxl pytesseract pillow
       brew install tesseract tesseract-lang poppler      (Mac)
"""
import argparse, collections, hashlib, os, re, subprocess, tempfile, unicodedata

import pdfplumber
from docx import Document
from openpyxl import Workbook

# ------------------------------------------------------------------ config
# Paths are relative to --src (default docs/diwans), one folder per book ID.
SOURCES = {
    "zayed":  dict(file="BK-001/BK001_dirasa-tahliliya-vol2.docx", prefix="ZAY", poet="زايد بن سلطان آل نهيان",
                   region="Abu Dhabi", era="modern", ref="BK-001 (vol. 2)",
                   permission="Tier1-RAG-only"),
    "mitrif": dict(file="BK-007/BK007_bin-mitrif-poetry.pdf", prefix="MIT", poet="خليفة بن مترف",
                   region="Abu Dhabi", era="19th-20th c.", ref="BK-007",
                   permission="Tier1-RAG-only"),
    "tannaf": dict(file="BK-006/BK006_bin-tannaf-poetry.pdf", prefix="TAN", poet="راشد بن طناف",
                   region="Ajman", era="19th-20th c.", ref="BK-006",
                   permission="Tier1-RAG-only"),
    "majidi": dict(file="BK-005/BK005_poems-of-al-majidi.pdf", prefix="MAJ", poet="ابن ظاهر (الماجدي)",
                   region="", era="", ref="BK-005",
                   permission="Tier1-RAG-only"),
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


def page_range(spec, n):
    if not spec:
        return range(n)
    a, _, b = spec.partition("-")
    return range(int(a) - 1, min(int(b or a), n))


class Poem:
    def __init__(self, title, poet, source):
        self.title, self.poet, self.source = title, poet, source
        self.bayts = []
        self.notes = []
        self.flags = []
        self.pg = None


# ------------------------------------------------------------------ ZAYED (docx)
def read_zayed(path, pages=None):
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    doc = Document(path)
    poems, cur = [], None
    for el in doc.element.body.iterchildren():
        tag = el.tag.split("}")[1]
        if tag == "p":
            p = Paragraph(el, doc)
            if p.style.name.lower().startswith("heading 3") and p.text.strip():
                parts = [x.strip() for x in p.text.split("\n") if x.strip()]
                cur = Poem(clean_line(parts[0]), clean_line(parts[1]) if len(parts) > 1 else "", "zayed")
                cur.loose = []
                poems.append(cur)
            elif cur is not None and not cur.bayts and p.text.strip():
                # some poems are plain paragraphs: "sadr \n      ajuz"
                cur.loose += [clean_line(x) for x in p.text.split("\n") if len(clean_line(x)) > 8]
        elif tag == "tbl" and cur is not None:
            t = Table(el, doc)
            for row in t.rows:
                cells = row.cells
                if len(cells) < 2:
                    continue
                # 3-cell tables: [sadr | gap | ajuz]; 2-cell tables: [sadr | ajuz]
                sad = [clean_line(x) for x in cells[0].text.split("\n") if x.strip()]
                aju = [clean_line(x) for x in cells[-1].text.split("\n") if x.strip()]
                if len(sad) != len(aju):
                    cur.flags.append(f"sadr/ajuz mismatch {len(sad)}/{len(aju)}")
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
    return clean_line("".join(c["text"] for c in cs))


def _mitrif_raw(path, pages=None):
    poems, cur = [], None
    with pdfplumber.open(path) as pdf:
        for pn in page_range(pages, len(pdf.pages)):
            pg = pdf.pages[pn]
            rows = collections.defaultdict(list)
            for c in pg.chars:
                rows[round(c["top"] / 4)].append(c)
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
                            i = max(gaps)[1]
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
def read_tannaf(path, pages=None):
    poems, cur = [], None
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
            for top, ws in lines:
                if sum(len(w[3]) for w in ws) < 6:
                    continue
                gaps = [(ws[i][0] - (ws[i + 1][0] + ws[i + 1][1]), i) for i in range(len(ws) - 1)]
                cand = [g for g in gaps
                        if abs((ws[g[1]][0] + ws[g[1] + 1][0] + ws[g[1] + 1][1]) / 2 - W * 0.5) < W * 0.2]
                if cand and max(cand)[0] > W * 0.03:
                    i = max(cand)[1]
                    cur.bayts.append((join(ws[:i + 1]), join(ws[i + 1:])))
                else:
                    cur.bayts.append((join(ws), ""))
                    cur.flags.append(f"no column gap p{pn+1}")
    return poems


# ------------------------------------------------------------------ MAJIDI (OCR, hemistichs one per line)
def read_majidi(path, pages=None):
    poems, cur = [], None
    with pdfplumber.open(path) as pdf:
        for pn in page_range(pages, len(pdf.pages)):
            pg = pdf.pages[pn]
            bold = [c for c in pg.chars if "Bold" in c["fontname"] and round(c["size"]) == 11]
            body = [c for c in pg.chars if "Light" in c["fontname"]]
            if not body and not bold:
                continue
            img, data = ocr_page(path, pn, psm=4)
            sc = img.height / pg.height
            lines = ocr_lines(data)
            if bold:
                bt, bb = min(c["top"] for c in bold) * sc, max(c["bottom"] for c in bold) * sc
                tl = [l for l in lines if bt - 12 <= l[0] <= bb + 12]
                cur = Poem(clean_line(" ".join(join(ws) for _, ws in tl)), "", "majidi")
                cur.pg = pn; cur.hem = []; poems.append(cur)
                lines = [l for l in lines if l[0] > bb + 12]
            if cur is None:
                continue
            for top, ws in lines:
                txt = join(ws)
                if len(txt) > 5 and not re.fullmatch(r"[\d\s]+", txt):
                    cur.hem.append(txt)
    for p in poems:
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
    ap.add_argument("--out", default="data/processed/DS01_poems.xlsx")
    ap.add_argument("--only", nargs="*", choices=list(SOURCES))
    ap.add_argument("--pages", nargs="*", default=[], help="e.g. tannaf=17-40")
    a = ap.parse_args()
    pages = dict(x.split("=") for x in a.pages)

    wb = Workbook()
    ws_p = wb.active; ws_p.title = "poems"
    ws_h = wb.create_sheet("hemistichs"); ws_r = wb.create_sheet("review")
    ws_p.append(["poem_id", "group_id", "title", "poet", "era", "region", "source_type", "source_ref",
                 "permission", "raw_text", "n_abyat", "split"])
    ws_h.append(["hemistich_id", "poem_id", "bayt_no", "position", "original_text"])
    ws_r.append(["poem_id", "title", "n_abyat", "issue"])
    seen = {}
    for name in (a.only or SOURCES):
        cfg = SOURCES[name]
        path = os.path.join(a.src, cfg["file"])
        if not os.path.exists(path):
            print(f"[skip] {path} not found"); continue
        print(f"[{name}] reading ...", flush=True)
        poems = READERS[name](path, pages.get(name))
        for i, p in enumerate(poems, 1):
            pid = f"{cfg['prefix']}-{i:04d}"
            p.bayts = [(s, j) for s, j in p.bayts if s or j]
            raw = "\n".join(f"{s}    {j}".rstrip() for s, j in p.bayts)
            key = norm_key(" ".join(s + j for s, j in p.bayts))[:120]
            gid = seen.setdefault(key, pid) if key else pid
            sref = cfg["ref"] + (f", pdf p.{p.pg + 1}" if p.pg is not None else "")
            ws_p.append([pid, gid, p.title, p.poet or cfg["poet"], cfg["era"], cfg["region"], "book",
                         sref, cfg["permission"], raw, len(p.bayts), assign_split(gid)])
            for b, (s, j) in enumerate(p.bayts, 1):
                ws_h.append([f"{pid}_{b}_S", pid, b, "sadr", s])
                ws_h.append([f"{pid}_{b}_A", pid, b, "ajuz", j])
            issues = list(dict.fromkeys(p.flags))
            if not p.title: issues.append("empty title")
            if len(p.bayts) < 2: issues.append("fewer than 2 abyat")
            if any(not j for _, j in p.bayts): issues.append("missing ajuz")
            if issues:
                ws_r.append([pid, p.title, len(p.bayts), "; ".join(issues)])
        print(f"[{name}] {len(poems)} poems")
    for ws in (ws_p, ws_h, ws_r):
        ws.sheet_view.rightToLeft = True
    wb.save(a.out)
    print("saved", a.out)


if __name__ == "__main__":
    main()
