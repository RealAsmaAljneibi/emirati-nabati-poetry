"""ReuseChecker: index the corpus once, then return labelled similarity evidence for a query."""
from .. import config as _config
from .exact import ExactMatcher
from .minhash_sw import MinHashSWMatcher
from .relations import Labeller
from .winnow import WinnowMatcher
from .wordgram import WordGramMatcher

DEFAULT_MATCHERS = (ExactMatcher, WinnowMatcher, MinHashSWMatcher, WordGramMatcher)


class ReuseChecker:
    def __init__(self, docs, cfg=None, matchers=DEFAULT_MATCHERS, cues=None, stoplist=None, candidate_filter=None):
        self.cfg = cfg or _config.load()
        self.docs = dict(docs)
        self.matchers = [m(self.cfg) if isinstance(m, type) else m for m in matchers]
        for d in self.docs.values():
            for m in self.matchers:
                m.add(d)
        self.labeller = Labeller(self.docs, self.cfg, cues, stoplist)
        self.candidate_filter = candidate_filter  # retrieval_hooks.as_candidate_filter(...)

    def check(self, query, matchers=None):
        """Matches of `query` (a Doc, in or out of the corpus) against the corpus; labelled, best score first."""
        self.docs.setdefault(query.poem_id, query)
        self.labeller.docs = self.docs
        allowed = self.candidate_filter(query) if self.candidate_filter else None
        out = []
        for m in self.matchers:
            if matchers and m.name not in matchers:
                continue
            for r in m.query(query):
                if allowed is None or r.source_id in allowed:
                    out.append(self.labeller.label(r))
        return sorted(out, key=lambda r: -r.score)
