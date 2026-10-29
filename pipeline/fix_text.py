"""
fix_text.py - deterministic repairs for OCR books (Tannaf, Al-Majidi): symbol noise and joined words.

 * ocr_clean(): removes characters that are OCR noise or footnote references, never Arabic letters.
 * Vocab / segment(): a word that is 13+ Arabic letters long is a run of words whose spaces the OCR lost.
   It is split ONLY when every piece is a word seen in the clean books (Zayed, Bin Mitrif) or in the
   owner's own transcriptions. Otherwise it is left as is and flagged. Nothing is guessed.
"""
import collections, math, re

TASH = re.compile(r"[ً-ٰٟـۖ-ۭ]")     # tashkeel + tatweel + Quranic marks
_MAP = {"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"}
_AR = re.compile(r"[ء-ي]")
_NOISE = re.compile(r"[©®™#*_^~<>\[\]{}@&=+$%\\|•·°§]")
_DIGITS = re.compile(r"\(?\s*[0-9٠-٩]+\s*[()]?")
_PUNCT_SPACE = re.compile(r"[,.:;!\-–—/،؛؟?]+")
_QUOTE_DROP = re.compile(r"[\"”“'‘’`]")
MIN_LONG = 13


def base(tok):
    """letters only, tashkeel/tatweel stripped, hamza/yaa/taa-marbuta folded"""
    return "".join(_MAP.get(c, c) for c in TASH.sub("", tok) if _AR.match(c))


def ocr_clean(s):
    """symbol noise out; punctuation that sits between words becomes a space; '«' '»' stay"""
    s = _NOISE.sub(" ", s)
    s = _DIGITS.sub(" ", s)
    s = _QUOTE_DROP.sub("", s)
    s = _PUNCT_SPACE.sub(" ", s)
    s = re.sub(r"[()]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


class Vocab:
    def __init__(self):
        self.n = collections.Counter()

    def add(self, text):
        for t in text.split():
            b = base(t)
            if 1 < len(b) < MIN_LONG:
                self.n[b] += 1

    def __len__(self):
        return len(self.n)

    def segment(self, tok):
        """-> spaced token, or None if no full segmentation exists"""
        b = base(tok)
        L = len(b)
        if L < MIN_LONG or not self.n:
            return None
        total = sum(self.n.values())
        INF = float("inf")
        best = [(INF, -1)] * (L + 1)
        best[0] = (0.0, -1)
        for i in range(1, L + 1):
            for j in range(max(0, i - 12), i - 1):               # pieces of 2..12 letters
                if best[j][0] == INF:
                    continue
                c = self.n.get(b[j:i])
                if not c:
                    continue
                cost = best[j][0] + 2.5 + math.log(total / c)
                if cost < best[i][0]:
                    best[i] = (cost, j)
        if best[L][0] == INF:
            return None
        cuts, i = [], L
        while i > 0:
            cuts.append(i); i = best[i][1]
        cuts = sorted(cuts)[:-1]                                  # internal cut points, in letters
        # map letter index -> position in the original token (diacritics stay with the letter before)
        pos, out, k = [], [], 0
        for idx, ch in enumerate(tok):
            if _AR.match(ch):
                pos.append(idx)
        starts = [pos[c] for c in cuts]
        res, last = [], 0
        for s in starts:
            res.append(tok[last:s]); last = s
        res.append(tok[last:])
        return " ".join(res)

    def fix(self, text):
        """-> (new_text, still_long_tokens)"""
        out, left = [], []
        for t in text.split():
            if len(base(t)) >= MIN_LONG:
                seg = self.segment(t)
                if seg:
                    out.append(seg); continue
                left.append(t)
            out.append(t)
        return " ".join(out), left
