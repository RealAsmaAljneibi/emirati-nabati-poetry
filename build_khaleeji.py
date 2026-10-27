#!/usr/bin/env python3
"""
build_khaleeji.py - compile the owner's Khaleeji poems (Nabat-AI deep-learning project, Mar 2026) into the
same shape as DS01, so the "published before? by the same poet or another?" check can search both.

Input (outside this repo, read only): <src>/master_dataset_full.xlsx - one row per audio clip of a
recited poem: the clip's corrected transcription (text_corrected), poet, title, labels.
SADA files (sada_*.jsonl) are conversational speech, not poems, and are NOT read.

Output (git-ignored): data/processed/DSK_khaleeji_poems.xlsx
  sheet "poems"      : DS01 poem columns + country, poem_date, dl_split
  sheet "lines"      : one row per clip, in recitation order. A clip is cut at a pause in the audio, so it is
                       a hemistich, a part of one, or a whole bayt: it is NOT labelled sadr/ajuz here.
  sheet "labels"     : the DL project's genre / emotion / value labels, kept apart from the text
  sheet "dl_vs_ds01" : Khaleeji lines that closely match a DS01 hemistich or bayt (evidence for DS05:
                       the same verse in two sources)
Nothing is rewritten: original_text = text_corrected exactly; normalised_text only strips tatweel.
Usage: python build_khaleeji.py --src "<DL project>/data/processed"
"""
import argparse, collections, os, re

from openpyxl import Workbook, load_workbook

from extract_poems import assign_split, norm_key, normalise_hemistich

COUNTRY = {"em": "UAE", "sa": "Saudi Arabia", "ku": "Kuwait", "om": "Oman", "qa": "Qatar", "bh": "Bahrain"}


def grams(s, n=3):
    s = norm_key(s).replace(" ", "")
    return {s[i:i + n] for i in range(len(s) - n + 1)}


def poet_key(name):
    """'الشيخ زايد بن سلطان آل نهيان' -> 'زايد بن سلطان ال نهيان' (titles dropped, spelling folded)"""
    return " ".join(w for w in norm_key(name or "").split() if w not in ("الشيخ", "الشيخه", "الشاعر")) or "?"


def jacc(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="the DL project's data/processed folder")
    ap.add_argument("--ds01", default="data/processed/DS01_poems.xlsx")
    ap.add_argument("--out", default="data/processed/DSK_khaleeji_poems.xlsx")
    a = ap.parse_args()

    rows = list(load_workbook(os.path.join(a.src, "master_dataset_full.xlsx"), read_only=True)
                .active.iter_rows(values_only=True))
    hdr = rows[0]
    clips = [dict(zip(hdr, r)) for r in rows[1:] if r[1]]
    by = collections.OrderedDict()
    for c in clips:
        by.setdefault(c["source_poem"], []).append(c)

    dl_split = {}
    for f in ("train", "val", "test"):
        p = os.path.join(a.src, f + ".jsonl")
        if os.path.exists(p):
            import json
            for ln in open(p, encoding="utf-8"):
                dl_split.setdefault(json.loads(ln)["source_poem"], f)

    wb = Workbook()
    ws_p = wb.active; ws_p.title = "poems"
    ws_p.append(["poem_id", "group_id", "title", "poet", "era", "region", "source_type", "source_ref",
                 "permission", "raw_text", "n_lines", "split", "phase1_use", "country", "poem_date", "dl_split"])
    ws_l = wb.create_sheet("lines")
    ws_l.append(["line_id", "poem_id", "line_no", "original_text", "normalised_text", "asr_text",
                 "start_ms", "end_ms"])
    ws_b = wb.create_sheet("labels")
    ws_b.append(["line_id", "genre_en", "genre_ar", "emotion_text", "emotion_audio", "khaleeji_value",
                 "audio_quality", "imagery_tags_en", "translation_en"])
    seen, all_lines = {}, []
    for k, (src, cs) in enumerate(by.items(), 1):
        pid = f"KHA-{k:04d}"
        cs.sort(key=lambda c: (c["audio_filename"] or "", int(c["start"] or 0)))
        texts = [" ".join(str(c["text_corrected"] or "").split()) for c in cs]
        key = norm_key(" ".join(texts))[:120]
        gid = seen.setdefault(key, pid) if key else pid
        cc = src.rsplit("_", 1)[-1]
        c0 = cs[0]
        ws_p.append([pid, gid, c0["poem_title"], c0["poet_ar"], c0["poem_date"] or "unknown",
                     COUNTRY.get(cc, "unknown (TODO owner)"), "recording",
                     f"Nabat-AI dataset (Mar 2026), {src}", "TODO(owner): source of the recordings",
                     "\n".join(texts), len(cs), assign_split(gid), False, COUNTRY.get(cc, ""),
                     c0["poem_date"], dl_split.get(src, "")])
        for i, (c, t) in enumerate(zip(cs, texts), 1):
            lid = f"{pid}_L{i}"
            ws_l.append([lid, pid, i, t, normalise_hemistich(t), c["text_whisper"], c["start"], c["end"]])
            ws_b.append([lid, c["genre_en"], c["genre_ar"], c["emotion_text"], c["emotion_audio"],
                         c["khaleeji_value"], c["audio_quality"], c["imagery_tags_en"], c["translation_en"]])
            all_lines.append((lid, pid, c0["poet_ar"], t))

    # the same verse in DS01 (book) and in a recording: candidate pairs, judged later by the expert
    ws_m = wb.create_sheet("dl_vs_ds01")
    ws_m.append(["line_id", "khaleeji_poet", "khaleeji_text", "ds01_id", "ds01_poet", "ds01_text", "score",
                 "same_poet"])
    if os.path.exists(a.ds01):
        d = load_workbook(a.ds01, read_only=True)
        poet = {r[0]: r[3] for r in list(d["poems"].iter_rows(values_only=True))[1:]}
        units = collections.defaultdict(dict)
        for r in list(d["hemistichs"].iter_rows(values_only=True))[1:]:
            units[(r[1], r[2])][r[3]] = r[5] or ""
        cand = []                                 # hemistichs and whole bayts, so a whole-bayt clip can match
        for (pid, b), u in units.items():
            for t, uid in ((u.get("sadr", ""), f"{pid}_{b}_S"), (u.get("ajuz", ""), f"{pid}_{b}_A"),
                           (f"{u.get('sadr', '')} {u.get('ajuz', '')}", f"{pid}_{b}")):
                if len(norm_key(t).replace(" ", "")) >= 10:
                    cand.append((uid, pid, t, grams(t)))
        index = collections.defaultdict(list)
        for i, (_, _, _, g) in enumerate(cand):
            for x in g:
                index[x].append(i)
        for lid, pid, kpoet, t in all_lines:
            g = grams(t)
            if len(g) < 8:
                continue
            hits = collections.Counter(i for x in g for i in index.get(x, ()))
            best = max(((jacc(g, cand[i][3]), i) for i, _ in hits.most_common(30)), default=(0, None))
            if best[0] >= 0.5:
                uid, dpid, dt, _ = cand[best[1]]
                dp = poet.get(dpid) or ""
                same = poet_key(kpoet) == poet_key(dp) or (poet_key(kpoet) in poet_key(dp)) or \
                    (poet_key(dp) in poet_key(kpoet))
                ws_m.append([lid, kpoet, t, uid, dp, dt, round(best[0], 3), same])
    for ws in wb.worksheets:
        ws.sheet_view.rightToLeft = True
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    wb.save(a.out)
    print(f"{len(by)} poems, {len(all_lines)} lines, {ws_m.max_row - 1} lines matching DS01 -> {a.out}")


if __name__ == "__main__":
    main()
