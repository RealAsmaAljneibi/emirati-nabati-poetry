"""
manual_review.py - apply the owner's review decisions on top of the automatic extraction.

Input (git-ignored, never committed): data/manual/DS01_review_annotated.xlsx, sheet "review", where the
owner wrote the full poem (column E "full poem, if available") for poems the extractor got wrong, or
"not a poem" / "it is written above (ID)".

Rules (the owner's teaching):
  * the owner's text wins over the extractor, always;
  * "not a poem" / "it is written above" -> the poem is dropped (its poem_id is NOT reused);
  * a poem can run over several pages, and editor's context text sits before or around it: it is not
    part of the verse and is kept out of the hemistichs;
  * footnote markers ((1), (((, )))) are not verse: they are removed and recorded in sheet "footnote_refs".
Nothing here writes or invents verse: it only re-reads the owner's own transcription.
"""
import collections, difflib, os, re

from openpyxl import load_workbook

MANUAL_GLOB = "data/manual/*.xlsx"      # every workbook here with a "review" sheet; column E = the owner's poem

# poet / title facts the owner gave in the remarks column (D), applied as metadata only
POET_FIX = {
    "ZAY-0062": "محمد بن راشد آل مكتوم",     # remark: "read footnotes, this is from Mohammed bin Rashid Almaktoum"
}
EXTRA_FLAGS = {
    "ZAY-0092": "owner: the poet is not Shaikh Zayed",
    "ZAY-0194": "owner could not find this poem in the book: check title/poet merge",
    "MIT-0004": "owner: one poem over p24-p26; context text may be written before/around the poem",
    "TAN-0015": "owner: title was merged with a context paragraph in another font",
}

_DROP = re.compile(r"not a poem|it is written above", re.I)
_MARK = re.compile(r"\s*\(\s*(\d{1,2})\s*[()]|\s*\(\(\(+|\s*\)\)\)+|\s*\(\s*\(\s*\(")
_ARABIC = re.compile(r"[\u0621-\u063F\u0641-\u064A]")


def split_marks(s):
    """('text(1(', ) -> ('text', ['1']); '(((' / ')))' without a digit -> marker '?'"""
    marks = []

    def grab(m):
        marks.append(m.group(1) or "?")
        return ""
    return re.sub(r"\s+", " ", _MARK.sub(grab, s)).strip(), marks


def load(pattern=MANUAL_GLOB):
    """-> {poem_id: {"drop": bool, "text": str|None}}  (later files in name order win)"""
    import glob
    out = {}
    for path in sorted(glob.glob(pattern)):
        if os.path.basename(path).startswith("~$"):
            continue
        wb = load_workbook(path, read_only=True)
        if "review" not in wb.sheetnames:
            continue
        for r in list(wb["review"].iter_rows(values_only=True))[1:]:
            pid, txt = r[0], (r[4] if len(r) > 4 else None)
            if not pid or not txt or not str(txt).strip():
                continue
            txt = str(txt).strip()
            drop = bool(_DROP.search(txt)) and len(txt) < 60
            out[pid] = {"drop": drop, "text": None if drop else txt}
    return out


REVIEW_DONE_FILES = {"DS01_review_annotated.xlsx"}   # the owner went through every row of these (27 Oct 2026)


def reviewed(pattern=MANUAL_GLOB):
    """poem_ids the owner looked at: a filled column E anywhere, or any row of a file she finished"""
    import glob
    out = set()
    for path in sorted(glob.glob(pattern)):
        if os.path.basename(path).startswith("~$"):
            continue
        wb = load_workbook(path, read_only=True)
        if "review" in wb.sheetnames:
            done = os.path.basename(path) in REVIEW_DONE_FILES
            out |= {r[0] for r in list(wb["review"].iter_rows(values_only=True))[1:]
                    if r and r[0] and (done or (len(r) > 4 and r[4] and str(r[4]).strip()))}
    return out


def _words(s):
    return [w for w in s.split() if _ARABIC.search(w)]


def _blocks(text):
    """blank-line separated groups of non-empty lines"""
    blocks, cur = [], []
    for ln in text.split("\n"):
        if ln.strip():
            cur.append(ln.strip())
        elif cur:
            blocks.append(cur); cur = []
    if cur:
        blocks.append(cur)
    return blocks


def _split_whole_line(line, extracted, i=0):
    """a bayt written on ONE line: split it into sadr/ajuz. Prefer the extractor's own split when the
    extractor saw the same bayt; otherwise the middle word. Returns (sadr, ajuz, how)."""
    w = line.split()
    key = re.sub(r"[^\u0621-\u063F\u0641-\u064A]", "", line)
    best, br = None, 0.0
    for s, j in extracted:
        if not (s and j):
            continue
        k = re.sub(r"[^\u0621-\u063F\u0641-\u064A]", "", s + j)
        r = difflib.SequenceMatcher(None, key, k).ratio()
        if r > br:
            best, br = (s, j), r
    if best and br >= 0.55:
        ns, nj = len(best[0].split()), len(best[1].split())
        cut = max(1, min(len(w) - 1, round(len(w) * ns / (ns + nj))))
        return " ".join(w[:cut]), " ".join(w[cut:]), "extractor split"
    cut = len(w) // 2
    return " ".join(w[:cut]), " ".join(w[cut:]), "middle word"


def _last_letter(line):
    t = re.sub(r"[^\u0621-\u063F\u0641-\u064A]", "", line)
    return {"ى": "ي", "ة": "ه", "أ": "ا", "إ": "ا", "آ": "ا"}.get(t[-1:], t[-1:])


def _whole_bayt_lines(lines, avg_words):
    """True when each line holds a full bayt (sadr + ajuz), False when lines alternate sadr / ajuz.
    Alternating lines end in two different letters (sadr one, ajuz another); a bayt per line ends every
    line in the same rhyme letter. When both patterns look alike, fall back on length (>= 6 words)."""
    ends = [_last_letter(l) for l in lines]
    top = collections.Counter(ends).most_common(1)[0]
    if top[1] / len(ends) < 0.6:
        return False
    odd = [e for i, e in enumerate(ends) if i % 2 == 0]       # sadr candidates
    even = [e for i, e in enumerate(ends) if i % 2 == 1]      # ajuz candidates
    share = lambda xs: collections.Counter(xs).most_common(1)[0][1] / max(1, len(xs))
    if len(lines) >= 6 and share(odd) >= 0.8 and share(even) >= 0.8 \
            and collections.Counter(odd).most_common(1)[0][0] != collections.Counter(even).most_common(1)[0][0]:
        return False
    return avg_words >= 6


def parse(text, extracted=()):
    """owner text -> ([(sadr, ajuz)], flags, marks). Formats seen in the owner's paste:
       1. 'sadr ... ajuz' on one line
       2. sadr and ajuz on consecutive lines (blank line between abyat or none)
       3. the whole bayt on one line (>= 7 words per line on average)"""
    flags, marks, bayts = [], [], []
    clean = []
    for ln in text.split("\n"):
        c, m = split_marks(ln)
        marks += m
        clean.append(c)
    text = "\n".join(clean)
    lines = [l for l in text.split("\n") if l.strip()]
    if not lines:
        return [], ["owner text empty"], marks
    if sum(" ... " in l or "..." in l for l in lines) >= len(lines) * 0.8:
        for l in lines:
            a = re.split(r"\s*\.\.\.+\s*", l, maxsplit=1)
            bayts.append((a[0].strip(), a[1].strip() if len(a) > 1 else ""))
        return bayts, flags, marks
    avg = sum(len(l.split()) for l in lines) / len(lines)
    blocks = _blocks(text)
    if len(blocks) > 1 and sum(len(b) == 2 for b in blocks) >= 0.7 * len(blocks):   # blank line between abyat
        for b in blocks:                          # a longer block (blank line forgotten) is read in pairs
            for i in range(0, len(b), 2):
                bayts.append((b[i], b[i + 1] if i + 1 < len(b) else ""))
            if len(b) % 2:
                flags.append("owner text: a block with an odd number of lines (last line has no ajuz)")
        return bayts, flags, marks
    if _whole_bayt_lines(lines, avg):                                      # whole bayt per line
        how = collections.Counter()
        for i, l in enumerate(lines):
            s, j, h = _split_whole_line(l, extracted, i)
            bayts.append((s, j)); how[h] += 1
        if how["middle word"]:
            flags.append(f"owner text: {how['middle word']} bayts split at the middle word (verify)")
        return bayts, flags, marks
    for i in range(0, len(lines), 2):                                      # alternating lines
        bayts.append((lines[i], lines[i + 1] if i + 1 < len(lines) else ""))
    if len(lines) % 2:
        flags.append("owner text has an odd number of lines: last line has no ajuz (context line?)")
    return bayts, flags, marks
