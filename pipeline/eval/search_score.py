#!/usr/bin/env python3
"""
search_score.py - O5 exact, half-line and echo/duplicate search, plan item 3. The matchers are rule-based and untuned (config/matching.toml
starting values), so every poem is used and nothing is trained. Matchers: exact (hash), winnow, wordgram, minhash+SW, the union (best score per
source) and a BM25 baseline over character 4-grams. Added (23 Nov 2026): dense search with a pretrained, frozen multilingual sentence-embedding model
(intfloat/multilingual-e5-small, mean pooling, L2-normalised, "query: " / "passage: " prefixes; fallback paraphrase-multilingual-MiniLM-L12-v2),
one embedding per corpus hemistich; a poem's score is the cosine of its best hemistich for a one-hemistich query (Part A) and, for a whole-poem
query (Part B), the mean over the query's hemistichs of the per-hemistich best cosine (similarity/dense.py). hybrid_rrf is reciprocal rank
fusion (k = 60) of the bm25_char4 and dense rankings. Nothing is fine-tuned or fitted on any split. Corpus embeddings are cached under
data/reports/ keyed by model name and a hash of the corpus text. No verse is written to any output.
Part A, known-item search under noise: a query is a hemistich (full) or its second half (half) of a poem, with a share of its letters substituted,
  deleted or inserted; the relevant source is the poem it came from. Recall@1, Recall@5, MRR per noise level (the robustness curve, headline),
  3 seeds, bootstrap over source poems ("sampling noise only"). A formulaic hemistich shared with another poem counts as a miss.
Part B, echo and duplicate search: the query is a whole poem that belongs to a group (DS01 group_id: exchange poems and riwaya variants); relevant =
  the other poems of the group. Gain 3 for riwaya (variant), 2 for maradda / mushakah / mujarah, until Bu Nasser's DS05 pair labels exist.
  Headline nDCG@10 with those gains, and average precision over all other poems. By link type, and for the 20 transcripts.
Output: results/search_matchers.md
Usage: python pipeline/eval/search_score.py
"""
import collections, json, math, os, random, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import lib, metrics, report
from common import ROOT
from emirati_poetry import config as cfgmod
from emirati_poetry.normalise.document import Doc, Hemistich
from emirati_poetry.similarity.checker import ReuseChecker
from emirati_poetry.similarity import dense as densemod

NOISE = (0.0, 0.05, 0.10, 0.20, 0.30)
SEEDS = (1, 2, 3)
N_Q = 150
GAIN = {"riwaya": 3, "maradda": 2, "mushakah": 2, "mujarah": 2}


def build_docs():
    P = {p["poem_id"]: p for p in lib.rj("data/ds01/export/poems.jsonl")}
    H = collections.defaultdict(list)
    for h in lib.rj("data/ds01/export/hemistichs.jsonl"):
        H[h["poem_id"]].append(h)
    docs = {}
    for pid, p in P.items():
        hs = sorted(H[pid], key=lambda h: (h.get("bayt_no") or 0, h["position"] != "sadr"))
        docs[pid] = Doc(pid, [Hemistich(h["hemistich_id"], h["original_text"], {"sadr": "sadr", "ajuz": "ajuz"}.get(h["position"], "")) for h in hs],
                        {"poet": p["poet"], "group_id": p["group_id"], "split": p["split"], "link_type": p["link_type"], "source_type": p["source_type"]})
    return P, H, docs


def noisy(text, rate, rng):
    letters = [c for c in text if lib.is_letter(c)] or ["ا"]
    out = []
    for c in text:
        if lib.is_letter(c) and rng.random() < rate:
            op = rng.choice("sdi")
            if op == "s":
                out.append(rng.choice(letters))
            elif op == "i":
                out += [c, rng.choice(letters)]
        else:
            out.append(c)
    return "".join(out)


class BM25:
    """character 4-gram BM25 over the poems' matching streams (a plain lexical baseline)"""

    def __init__(self, docs, cfg, k1=1.5, b=0.75):
        self.cfg, self.k1, self.b = cfg, k1, b
        self.tf, self.len = {}, {}
        df = collections.Counter()
        for pid, d in docs.items():
            g = self.grams(d.stream(cfg)[0])
            self.tf[pid] = collections.Counter(g); self.len[pid] = len(g)
            df.update(set(g))
        n = len(docs); self.avg = sum(self.len.values()) / n
        self.idf = {t: math.log(1 + (n - c + .5) / (c + .5)) for t, c in df.items()}

    @staticmethod
    def grams(s, k=4):
        s = s.replace(" ", "_")
        return [s[i:i + k] for i in range(max(1, len(s) - k + 1))]

    def query(self, doc):
        q = collections.Counter(self.grams(doc.stream(self.cfg)[0]))
        out = []
        for pid, tf in self.tf.items():
            if pid == doc.poem_id:
                continue
            sc = sum(self.idf.get(t, 0) * tf[t] * (self.k1 + 1) / (tf[t] + self.k1 * (1 - self.b + self.b * self.len[pid] / self.avg)) for t in q if t in tf)
            if sc > 0:
                out.append((pid, sc))
        return out


def dense_index(docs):
    return densemod.DenseIndex(docs, cache_dir=os.path.join(ROOT, "data/reports"))


def scores_by_system(ck, bm, doc, dn=None):
    """-> {system: {source_id: score}}; with a dense index dn also its system and hybrid_rrf (RRF of bm25_char4 and dense)"""
    res = {}
    union = collections.defaultdict(float)
    for m in ck.matchers:
        d = collections.defaultdict(float)
        for r in m.query(doc):
            d[r.source_id] = max(d[r.source_id], r.score)
        res[m.name] = dict(d)
        for k, v in d.items():
            union[k] = max(union[k], v)
    res["union"] = dict(union)
    res["bm25_char4"] = dict(bm.query(doc))
    if dn is not None:
        res[dn.name] = dict(dn.query(doc))
        res["hybrid_rrf"] = densemod.rrf([ranked(res["bm25_char4"]), ranked(res[dn.name])])
    return res


def ranked(sc):
    return [k for k, _ in sorted(sc.items(), key=lambda kv: -kv[1])]


def main():
    cfg = cfgmod.load()
    P, H, docs = build_docs()
    t0 = time.time(); ck = ReuseChecker(docs, cfg); bm = BM25(docs, cfg)
    td = time.time(); dn = dense_index(docs); td = time.time() - td
    systems = [m.name for m in ck.matchers] + ["union", "bm25_char4", dn.name, "hybrid_rrf"]
    allh = [h for pid in sorted(H) for h in H[pid] if len(h["original_text"].split()) >= 4]
    # ---- Part A
    acc = collections.defaultdict(list)
    for seed in SEEDS:
        rng = random.Random(seed)
        for h in rng.sample(allh, N_Q):
            words = h["original_text"].split()
            for mode in ("full", "half"):
                base = " ".join(words) if mode == "full" else " ".join(words[len(words) // 2:])
                for rate in NOISE:
                    q = Doc("QUERY", [Hemistich("QUERY_1", noisy(base, rate, rng), "sadr")], {})
                    res = scores_by_system(ck, bm, q, dn)
                    for s in systems:
                        r = ranked(res[s])
                        rel = {h["poem_id"]}
                        acc[(s, mode, rate)].append((h["poem_id"], (metrics.recall_at_k(r, rel, 1), metrics.recall_at_k(r, rel, 5), metrics.reciprocal_rank(r, rel))))
    ta = time.time() - t0
    L = ["# Search matchers (O5)", "",
         f"Rule-based, untuned matchers (`config/matching.toml`), so all 500 poems are used. Part A: {N_Q} hemistichs per seed, seeds {SEEDS}, each as a full hemistich and as its second half, "
         "with a share of letters substituted, deleted or inserted; the relevant source is the poem of origin (a formulaic line shared with another poem counts as a miss). "
         "**Headline: the Recall@1 robustness curve against noise.** Intervals: bootstrap over source poems, **sampling noise only**. No verse is printed here.", "",
         f"Dense rows: `{dn.name}` is the pretrained, frozen sentence-embedding model `{dn.model_name}` (mean pooling, L2-normalised cosine, "
         f"prefixes \"query: \" / \"passage: \"{' as the model requires' if dn.qp else ' (none for this model)'}); nothing is fine-tuned or fitted on any split. "
         "Every corpus hemistich is one embedding; a poem's score is its best hemistich's cosine for a hemistich query, and for a whole-poem query (Part B) the mean over the query's hemistichs "
         "of the per-hemistich best cosine. `hybrid_rrf` is reciprocal rank fusion, score = sum over the two rankings of 1 / (60 + rank), of `bm25_char4` and the dense ranking. "
         "All metrics in every table: **higher is better**.", ""]
    for mode in ("full", "half"):
        L += [f"## Part A, {mode} hemistich query: Recall@1 [95 % interval] by noise level (share of letters changed); higher is better", "",
              "| system | " + " | ".join(f"{int(r * 100)} %" for r in NOISE) + " |", "|---|" + "---|" * len(NOISE)]
        for s in systems:
            cells = []
            for r in NOISE:
                v = lib.bootstrap_by_poem(acc[(s, mode, r)], lambda xs: sum(x[0] for x in xs) / len(xs), boots=200)
                cells.append(report.cell(v))
            L.append(f"| {s} | " + " | ".join(cells) + " |")
        L += ["", f"MRR and Recall@5 ({mode}), higher is better:", "", "| system | " + " | ".join(f"{int(r * 100)} %" for r in NOISE) + " |", "|---|" + "---|" * len(NOISE)]
        for s in systems:
            L.append(f"| {s} | " + " | ".join(f"MRR {sum(x[1][2] for x in acc[(s, mode, r)]) / len(acc[(s, mode, r)]):.2f}, R@5 {sum(x[1][1] for x in acc[(s, mode, r)]) / len(acc[(s, mode, r)]):.2f}" for r in NOISE) + " |")
        L.append("")
    # ---- Part B
    group = collections.defaultdict(list)
    for pid, p in P.items():
        group[p["group_id"]].append(pid)
    queries = [pid for pid, p in sorted(P.items()) if len(group[p["group_id"]]) > 1]
    rows = collections.defaultdict(list)
    for pid in queries:
        res = scores_by_system(ck, bm, docs[pid], dn)
        rel = {o: GAIN.get(P[o]["link_type"], 1) for o in group[P[pid]["group_id"]] if o != pid}
        others = [o for o in P if o != pid]
        for s in systems:
            r = ranked(res[s])[:10]
            nd = metrics.ndcg_at_k([rel.get(o, 0) for o in r], 10, ideal=list(rel.values()))
            ap = metrics.average_precision([int(o in rel) for o in others], [res[s].get(o, 0.0) for o in others])
            rows[s].append((pid, (nd, ap, metrics.recall_at_k(r, set(rel), 10))))
    L += [f"## Part B, echo and duplicate search: {len(queries)} query poems in groups (relevant = the rest of the group; gain 3 riwaya, 2 exchange); higher is better", "",
          "| system | nDCG@10 | average precision | recall@10 |", "|---|---|---|---|"]
    for s in systems:
        c = [lib.bootstrap_by_poem(rows[s], (lambda i: lambda xs: sum(x[i] for x in xs if x[i] == x[i]) / max(1, sum(1 for x in xs if x[i] == x[i])))(i), boots=200) for i in range(3)]
        L.append(f"| {s} | {report.cell(c[0])} | {report.cell(c[1])} | {report.cell(c[2])} |")
    L += ["", "### nDCG@10 of the union by link type and by source type of the query (higher is better)", "", "| group | queries | nDCG@10 | average precision |", "|---|---|---|---|"]
    for name, flt in [(f"link type {lt}", (lambda lt: lambda p: P[p]["link_type"] == lt)(lt)) for lt in ("maradda", "mushakah", "mujarah", "riwaya")] + [("query is a transcript", lambda p: P[p]["source_type"] == "recording"), ("query is a book poem", lambda p: P[p]["source_type"] == "book")]:
        xs = [(p, v) for p, v in rows["union"] if flt(p)]
        if xs:
            L.append(f"| {name} | {len(xs)} | {sum(v[0] for _, v in xs if v[0] == v[0]) / len(xs):.3f} | {sum(v[1] for _, v in xs) / len(xs):.3f} |")
    L += ["", "## Reading the results", "",
          "- BM25 over character 4-grams leads both parts. In Part B it partly profits from what exchange poems share by design (the rhyme words and the theme), which the built matchers mask on purpose: "
          "BM25 measures \"related\", the matchers measure \"reused wording with evidence spans\". Part B therefore does not show BM25 to be the better reuse checker; it shows that the matchers are not a retrieval engine. "
          "Part A (same text, noised) is the fair comparison, and there the wordgram matcher is the best built one and BM25 is more robust above 10 % noise.",
          "- Part B labels are the DS01 group ids (the owner's exchange and riwaya links), not Bu Nasser's DS05 pair labels (variant / echo / shared formula / unrelated); the gains are a stand-in until those arrive.",
          "- A poem that shares a formulaic hemistich with a non-group poem is counted as a miss; Part A therefore under-states recall on formulaic lines.",
          f"- The frozen dense model (`{dn.name}`) is strong on whole hemistichs at low noise but loses to BM25 as letters are corrupted and on half-hemistich queries: "
          "a sub-word model sees a misspelt word as new pieces, a character 4-gram index still shares most grams. Fused by RRF, the two lists are complementary in Part A (hybrid_rrf is "
          "at or near the top at every noise level). In Part B the dense ranking is close to the matchers' union and far below BM25, so fusion pulls BM25 down: for echo and "
          "duplicate search BM25 alone stays the better ranker; the hybrid is worth it for noisy known-item search. A general-domain embedding is not trained on Emirati Nabati; no fine-tuning was done.",
          "- The wordgram matcher (and so the union) breaks score ties in an order that depends on Python's string hashing, so its rows move by up to about 0.01 between runs "
          "(PYTHONHASHSEED); bm25_char4, the dense rows and hybrid_rrf are identical across runs.",
          f"- Machine time {ta:.0f} s for Part A including the indexes; the dense index took {td:.0f} s ({'read from the cache' if dn.cached else 'embedded now'}, device {dn.model.device})."]
    print(report.write("search_matchers.md", "\n".join(L)))


if __name__ == "__main__":
    main()
