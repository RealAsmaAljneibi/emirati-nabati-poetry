#!/usr/bin/env python3
"""
serve_engine.py - the local HTTP bridge between the interface (ui/) and the engine. Answers the six calls of ui/src/engine/adapter.ts with
the shapes of ui/src/engine/types.ts. Binds to 127.0.0.1 only, so the poet's text never leaves the device; nothing is logged or written.
  /segment    rule segmenter (segment.py); one paragraph with no line breaks goes to the meter-guided segmenter (segment_meter.py)
  /rhythm     the Expert Rules scan of the poem (wazn/engine.py): class references, sound lines, break candidates with their spans
  /rhyme      rawi, rhyme per verse line and rhyme structure from the same scan
  /normalise  spelling layers L1 (Unicode) and L3 (orthography) of the matching view, each change returned with its span and layer
  /pronounce  the ByT5 + LoRA reading model (data/models/byt5_reading, built by pipeline/train_reading_model.py); unavailable until built
  /retrieve   BM25 over character 4-grams ("bm25"), the rule matchers ("duplicates"), a frozen pretrained sentence-embedding index
              ("embedding", similarity/dense.py) or the RRF hybrid of BM25 and embedding ("both") against DS01; hits carry ids, poet and score, never text
The engine uses no LLM. A hemistich typed with its marks is scanned as typed; one without marks is read by the reading model first when it
exists, and its result carries the low_confidence flag.
Usage: .venv/bin/python pipeline/serve_engine.py [--port 8765]
"""
import argparse, json, os, re, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "pipeline", "eval"))
from emirati_poetry import config as cfgmod, segment as seg_rules
from emirati_poetry.normalise import layers as L
from emirati_poetry.normalise.offsetmap import identity
from emirati_poetry.segment_meter import Segmenter
from emirati_poetry.wazn import engine, qafiya

VERSION = "engine-v3.2+serve-1"
ADAPTER = os.path.join(ROOT, "data/models/byt5_reading")
BASE = os.path.join(ROOT, "data/models/fine_tashkeel")
MAX_CHARS = 20000
MARKS = {chr(c) for c in range(0x064B, 0x0653)}          # fathatan .. sukun
ORIGINS = ("http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:4173", "http://127.0.0.1:4173")


def ok(data):
    return {"status": "ok", "data": data, "engineVersion": VERSION}


def unavailable(code):
    return {"status": "unavailable", "messageCode": code}


def marked(text):
    """True when the hemistich carries enough marks to be a reading (at least one mark per three letters)."""
    letters = sum(1 for c in text if "ء" <= c <= "ي")
    return letters > 0 and sum(1 for c in text if c in MARKS) * 3 >= letters


# ---- segmentation -------------------------------------------------------------------------------------------------------------
_segmenter = None


def hemistich_spans(text):
    """-> ([(start, end)], [[hemistich index]] per verse line, flags). Offsets into the text exactly as typed."""
    global _segmenter
    flags = []
    got = _paragraph_by_rhyme(text)                                       # any layout: sadr and ajuz from the two rhymes
    if got and not got[2]:
        return got
    if "\n" not in text.strip() and len(_SEP.findall(text)) >= 1:     # one paragraph with separators (.. … * |): cut there, pair by rhyme
        got = _by_separators(text)
        if got:
            return got
    if "\n" not in text.strip() and len(text.split()) >= 8:             # one paragraph, no separators: verse-line ends by the rhyme
        got = _paragraph_by_rhyme(text)
        if got:
            return got
    if "\n" not in text.strip() and len(text.split()) >= 12:            # one paragraph: cut by the meter
        _segmenter = _segmenter or Segmenter()
        words = list(re.finditer(r"\S+", text))
        r = _segmenter.run([m.group() for m in words])
        spans = [(words[i].start(), words[j - 1].end()) for i, j in r["spans"]]
        return spans, [list(range(k, min(k + 2, len(spans)))) for k in range(0, len(spans), 2)], ["segmentation_uncertain"]
    spans, bayts, cur, start = [], [], [], 0
    for b in seg_rules.segment(text):              # sorted; at one offset the hemistich end comes before the verse-line end
        if b["type"] == "hemistich" or start < b["offset"]:   # a verse-line end with text since the last cut: a one-hemistich line
            spans.append(_trim(text, start, b["offset"])); cur.append(len(spans) - 1); start = b["offset"]
        if b["type"] == "bayt":
            bayts.append(cur); cur = []
    return spans, bayts, flags


_SEP = re.compile(r"\s*(?:\.{2,}|…+|\*+|\|+|ـ{3,}|،،+)\s*")
_LETTER = re.compile(r"[\u0621-\u064A]")


def _end_letter(t):
    """the last Arabic letter, with the vowel letters ا و ي and ه/ة after it skipped once (a rough rhyme letter)"""
    ls = _LETTER.findall(t)
    while len(ls) > 1 and ls[-1] in "اويىهة":
        ls.pop()
    return ls[-1] if ls else ""


def _by_separators(text):
    """cut at the separators; pair the pieces into verse lines so that the second hemistichs share one end letter (the rhyme).
    A piece that is clearly a whole verse line (twice the median length) is cut in two by the meter segmenter."""
    global _segmenter
    parts, start = [], 0
    for m in _SEP.finditer(text):
        if m.start() > start:
            parts.append(_trim(text, start, m.start()))
        start = m.end()
    if start < len(text):
        parts.append(_trim(text, start, len(text)))
    parts = [p for p in parts if p[1] > p[0]]
    if len(parts) < 2:
        return None
    n_words = [len(text[a:b].split()) for a, b in parts]
    rhymed = _cut_by_rhyme(text, parts, n_words)
    if rhymed:
        return rhymed
    med = sorted(n_words)[len(n_words) // 2]
    spans = []
    for (a, b), n in zip(parts, n_words):
        if n >= 2 * med and n >= 8:                       # a whole verse line between two separators
            _segmenter = _segmenter or Segmenter()
            words = list(re.finditer(r"\S+", text[a:b]))
            r = _segmenter.run([w.group() for w in words])
            spans += [(a + words[i].start(), a + words[j - 1].end()) for i, j in r["spans"]]
        else:
            spans.append((a, b))
    best = None
    for off in (0, 1):                                    # off = 1: the first piece is a one-hemistich opening line
        bayts = ([[0]] if off else []) + [list(range(k, min(k + 2, len(spans)))) for k in range(off, len(spans), 2)]
        ends = [_end_letter(text[spans[b[-1]][0]:spans[b[-1]][1]]) for b in bayts if len(b) == 2]
        agree = max((ends.count(e) for e in set(ends)), default=0) / max(len(ends), 1)
        if best is None or agree > best[0]:
            best = (agree, bayts)
    flags = [] if best[0] >= 0.75 and len(spans) % 2 == 0 else ["segmentation_uncertain"]
    return spans, best[1], flags


def _tail(word, n):
    ls = _LETTER.findall(word)
    return "".join(ls[-n:])


def _cut_by_rhyme(text, parts, n_words):
    """separators only inside each verse line ("first .. second first .. second ..."): every middle piece holds a second hemistich
    and the next first hemistich. Cut each middle piece after the word that ends like the last piece (the rhyme), nearest to
    the usual hemistich length. None when the pieces do not look like that."""
    if len(parts) < 3:
        return None
    mid = n_words[1:-1]
    unit = (n_words[0] + n_words[-1]) / 2
    if not mid or min(mid) < 1.5 * unit:
        return None
    last_word = text[parts[-1][0]:parts[-1][1]].split()[-1]
    key2, key1 = _tail(last_word, 2), _end_letter(last_word)
    spans = [parts[0]]
    for a, b in parts[1:-1]:
        words = list(re.finditer(r"\S+", text[a:b]))
        best = None
        for k in range(1, len(words)):                    # cut after word k-1
            w = words[k - 1].group()
            score = (2 if _tail(w, 2) == key2 else 1 if _end_letter(w) == key1 else 0) - 0.15 * abs(k - unit)
            if best is None or score > best[0]:
                best = (score, k)
        k = best[1]
        spans += [_trim(text, a, a + words[k - 1].end()), _trim(text, a + words[k].start(), b)]
    spans.append(parts[-1])
    bayts = [list(range(k, min(k + 2, len(spans)))) for k in range(0, len(spans), 2)]
    ends = [_end_letter(text[spans[x[-1]][0]:spans[x[-1]][1]]) for x in bayts if len(x) == 2]
    agree = max((ends.count(e) for e in set(ends)), default=0) / max(len(ends), 1)
    return spans, bayts, ([] if agree >= 0.75 else ["segmentation_uncertain"])


def _paragraph_by_rhyme(text):
    """a poem typed as one paragraph: a verse line ends at each word that rhymes with the last word (at least 5 words apart);
    each verse line is cut into two hemistichs near its middle, at the word ending most shared across lines (the first-hemistich
    rhyme of Nabati poems), else at the middle word. None when fewer than two verse lines are found."""
    words = list(re.finditer(r"[^\s.…*|،]+", text))         # words only; separators and line breaks are ignored
    if len(words) < 8:
        return None
    best = None
    for n in (3, 2, 1):                                    # the rhyme key: try the last 3, 2, 1 letters; keep the most regular cut
        key = _tail(words[-1].group(), n)
        for gap in (4, 5, 6, 7):
            cand, last = [], -1
            for i, w in enumerate(words):
                if _tail(w.group(), n) == key and i - last >= gap:
                    cand.append(i)
                    last = i
            if len(cand) < 2 or cand[-1] != len(words) - 1:
                continue
            lens = [b - a for a, b in zip([-1] + cand[:-1], cand)]
            mean = sum(lens) / len(lens)
            spread = (sum((x - mean) ** 2 for x in lens) / len(lens)) ** 0.5 / mean
            score = spread - 0.02 * n
            if best is None or score < best[0]:
                best = (score, cand)
    ends = best[1] if best else []
    if not ends or ends[-1] != len(words) - 1:
        if ends and len(words) - 1 - ends[-1] < 5:
            ends[-1] = len(words) - 1
        else:
            ends.append(len(words) - 1)
    if len(ends) < 2:
        return None
    lines, start = [], 0
    for e in ends:
        lines.append((start, e + 1))
        start = e + 1
    lens = [b - a for a, b in lines]
    med = sorted(lens)[len(lens) // 2]
    if max(lens) > 2.2 * med:                              # an uneven cut: not a rhymed paragraph
        return None
    counts = {}
    for a, b in lines:
        n = b - a
        seen = set()
        for k in range(a + max(1, int(n * 0.3)), a + int(n * 0.7) + 1):
            t = _tail(words[k - 1].group(), 2)
            if t not in seen:
                counts[t] = counts.get(t, 0) + 1
                seen.add(t)
    skey = max(counts, key=counts.get) if counts else ""
    use_key = counts.get(skey, 0) >= max(2, len(lines) // 2)
    spans, bayts = [], []
    for a, b in lines:
        n = b - a
        mid = a + n / 2
        cands = [k for k in range(a + max(1, int(n * 0.3)), a + int(n * 0.7) + 1) if use_key and _tail(words[k - 1].group(), 2) == skey]
        k = min(cands, key=lambda k: abs(k - mid)) if cands else a + round(n / 2)
        spans += [(words[a].start(), words[k - 1].end()), (words[k].start(), words[b - 1].end())]
        bayts.append([len(spans) - 2, len(spans) - 1])
    return spans, bayts, ([] if use_key else ["segmentation_uncertain"])


def _trim(text, a, b):
    while a < b and text[a].isspace():
        a += 1
    while b > a and text[b - 1].isspace():
        b -= 1
    return a, b


def segment_result(text):
    spans, bayts, flags = hemistich_spans(text)
    abyat = []
    for k, idx in enumerate(bayts):
        h = [{"id": f"h{i + 1}", "side": "sadr" if n == 0 else "ajuz", "span": {"start": spans[i][0], "end": spans[i][1]}} for n, i in enumerate(idx)]
        abyat.append({"index": k + 1, "span": {"start": h[0]["span"]["start"], "end": h[-1]["span"]["end"]}, "sadr": h[0], "ajuz": h[1] if len(h) > 1 else None})
    return {"abyat": abyat, "flags": flags}, spans, bayts


# ---- reading model -------------------------------------------------------------------------------------------------------------
_model = None


def reading_model():
    global _model
    if _model is None and os.path.exists(os.path.join(ADAPTER, "adapter_config.json")):
        import torch
        from peft import PeftModel
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
        dev = "mps" if torch.backends.mps.is_available() else "cpu"
        tok = AutoTokenizer.from_pretrained(BASE)
        m = PeftModel.from_pretrained(AutoModelForSeq2SeqLM.from_pretrained(BASE), ADAPTER).to(dev).eval()
        _model = (tok, m, dev)
    return _model


def read(lines):
    """printed hemistichs -> readings with the reading model (greedy beam of 4), or None when no model is built."""
    rm = reading_model()
    if rm is None:
        return None
    import torch
    import lib
    tok, m, dev = rm
    out = []
    with torch.no_grad():
        for i in range(0, len(lines), 8):
            x = tok([lib.norm(t) for t in lines[i:i + 8]], return_tensors="pt", padding=True, truncation=True, max_length=256)
            o = m.generate(input_ids=x.input_ids.to(dev), attention_mask=x.attention_mask.to(dev), max_new_tokens=300, num_beams=4)
            out += tok.batch_decode(o, skip_special_tokens=True, clean_up_tokenization_spaces=False)
    return out


# ---- the scan ------------------------------------------------------------------------------------------------------------------
def scan(text):
    """-> (segment result, spans, bayts, scan output, flags) or an EngineResponse error dict."""
    segres, spans, bayts = segment_result(text)
    if not spans:
        return unavailable("no_text")
    hs = [text[a:b] for a, b in spans]
    flags = list(segres["flags"])
    need = [i for i, h in enumerate(hs) if not marked(h)]
    readings = list(hs)
    if need:
        got = read([hs[i] for i in need])
        if got is None:
            return unavailable("reading_model_not_built")
        for i, r in zip(need, got):
            readings[i] = r
        flags.append("low_confidence")
    pos_of, bayt_of = {}, {}
    for k, idx in enumerate(bayts):
        for n, i in enumerate(idx):
            pos_of[i] = ("sadr" if n == 0 else "ajuz") if len(idx) > 1 else "mashtour"
            bayt_of[i] = k + 1
    structure = "mashtour" if all(len(b) == 1 for b in bayts) else "shatrayn"
    lines = [{"id": f"h{i + 1}", "position": pos_of.get(i, "mashtour"), "bayt_no": bayt_of.get(i), "reading": readings[i], "original": hs[i],
              "source": "owner"} for i in range(len(hs))]
    res = engine.scan_poem("ui", lines, structure)
    return segres, spans, bayts, res, flags


def rhythm_result(text):
    r = scan(text)
    if isinstance(r, dict):
        return r
    _, spans, _, res, flags = r
    poem, by_id = res["poem"], {L_["hemistich_id"]: L_ for L_ in res["lines"]}
    refs = {c: [L_["hemistich_id"] for L_ in res["lines"] if L_["class"] == c and L_["khalili_metrical"] == k] for c, k in poem["references"].items()}
    hem, kasr = [], []
    for i, (a, b) in enumerate(spans):
        L_ = by_id[f"h{i + 1}"]
        w = L_["verdict"]["wazn"]
        hem.append({"id": f"h{i + 1}", "span": {"start": a, "end": b}, "letterStates": L_["khalili"] or "",
                    "consistent": True if w == "salim" else False if w == "kasr" else None})
        if w == "kasr":
            sp = L_["kasr_spans_L0"] or [[0, b - a]]
            ref_ids = refs.get(L_["class"]) or [""]
            for s, e in sp:
                kasr.append({"hemistichId": f"h{i + 1}", "span": {"start": a + s, "end": a + e}, "departsFromReferenceId": ref_ids[0],
                             "noteCode": L_["verdict"].get("reason") or "kasr_in_wazn"})
    return ok({"pattern": "undetermined", "rhythmName": poem["bahr"], "referenceHemistichIds": sorted({x for v in refs.values() for x in v}),
               "hemistichs": hem, "kasr": kasr, "flags": flags})


def rhyme_result(text):
    r = scan(text)
    if isinstance(r, dict):
        return r
    _, spans, bayts, res, flags = r
    by_id = {L_["hemistich_id"]: L_ for L_ in res["lines"]}

    def rawi_span(i):
        L_ = by_id[f"h{i + 1}"]
        rw = (L_.get("rhyme") or {}).get("rawi")
        if not rw:
            return None
        for s in reversed(L_["khalili_map"]):
            if qafiya._norm(s["letter"]) == rw and s.get("l0") is not None:
                return {"start": spans[i][0] + s["l0"], "end": spans[i][0] + s["l0"] + 1}
        return None

    per = []
    for k, idx in enumerate(bayts):
        last = idx[-1]
        q = by_id[f"h{last + 1}"]["verdict"]["qafiya"]
        per.append({"baytIndex": k + 1, "rawiSpan": rawi_span(last), "consistent": True if q == "ok" else False if q == "review" else None})
    first = next((p["rawiSpan"] for p in per if p["rawiSpan"]), None)
    rs = res["poem"]["rhyme_structure"]
    return ok({"rawi": {"span": first} if first else None, "perBayt": per,
               "doubleRhymed": True if rs == "madmouma" else False if rs in ("muhmala", "taghrouda") else None, "flags": flags})


# ---- spelling --------------------------------------------------------------------------------------------------------------------
def normalise_result(text):
    cfg = cfgmod.load()
    opts = cfg["layers"]
    steps = [("L1", lambda v: L.l1_unicode(v)),
             ("L3", lambda v: L.l3_orthography(v, ya=opts["ya"], ta_marbuta=opts["ta_marbuta"], hamza_seat=opts["hamza_seat"], collapse_run=opts["collapse_run"]))]
    view, rule_of = identity(text), {}
    for name, fn in steps:
        before = _per_origin(view)
        view = fn(view)
        after = _per_origin(view)
        for o in range(len(text)):
            if before.get(o, "") != after.get(o, "") and o not in rule_of:
                rule_of[o] = name
    final = _per_origin(view)
    edits = [{"span": {"start": o, "end": o + 1}, "from": text[o], "to": final.get(o, ""), "ruleId": rule_of[o]}
             for o in sorted(rule_of) if final.get(o, "") != text[o]]
    return ok({"normalisedText": view.text, "edits": edits})


def _per_origin(view):
    out = {}
    for ch, o in zip(view.text, view.omap):
        out[o] = out.get(o, "") + ch
    return out


def pronounce_result(text):
    segres, spans, _ = segment_result(text)
    hs = [text[a:b] for a, b in spans]
    got = read(hs) if hs else []
    if got is None:
        return unavailable("reading_model_not_built")
    return ok({"orthographic": text, "phonetic": "\n".join(got), "edits": [{"span": {"start": a, "end": b}, "ruleId": "byt5_reading"} for a, b in spans]})


# ---- search -----------------------------------------------------------------------------------------------------------------------
_index = None


def index():
    global _index
    if _index is None:
        import search_score
        from emirati_poetry.similarity.checker import ReuseChecker
        cfg = cfgmod.load()
        P, H, docs = search_score.build_docs()
        _index = (cfg, P, ReuseChecker(docs, cfg), search_score.BM25(docs, cfg))
        global _hems
        _hems = H
    return _index


_dense = None


def dense_index():
    """the frozen sentence-embedding index of search_score.py (corpus embeddings cached under data/reports/), loaded once"""
    global _dense
    if _dense is None:
        import search_score
        _, _, docs = search_score.build_docs()
        _dense = search_score.dense_index(docs)
    return _dense


def retrieve_result(query, method):
    from emirati_poetry.normalise.document import Doc
    from emirati_poetry.similarity.dense import rrf
    cfg, P, ck, bm = index()
    q = Doc.from_text("__query__", query)
    scores = {}
    if method in ("embedding", "both"):
        dn = dense_index()
        dense = sorted(dn.query(q), key=lambda kv: -kv[1])
        if method == "embedding":
            scores = {pid: (s, "embedding") for pid, s in dense}
        else:                                   # hybrid: reciprocal rank fusion (k = 60) of BM25 and dense, as in search_score.py
            lex = sorted(bm.query(q), key=lambda kv: -kv[1])
            rank_b = {pid: i for i, (pid, _) in enumerate(lex, 1)}
            rank_e = {pid: i for i, (pid, _) in enumerate(dense, 1)}
            fused = rrf([[p for p, _ in lex], [p for p, _ in dense]])
            scores = {pid: (s, "embedding" if rank_e.get(pid, 10 ** 9) < rank_b.get(pid, 10 ** 9) else "bm25") for pid, s in fused.items()}
    if method == "bm25":
        for pid, s in bm.query(q):
            scores[pid] = max(scores.get(pid, (0, ""))[0], s), "bm25"
    if method == "duplicates":
        for r in ck.check(q):
            if r.source_id != "__query__" and r.score > scores.get(r.source_id, (0, ""))[0]:
                scores[r.source_id] = r.score, "rule"
    ck.docs.pop("__query__", None)
    hits = [{"corpusId": pid, "poet": P[pid]["poet"], "sourceId": P[pid].get("source_id") or P[pid].get("book_id") or "", "score": round(s, 4), "method": m,
             **poem_card(pid)}
            for pid, (s, m) in sorted(scores.items(), key=lambda kv: -kv[1][0])[:20] if pid in P]
    return ok({"hits": hits})


# ---- poem cards for the lookup: title, first verse line, the poems it answers or that answer it, and its story when the book gives one
_hems = None
_links = None
_LINK_COLS = {"reply_to_poem_id": "replies_to", "emulates_poem_id": "emulates", "follow_up_of_poem_id": "follows_up"}


def links():
    """DS01_dialogue_links.xlsx (links sheet), read once; {} when the workbook is absent"""
    global _links
    if _links is None:
        _links = {}
        f = os.path.join(ROOT, "data/ds01/DS01_dialogue_links.xlsx")
        if os.path.exists(f):
            import openpyxl
            ws = openpyxl.load_workbook(f, read_only=True, data_only=True)["links"]
            rows = ws.iter_rows(values_only=True)
            head = next(rows)
            for r in rows:
                d = dict(zip(head, r))
                if d.get("poem_id"):
                    _links[d["poem_id"]] = d
    return _links


def _clean(v):
    return None if v in (None, "", "None", "none") else str(v)


def abyat_of(pid):
    out = []
    for h in sorted(_hems.get(pid, []), key=lambda h: (h.get("bayt_no") or 0, h["position"] != "sadr")):
        if h["position"] == "sadr" or not out or out[-1][1] is not None:
            out.append([h["original_text"], None] if h["position"] == "sadr" else ["", h["original_text"]])
        else:
            out[-1][1] = h["original_text"]
    return out


def poem_card(pid):
    _, P, _, _ = index()
    p, L = P[pid], links()
    d = L.get(pid, {})
    related = []
    for col, rel in _LINK_COLS.items():
        other = _clean(d.get(col))
        if other and other in P:
            related.append({"corpusId": other, "title": P[other].get("title") or "", "poet": P[other]["poet"], "relation": rel})
    for oid, od in L.items():                                   # poems that point back at this one
        for col, rel in _LINK_COLS.items():
            if _clean(od.get(col)) == pid and oid in P:
                related.append({"corpusId": oid, "title": P[oid].get("title") or "", "poet": P[oid]["poet"], "relation": rel + "_by"})
    thread = _clean(d.get("thread_id"))
    if thread:
        seen = {r["corpusId"] for r in related} | {pid}
        related += [{"corpusId": oid, "title": P[oid].get("title") or "", "poet": P[oid]["poet"], "relation": "same_exchange"}
                    for oid, od in L.items() if _clean(od.get("thread_id")) == thread and oid not in seen and oid in P]
    story = {k: _clean(d.get(k)) for k in ("exchange_type", "relationship", "addressee", "section")}
    ab = abyat_of(pid)
    return {"title": p.get("title") or "", "sourceRef": p.get("source_ref") or "", "nAbyat": p.get("n_abyat") or len(ab),
            "firstBayt": ab[0] if ab else None, "related": related, "story": {k: v for k, v in story.items() if v}}


# ---- reading corrections from the interface: saved for the next training run (pipeline/train_reading_model.py --with-corrections)
FEEDBACK = os.path.join(ROOT, "data/feedback/reading_corrections.jsonl")


def feedback_result(b):
    """{original, model, edited}: the printed text, the model's reading and the user's edited reading, one hemistich per row.
    Appends one row per hemistich to data/feedback/ (git-ignored); never edits any dataset."""
    import datetime
    original, model, edited = b.get("original", ""), b.get("model", ""), b.get("edited", "")
    if not original.strip() or not edited.strip():
        return unavailable("no_text")
    _, spans, _ = segment_result(original)
    hs = [original[a:c] for a, c in spans]
    ms = [x for x in model.split("\n") if x.strip()]
    es = [x for x in edited.split("\n") if x.strip()]
    if not (len(hs) == len(es)):                          # the user changed the line layout: keep the whole text as one row
        hs, es, ms = [" ".join(original.split())], [" ".join(es)], [" ".join(ms)]
    if len(ms) != len(es):
        ms = [""] * len(es)
    now = datetime.datetime.now().isoformat(timespec="seconds")
    rows = [{"time": now, "original": h.strip(), "model_reading": m.strip(), "reading": e.strip(), "changed": m.strip() != e.strip(),
             "source": "interface_user"} for h, m, e in zip(hs, ms, es)]
    os.makedirs(os.path.dirname(FEEDBACK), exist_ok=True)
    with open(FEEDBACK, "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(FEEDBACK, encoding="utf-8") as f:
        total = sum(1 for _ in f)
    return ok({"saved": len(rows), "changed": sum(r["changed"] for r in rows), "total": total})


def example_result(b):
    """a real poem from the local corpus (git-ignored data) for the 'try an example' buttons, so the interface source holds no verse:
    the poem as one unmarked paragraph, its first verse line (sadr and ajuz on two rows) and its first sadr as a search query"""
    import random
    _, P, _, _ = index()
    pool = [pid for pid, p in P.items() if p.get("verse_structure") == "shatrayn" and 4 <= (p.get("n_abyat") or 0) <= 12]
    rng = random.Random(b.get("seed"))
    for pid in rng.sample(pool, len(pool)):
        ab = [x for x in abyat_of(pid) if x[0] and x[1]]
        if len(ab) >= 4:
            ab = ab[:6]
            return ok({"corpusId": pid, "paragraph": " ".join(f"{a} {c}" for a, c in ab), "line": f"{ab[0][0]}\n{ab[0][1]}", "query": ab[0][0]})
    return unavailable("no_example")


def poem_result(pid):
    _, P, _, _ = index()
    if pid not in P:
        return unavailable("unknown_poem")
    return ok({"corpusId": pid, "poet": P[pid]["poet"], **poem_card(pid), "abyat": abyat_of(pid)})


# ---- HTTP ---------------------------------------------------------------------------------------------------------------------------
ROUTES = {
    "/segment": lambda b: ok(segment_result(b["text"])[0]),
    "/rhythm": lambda b: rhythm_result(b["text"]),
    "/rhyme": lambda b: rhyme_result(b["text"]),
    "/normalise": lambda b: normalise_result(b["text"]),
    "/pronounce": lambda b: pronounce_result(b["text"]),
    "/poem": lambda b: poem_result(b.get("id", "")),
    "/feedback": feedback_result,
    "/example": example_result,
    "/retrieve": lambda b: retrieve_result(b.get("query", b.get("text", "")), b.get("method", "bm25")),
}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        origin = self.headers.get("Origin")
        if origin in ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(204)
        origin = self.headers.get("Origin")
        if origin in ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path == "/health":
            return self._send(200, {"status": "ok", "engineVersion": VERSION, "readingModel": os.path.exists(os.path.join(ADAPTER, "adapter_config.json"))})
        self._send(404, {"status": "error", "messageCode": "not_found"})

    def do_POST(self):
        route = ROUTES.get(self.path)
        if route is None:
            return self._send(404, {"status": "error", "messageCode": "not_found"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n) or b"{}")
            text = body.get("text", body.get("query", ""))
            if len(text) > MAX_CHARS:
                return self._send(200, {"status": "error", "messageCode": "input_too_long"})
            self._send(200, route(body))
        except Exception as e:                       # the interface shows the code; the text itself is never echoed or logged
            self._send(200, {"status": "error", "messageCode": f"engine_error:{type(e).__name__}"})

    def log_message(self, *args):                  # no request log: the poet's text stays private
        pass


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    print(f"engine on http://127.0.0.1:{a.port}  (reading model: {'built' if os.path.exists(os.path.join(ADAPTER, 'adapter_config.json')) else 'not built'})", flush=True)
    ThreadingHTTPServer(("127.0.0.1", a.port), Handler).serve_forever()
