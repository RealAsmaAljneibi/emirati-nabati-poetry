#!/usr/bin/env python3
"""
ds03_lexicon.py - word lexicon from the owner's confirmed readings (owner decision 31 Oct 2026): each word of the book text ->
the forms the owner wrote for it, with counts, keyed by context (line start / middle / end, what follows). Used to draft the
test sheet (lexicon first, then the model with the owner's most similar lines, rules only as fallback) and to measure how well
each source agrees with the owner. Nothing here writes to the workbook. Output files live under data/ds03/lexicon/ (git-ignored).

Alignment: the book words and the reading words of one line are aligned by dynamic programming over base letters, allowing 1:1,
2:1 (the owner joined two words) and 1:2 (the owner split one).
"""
import collections, difflib, json, os, re, sys
import openpyxl

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
WB = os.path.join(ROOT, "data", "ds03", "owner", "prosodic_emirati_pronunciation.xlsx")
OUT = os.path.join(ROOT, "data", "ds03", "lexicon")
DI = re.compile("[ً-ٰٟ]")
PUNCT = re.compile("[ـ«»\"“”،؟,.:!؛;()\\-\\d]")
SUN = set("تثدذرزسشصضطظلن")
PARTICLES = ["و", "في", "من", "لا", "م", "لي", "له"]


def base(w):
    return DI.sub("", PUNCT.sub("", w))


def book_words(text):
    return [b for b in (base(w) for w in (text or "").split()) if b]


def _sound(w):
    w = base(w)
    w = re.sub("[أإآٱ]", "ا", w).replace("ى", "ا").replace("ة", "ه")
    return re.sub(r"(.)\1+", r"\1", w)


def sim(a, b):
    a, b = _sound(a), _sound(b)
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() if a and b else 0.0


def align(ow, rw):
    """-> list of (i0, i1, j0, j1) with 1:1, 2:1, 1:2 spans (accepted pairs only)"""
    n, m = len(ow), len(rw)
    INF = 1e9
    D = [[INF] * (m + 1) for _ in range(n + 1)]
    P = [[None] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            d = D[i][j]
            if d >= INF:
                continue
            opts = []
            if i < n and j < m:
                opts.append((i + 1, j + 1, d + 1 - sim(ow[i], rw[j])))
            if i + 1 < n and j < m:
                opts.append((i + 2, j + 1, d + 1 - sim(ow[i] + ow[i + 1], rw[j]) + 0.15))
            if i < n and j + 1 < m:
                opts.append((i + 1, j + 2, d + 1 - sim(ow[i], rw[j] + rw[j + 1]) + 0.15))
            if i < n:
                opts.append((i + 1, j, d + 0.9))
            if j < m:
                opts.append((i, j + 1, d + 0.9))
            for ni, nj, c in opts:
                if c < D[ni][nj]:
                    D[ni][nj], P[ni][nj] = c, (i, j)
    i, j, out = n, m, []
    while (i, j) != (0, 0):
        pi, pj = P[i][j]
        if i > pi and j > pj:
            out.append((pi, i, pj, j))
        i, j = pi, pj
    return out[::-1]


def nextclass(ow, i):
    if i + 1 >= len(ow):
        return "end"
    w = ow[i + 1]
    if w.startswith("ال"):
        return "AL-sun" if len(w) > 2 and w[2] in SUN else "AL-moon"
    return "sun" if w[0] in SUN else "other"


def ctx(ow, i):
    pos = "start" if i == 0 else ("end" if i == len(ow) - 1 else "mid")
    return pos, nextclass(ow, i)


def load_lines(sheets=("train", "val")):
    """confirmed owner readings: hemistich_id -> (original_text, reading, poem_id, poet)"""
    wb = openpyxl.load_workbook(WB, read_only=True)
    out = {}
    for s in sheets:
        it = wb[s].iter_rows(values_only=True)
        h = next(it)
        ix = {c: k for k, c in enumerate(h)}
        for r in it:
            ms = str(r[ix["marks_source"]] or "")
            if r[ix["reading"]] and r[ix["reading_status"]] == "confirmed" and ms in ("hand", "owner-corrected"):
                out[r[ix["hemistich_id"]]] = {"orig": r[ix["original_text"]], "reading": r[ix["reading"]], "sheet": s,
                                              "poem": r[ix["hemistich_id"]].rsplit("_", 2)[0]}
    return out


def build(lines, exclude_poems=(), weights=None, lex=None):
    """-> lexicon {word: {"all": Counter, "ctx": {(pos,next): Counter}}}, join stats {particle: [joined, apart]}"""
    if lex is None:
        lex = collections.defaultdict(lambda: {"all": collections.Counter(), "ctx": collections.defaultdict(collections.Counter)})
    joins = {p: [0, 0] for p in PARTICLES}
    weights = weights or {}
    for hid, L in lines.items():
        if L["poem"] in exclude_poems:
            continue
        ow, rw = book_words(L["orig"]), L["reading"].split()
        for i0, i1, j0, j1 in align(ow, rw):
            if i1 - i0 == 1 and j1 - j0 == 1 and sim(ow[i0], rw[j0]) >= 0.6:
                wt = weights.get(L["poem"], 1)
                lex[ow[i0]]["all"][rw[j0]] += wt
                lex[ow[i0]]["ctx"][ctx(ow, i0)][rw[j0]] += wt
                if ow[i0] in joins:
                    joins[ow[i0]][1] += 1
            elif i1 - i0 == 2 and j1 - j0 == 1 and ow[i0] in joins:
                joins[ow[i0]][0] += 1
    return lex, joins


def lookup(lex, ow, i):
    """best form for ow[i] in its context -> (form, n, share, level) or None"""
    e = lex.get(ow[i])
    if not e:
        return None
    c = ctx(ow, i)
    for level, cnt in (("ctx", e["ctx"].get(c)), ("all", e["all"])):
        if cnt:
            form, k = cnt.most_common(1)[0]
            return form, sum(cnt.values()), k / sum(cnt.values()), level
    return None


if __name__ == "__main__" and len(sys.argv) == 1:
    lines = load_lines()
    lex, joins = build(lines)
    os.makedirs(OUT, exist_ok=True)
    print(len(lines), "confirmed owner lines;", len(lex), "word forms")
    print("particle: joined to the next word / left apart (share joined)")
    for p, (j, a) in joins.items():
        print(f"  {p}: {j} / {a}  ({j / max(1, j + a):.0%})")


# ----------------------------------------------------------------------------------------------- drafting (owner 31 Oct 2026)
import argparse, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

AUTO_N, AUTO_SHARE = 2, 0.6


def all_lines(sheet):
    """every line of a sheet, empty or not: hemistich_id -> {orig, reading, poem}"""
    wb = openpyxl.load_workbook(WB, read_only=True)
    it = wb[sheet].iter_rows(values_only=True)
    h = next(it)
    ix = {c: k for k, c in enumerate(h)}
    return {r[ix["hemistich_id"]]: {"orig": r[ix["original_text"]], "reading": r[ix["reading"]] or "",
                                    "poem": r[ix["hemistich_id"]].rsplit("_", 2)[0]} for r in it}


def prep(lines_to_draft, lex):
    """per line: tokens with the lexicon answer. source 'lexicon' only when the answer is frequent and stable."""
    out = {}
    for hid, L in lines_to_draft.items():
        ow = book_words(L["orig"])
        toks = []
        for i, w in enumerate(ow):
            r = lookup(lex, ow, i)
            if r and r[1] >= AUTO_N and r[2] >= AUTO_SHARE:
                toks.append({"w": w, "form": r[0], "src": "lexicon", "n": r[1], "share": round(r[2], 2)})
            else:
                toks.append({"w": w, "form": None, "src": None, "hint": r[0] if r else None, "n": r[1] if r else 0})
        out[hid] = toks
    return out


def stem_known(lex, w):
    """a near neighbour in the lexicon: the word without a one-letter prefix / suffix, or with ال removed"""
    for c in {w[1:], w[:-1], w[2:] if w.startswith("ال") else None, w[1:-1]}:
        if c and len(c) >= 2 and c in lex:
            return True
    return False


def assemble(prepped, written, lex):
    from ds03_sync import split_shadda
    """written: {hid: {token index: form}} -> {hid: (reading, per-token source list)}; و standing alone is joined to the next word."""
    out = {}
    for hid, toks in prepped.items():
        forms, srcs = [], []
        for i, t in enumerate(toks):
            if t["form"]:
                f, s = split_shadda(t["form"]), "lexicon"
            else:
                f = (written.get(hid) or {}).get(str(i))
                if f is None:
                    raise SystemExit(f"{hid}: token {i} ({t['w']}) has no form")
                f = split_shadda(t["hint"] if f == "@hint" else f)
                s = "lexicon-hint" if f == t.get("hint") else ("fewshot" if stem_known(lex, t["w"]) else "rules")
            forms.append(f); srcs.append(s)
        words, k = [], 0
        while k < len(forms):
            if toks[k]["w"] in ("و", "ف") and k + 1 < len(forms):
                words.append(forms[k] + forms[k + 1]); k += 2
            else:
                words.append(forms[k]); k += 1
        out[hid] = (" ".join(words), srcs, forms)
    return out


def agreement(drafts, gold_lines):
    """drafts {hid: (reading, srcs, forms)} against the owner's reading -> (tokens per source, agreeing per source, identical lines).
    A token agrees when its draft form equals the owner's form for the same book word (1:1 spans only; joins and splits count as misses)."""
    from ds03_sync import split_shadda
    tot, ok, lines_ok = collections.Counter(), collections.Counter(), 0
    for hid, (rd, srcs, forms) in drafts.items():
        g = split_shadda(gold_lines[hid]["reading"]).split()
        lines_ok += rd.split() == g
        spans = {i0: (i1 - i0, j1 - j0, j0) for i0, i1, j0, j1 in align(book_words(gold_lines[hid]["orig"]), g)}
        for i, sname in enumerate(srcs):
            tot[sname] += 1
            a = spans.get(i)
            if a and a[0] == 1 and a[1] == 1 and forms[i] == g[a[2]]:
                ok[sname] += 1
    return tot, ok, lines_ok


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("prep", "assemble"):
        p = sub.add_parser(name)
        p.add_argument("--sheet", required=True)
        p.add_argument("--poems", required=True, help="comma separated poem ids to draft")
        p.add_argument("--holdout", action="store_true", help="remove those poems from the lexicon (blind check on confirmed lines)")
        p.add_argument("--name", required=True)
    a = ap.parse_args()
    poems = a.poems.split(",")
    lines = load_lines()
    lex, joins = build(lines, exclude_poems=poems if a.holdout else ())
    target = {h: L for h, L in all_lines(a.sheet).items() if L["poem"] in poems}
    prepped = prep(target, lex)
    os.makedirs(OUT, exist_ok=True)
    pf, wf = os.path.join(OUT, f"prep_{a.name}.json"), os.path.join(OUT, f"written_{a.name}.json")
    if a.cmd == "prep":
        json.dump(prepped, open(pf, "w"), ensure_ascii=False, indent=1)
        nt = sum(len(v) for v in prepped.values()); na = sum(t["src"] == "lexicon" for v in prepped.values() for t in v)
        print(f"{len(target)} lines, {nt} words, {na} filled from the lexicon ({na / nt:.0%}); the rest in {pf}")
        for hid, toks in prepped.items():
            print(hid, " ".join(f"{t['w']}={'*' if t['form'] else (t.get('hint') or '?')}" for t in toks))
        return
    written = json.load(open(wf))
    drafts = assemble(prepped, written, lex)
    json.dump({h: v[0] for h, v in drafts.items()}, open(os.path.join(OUT, f"draft_{a.name}.json"), "w"), ensure_ascii=False, indent=1)
    if a.holdout:
        tot, ok, lines_ok = agreement(drafts, target)
        print(f"line agreement {lines_ok}/{len(drafts)}")
        for sname in sorted(tot):
            print(f"  {sname}: {ok[sname]}/{tot[sname]} words agree ({ok[sname] / tot[sname]:.0%})")
        print(f"  all sources: {sum(ok.values())}/{sum(tot.values())} ({sum(ok.values()) / sum(tot.values()):.0%})")
    else:
        c = collections.Counter(s for v in drafts.values() for s in v[1])
        print("sources:", dict(c))


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] in ("prep", "assemble"):
    main()


def write_test(name, poems, model="claude-sonnet-5-5"):
    """Owner 31 Oct 2026 lifted the 'test stays empty' ruling: put the drafts of draft_<name>.json into EMPTY test `reading` cells
    (also in reading_suggested). prefilled = yes, marks_source = llm-fewshot:<model>, reading_status = draft: a draft until the owner
    changes or confirms it. A typed cell is never overwritten. Per-word sources go to sources_<name>.csv, ك words to flags_<name>.csv."""
    import csv, datetime, shutil
    folder, base_name = os.path.split(WB)
    if os.path.exists(os.path.join(folder, "~$" + base_name)):
        raise SystemExit("Excel has the workbook open (lock file); close it first")
    draft = json.load(open(os.path.join(OUT, f"draft_{name}.json")))
    prepped = json.load(open(os.path.join(OUT, f"prep_{name}.json")))
    written = json.load(open(os.path.join(OUT, f"written_{name}.json")))
    lines, _ = load_lines(), None
    lex, _j = build(lines)
    drafts = assemble(prepped, written, lex)
    bk = os.path.join(ROOT, "data", "backup", "ds03_workbook_before_test_prefill_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + ".xlsx")
    shutil.copy(WB, bk)
    wb = openpyxl.load_workbook(WB)
    ws = wb["test"]
    h = {c.value: c.column for c in ws[1]}
    done = skipped = 0
    for row in range(2, ws.max_row + 1):
        hid = ws.cell(row, h["hemistich_id"]).value
        if hid not in draft:
            continue
        if (ws.cell(row, h["reading"]).value or "").strip():
            skipped += 1
            continue
        for col, val in (("reading", draft[hid]), ("reading_suggested", draft[hid]), ("prefilled", "yes"),
                         ("marks_source", f"llm-fewshot:{model}"), ("reading_status", "draft")):
            ws.cell(row, h[col]).value = val
        done += 1
    wb.save(WB)
    with open(os.path.join(OUT, f"sources_{name}.csv"), "w", newline="", encoding="utf-8") as f, \
         open(os.path.join(OUT, f"flags_{name}.csv"), "w", newline="", encoding="utf-8") as g:
        cw, gw = csv.writer(f), csv.writer(g)
        cw.writerow(["hemistich_id", "token", "book_word", "form", "source"])
        gw.writerow(["hemistich_id", "token", "book_word", "form", "why"])
        for hid, (rd, srcs, forms) in drafts.items():
            for i, (s, fo) in enumerate(zip(srcs, forms)):
                cw.writerow([hid, i, prepped[hid][i]["w"], fo, s])
                if fo.endswith("كْ"):
                    gw.writerow([hid, i, prepped[hid][i]["w"], fo, "final ك after fatha/kasra: owner has not ruled"])
                if s in ("rules", "lexicon-hint"):
                    gw.writerow([hid, i, prepped[hid][i]["w"], fo, f"source {s}: unsure"])
    print(f"test: {done} cells pre-filled as drafts, {skipped} typed cells left alone; backup {bk}")


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "write":
    write_test(sys.argv[2], sys.argv[3].split(","))


def load_test_corrected():
    """test lines the owner changed from the draft (owner-corrected, not yet confirmed): same shape as load_lines()"""
    wb = openpyxl.load_workbook(WB, read_only=True)
    it = wb["test"].iter_rows(values_only=True)
    h = next(it)
    ix = {c: k for k, c in enumerate(h)}
    out = {}
    for r in it:
        ms = str(r[ix["marks_source"]] or "")
        if ms.startswith("llm") and r[ix["reading"]] and r[ix["reading"]] != r[ix["reading_suggested"]]:
            hid = r[ix["hemistich_id"]]
            out[hid] = {"orig": r[ix["original_text"]], "reading": r[ix["reading"]], "sheet": "test", "poem": hid.rsplit("_", 2)[0]}
    return out
