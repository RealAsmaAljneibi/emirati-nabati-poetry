"""
khaleeji.py - read the owner's Khaleeji recited poems (Nabat-AI DL project, public recordings) and group the
recitation clips into abyat, so they fit the DS01 structure (poems + hemistichs).

A clip is cut where the reciter paused: a hemistich, part of one, a whole bayt, or spoken narration.
Grouping (automatic, flagged; nothing is rewritten):
  * a bayt ends at a clip whose last two letters are the poem's most frequent ending (the ajuz rhyme);
  * if almost every clip ends that way (sadr and ajuz share the rhyme), clips are paired in order;
  * the clips of one bayt are split into sadr / ajuz at the clip boundary nearest the middle word;
    a single clip of 7+ words is split at the middle word.
Each poem gets a status: "regular" when >= 80% of abyat have 2-9 words per half, else "needs check"
(usually narration before the poem, or several abyat merged into one clip).
"""
import collections, os

from openpyxl import load_workbook

from extract_poems import norm_key

COUNTRY = {"em": "UAE", "sa": "Saudi Arabia", "ku": "Kuwait", "om": "Oman", "qa": "Qatar", "bh": "Bahrain"}
SRC_ID = "PUB-001"          # RIGHTS.md: public recordings, no permission needed (owner, 27 Oct 2026)


def _end(t):
    return norm_key(t).replace(" ", "")[-2:]


def _halves(words_of_clips, clips):
    if len(clips) == 1:
        w = clips[0].split()
        if len(w) >= 7:
            c = len(w) // 2
            return " ".join(w[:c]), " ".join(w[c:]), True
        return clips[0], "", False
    tot, best, bd = sum(words_of_clips), 1, 1e9
    for i in range(1, len(clips)):
        d = abs(sum(words_of_clips[:i]) - tot / 2)
        if d < bd:
            bd, best = d, i
    return " ".join(clips[:best]), " ".join(clips[best:]), False


def segment(clips):
    """-> (bayts [(sadr, ajuz)], notes [str], status)"""
    clips = [c for c in clips if c.strip()]
    ends = [_end(c) for c in clips]
    cnt = collections.Counter(e for e in ends if e)
    if not cnt:
        return [], ["no text"], "needs check"
    rk, n = cnt.most_common(1)[0]
    groups, cur = [], []
    if n / len(clips) >= 0.7:                         # sadr and ajuz both rhyme: pair the clips in order
        groups = [clips[i:i + 2] for i in range(0, len(clips), 2)]
        how = "clips paired in order (sadr and ajuz share the rhyme)"
    else:
        for c, e in zip(clips, ends):
            cur.append(c)
            if e == rk:
                groups.append(cur); cur = []
        if cur:
            groups.append(cur)
        how = "abyat end at the rhyme ending"
    bayts, mid = [], 0
    for g in groups:
        s, j, m = _halves([len(x.split()) for x in g], g)
        bayts.append((s, j)); mid += m
    ok = sum(1 for s, j in bayts if 2 <= len(s.split()) <= 9 and 2 <= len(j.split()) <= 9)
    status = "regular" if ok >= 0.8 * len(bayts) else "needs check"
    notes = [f"automatic grouping of recitation clips: {how} (verify)"]
    if mid:
        notes.append(f"{mid} whole-bayt clips split at the middle word")
    if status == "needs check":
        notes.append(f"only {ok} of {len(bayts)} abyat look regular: narration or merged clips")
    return bayts, notes, status


def load(src):
    """src = the DL project's data/processed folder -> list of poem dicts in source order (KHA-0001 ...)"""
    rows = list(load_workbook(os.path.join(src, "master_dataset_full.xlsx"), read_only=True)
                .active.iter_rows(values_only=True))
    hdr = rows[0]
    by = collections.OrderedDict()
    for r in rows[1:]:
        c = dict(zip(hdr, r))
        if c["source_poem"]:
            by.setdefault(c["source_poem"], []).append(c)
    out = []
    for k, (src_poem, cs) in enumerate(by.items(), 1):
        cs.sort(key=lambda c: (c["audio_filename"] or "", int(c["start"] or 0)))
        clips = [" ".join(str(c["text_corrected"] or "").split()) for c in cs]
        bayts, notes, status = segment(clips)
        seen, rep = set(), 0                       # reciters often repeat a hemistich or a bayt
        for c in clips:
            ck = norm_key(c).replace(" ", "")
            rep += ck in seen and len(ck) > 8
            seen.add(ck)
        if rep:
            notes.append(f"{rep} clips repeat an earlier clip (recited twice); kept as recited")
        c0 = cs[0]
        out.append(dict(pid=f"KHA-{k:04d}", source_poem=src_poem, title=(c0["poem_title"] or "").strip(),
                        poet=(c0["poet_ar"] or "").strip(), country=COUNTRY.get(src_poem.rsplit("_", 1)[-1], ""),
                        date=c0["poem_date"] or "unknown", clips=clips,
                        full_text="\n".join(clips), bayts=bayts, notes=notes, status=status))
    return out


def grams(t, n=3):
    k = norm_key(t).replace(" ", "")
    return {k[i:i + n] for i in range(len(k) - n + 1)}


def jacc(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


class BookIndex:
    """char-trigram index over book hemistichs and whole abyat: finds the same verse in another source"""

    def __init__(self, poems):                 # poems: {poem_id: [(sadr, ajuz), ...]}
        self.units, self.idx = [], collections.defaultdict(list)
        for pid, bayts in poems.items():
            for b, (s, j) in enumerate(bayts, 1):
                for t, uid in ((s, f"{pid}_{b}_S"), (j, f"{pid}_{b}_A"), (f"{s} {j}", f"{pid}_{b}")):
                    g = grams(t)
                    if len(g) >= 8:
                        for x in g:
                            self.idx[x].append(len(self.units))
                        self.units.append((uid, pid, t, g))

    def best(self, text, min_score=0.5):
        g = grams(text)
        if len(g) < 8:
            return None
        hits = collections.Counter(i for x in g for i in self.idx.get(x, ()))
        sc, i = max(((jacc(g, self.units[i][3]), i) for i, _ in hits.most_common(30)), default=(0, None))
        return (round(sc, 3),) + self.units[i][:3] if sc >= min_score else None

    def same_poem(self, clips, min_lines=3):
        """the book poem that >= min_lines clips match (fewer for a short recording), else None"""
        min_lines = min(min_lines, max(2, len(clips) // 2))
        c = collections.Counter(m[2] for m in (self.best(x) for x in clips) if m)
        top = c.most_common(1)
        return top[0][0] if top and top[0][1] >= min_lines else None


def poet_key(name):
    return " ".join(w for w in norm_key(name or "").split() if w not in ("الشيخ", "الشيخه", "الشاعر")) or "?"


def same_poet(a, b):
    a, b = poet_key(a), poet_key(b)
    return a == b or a in b or b in a
