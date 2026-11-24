#!/usr/bin/env python3
"""
metrics_report.py - results/metrics_guide.md and results/figures/*.png (12 Nov 2026, owner's request): every metric explained in one
sentence with whether higher or lower is better, ordered by what Emirati pronunciation needs; a pronunciation score built from that order;
the cost per hemistich (measured tokens and seconds, list prices of the day) so a reader can choose a model for a use case; every model row
(hosted, learned, baselines) on the same 100 validation lines; the learned models on all 632 development lines; a per-poem view of the
tolerant metrical distance; worked examples; bar charts. Rule-based scanner only; nothing is sent anywhere; the saved hosted answers, the
saved usage and the out-of-fold run files are read as they are. Intervals: bootstrap over poems, sampling noise only.
Usage: python pipeline/eval/metrics_report.py
"""
import collections, glob, json, math, os, re, statistics, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib, fold_eval as FE, report
from fold_report import ci
from llm_report import sample_hids
from reading_models import PREDS
from common import ROOT

FIG = os.path.join(ROOT, "results", "figures")
FAMILY_COLOUR = {"learned": "#2a78d6", "hosted few-shot": "#1baf7a", "hosted zero-shot": "#eb6834", "baseline": "#6250d6"}   # validated categorical slots (dataviz palette)

# (rank, name, column key, better, range, what it measures, why this rank for Emirati pronunciation). The order IS the ranking (owner, 12 Nov 2026).
GUIDE = [
    (1, "mark error", "mark_err", "lower", "0 to 1",
     "Over the aligned letters: a missed sukun costs 1, an extra sukun 0.5, a vowel mark where there is none (or the reverse) 0.5, which vowel it is costs nothing. Divided by the aligned letter count.",
     "The reading is phonetic: whether a letter is still or moving is the pronunciation itself, and the owner's ruling makes a missed sukun the dearest mistake while the vowel type is free."),
    (2, "sukun recall", "sukun_recall", "higher", "0 to 1", "Share of the gold sukuns that the prediction also writes on the same letter.",
     "The still letters, long vowels included, are what the meter hears; losing one changes the rhythm."),
    (3, "tolerant letter error", "tcer", "lower", "0 to about 1",
     "Letter differences between the predicted and the gold reading, spaces ignored, each costed by the owner's own writing habits (`results/reading_patterns.md`): a spelling that keeps the Khalili string is free, a letter that adds, removes or moves a metrical symbol costs 1. Divided by the gold letter count.",
     "Which letters are pronounced at all (the unmarked silent letter, the dropped article alif, the doubled sun letter, the helping vowel) is the second half of the pronunciation; spelling that changes no sound is not counted."),
    (4, "long beat recall", "long_beat_recall", "higher", "0 to 1",
     "The Khalili string read as beats (– a long beat `/0`, ب a short beat); after aligning the two beat sequences, the share of the gold's long beats the prediction keeps as long beats.",
     "ب and – are the hearing writing of the expert's notes: a long beat turned short is heard at once."),
    (5, "short beat recall", "short_beat_recall", "higher", "0 to 1", "The same alignment, for the gold's short beats.",
     "The short beats are rarer and easier to swallow into a long one; they are counted apart so that neither hides the other."),
    (6, "tolerant metrical distance", "tmed", "lower", "0 to 1",
     "The smaller of the metrical edit distance to the gold string and the distance to the nearest string the line's class accepts: a prediction that sounds like the owner's reading or like the poem's meter for its class costs nothing. On sound gold lines it equals the metrical edit distance; on broken gold lines it stops charging a prediction that fits the poem.",
     "The rhythm of the whole hemistich, judged inside its poem (first hemistichs against the first-hemistich reference, second against the second)."),
    (7, "beat distance", "beat_dist", "lower", "0 to 1",
     "The metrical edit distance counted in beats instead of symbols (ب, –, and 0 for a lone still letter), normalised by the longer beat sequence. A moved still letter changes two symbols but often one beat.",
     "The same rhythm as the ear counts it; a beat sequence is shorter than a symbol string, so one wrong beat weighs more."),
    (8, "rhyme sound", "rhyme_acc", "higher", "0 to 1",
     "Share of lines whose predicted reading ends in the same rhyme sound as the gold: the rhyme tail (from the last still letter back to the previous still letter, plus the moving letter before it) with its short vowels (a / u / i / tanwin) and long vowels; a still letter counts as 0.",
     "The line end is where the ear expects the rhyme; Bu Nasser's rhyme is phonetic, so the vowels before and on the rhyme letter belong to it."),
    (9, "metrical edit distance", "med", "lower", "0 to 1",
     "Normalised edit distance between the Khalili string (`/` moving, `0` still) of the predicted reading and that of the gold reading: only what the meter hears, nothing about spelling.",
     "The plain rhythm distance; kept because it is the number the earlier reports used, and because the tolerant one forgives a repaired break."),
    (10, "MCC", "mcc", "higher", "-1 to 1", "Matthews correlation between gold and predicted break-or-not; 0 for a constant answer, 1 for a perfect one.",
     "The verdict is the use a poet makes of the reading, but it depends on the class reference as much as on the pronunciation, and most lines are sound."),
    (11, "verdict accuracy", "verdict_acc", "higher (always-sound 0.94)", "0 to 1",
     "Share of lines whose engine verdict on the predicted reading (sound / break / review) equals the verdict on the gold reading. Always answering sound scores 0.94, so read it with the MCC.",
     "Same reason as the MCC; easier to read, easier to fool."),
    (12, "sound share", "fit_rate", "higher (gold 0.94)", "0 to 1",
     "Share of predicted readings the engine scans as sound against the poem's class reference (licences and the zihaf layer as in the gold scan). The gold readings score 0.94; a model above that is inventing sound lines where the owner heard a break.",
     "A sanity figure: it says how often the model lands on the meter, not whether it is right to."),
    (13, "rhyme verdict accuracy", "qafiya_acc", "higher", "0 to 1", "Share of lines whose engine rhyme verdict (the rhyme letters of the line against the poem's rhyme class) on the predicted reading equals the verdict on the gold reading.",
     "A coarse rhyme view: the engine's key has no short vowels."),
    (14, "rhyme letters", "rhyme_letters_acc", "higher", "0 to 1", "The rhyme tail, letters only (consonants and long vowels, no short vowels): what the engine's rhyme key sees. Always at least the rhyme sound.",
     "Coarser than rhyme sound; shown so that the loss from the short vowels is visible."),
    (15, "class metrical distance", "cmed", "lower", "0 to 1",
     "Normalised edit distance between the predicted Khalili string and the nearest string the line's class accepts. Every poem has two classes and so two references, one for the first hemistichs and one for the second (they differ in 30 of the 58 poems); the owner's anchors may accept several strings in one class. The gold readings score 0.017 here: the gold's own broken lines.",
     "A diagnostic behind the tolerant distance, not a target: the gold itself does not score 0."),
    (16, "CER as scored", "cer", "lower", "0 to about 1", "Plain character error rate of the raw reading string, spaces and every mark included; the harshest view and the one other papers report.",
     "It punishes spelling choices the owner's own readings vary on (ruling: never penalise a writing with no issue); kept for comparison with other work."),
    (17, "exact", "exact", "higher", "0 to 1", "Share of lines whose predicted reading equals the gold reading character for character (after Unicode normalisation).",
     "All or nothing on a 30-letter line; it says little about how the line sounds."),
]
NAME = {g[2]: g[1] for g in GUIDE}
BETTER = {g[2]: g[3].split()[0] for g in GUIDE}
COLS = [g[2] for g in GUIDE if g[2] not in ("exact",)]
# the pronunciation score: weights follow the ranking above (a choice, stated as such; the equal-weight rank is printed beside it)
WEIGHTS = {"mark_err": 0.25, "sukun_recall": 0.10, "tcer": 0.20, "beat_recall": 0.10, "tmed": 0.15, "rhyme_acc": 0.10, "mcc": 0.10}

# list prices on 12 Nov 2026, USD per million tokens (input, output); sources in PRICE_NOTE
PRICES = {"claude-opus-5-5": (4.0, 20.0), "claude-sonnet-5-5": (2.0, 10.0), "claude-haiku-5-5": (0.10, 0.50), "claude-fable-5-1": (10.0, 50.0),
          "gemini-pro-latest": (2.0, 12.0), "gpt-5.6-luna": (0.20, 1.20), "kimi-k3.1-pro": (2.0, 10.0)}
# where tokens were not recorded, the prepaid credit spent over the answered requests (owner, 13 Nov 2026: "i put 20$ ... do the math")
SPEND = {"kimi-k3.1-pro": {"usd": 20.0, "requests": 198,
                           "note": "20 USD of prepaid credit spent on 11 Nov 2026 over 198 answered requests (100 zero-shot, 98 few-shot; 20 zero-shot answers cut off at 16,000 tokens); "
                                   "one average for both modes; an upper bound if any credit remains"}}
# "fit for use" (owner, 13 Nov 2026: "B+C; for C: 0.7 for quality and sukun placement, 0.2 for privacy, 0.1 for cost"); higher is better
FIT_WEIGHTS = {"quality": 0.7, "privacy": 0.2, "cost": 0.1}
COST_CEILING = 100.0                                                    # USD per 1,000 hemistichs at which the cost term reaches 0


def fit_score(score, usd, leaves):
    """quality = the pronunciation score (mark error and sukun recall are 0.35 of it); privacy = 1 if the text stays on the device;
    cost term = 1 - log10(1 + usd) / log10(1 + ceiling), so 0 USD gives 1 and the ceiling gives 0. None when the cost is unknown."""
    if usd is None:
        return None
    cost_term = max(0.0, 1 - math.log10(1 + usd) / math.log10(1 + COST_CEILING))
    privacy = 0.0 if leaves == "yes" else 1.0
    return FIT_WEIGHTS["quality"] * score + FIT_WEIGHTS["privacy"] * privacy + FIT_WEIGHTS["cost"] * cost_term


def pareto_front(crows):
    """labels of the rows no other row beats on all three of: pronunciation score (higher), USD per 1,000 (lower), text stays on the device"""
    pts = [c for c in crows if c[5] is not None and not c[0].startswith("gold")]
    key = lambda c: (c[2], -c[5], 0.0 if c[7] == "yes" else 1.0)
    front = set()
    for c in pts:
        a = key(c)
        if not any(all(x >= y for x, y in zip(key(o), a)) and key(o) != a for o in pts if o is not c):
            front.add(c[0])
    return front
PRICE_NOTE = ("Prices read on 12 Nov 2026: Claude from platform.claude.com/docs/en/about-claude/pricing; GPT-5.6 Luna from developers.openai.com/api/docs/pricing "
              "(standard tier, prompts up to 272K); Gemini priced as Gemini 3.1 Pro Preview from aistudio.google.com/docs/pricing (the page does not say which model "
              "the alias gemini-pro-latest resolves to); Kimi K3.1 Pro from an aggregator dated 27 Oct 2026 (the official table did not load). "
              "Output prices cover the thinking tokens where the provider bills them as output (Claude, Gemini, OpenAI reasoning tokens).")
LOCAL = {"byt5": {"s": None, "train_s": None, "note": "ByT5 (Fine-Tashkeel, 720M) + LoRA on an Apple M4 Max laptop (MPS)"},
         "qwen3-1.7b": {"s": None, "train_s": None, "note": "Qwen3-1.7B + LoRA on the same laptop"}}


def oriented(sm, k):
    """metric value -> a quality in [0, 1], higher is better"""
    if k == "beat_recall":
        return (sm["long_beat_recall"] + sm["short_beat_recall"]) / 2
    v = sm.get(k)
    if v is None or v != v:
        return float("nan")
    if k == "mcc":
        return max(0.0, v)
    return 1 - min(1.0, v) if BETTER[k] == "lower" else v


def score(sm, weights=WEIGHTS):
    qs = {k: oriented(sm, k) for k in weights}
    return sum(weights[k] * qs[k] for k in weights), statistics.mean(qs.values())


def fmt(vals, p=3):
    vals = [v for v in vals if v == v]
    if not vals:
        return "n/a"
    return f"{statistics.mean(vals):.{p}f}" if len(vals) == 1 else f"{statistics.mean(vals):.{p}f} [{min(vals):.{p}f}–{max(vals):.{p}f}]"


def table(rows, hids, with_ci=("tcer", "tmed", "verdict_acc", "rhyme_acc")):
    """rows: [(label, family, [perline per seed], meta)] -> markdown lines, columns in the ranking order, a score first"""
    head = "| row | n | pronunciation score (higher is better) | " + " | ".join(f"{NAME[k]} ({BETTER[k]})" + (" [interval]" if k in with_ci else "") for k in COLS) + " |"
    L = [head, "|---|---|---|" + "---|" * len(COLS)]
    flt = lambda h: h in hids
    for label, fam, per, _ in rows:
        sm = [FE.summarise([r for h, r in ps.items() if flt(h)]) for ps in per]
        if not sm or not sm[0]:
            continue
        cells = []
        for k in COLS:
            c = fmt([m[k] for m in sm], 2 if k == "mcc" else 3)
            if k in with_ci:
                c += " " + report.cell(ci(per, flt, k))[5:]
            cells.append(c)
        L.append(f"| {label} | {sm[0]['n']} | {fmt([score(m)[0] for m in sm])} | " + " | ".join(cells) + " |")
    return L


def usage_of(mode, model):
    """saved tokens and seconds per line -> mean in / out / s and n, or None"""
    p = os.path.join(PREDS, f"llm_usage_{mode}_{model}.json")
    if not os.path.exists(p):
        return None
    u = [x for x in json.load(open(p)).values() if x and x.get("in") is not None and x.get("out") is not None]
    if not u:
        return None
    return {"in": statistics.mean(x["in"] for x in u), "out": statistics.mean(x["out"] for x in u), "s": statistics.mean(x["s"] for x in u), "n": len(u)}


def hosted_rows(corpus, hids):
    out = []
    for p in sorted(glob.glob(os.path.join(PREDS, "llm_raw_*.json"))):
        m = re.match(r"llm_raw_(zero|few)_(.+)\.json", os.path.basename(p))
        if not m:
            continue
        mode, model = m.groups()
        raw = json.load(open(p, encoding="utf-8"))
        preds = {h: (v[0] if isinstance(v, list) else v) for h, v in raw.items() if h in hids}
        if not preds:
            continue
        empty = sum(1 for v in preds.values() if not v)
        label = f"{model} {mode}-shot" + (f" (partial: {len(preds)} of 100)" if len(preds) < 100 else "") + (f" ({empty} empty)" if empty else "")
        meta = {"model": model, "mode": mode, "empty": empty, "n": len(preds), "usage": usage_of(mode, model), "price": PRICES.get(model)}
        out.append((label, f"hosted {mode}-shot", [FE.perline(corpus, preds)], meta))
    return out


def learned_rows(corpus, hids=None):
    out = []
    for name in ("byt5", "qwen3-1.7b"):
        FE.MODEL[0] = name
        ss = [s for s in (1, 2, 3) if FE.complete("all", s)]
        if ss:
            runs = [FE.load_runs("all", s) for s in ss]
            per = [FE.perline(corpus, {h: c[0] for h, c in r["cands"].items() if hids is None or h in hids}) for r in runs]
            metas = [m for r in runs for m in r["meta"]]
            sec = [m["seconds_per_hemistich_beam4"] for m in metas if m.get("seconds_per_hemistich_beam4")]
            LOCAL[name]["s"] = statistics.mean(sec) if sec else None
            LOCAL[name]["train_s"] = statistics.mean(m["seconds"] for m in metas if m.get("seconds"))
            out.append((f"{name} + LoRA r16, out-of-fold, {len(ss)} seeds", "learned", per, {"model": name, "local": True}))
    FE.MODEL[0] = "byt5"
    return out


def baseline_rows(corpus, hids):
    out = []
    cl_path = os.path.join(FE.DIR, "classic_oof.json")
    if os.path.exists(cl_path):
        cl = json.load(open(cl_path, encoding="utf-8"))
        if "lexicon" in cl:
            out.append(("lexicon lookup, out-of-fold", "baseline", [FE.perline(corpus, {h: v["reading"] for h, v in cl["lexicon"].items() if h in hids})], {"model": "lexicon", "local": True}))
    out.append(("print as is (no change)", "baseline", [FE.perline(corpus, {h: corpus[h]["original"] for h in hids})], {"model": "print", "local": True}))
    out.append(("gold reading (what a perfect model scores)", "baseline", [FE.perline(corpus, {h: corpus[h]["reading"] for h in hids})], {"model": "gold", "local": True}))
    return out


def examples():
    """one worked example per metric, computed here on made-up words and symbol strings (never verse), so the numbers in the guide are true"""
    import letters, metrics, poem_metrics as PM
    g = "كِتَاْبْ"                                     # a made-up gold word, every letter marked, the long vowel still (as the owner writes)
    lic = FE.licensed()
    def letter(p): return letters.distance(g, p, lic)
    def marks(p): return letters.mark_errors(g, p)
    def cer(p): return metrics.edit_distance(lib.norm(g), lib.norm(p)), len(lib.norm(g))
    p1, p2, p3, p4 = "كِتَبْ", "كُتَاْبْ", "كِتَاْبَ", "كْتَاْبْ"
    b = lambda s: " ".join(PM.beats(s))
    br = PM.beat_recall("/0/0/0", "/0//0/0")
    v_gold, v_pred = [0, 0, 1, 0], [0, 1, 1, 0]
    return ["### How each metric works, on made-up words and symbol strings", "",
            f"The gold word in the first examples is `{g}` (four letters, two of them still: the long vowel and the last letter). None of these strings is verse. Each line repeats the direction of the metric.", "",
            f"- **mark error** (lower is better): `{p3}` gives the last letter a vowel where the gold has a sukun: cost {marks(p3)[0]:.1f} over {marks(p3)[1]} aligned letters = {marks(p3)[0] / marks(p3)[1]:.2f}. "
            f"`{p4}` puts a sukun where the gold has a vowel: {marks(p4)[0]:.1f} / {marks(p4)[1]} = {marks(p4)[0] / marks(p4)[1]:.3f}. `{p2}` (another vowel, same mark class): {marks(p2)[0]:.1f}.",
            f"- **sukun recall** (higher is better): the gold has {marks(p3)[2]} sukuns; `{p3}` keeps {marks(p3)[3]} of them = {marks(p3)[3] / marks(p3)[2]:.2f}; `{p4}` keeps both and adds one (extra sukun {marks(p4)[4]}).",
            f"- **tolerant letter error** (lower is better): `{p1}` drops the long vowel letter inside the word: cost {letter(p1)[0]:.0f} over {letter(p1)[1]} gold letters = {letter(p1)[0] / letter(p1)[1]:.2f}. "
            f"`{p2}` changes only a vowel mark: letter cost {letter(p2)[0]:.0f}. A dropped article alif, a lam before a sun letter or an edge long vowel the owner herself drops would also cost 0 (`results/reading_patterns.md`).",
            f"- **long beat recall** and **short beat recall** (higher is better): gold `/0//0/0` is {b('/0//0/0')} (three long beats, one short). Predicted `/0/0/0` ({b('/0/0/0')}) keeps {br['long_hit']} of {br['long_gold']} long beats and {br['short_hit']} of {br['short_gold']} short beat: "
            f"long beat recall {br['long_hit'] / br['long_gold']:.2f}, short beat recall {br['short_hit'] / br['short_gold']:.2f}.",
            "- **tolerant metrical distance** (lower is better): the gold line is broken, its string `//0//0` against a class reference `//0/0//0`. A prediction that reproduces the break (`//0//0`) scores 0 on both distances. A prediction that fits the poem (`//0/0//0`) scores "
            f"{metrics.metrical_edit_distance('//0/0//0', '//0//0'):.2f} on the plain distance and {PM.tolerant_med('//0/0//0', '//0//0', ['//0/0//0']):.2f} on the tolerant one. A prediction that fits neither (`//0///`) scores the smaller of its two distances, {PM.tolerant_med('//0///', '//0//0', ['//0/0//0']):.2f}.",
            f"- **beat distance** (lower is better): predicted `/0//0` ({b('/0//0')}) against gold `//0/0` ({b('//0/0')}): the symbols differ in two places ({metrics.metrical_edit_distance('/0//0', '//0/0'):.2f}), the beats in two of three ({PM.beat_distance('/0//0', '//0/0'):.2f}); "
            f"predicted `/0/00` against gold `/0/0`: one lone still letter added at the end, beat distance {PM.beat_distance('/0/00', '/0/0'):.2f}.",
            f"- **rhyme sound** and **rhyme letters** (higher is better): gold `مَرْ كَتَبْ`, tail `{PM.show_tail(PM.sound_tail('مَرْ كَتَبْ'))}` (letter·vowel pairs, 0 = still). Predicted `مَرْ كَتُبْ`: tail `{PM.show_tail(PM.sound_tail('مَرْ كَتُبْ'))}`: "
            f"rhyme letters {int(PM.letters_tail('مَرْ كَتُبْ') == PM.letters_tail('مَرْ كَتَبْ'))} (same consonants), rhyme sound {int(PM.sound_tail('مَرْ كَتُبْ') == PM.sound_tail('مَرْ كَتَبْ'))} (the short vowel before the rhyme letter differs). "
            f"With a long vowel, gold `مَرْ سَلَاْمْ` has the tail `{PM.show_tail(PM.sound_tail('مَرْ سَلَاْمْ'))}`: the long vowel is a still letter in the tail, so predicting `مَرْ سَلَمْ` (tail `{PM.show_tail(PM.sound_tail('مَرْ سَلَمْ'))}`) fails both columns.",
            f"- **metrical edit distance** (lower is better): gold string `//0/0` (beats {b('//0/0')}), predicted `//0//` (beats {b('//0//')}): 1 symbol of 5 = {metrics.metrical_edit_distance('//0//', '//0/0'):.2f}. Spelling is invisible here: `{p2}` scores 0.",
            f"- **MCC, verdict accuracy, sound share** (higher is better): four lines, gold verdicts sound / sound / break / sound, predicted sound / break / break / sound. MCC {metrics.mcc(v_gold, v_pred):.2f}, verdict accuracy {sum(a == b for a, b in zip(v_gold, v_pred)) / 4:.2f}, sound share {1 - sum(v_pred) / 4:.2f} (gold {1 - sum(v_gold) / 4:.2f}). "
            "Predicting sound for all four would score verdict accuracy 0.75 too, but MCC 0.",
            "- **rhyme verdict accuracy** (higher is better): the engine's rhyme verdict of the line inside its poem (ok, or the rawi / radf / tasis differs from the class); 1 when the verdict on the predicted reading equals the verdict on the gold reading.",
            "- **class metrical distance** (lower is better): a poem whose first hemistichs share `/0//0/0//0` and whose second hemistichs share `/0//0/0//00` has two references. A predicted first hemistich `/0//0/0//00` is compared with the first-hemistich reference only: "
            f"{PM.class_distance('/0//0/0//00', ['/0//0/0//0']):.2f}. If the owner's anchor lets that class accept both strings, the same prediction scores {PM.class_distance('/0//0/0//00', ['/0//0/0//0', '/0//0/0//00']):.2f}.",
            f"- **CER as scored** (lower is better): `{p1}` against the gold: {cer(p1)[0]} edits over {cer(p1)[1]} characters (letters and marks) = {cer(p1)[0] / cer(p1)[1]:.2f}; `{p2}`: {cer(p2)[0]} edit, {cer(p2)[0] / cer(p2)[1]:.2f}, although the letter error is 0. **exact** (higher is better) is 1 only for the identical string.",
            f"- **pronunciation score** (higher is better): each weighted metric is turned into a quality from 0 to 1 (1 − error for the lower-is-better ones, MCC floored at 0, the two beat recalls averaged) and the qualities are combined with the weights "
            + ", ".join(f"{NAME.get(k, 'beat recall')} {w:.2f}" for k, w in WEIGHTS.items()) + ". The gold reading scores 1.00; a model with mark error 0.10, sukun recall 0.90, letter error 0.02, beat recalls 0.90, tolerant metrical distance 0.07, rhyme sound 0.80 and MCC 0.15 scores "
            f"{score({'mark_err': 0.10, 'sukun_recall': 0.90, 'tcer': 0.02, 'long_beat_recall': 0.90, 'short_beat_recall': 0.90, 'tmed': 0.07, 'rhyme_acc': 0.80, 'mcc': 0.15})[0]:.3f}.", ""]


def cost_rows(rows):
    """-> [(label, family, score, equal-weight score, answers given, usd per 1000 hemistichs or None, seconds per hemistich or None, leaves device, needs readings, note)]"""
    out = []
    for label, fam, per, meta in rows:
        sm = [FE.summarise(list(ps.values())) for ps in per]
        s, eq = statistics.mean(score(m)[0] for m in sm), statistics.mean(score(m)[1] for m in sm)
        if meta.get("local"):
            loc = LOCAL.get(meta["model"], {})
            out.append((label, fam, s, eq, 1.0, 0.0, loc.get("s"), "no", "no (trained once on them)" if meta["model"] in LOCAL else "no", loc.get("note", "")))
            continue
        u, pr = meta.get("usage"), meta.get("price")
        usd = (u["in"] * pr[0] + u["out"] * pr[1]) / 1e6 * 1000 if u and pr else None
        given = 1 - meta["empty"] / max(1, meta["n"])
        note = (f"{u['n']} lines measured: {u['in']:.0f} tokens in, {u['out']:.0f} out per hemistich" if u else "usage not measured") + (f"; list price {pr[0]:g} / {pr[1]:g} USD per million tokens" if pr else "")
        if usd is None and meta["model"] in SPEND:
            sp = SPEND[meta["model"]]
            usd, note = sp["usd"] / sp["requests"] * 1000, sp["note"]
        out.append((label, fam, s, eq, given, usd, u["s"] if u else None, "yes", "yes, 5 per line" if meta["mode"] == "few" else "no", note))
    return out


def chart(rows, hids, path, title, keys=("score", "mark_err", "tcer", "long_beat_recall", "tmed", "rhyme_acc", "mcc")):
    """small multiples of horizontal bars, one panel per metric, rows sorted by the pronunciation score; colour = family, direct labels"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    flt = lambda h: h in hids
    data = []
    for label, fam, per, _ in rows:
        sm = [FE.summarise([r for h, r in ps.items() if flt(h)]) for ps in per]
        if sm and sm[0]:
            vals = {k: statistics.mean([m[k] for m in sm if m[k] == m[k]] or [float("nan")]) for k in keys if k != "score"}
            vals["score"] = statistics.mean(score(m)[0] for m in sm)
            data.append((label, fam, vals))
    name = {**NAME, "score": "pronunciation score"}; better = {**BETTER, "score": "higher"}
    data.sort(key=lambda d: d[2]["score"])
    n = len(data)
    fig, axes = plt.subplots(1, len(keys), figsize=(2.9 * len(keys), 0.42 * n + 2.0), sharey=True)
    for ax, k in zip(axes, keys):
        vals = [d[2][k] for d in data]
        ax.barh(range(n), [max(v, 0) if v == v else 0 for v in vals], height=0.62, color=[FAMILY_COLOUR[d[1]] for d in data], edgecolor="#fcfcfb", linewidth=1)
        for i, v in enumerate(vals):
            if v == v:
                ax.text(max(v, 0) + 0.01, i, f"{v:.2f}" if k == "mcc" else f"{v:.3f}", va="center", ha="left", fontsize=7.5, color="#52514e")
        ax.set_title(f"{name[k]}\n({better[k]} is better)", fontsize=9, color="#0b0b0b")
        ax.set_xlim(0, max(1.0, max([v for v in vals if v == v] or [1]) * 1.25))
        ax.tick_params(axis="x", labelsize=7.5, colors="#52514e"); ax.grid(axis="x", color="#e6e6e3", linewidth=0.6); ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color("#c3c2b7")
    axes[0].set_yticks(range(n)); axes[0].set_yticklabels([d[0] for d in data], fontsize=8, color="#0b0b0b")
    fams = [f for f in FAMILY_COLOUR if any(d[1] == f for d in data)]
    fig.legend(handles=[Patch(color=FAMILY_COLOUR[f], label=f) for f in fams], loc="lower center", ncol=len(fams), frameon=False, fontsize=8, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle(title, fontsize=10, color="#0b0b0b", x=0.01, ha="left")
    fig.patch.set_facecolor("#fcfcfb")
    fig.tight_layout(rect=(0, 0.05, 1, 0.96))
    fig.savefig(path, dpi=160, facecolor="#fcfcfb")
    plt.close(fig)


def cost_chart(crows, path, front=frozenset()):
    """pronunciation score (higher is better) against USD per 1000 hemistichs (lower is better); on-device rows at 0; Pareto-front rows ringed;
    the list at the right also gives the fit-for-use score (higher is better)"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    pts = sorted([c for c in crows if c[5] is not None and not c[0].startswith("gold")], key=lambda c: -(fit_score(c[2], c[5], c[7]) or 0))
    fig = plt.figure(figsize=(11, 5.4))
    ax = fig.add_axes((0.07, 0.12, 0.56, 0.78))
    short = lambda label: label.split(" (")[0].replace(", out-of-fold", "").replace(" + LoRA r16", "")
    for i, (label, fam, s, _, given, usd, sec, *_) in enumerate(pts, 1):      # numbered points, names in the list at the right: no label collisions
        on = label in front
        ax.scatter(usd, s, s=150, color=FAMILY_COLOUR[fam], edgecolor="#0b0b0b" if on else "#fcfcfb", linewidth=2.2 if on else 1.5, zorder=3)
        ax.text(usd, s, str(i), ha="center", va="center", fontsize=7, color="#fcfcfb", zorder=4, fontweight="bold")
    lines = [f"{i:>2}  {short(c[0]):<27} {fit_score(c[2], c[5], c[7]):.3f}  {c[2]:.3f}  {c[5]:>6.2f}{'  ●' if c[0] in front else ''}" for i, c in enumerate(pts, 1)]
    fig.text(0.655, 0.90, "best fit for use first: fit (higher is better) · score (higher is better)\n· USD per 1,000 hemistichs (lower is better) · ● on the Pareto front", fontsize=7.2, color="#52514e", va="top")
    fig.text(0.655, 0.83, "\n".join(lines), fontsize=7.5, color="#0b0b0b", va="top", family="monospace")
    ax.set_xscale("symlog", linthresh=0.01)
    ax.set_xlabel("USD per 1,000 hemistichs, list price, measured tokens (lower is better); 0 = runs on your own laptop", fontsize=8.5, color="#52514e")
    ax.set_ylabel("pronunciation score (higher is better)", fontsize=8.5, color="#52514e")
    ax.set_ylim(0, 1.0); ax.grid(color="#e6e6e3", linewidth=0.6); ax.set_axisbelow(True)
    ax.tick_params(labelsize=7.5, colors="#52514e")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fams = [f for f in FAMILY_COLOUR if any(c[1] == f for c in pts)]
    handles = [Patch(color=FAMILY_COLOUR[f], label=f) for f in fams] + [Line2D([], [], marker="o", markersize=9, markerfacecolor="none", markeredgecolor="#0b0b0b", markeredgewidth=2, linestyle="none", label="Pareto front: no row beats it on score, cost and privacy at once")]
    ax.legend(handles=handles, loc="lower right", frameon=False, fontsize=7.5)
    ax.set_title("Quality against cost on the same 100 validation lines\nup and to the left is better; ringed = Pareto front", fontsize=10, color="#0b0b0b", loc="left")
    fig.patch.set_facecolor("#fcfcfb")
    fig.savefig(path, dpi=160, facecolor="#fcfcfb")
    plt.close(fig)


def write_model_choice(crows, front, path):
    """docs/model_choice.md: the compact fit-for-use table (owner, 13 Nov 2026: 'ensure the table above is printed in my docs') with the meaning of each column"""
    fit_of = lambda c: fit_score(c[2], c[5], c[7])
    rows = sorted([c for c in crows if c[4] >= 0.9 and not c[0].startswith("gold") and fit_of(c) is not None], key=lambda c: -fit_of(c))
    short = lambda label: label.split(" (")[0].replace(", out-of-fold", "").replace(" + LoRA r16", "")
    L = ["# Model choice: fit for use and the Pareto front", "",
         "Generated by `pipeline/eval/metrics_report.py` from the same 100 validation lines as `results/metrics_guide.md` (section 2 there has every column and every row). Rows with 10 or more empty answers are left out here.", "",
         f"**Fit for use** (higher is better, 0 to 1) = {FIT_WEIGHTS['quality']:.1f} × pronunciation score + {FIT_WEIGHTS['privacy']:.1f} × privacy + {FIT_WEIGHTS['cost']:.1f} × cost term. "
         "The pronunciation score (higher is better) is the weighted quality of the reading, in which mark error and sukun recall together weigh 0.35, so sukun placement is inside it. "
         "Privacy is 1 when the poem stays on the reader's device and 0 when it is sent to a hosted service. "
         f"The cost term is 1 − log10(1 + USD per 1,000 hemistichs) / log10(1 + {COST_CEILING:.0f}): 1 at 0 USD, 0 at {COST_CEILING:.0f} USD or more; lower cost is better.", "",
         "**Pareto front.** A row is on the front when no other row is at least as good on all three criteria (score higher, cost lower, text on the device) and better on at least one. "
         "A row off the front is dominated: some row on the front equals or beats it on every criterion, so no choice of weights can prefer it. The front is the set of defensible choices; the weights only pick among them.", "",
         "| row | fit for use (higher is better) | on the Pareto front | pronunciation score (higher is better) | USD per 1,000 hemistichs (lower is better) | text stays on the device |",
         "|---|---|---|---|---|---|"]
    for c in rows:
        L.append(f"| {short(c[0])} | {fit_of(c):.3f} | {'yes' if c[0] in front else ''} | {c[2]:.3f} | {c[5]:.2f} | {'no' if c[7] == 'yes' else 'yes'} |")
    L += ["", "Cost is the measured tokens per hemistich at the list price of 12 Nov 2026, or, for Kimi, the prepaid credit spent divided by the answered requests. Learned models run on the laptop at no cost per call; their one-off training time is in the guide.",
          "", "Chart: `results/figures/score_vs_cost.png` (ringed points are the front)."]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return path


def main():
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    os.makedirs(FIG, exist_ok=True)
    hids100 = set(sample_hids(corpus))
    dev = {h for h, r in corpus.items() if r["split"] != "test"}
    L = ["# Metrics guide, pronunciation score, cost, and every model row", "",
         "Written by `pipeline/eval/metrics_report.py` (12 Nov 2026). Section 1 orders the metrics by what Emirati pronunciation needs, explains each in one sentence and says whether higher or lower is better; "
         "section 2 builds one pronunciation score from that order and puts it beside the cost per hemistich, so a reader can choose a model for a use case; section 3 has every row, hosted and learned, "
         "on the same 100 validation lines; section 4 the learned models on all 632 development lines (out-of-fold); section 5 the per-poem view; section 6 the charts. Test is never read. "
         "Seed mean with min–max in brackets where there are several seeds; intervals are a bootstrap over poems, **sampling noise only**. No line of verse appears here.", "",
         "## 1. The metrics, ordered from most to least important for Emirati pronunciation", "",
         "Every reading metric compares the predicted reading of a printed hemistich with the owner's gold reading of the same hemistich; the verdict, rhyme and class metrics "
         "first run the predicted reading through the rule-based scanner inside its whole poem (the other lines keep their gold readings; the class reference is the poem's gold reference). "
         "The order follows the rules of the reading (METHODOLOGY §3–§4): the reading is phonetic, a letter is pronounced still or moving or not at all, long vowels are still, the meter hears only that, "
         "and the rhyme is phonetic. Spelling that changes no sound comes last.", "",
         "| rank | metric | better | range | what it measures | why this rank |", "|---|---|---|---|---|---|"]
    for rank, nm, key, better, rng, what, why in GUIDE:
        L.append(f"| {rank} | **{nm}** | {better} | {rng} | {what} | {why} |")
    L += ["", "Four of these are new on 12 Nov 2026 at the owner's request: **tolerant metrical distance** (the poem's corresponding hemistichs, two class references per poem, several accepted strings where the owner's anchors say so), "
          "**rhyme sound** (the line end with its short and long vowels), **beat distance** and the two **beat recalls** (ب and –, the hearing writing of the expert's notes that the Innovation Week page plays as a drum). "
          "All are in `pipeline/eval/poem_metrics.py` with unit tests on symbol strings.", "",
          "What the metrics cannot see: a reading that is wrong in a way the meter does not hear is caught only by the letter and mark metrics; a reading that fits the meter by a different word is caught only by the letter metrics. Read the letter, mark and metrical columns together.", ""]
    L += examples()
    hosted = hosted_rows(corpus, hids100)
    rows100 = hosted + learned_rows(corpus, hids100) + baseline_rows(corpus, hids100)
    crows = cost_rows(rows100)
    # section 2: score and cost
    L += ["## 2. Which model for which use: pronunciation score beside cost", "",
          "**Pronunciation score** (higher is better, 0 to 1): the weighted mean of the top metrics as qualities (1 − error for the lower-is-better ones, MCC floored at 0, the two beat recalls averaged), weights "
          + ", ".join(f"{NAME.get(k, 'beat recall')} {w:.2f}" for k, w in WEIGHTS.items()) + ". The weights are a choice that follows the ranking of section 1, stated so that a reader can change them; the equal-weight score is printed beside it and the order barely moves. "
          "The gold reading scores 1.00.", "",
          "**Cost** (lower is better): USD per 1,000 hemistichs = measured tokens per hemistich × list price of the day. Tokens and seconds were measured by re-asking a few of the same lines one at a time (`llm_baseline.py --usage`), "
          "or recorded during the run where the run happened after 12 Nov; output tokens include the model's thinking. Seconds per hemistich is the wall time of one request (hosted) or of beam-4 decoding on the laptop (learned). "
          "A learned model costs nothing per call once trained; its training run is given in the note. " + PRICE_NOTE, "",
          f"**Fit for use** (higher is better, 0 to 1; the owner's choice of 13 Nov 2026): {FIT_WEIGHTS['quality']:.1f} × pronunciation score (quality, in which mark error and sukun recall together weigh 0.35, so sukun placement is inside it) "
          f"+ {FIT_WEIGHTS['privacy']:.1f} × privacy (1 when the text stays on the device, 0 when it goes to a hosted service) "
          f"+ {FIT_WEIGHTS['cost']:.1f} × cost term (1 − log10(1 + USD per 1,000 hemistichs) / log10(1 + {COST_CEILING:.0f}); 0 USD gives 1, {COST_CEILING:.0f} USD or more gives 0; lower cost is better). "
          "A row whose cost is unknown has no fit score. **Pareto front**: the rows that no other row beats on all three of score (higher), cost (lower) and staying on the device at once; a reader who rejects the weights can still choose along the front, and a row off the front is beaten on every count by some row on it.", "",
          "| row | fit for use (higher is better) | on the Pareto front | pronunciation score (higher is better) | equal-weight score | answers given (higher is better) | USD per 1,000 hemistichs (lower is better) | seconds per hemistich (lower is better) | text leaves your device | needs your readings at run time | measurement |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    front = pareto_front(crows)
    fit_of = lambda c: fit_score(c[2], c[5], c[7])
    for c in sorted(crows, key=lambda c: -(fit_of(c) if fit_of(c) is not None else -1)):
        label, fam, s, eq, given, usd, sec, leaves, needs, note = c
        f = fit_of(c)
        L.append(f"| {label} | {'n/a' if f is None else f'{f:.3f}'} | {'yes' if label in front else ''} | {s:.3f} | {eq:.3f} | {given:.2f} | {'n/a' if usd is None else f'{usd:.2f}'} | {'n/a' if sec is None else f'{sec:.2f}'} | {leaves} | {needs} | {note} |")
    valid = [c for c in crows if c[4] >= 0.9 and not c[0].startswith("gold")]
    best = max(valid, key=lambda c: c[2]); best_local = max([c for c in valid if c[7] == "no"], key=lambda c: c[2])
    cheap = [c for c in valid if c[5] is not None and c[5] <= 1.0]
    best_fit = max([c for c in valid if fit_of(c) is not None], key=fit_of)
    L += ["", f"- Highest fit for use (the owner's weights): **{best_fit[0]}** ({fit_of(best_fit):.3f}); the next rows are " + ", ".join(f"{c[0].split(' (')[0]} {fit_of(c):.3f}" for c in sorted([c for c in valid if fit_of(c) is not None and c is not best_fit], key=lambda c: -fit_of(c))[:3]) + ".",
          "- On the Pareto front: " + ", ".join(sorted(front, key=lambda l: -[c for c in crows if c[0] == l][0][2])) + ".",
          f"- Highest score of any row that answers at least 9 lines in 10: **{best[0]}** ({best[2]:.3f}).",
          f"- Highest score that keeps the text on your device and needs no reading of yours at run time: **{best_local[0]}** ({best_local[2]:.3f}).",
          (f"- Highest score at 1 USD or less per 1,000 hemistichs: **{max(cheap, key=lambda c: c[2])[0]}** ({max(cheap, key=lambda c: c[2])[2]:.3f})." if cheap else "- No priced row at 1 USD or less per 1,000 hemistichs has measured usage yet."),
          "- Rows with many empty answers (Claude Fable 5.1: API refusals; Kimi zero-shot: cut-offs) are listed for completeness; their score is not a reading result. Kimi's tokens were not recorded; its cost is the 20 USD of credit spent divided by the 198 answered requests, one average for both modes (an upper bound if any credit remains); it thinks about 7 minutes per line.",
          f"- Learned-model notes: ByT5 training run {LOCAL['byt5']['train_s'] / 60 if LOCAL['byt5']['train_s'] else float('nan'):.0f} min, Qwen {LOCAL['qwen3-1.7b']['train_s'] / 60 if LOCAL['qwen3-1.7b']['train_s'] else float('nan'):.0f} min per fold on the Apple M4 Max; both run offline.", ""]
    L += ["## 3. Every row on the same 100 validation lines", "",
          "The 100 lines are the seeded sample `llm_baseline.py` sends (zero-shot: the printed hemistich and the task statement; few-shot: five training examples chosen by character overlap). "
          "Empty hosted answers (refusals, cut-offs) are scored as empty readings; a partial row asked fewer than 100 lines. The learned rows are their out-of-fold predictions for the same lines. Columns follow the ranking of section 1; each header says its direction.", ""]
    L += table(rows100, hids100)
    rows632 = learned_rows(corpus) + baseline_rows(corpus, dev)
    L += ["", "## 4. Learned models on all 632 development lines (out-of-fold, 5 folds)", ""] + table(rows632, dev)
    by5 = next((per for lab, fam, per, _ in rows632 if lab.startswith("byt5")), None)
    gold = baseline_rows(corpus, dev)[-1][2][0]
    if by5:
        L += ["", "## 5. Per poem: the tolerant metrical distance beside the plain one (ByT5, mean over seeds)", "",
              "A poem whose gold has broken lines, or whose class accepts several strings, shows the tolerance: the plain distance (lower is better) charges a prediction that fits the poem's meter, the tolerant one (lower is better) does not. "
              "Sound share (higher is better, gold at most 1): the share of lines the engine scans as sound, for the gold readings and for the predictions. Rhyme sound: higher is better.", "",
              "| poem | lines | gold broken | gold sound share | ByT5 sound share | metrical edit distance | tolerant metrical distance | rhyme sound |", "|---|---|---|---|---|---|---|---|"]
        poems = collections.defaultdict(list)
        for h in by5[0]:
            poems[corpus[h]["poem_id"]].append(h)
        for pid in sorted(poems):
            hs = poems[pid]
            sm = [FE.summarise([ps[h] for h in hs]) for ps in by5]
            g = FE.summarise([gold[h] for h in hs])
            L.append(f"| {pid} | {len(hs)} | {g['n_broken']} | {g['fit_rate']:.2f} | {fmt([m['fit_rate'] for m in sm], 2)} | {fmt([m['med'] for m in sm])} | {fmt([m['tmed'] for m in sm])} | {fmt([m['rhyme_acc'] for m in sm], 2)} |")
    # charts
    valid100 = [r for r in hosted if r[3]["empty"] < 10 and r[3]["n"] >= 90] + learned_rows(corpus, hids100) + [r for r in baseline_rows(corpus, hids100) if not r[0].startswith("gold")]
    chart(valid100, hids100, os.path.join(FIG, "metrics_100lines.png"), "Same 100 validation lines: hosted models, learned models and baselines, sorted by pronunciation score (rows with many empty answers or partial runs left out)")
    chart([r for r in rows632 if not r[0].startswith("gold")], dev, os.path.join(FIG, "metrics_dev632.png"), "All 632 development lines, out-of-fold: learned models and baselines, sorted by pronunciation score")
    cost_chart([c for c in crows if c[4] >= 0.9], os.path.join(FIG, "score_vs_cost.png"), pareto_front(crows))
    L += ["", "## 6. Charts", "",
          "- `results/figures/metrics_100lines.png`: the 100-line rows, one panel per metric (pronunciation score first, then the top of the ranking), rows sorted by the score; each panel title says whether higher or lower is better; colour = family (learned, hosted few-shot, hosted zero-shot, baseline); rows with 10 or more empty answers or fewer than 90 lines are left out of the chart (they stay in the tables).",
          "- `results/figures/metrics_dev632.png`: the learned models and baselines on all 632 development lines, same panels.",
          "- `results/figures/score_vs_cost.png`: pronunciation score (higher is better) against USD per 1,000 hemistichs (lower is better; the learned models sit at 0 because they run on the laptop). Up and to the left is better. Rows without measured usage are not drawn.",
          "", "The gold row is left out of the charts (it scores 1 or 0 by construction except sound share 0.94 and class metrical distance 0.017)."]
    print(report.write("metrics_guide.md", "\n".join(L)))
    print(write_model_choice(crows, pareto_front(crows), os.path.join(ROOT, "docs", "model_choice.md")))


if __name__ == "__main__":
    main()
