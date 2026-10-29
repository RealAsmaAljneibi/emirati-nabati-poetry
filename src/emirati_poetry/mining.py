"""Candidate lists for the owner to review (D2 heading cues, formulaic phrases). Pure functions; nothing is approved here."""
from collections import Counter, defaultdict

from . import config as _config
from .normalise import to_matching_view
from .similarity.relations import EXCHANGE_TYPES
from .similarity.wordgram import tokens

RULE_SPLITS = ("train", "val")  # the test split is never read for rules, thresholds or exclusions


def _check_splits(rows):
    bad = {r["split"] for r in rows} - set(RULE_SPLITS)
    if bad:
        raise ValueError(f"rows from split(s) {sorted(bad)}: rules may only be built from {RULE_SPLITS}")


def title_words(title, cfg):
    view, _ = to_matching_view(title or "", None, cfg)
    return set(w for w in view.split(" ") if len(w) > 1)


def mine_cues(rows, cfg=None, min_linked=2):
    """rows: dicts with title, link_type, split. Words of the titles of poems already linked by group + link_type,
    counted against all other poems. Returns [dict] sorted by linked count; the owner decides which become cues."""
    cfg = cfg or _config.load()
    _check_splits(rows)
    linked = [r for r in rows if r.get("link_type") in EXCHANGE_TYPES]
    other = [r for r in rows if r.get("link_type") not in EXCHANGE_TYPES]
    cl, co = Counter(), Counter()
    by_type = defaultdict(Counter)
    for r in linked:
        for w in title_words(r["title"], cfg):
            cl[w] += 1
            by_type[w][r["link_type"]] += 1
    for r in other:
        co.update(title_words(r["title"], cfg))
    out = []
    for w, n in cl.items():
        if n >= min_linked:
            out.append({"word": w, "in_linked_titles": n, "linked_total": len(linked), "in_other_titles": co[w],
                        "other_total": len(other), "precision": round(n / (n + co[w]), 3),
                        "by_link_type": dict(by_type[w])})
    return sorted(out, key=lambda d: (-d["in_linked_titles"], d["word"]))


def mine_formulaic(docs, cfg=None, min_poets=None):
    """Word n-grams (stemmed, as the matcher sees them) found in poems of at least `min_poets` distinct poets."""
    cfg = cfg or _config.load()
    _check_splits([{"split": d.meta.get("split")} for d in docs.values()])
    n = cfg["stoplist"]["n"]
    min_poets = min_poets or cfg["stoplist"]["min_distinct_poets"]
    w = cfg["wordgram"]
    poets, poems = defaultdict(set), defaultdict(set)
    for d in docs.values():
        view, _ = d.stream(cfg)
        toks = [t[0] for t in tokens(view, w["clitics"], w["min_stem"])]
        for i in range(len(toks) - n + 1):
            g = " ".join(toks[i:i + n])
            poets[g].add(d.meta.get("poet"))
            poems[g].add(d.poem_id)
    rows = [{"ngram": g, "distinct_poets": len(p), "poems": len(poems[g]), "example_poems": " ".join(sorted(poems[g])[:3])}
            for g, p in poets.items() if len(p) >= min_poets]
    return sorted(rows, key=lambda r: (-r["distinct_poets"], r["ngram"]))
