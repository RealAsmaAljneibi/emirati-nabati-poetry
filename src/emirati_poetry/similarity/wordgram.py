"""Matcher 4: word n-grams after light stemming and clitic removal, compared as sets so reordering does not hide reuse."""
from collections import defaultdict

from .. import config as _config
from .schema import Match, Matcher


def stem(word, clitics, min_stem):
    for _ in range(2):  # و + ال, ب + ال ...
        for c in sorted(clitics, key=len, reverse=True):
            need = 2 if c == "ال" else min_stem
            if word.startswith(c) and len(word) - len(c) >= need:
                word = word[len(c):]
                break
        else:
            break
    return word


def tokens(view, clitics, min_stem):
    """[(stem, start, end)] over a stream view."""
    out, i = [], 0
    while i < len(view):
        if view[i] == " ":
            i += 1
            continue
        j = view.find(" ", i)
        j = len(view) if j < 0 else j
        out.append((stem(view[i:j], clitics, min_stem), i, j))
        i = j
    return out


class WordGramMatcher(Matcher):
    name = "wordgram"

    def __init__(self, cfg=None):
        self.cfg = cfg or _config.load()
        w = self.cfg["wordgram"]
        self.n, self.clitics, self.min_stem = w["n"], w["clitics"], w["min_stem"]
        self.index = {self.n: defaultdict(set), 1: defaultdict(set)}
        self.docs = {}
        self.toks = {}

    def _prep(self, doc):
        view, omap = doc.stream(self.cfg)
        toks = tokens(view, self.clitics, self.min_stem)
        masked = doc.masked_positions(omap, self.cfg) if self.cfg["rhyme"]["mask"] else set()
        dead = {i for i, (_, a, b) in enumerate(toks) if any(p in masked for p in range(a, b))}
        return omap, toks, dead

    @staticmethod
    def _grams(toks, dead, n):
        """{gram: [first token index]} for grams with no masked token."""
        g = defaultdict(list)
        for i in range(len(toks) - n + 1):
            if not any(t in dead for t in range(i, i + n)):
                g[tuple(t[0] for t in toks[i:i + n])].append(i)
        return g

    def add(self, doc):
        self.docs[doc.poem_id] = doc
        omap, toks, dead = self._prep(doc)
        self.toks[doc.poem_id] = (omap, toks, dead)
        for n in (self.n, 1):
            for g in self._grams(toks, dead, n):
                self.index[n][g].add(doc.poem_id)

    @staticmethod
    def _runs(idx, n):
        """Token indices covered by shared grams -> contiguous (first, last+1) token runs."""
        cov = sorted({t for i in idx for t in range(i, i + n)})
        runs = []
        for t in cov:
            if runs and t == runs[-1][1]:
                runs[-1][1] = t + 1
            else:
                runs.append([t, t + 1])
        return runs

    def query(self, doc):
        qmap, qt, qdead = self._prep(doc)
        n = self.n if len(qt) >= self.n else 1
        qg = self._grams(qt, qdead, n)
        if not qg:
            return []
        cands = defaultdict(int)
        for g in qg:
            for sid in self.index[n].get(g, ()):
                if sid != doc.poem_id:
                    cands[sid] += 1
        out = []
        for sid in cands:
            smap, st, sdead = self.toks[sid]
            sg = self._grams(st, sdead, n)
            shared = [g for g in qg if g in sg]
            if not shared:
                continue
            sdoc = self.docs[sid]
            qr = self._runs([i for g in shared for i in qg[g]], n)
            sr = self._runs([i for g in shared for i in sg[g]], n)
            out.append(Match(doc.poem_id, sid, self.name, len(shared) / len(qg),
                             [s for a, b in qr for s in doc.view_spans(qmap, qt[a][1], qt[b - 1][2])],
                             [s for a, b in sr for s in sdoc.view_spans(smap, st[a][1], st[b - 1][2])]))
        return out
