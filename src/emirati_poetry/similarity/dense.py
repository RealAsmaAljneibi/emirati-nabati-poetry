"""Dense (sentence-embedding) search over the poems and reciprocal rank fusion with a lexical ranking.

The model is pretrained and frozen: nothing is fine-tuned and nothing is fitted on any split. Default model
intfloat/multilingual-e5-small (mean pooling, L2-normalised, 384 dimensions); E5 wants the prefixes "query: " for the query
and "passage: " for the indexed text. Each hemistich of the corpus is one passage.
Poem score for a query: for every query hemistich take the best cosine over the poem's hemistichs, then average over the query
hemistichs. A one-hemistich query therefore scores a poem by its best-matching hemistich (max), a whole-poem query by the mean of
the per-hemistich maxima.
Embeddings of the corpus are cached as .npz under data/reports/ (git-ignored), keyed by model name and a hash of the corpus text.
No text is printed or logged.
"""
import hashlib, os, unicodedata

import numpy as np

DEFAULT_MODEL = "intfloat/multilingual-e5-small"
FALLBACK_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
RRF_K = 60


def rrf(rankings, k=RRF_K):
    """Reciprocal rank fusion: rankings is a list of id lists, best first -> {id: sum of 1 / (k + rank)}, rank from 1."""
    out = {}
    for r in rankings:
        for i, x in enumerate(r, 1):
            out[x] = out.get(x, 0.0) + 1.0 / (k + i)
    return out


def _clean(t):
    return unicodedata.normalize("NFC", t).replace("ـ", "").strip()


def _prefixes(model_name):
    return ("query: ", "passage: ") if "e5" in model_name.lower() else ("", "")


def short_name(model_name):
    n = model_name.split("/")[-1].lower()
    return "dense_e5" if "e5" in n else "dense_minilm" if "minilm" in n else "dense_" + n.split("-")[0]


class DenseIndex:
    def __init__(self, docs, model_name=None, cache_dir=None, device=None):
        """docs: {poem_id: Doc}. Loads the model (falling back to FALLBACK_MODEL if the first one cannot be loaded)."""
        from sentence_transformers import SentenceTransformer
        try:
            self.model_name = model_name or DEFAULT_MODEL
            self.model = SentenceTransformer(self.model_name, device=device)
        except Exception:
            self.model_name = FALLBACK_MODEL
            self.model = SentenceTransformer(self.model_name, device=device)
        self.name = short_name(self.model_name)
        self.qp, self.pp = _prefixes(self.model_name)
        self.pids = sorted(docs)
        texts, owner = [], []
        for j, pid in enumerate(self.pids):
            for h in docs[pid].hemistichs:
                if h.text.strip():
                    texts.append(_clean(h.text)); owner.append(j)
        owner = np.asarray(owner)
        order = np.argsort(owner, kind="stable")                 # hemistichs grouped by poem for reduceat
        self.owner = owner[order]
        texts = [texts[i] for i in order]
        self.starts = np.flatnonzero(np.r_[True, self.owner[1:] != self.owner[:-1]])
        self.poem_of_group = self.owner[self.starts]
        digest = hashlib.sha1("\n".join(f"{self.pids[o]}\t{t}" for o, t in zip(self.owner, texts)).encode("utf-8")).hexdigest()[:16]
        path = os.path.join(cache_dir, f"dense_{self.model_name.replace('/', '__')}_{digest}.npz") if cache_dir else None
        self.cached = bool(path and os.path.exists(path))
        if self.cached:
            self.E = np.load(path)["E"]
        else:
            self.E = self.encode([self.pp + t for t in texts])
            if path:
                os.makedirs(cache_dir, exist_ok=True)
                np.savez(path, E=self.E)

    def encode(self, texts):
        return np.asarray(self.model.encode(texts, batch_size=64, normalize_embeddings=True, convert_to_numpy=True,
                                            show_progress_bar=False), dtype=np.float32)

    def scores(self, hemistich_texts, exclude=None):
        """-> {poem_id: score} for every poem with at least one hemistich (exclude: a poem id left out)."""
        qs = [self.qp + _clean(t) for t in hemistich_texts if t.strip()]
        if not qs:
            return {}
        S = self.encode(qs) @ self.E.T                          # (query hemistichs, corpus hemistichs)
        best = np.maximum.reduceat(S, self.starts, axis=1).mean(axis=0)
        return {self.pids[j]: float(s) for j, s in zip(self.poem_of_group, best) if self.pids[j] != exclude}

    def query(self, doc):
        """Same interface as the BM25 baseline: [(poem_id, score)], the query poem itself left out."""
        return list(self.scores([h.text for h in doc.hemistichs], exclude=doc.poem_id).items())
