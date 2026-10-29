"""Matcher 1: hash of the normalised hemistich."""
from collections import defaultdict

from .. import config as _config
from .schema import Match, Matcher, h64


class ExactMatcher(Matcher):
    name = "exact"

    def __init__(self, cfg=None):
        self.cfg = cfg or _config.load()
        self.index = defaultdict(list)  # hash -> [(doc, hemistich index)]

    def _hashes(self, doc):
        for i, (view, _) in enumerate(doc.per_hemistich(self.cfg)):
            if len(view.replace(" ", "")) >= self.cfg["exact"]["min_chars"]:
                yield i, h64(view)

    def add(self, doc):
        for i, h in self._hashes(doc):
            self.index[h].append((doc, i))

    def query(self, doc):
        hits, total = defaultdict(list), 0
        for i, h in self._hashes(doc):
            total += 1
            for sdoc, j in self.index.get(h, ()):
                if sdoc.poem_id != doc.poem_id:
                    hits[sdoc.poem_id].append((sdoc, i, j))
        out = []
        for sid, lst in hits.items():
            sdoc = lst[0][0]
            sq = [s for _, i, _ in lst for s in doc.spans(doc.starts[i], doc.starts[i] + len(doc.hemistichs[i].text))]
            ss = [s for _, _, j in lst for s in sdoc.spans(sdoc.starts[j], sdoc.starts[j] + len(sdoc.hemistichs[j].text))]
            out.append(Match(doc.poem_id, sid, self.name, len({i for _, i, _ in lst}) / max(total, 1), sq, ss))
        return out
