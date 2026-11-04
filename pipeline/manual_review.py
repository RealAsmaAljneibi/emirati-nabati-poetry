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
# poems whose context line (printed before the poem) names another poet as the author, 29 Oct 2026
_ZH = "محمد بن سالم الظاهري"; _TJ = "سعيد بن عبيد بن خميس الطنيجي"; _KO = "محمد بن علي الكوس"
POET_FIX = {**{k: _ZH for k in ("MIT-0098", "MIT-0101", "MIT-0104", "MIT-0105")},
            **{k: _TJ for k in ("MIT-0113", "MIT-0115", "MIT-0117", "MIT-0119", "MIT-0122", "MIT-0123", "MIT-0125")},
            "MIT-0120": "مصبح بن جاسم الطنيجي",
            **{k: _KO for k in ("TAN-0085", "TAN-0088", "TAN-0090", "TAN-0092", "TAN-0102", "TAN-0103", "TAN-0104",
                                "TAN-0087", "TAN-0096", "TAN-0105", "TAN-0107", "TAN-0108", "TAN-0109", "TAN-0110", "TAN-0111", "TAN-0117")},
            "TAN-0113": "سعود الدوسري",
            "MIT-0111": "بومحمد"}   # a nickname; the owner does not know who this is, so it stays a person of its own
# Poems the context line says the diwan poet "يسندها على" (directs to) another poet: they open a mushakah and
# the addressee's answer is expected (same rhythm and rhyme). Poet X = the diwan poet, addressee = Y.
# Bin Mitrif context lines read again 31 Oct 2026: openers sent to a named poet whose answer is not in the book
_MK = "خليفة بن مترف"
ADDRESSEE = {"MIT-0095": "سهيل بن مبارك الكتبي", "MIT-0097": "علي بن سالم الكعبي", "MIT-0116": "سعيد بن عبيد بن خميس الطنيجي",
             "MIT-0117": _MK, "MIT-0122": _MK,
             "MIT-0050": "سالم بن محمد الجمري", "TAN-0033": _KO, "TAN-0035": _KO, "TAN-0036": _KO, "TAN-0074": _KO,
             "TAN-0095": _KO, "TAN-0100": _KO, "TAN-0042": "سعيد بن جمعة الصواية",
             "TAN-0048": "حمد بن خليفة بوشهاب", "TAN-0094": "سالم بن محمد الجمري"}
# Replies whose context line names the poet they answer, but that poem is not in the book: (poet answered, note).
# Kept in the data as a maraddah with the partner marked missing (owner, 31 Oct 2026).
MISSING_PARTNER = {"MIT-0096": ("سهيل بن مبارك الكتبي", ""), "MIT-0100": ("محمد بن سالم الظاهري", ""),
                   "MIT-0107": ("محمد بن سالم الظاهري", ""), "MIT-0108": ("محمد بن ذيبان", "from Dubai"),
                   "MIT-0109": ("علي بن رحمه الشامسي", "his poem emulated the diwan poet's"),
                   "TAN-0099": ("سالم بن محمد الجمري", "the context line says he sent Tannaf a poem; the printed poem is Tannaf's, speaking to him (owner, 31 Oct 2026)"),
                   "MIT-0126": ("", "answers a friend's poem; the friend is not named")}
# The partner's poem is not in the book as a poem, but ONE bayt of it is printed inside the reply (owner note on MIT-0107, 1 Nov 2026):
# poem_id -> bayt numbers (1-based) of this poem whose two hemistichs are the partner's, not the diwan poet's. The lines stay in the poem.
PARTNER_BAYT_INSIDE = {"MIT-0107": [1]}
# Pairs printed next to each other in Bin Mitrif / Tannaf whose context lines say one poem answers the other
# (read from the context text, 29 Oct 2026): (first printed, second printed, kind, note). kind "reply": the second
# answers the first (mushakah -> maraddah); kind "mujarah": the second emulates the first (not a reply).
# The builder checks adjacency and the rhyme of every pair and flags what does not match.
EXCHANGE_PAIRS = [
    ("MIT-0098", "MIT-0099", "reply", "the book notes the answer's rhyme differs"),
    ("MIT-0101", "MIT-0102", "reply", ""),
    ("MIT-0103", "MIT-0104", "reply", ""),
    ("MIT-0105", "MIT-0106", "reply", ""),
    ("MIT-0110", "MIT-0111", "reply", "the answer's poet is the unidentified بومحمد"),
    ("MIT-0113", "MIT-0114", "reply", ""),
    ("MIT-0114", "MIT-0115", "reply", "second round: the book notes a different rhyme"),
    ("MIT-0118", "MIT-0119", "reply", ""),
    ("MIT-0120", "MIT-0121", "reply", ""),
    ("MIT-0124", "MIT-0125", "mujarah", "the context line calls it مجاراة"),
    ("TAN-0084", "TAN-0085", "reply", ""),
    ("TAN-0086", "TAN-0087", "reply", "owner: TAN-0087 (p.141) is الكوس's answer to TAN-0086 (p.139)"),
    ("TAN-0088", "TAN-0089", "mujarah", "the context line says مجارياً ومواسياً"),
    ("TAN-0090", "TAN-0091", "reply", "the context line only says Tannaf answers the name Kous gave him"),
    ("TAN-0092", "TAN-0093", "reply", ""),
    ("TAN-0096", "TAN-0097", "reply", "owner: TAN-0096 (p.164) is الكوس's; Tannaf answers it in TAN-0097"),
]
# Owner's comments on the flagged Zayed rows (29 Oct 2026), applied by build_dialogue_links.py
ZAY_ADDRESSEE = {"ZAY-0078": "الشيخ عبدالرحمن بن علي المبارك"}          # Zayed's poem to him; no answer printed
# a second poem by the sender after Zayed's answer: (follow-up poem, the answer it follows)
ZAY_FOLLOW_UPS = {"ZAY-0105": "ZAY-0104", "ZAY-0114": "ZAY-0113", "ZAY-0227": "ZAY-0226"}
# inside the maraddah section Zayed opens and the other poet answers on the next page: (opener, answer)
ZAY_OPENS_IN_MARADDAH = [("ZAY-0192", "ZAY-0193")]
# poems of the mujarah section the owner joined to the poem before it although the rhyme check missed it
ZAY_MUJARAH_PAIRS = [("ZAY-0194", "ZAY-0195")]
# flags the owner cleared: the answer printed right after the poem is the linked one (ZAY-0108 -> 0109 on p.289,
# ZAY-0156 -> 0157 on the next page)
ZAY_FLAG_CLEARED = {"ZAY-0108", "ZAY-0156"}
# ZAY-0062 is Sheikh Zayed's poem (owner, 29 Oct 2026): it opens a mushakah and ZAY-0063 answers it
# One poet printed under several spellings: every variant becomes the longer spelling (owner, 29 Oct 2026).
# The stray "/" after معالي and the dedication ل in لعبدالله are not part of the name.
POET_SAME = {
    "حمد خليفة بوشهاب": "حمد بن خليفة بوشهاب",          # owner, 31 Oct 2026: one poet
    "الدكتور مانع العتيبة": "الدكتور مانع سعيد العتيبة",
    "أحمد خليفة السويدي": "معالي أحمد خليفة السويدي",
    "معالي/ أحمد خليفة السويدي": "معالي أحمد خليفة السويدي",
    "عبدالله علي بن شيبان": "عبدالله بن علي بن شيبان",
    "لعبدالله بن علي بن شيبان": "عبدالله بن علي بن شيبان",
}
EXTRA_FLAGS = {
    "ZAY-0092": "owner: the poet is not Shaikh Zayed",
    "ZAY-0194": "owner could not find this poem in the book: check title/poet merge",
    "MIT-0004": "owner: one poem over p24-p26; context text may be written before/around the poem",
    "TAN-0015": "owner: title was merged with a context paragraph in another font",
}

_DROP = re.compile(r"not a poem|it is written above", re.I)
# "already in the dataset I transcribed from the book" (owner's note on a recording of a book poem)
_DUP = re.compile(r"موجود[ةه]?\s+في\s+(ال)?داتا|already in the dataset", re.I)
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
            if _DUP.search(txt) and len(txt) < 120:
                out[pid] = {"drop": True, "text": None, "dup": True, "note": txt}
                continue
            drop = bool(_DROP.search(txt)) and len(txt) < 60
            if not drop and not _ARABIC.search(txt):     # an answer in words, not verse: a ruling
                out[pid] = {"drop": False, "text": None, "ruling": txt}
                continue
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


def _ends(w, n=2):
    t = re.sub(r"[^\u0621-\u063F\u0641-\u064A]", "", w)
    t = "".join({"ى": "ي", "ة": "ه", "أ": "ا", "إ": "ا", "آ": "ا"}.get(c, c) for c in t).rstrip("ء")
    return t[-n:]


def rhyme_split(text, lo=3, hi=10):
    """a poem typed without its line breaks: cut it alternately at the sadr rhyme and the ajuz rhyme.
    The ajuz rhyme = the ending of the poem's last word; the sadr rhyme = the ending that gives the most
    regular abyat (lo..hi words per half). -> (bayts, n_regular) or (None, 0)"""
    words = [w for w in text.split() if _ARABIC.search(w)]
    if len(words) < 2 * lo:
        return None, 0
    best, score = None, 0
    for n in (2, 3):              # 3 letters when the two rhymes share their last two (ـونك / ـانك)
        A = _ends(words[-1], n)
        cands = collections.Counter(_ends(w, n) for w in words[lo - 1:-1]).most_common(8)
        for S, _ in cands:
            if S == A:
                continue
            bayts, reg = _cut(words, S, A, n, lo, hi)
            if reg > score:
                best, score = bayts, reg
    return best, score


def _cut(words, S, A, n, lo, hi):
    """cut at the next word ending in S (sadr), then A (ajuz), alternately; >= lo words per half"""
    out, cur, want = [], [], S
    for w in words:
        cur.append(w)
        if len(cur) >= lo and _ends(w, n) == want:
            out.append(" ".join(cur)); cur = []
            want = A if want == S else S
    if cur:
        out.append(" ".join(cur))
    bayts = [(out[i], out[i + 1] if i + 1 < len(out) else "") for i in range(0, len(out), 2)]
    return bayts, sum(1 for s_, j_ in bayts if lo <= len(s_.split()) <= hi and lo <= len(j_.split()) <= hi)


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
    if sum(".." in l for l in lines) >= len(lines) * 0.8:              # 'sadr ... ajuz' or 'sadr .. ajuz'
        for l in lines:
            a = re.split(r"\s*\.\.+\s*", l, maxsplit=1)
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


def _regular(bayts, lo=2, hi=10):
    return sum(1 for s, j in bayts if lo <= len(s.split()) <= hi and lo <= len(j.split()) <= hi)


def parse_recited(text, extracted=()):
    """owner text for a recited poem: the usual formats, but lines are often broken where the clip broke.
    If the usual reading gives irregular abyat, the text is re-cut by its two rhymes (rhyme_split)."""
    bayts, flags, marks = parse(text, extracted)
    longest = max((len(h.split()) for b in bayts for h in b), default=0)
    middle = any("middle word" in f or "odd number" in f for f in flags)
    if bayts and _regular(bayts) >= 0.8 * len(bayts) and longest <= 14 and not middle:
        return bayts, flags, marks
    flat = " ".join(split_marks(l)[0] for l in text.split("\n"))
    rb, reg = rhyme_split(flat)
    if rb and reg >= 0.8 * len(rb) and (reg > _regular(bayts) or longest > 14 or
                                        (middle and reg >= _regular(bayts) and len(rb) == len(bayts))):
        return rb, ["owner text re-cut by its sadr/ajuz rhymes (line breaks were irregular): verify"], marks
    return bayts, flags + [f"owner text: only {_regular(bayts)} of {len(bayts)} abyat look regular (verify)"], marks


def split_exchange(text):
    """'البدع:' ... 'الرد:' ... -> [("badʿ", text), ("radd", text)]; a single poem -> [("", text)]"""
    parts = re.split(r"^\s*(البدع|الرد)\s*:?\s*$", text, flags=re.M)
    if len(parts) < 4:
        return [("", text)]
    out = []
    for i in range(1, len(parts) - 1, 2):
        out.append(("badʿ" if parts[i] == "البدع" else "radd", parts[i + 1].strip()))
    return out
