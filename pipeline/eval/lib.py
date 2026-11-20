"""
lib.py - evaluation library (T2): data, metrics, poem-level bootstrap, verdict-from-reading, Expert Rules post-filter.
Gold is read-only. No LLM anywhere in the scanner path. Labels for letter states come from data/ds03/tables/letters.jsonl
(a deterministic function of the owner's reading by the rule-based engine).
"""
import collections, csv, json, os, random, unicodedata
from common import ROOT, load_gold, clean_ids
from emirati_poetry.wazn import engine, phonotactics

STATES = ["silent", "sakin", "moving", "doubled"]
EXPAND = {"silent": "", "sakin": "0", "moving": "/", "doubled": "0/"}
IGNORED = set("ـ\"“”„‟«»‹›'‘’")
SETS = ["full", "poet_disjoint", "clean"]
WEAK = {"ZAY-0149", "TAN-0045"}


def rj(path):
    return [json.loads(l) for l in open(os.path.join(ROOT, path), encoding="utf-8") if l.strip()]


def norm(reading):
    """comparison form: NFC, tatweel and quotation marks removed, whitespace collapsed"""
    s = unicodedata.normalize("NFC", reading or "")
    return " ".join("".join(c for c in s if c not in IGNORED).split())


def is_letter(ch):
    return "ء" <= ch <= "ي"


def load_corpus():
    """-> dict hid -> row with split, poem_id, original, reading, letters [(char_index, letter, word_index)], states [label]"""
    lab = collections.defaultdict(dict)
    for r in rj("data/ds03/tables/letters.jsonl"):
        lab[r["hemistich_id"]][r["char_index"]] = r["state"]
    poems = {p["poem_id"]: p for p in rj("data/ds03/exports/poems_master.jsonl")}
    cl = clean_ids()
    out = {}
    for g in load_gold():
        hid, o = g["hemistich_id"], g["original_text"]
        word, letters, in_word = -1, [], False
        for i, ch in enumerate(o):
            if ch.isspace():
                in_word = False
            elif not in_word:
                word += 1; in_word = True
            if is_letter(ch):
                letters.append((i, ch, word))
        states = [lab[hid].get(i) for i, _, _ in letters] if hid in lab else None
        out[hid] = {"hid": hid, "poem_id": g["poem_id"], "split": g["split"], "bayt_no": g["bayt_no"], "position": {"صدر": "sadr", "عجز": "ajuz", "مشطور": "mashtour"}.get(g["position"], g["position"]),
                    "original": o, "reading": g["reading"], "letters": letters, "states": states, "clean": hid in cl,
                    "verse_structure": poems[g["poem_id"]]["verse_structure"], "marks_source": g["marks_source"]}
    return out


def poet_disjoint(corpus, split="val"):
    """poems of `split` whose poet has no poem in the train split (same poet_key rule as pipeline/poet_disjoint_slice.py)"""
    from poet_disjoint_slice_shim import keyer
    key = keyer()
    poems = {p["poem_id"]: p for p in rj("data/ds01/export/poems.jsonl")}
    train = {key(poems[r["poem_id"]]["poet"]) for r in corpus.values() if r["split"] == "train"}
    return {pid for pid in {r["poem_id"] for r in corpus.values() if r["split"] == split} if key(poems[pid]["poet"]) not in train}


def subsets(corpus, split="val"):
    pd = poet_disjoint(corpus, split)
    rows = [r for r in corpus.values() if r["split"] == split]
    out = {"full": rows, "poet_disjoint": [r for r in rows if r["poem_id"] in pd], "clean": [r for r in rows if r["clean"]]}
    if split == "test":                    # the two weak poems (balance band) are reported without as well
        out["full_minus_weak"] = [r for r in rows if r["poem_id"] not in WEAK]
        out["clean_minus_weak"] = [r for r in out["clean"] if r["poem_id"] not in WEAK]
    return out


def oov_rate(rows, train_rows):
    """token-level share of printed words (letters only, NFC) that do not occur in train, and share of lines with at least one"""
    def words(r):
        return ["".join(c for c in w if is_letter(c) and c != "ـ") for w in r["original"].split()]
    vocab = {w for r in train_rows for w in words(r)}
    tok = [w for r in rows for w in words(r) if w]
    miss = sum(w not in vocab for w in tok)
    lines = sum(any(w and w not in vocab for w in words(r)) for r in rows)
    return {"oov_tokens": miss / max(1, len(tok)), "lines_with_oov": lines / max(1, len(rows)), "n_tokens": len(tok)}


# ---------------------------------------------------------------- metrics
def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def line_stats(row, pred):
    """sufficient statistics of one line (so that poem-level bootstrap can re-sum them)"""
    s = collections.Counter()
    s["lines"] = 1
    if pred.get("reading") is not None:
        g, p = norm(row["reading"]), norm(pred["reading"])
        s["r_lines"] = 1; s["r_exact"] = g == p; s["r_dist"] = edit_distance(g, p); s["r_len"] = len(g)
    if pred.get("states") is not None and row["states"] is not None:
        for g, p in zip(row["states"], pred["states"]):
            s[f"cm:{g}>{p}"] += 1
        s["l_n"] = len(row["states"])
    if pred.get("verdict") is not None:
        gv, pv = row["gold_verdict"], pred["verdict"]
        s["v_lines"] = 1
        s["v_wazn"] = gv["wazn"] == pv["wazn"]
        s["v_qaf"] = gv["qafiya"] == pv["qafiya"]
        gb, pb = gv["wazn"] != "salim", pv["wazn"] != "salim"        # broken = kasr or review
        s["b_tp"] = gb and pb; s["b_fp"] = (not gb) and pb; s["b_fn"] = gb and not pb; s["b_gold"] = gb
    return s


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def summarise(s):
    """pooled stats -> metric dict"""
    m = {}
    if s["r_lines"]:
        m["reading_exact"] = s["r_exact"] / s["r_lines"]; m["reading_cer"] = s["r_dist"] / max(1, s["r_len"])
    if s["l_n"]:
        tot = s["l_n"]; m["state_acc"] = sum(s[f"cm:{c}>{c}"] for c in STATES) / tot
        f1s = []
        for c in STATES:
            tp = s[f"cm:{c}>{c}"]; fp = sum(s[f"cm:{g}>{c}"] for g in STATES if g != c); fn = sum(s[f"cm:{c}>{p}"] for p in STATES if p != c)
            p, r, f = prf(tp, fp, fn); m[f"f1_{c}"] = f; f1s.append(f) if c != "doubled" else None
        m["state_macro_f1"] = sum(f1s) / len(f1s)       # silent, sakin, moving; "doubled" is too rare (1 val line) and is reported on its own
    if s["v_lines"]:
        m["verdict_wazn_acc"] = s["v_wazn"] / s["v_lines"]; m["verdict_qafiya_acc"] = s["v_qaf"] / s["v_lines"]
        p, r, f = prf(s["b_tp"], s["b_fp"], s["b_fn"]); m["broken_P"], m["broken_R"], m["broken_F1"] = p, r, f; m["broken_gold_n"] = s["b_gold"]
    return m


def evaluate(rows, preds, boots=1000, seed=7):
    """rows: gold rows (with gold_verdict when verdicts are scored); preds: {hid: {reading?, states?, verdict?}}.
    -> {metric: (value, lo, hi)} with a 95 % poem-level percentile bootstrap (1000 resamples)."""
    by_poem = collections.defaultdict(collections.Counter)
    for r in rows:
        if r["hid"] in preds:
            by_poem[r["poem_id"]].update(line_stats(r, preds[r["hid"]]))
    pid = sorted(by_poem)
    if not pid:
        return {}
    tot = collections.Counter()
    for p in pid:
        tot.update(by_poem[p])
    point = summarise(tot)
    rng = random.Random(seed); draws = collections.defaultdict(list)
    for _ in range(boots):
        c = collections.Counter()
        for p in (rng.choice(pid) for _ in pid):
            c.update(by_poem[p])
        for k, v in summarise(c).items():
            draws[k].append(v)
    out = {}
    for k, v in point.items():
        d = sorted(draws[k]); out[k] = (v, d[int(.025 * len(d))], d[int(.975 * len(d)) - 1])
    out["n_lines"] = (tot["lines"], None, None); out["n_poems"] = (len(pid), None, None)
    return out


# ---------------------------------------------------------------- verdicts from readings
def _anchors():
    return {p["poem_id"]: p["reference_allowed"] for p in rj("data/ds03/tables/poem_analysis.jsonl")}


def attach_gold_verdicts(corpus):
    v = {r["hemistich_id"]: r for r in rj("data/ds03/tables/verdicts.jsonl")}
    for hid, r in corpus.items():
        r["gold_verdict"] = {"wazn": v[hid]["wazn"], "qafiya": v[hid]["qafiya"]} if hid in v else None


def verdicts_from_readings(corpus, readings, scope="poem"):
    """readings: {hid: reading text} for the lines to judge (all other lines of the same poems keep their gold reading).
    scope "poem": scan each poem as a whole; "bayt": scan each bayt alone (no poem context). The class reference is the poem's
    gold reference in both. -> {hid: {wazn, qafiya, flags}}"""
    anchors = _anchors()
    by_poem = collections.defaultdict(list)
    for r in corpus.values():
        if r["poem_id"] in {corpus[h]["poem_id"] for h in readings if h in corpus} and r["gold_verdict"] is not None:
            by_poem[r["poem_id"]].append(r)
    out = {}
    for pid, rs in by_poem.items():
        rs.sort(key=lambda r: (r["bayt_no"], r["position"] != "sadr"))
        groups = [rs] if scope == "poem" else [list(g) for _, g in __import__("itertools").groupby(rs, key=lambda r: r["bayt_no"])]
        for grp in groups:
            lines = [{"id": r["hid"], "hemistich_id": r["hid"], "position": r["position"], "bayt_no": r["bayt_no"],
                      "reading": readings.get(r["hid"], r["reading"]), "original": r["original"], "source": "owner", "status": "confirmed",
                      "reading_id": r["hid"]} for r in grp]
            res = engine.scan_poem(pid, lines, grp[0]["verse_structure"], anchors.get(pid))
            allowed = res["poem"]["reference_allowed"]
            for L in res["lines"]:
                if L["hemistich_id"] in readings:
                    out[L["hemistich_id"]] = {"wazn": L["verdict"]["wazn"], "qafiya": L["verdict"]["qafiya"],
                                              "flags": [f["rule"] for f in L["rule_flags"]],
                                              # 12 Nov 2026 (poem-level metrics): the folded string, the class and the strings its class accepts,
                                              # the fit flags and the rhyme features of the predicted reading
                                              "metrical": L["khalili_metrical"], "class": L["class"], "allowed": list(allowed.get(L["class"]) or []),
                                              "fit_strict": L["verdict"].get("fit_strict"), "fit_with_licences": L["verdict"].get("fit_with_licences"),
                                              "rhyme": L["rhyme"]}
    return out


def pseudo_reading(row, states):
    """a reading that realises predicted letter states: moving -> fatha, sakin -> sukun, doubled -> sukun + fatha, silent dropped.
    Used only to push a states-only model through the same scanner; it is not a pronunciation claim."""
    parts, last = [], -1
    o = row["original"]
    for (i, ch, w), st in zip(row["letters"], states):
        if parts and w != last:
            parts.append(" ")
        last = w
        if st == "silent":
            continue
        parts.append(ch + {"moving": "َ", "sakin": "ْ", "doubled": "ْ" + ch + "َ"}[st])
    return "".join(parts)


# ---------------------------------------------------------------- Expert Rules post-filter
def valid_sequence(letters, states):
    """True when the states give no R1 / R2 / F1 flag (the engine's own phonotactics on the Khalili string)"""
    sym, word = [], []
    for (i, ch, w), st in zip(letters, states):
        for c in EXPAND[st]:
            sym.append(c); word.append({"word": w})
    return not phonotactics.check("".join(sym), word) if sym else True


def constrained_decode(letters, logp):
    """Viterbi over letter states with R1 / R2 / F1 as hard constraints on the Khalili string (same definitions as phonotactics.py).
    logp: list (per letter) of {state: log prob}. Falls back to the unconstrained argmax when no valid path exists."""
    beams = {("", -1, False): (0.0, [])}
    for (i, ch, w), lp in zip(letters, logp):
        nxt = {}
        for (l2, wl, pend), (sc, path) in beams.items():
            for st, p in lp.items():
                l2n, wln, pn, ok = l2, wl, pend, True
                for c in EXPAND[st]:
                    if pn and w == wln:
                        ok = False; break
                    if pn and w != wln:
                        pn = False
                    if (l2n + c).endswith("///"):
                        ok = False; break
                    if c == "0" and l2n.endswith("0"):
                        if w != wln:
                            ok = False; break
                        pn = True
                    l2n, wln = (l2n + c)[-2:], w
                if not ok:
                    continue
                key = (l2n, wln, pn)
                if key not in nxt or sc + p > nxt[key][0]:
                    nxt[key] = (sc + p, path + [st])
        beams = nxt
        if not beams:
            break
    ends = [v for (l2, wl, pend), v in beams.items() if not l2 or l2[-1] == "0"] if beams else []
    best = max(ends, key=lambda v: v[0]) if ends else None
    if best is None:                                     # no path with F1 satisfied: keep R1/R2, drop F1
        best = max(beams.values(), key=lambda v: v[0]) if beams else None
    return best[1] if best else [max(lp, key=lp.get) for lp in logp]


# ---------------------------------------------------------------- Expert Rules on whole readings
def reading_flags(reading, original=None, source="owner"):
    """R1/R2/F1 flags of a full reading, by the engine's own scanner (rule-based, no LLM). [] for a valid reading."""
    r = engine.khalili.scan_symbols(reading, original, source)
    return [] if r is None else [f["rule"] for f in phonotactics.check(r["khalili"], r["symbols"])]


def postfilter_reading(candidates, original=None):
    """Expert Rules post-filter on model output: the first candidate (best-first) with no R1/R2/F1 flag; if none passes, the
    candidate with the fewest flags (ties: best-ranked). -> (reading, n_flags, rank)"""
    best = None
    for k, c in enumerate(candidates):
        n = len(reading_flags(c, original))
        if n == 0:
            return c, 0, k
        if best is None or n < best[1]:
            best = (c, n, k)
    return best


def states_from_reading(row, reading):
    """letter states over the PRINTED letters implied by a reading, built as letters.jsonl was (engine symbols mapped to printed indices)"""
    r = engine.khalili.scan_symbols(reading, row["original"])
    by = collections.defaultdict(list)
    for s in (r["symbols"] if r else []):
        if s["l0"] is not None:
            by[s["l0"]].append(s["state"])
    return ["silent" if not by.get(i) else "doubled" if len(by[i]) > 1 else "moving" if by[i][0] == "/" else "sakin" for i, _, _ in row["letters"]]


# ---------------------------------------------------------------- shared helpers added 10 Nov 2026 (protocol §4.1, §5)
def poem_lines(corpus, pid, readings=None, originals=None):
    """the scanner input of one poem (all its gold lines, bayt order); `readings` / `originals` override single lines by hid (copies only)"""
    rs = sorted([r for r in corpus.values() if r["poem_id"] == pid and r.get("gold_verdict") is not None],
                key=lambda r: (r["bayt_no"], r["position"] != "sadr"))
    readings, originals = readings or {}, originals or {}
    return rs, [{"id": r["hid"], "hemistich_id": r["hid"], "position": r["position"], "bayt_no": r["bayt_no"],
                 "reading": readings.get(r["hid"], r["reading"]), "original": originals.get(r["hid"], r["original"]),
                 "source": "owner", "status": "confirmed", "reading_id": r["hid"]} for r in rs]


def bootstrap_by_poem(items, fn, boots=1000, seed=7):
    """items: list of (poem_id, payload); fn(list of payloads) -> float. -> (point, lo, hi), 95 % percentile bootstrap over POEMS.
    Label every use 'sampling noise only'."""
    by = collections.defaultdict(list)
    for pid, x in items:
        by[pid].append(x)
    pids = sorted(by)
    if not pids:
        return float("nan"), float("nan"), float("nan")
    point = fn([x for p in pids for x in by[p]])
    rng = random.Random(seed); draws = []
    for _ in range(boots):
        v = fn([x for p in (rng.choice(pids) for _ in pids) for x in by[p]])
        if v == v:
            draws.append(v)
    draws.sort()
    if not draws:
        return point, float("nan"), float("nan")
    return point, draws[int(.025 * len(draws))], draws[max(0, int(.975 * len(draws)) - 1)]
