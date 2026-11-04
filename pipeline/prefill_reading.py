#!/usr/bin/env python3
"""
prefill_reading.py - draft the `reading` column with a few-shot model, for the owner to review (never gold).

The model only re-writes a given line as it is pronounced, with marks; it never writes a line of its own. By default the
model is Claude Code itself, in the session: `prepare` writes the prompt and the batches, the session writes one
result file per batch, `apply` validates it and fills `reading_suggested`. No API is called by this script.

  prepare  --sheet train|val   write data/ds03/prefill/prompt.md and batch_NN.json (<= 20 rows each)
  apply    result_NN.json ...  validate and write `reading_suggested` (+ marks_source, reading_status = draft)
  fill                         copy reading_suggested into the EMPTY `reading` cells of train and val (owner ruling 31 Oct 2026):
                               marks_source = llm-fewshot:<model>, reading_status = draft, prefilled = yes; test is never filled
  sync                         marks_source after the owner has reviewed: llm-fewshot:<model> (unchanged) | owner-corrected (changed)
  measure                      edit distance between reading_suggested and the owner's final reading
                               -> results/prefill_edit_rates.csv

Rules (docs/prompts/prefill_reading_prompt.md):
  - a typed `reading` is never overwritten (hand transcription has priority); test-split rows are refused with a hard error (hand-marked only, so LLM bias does
    not leak into the gold used for the LLM baseline);
  - a result row is rejected when it has more words than its input plus 2, a second line, a character the checker
    forbids, a consonant without a mark, or (marks-only) letters that differ from the owner's letters;
  - a full-mode row with more changes than the most in any example is written but flagged.
Close Excel first (the workbook is backed up before every write).
"""
import argparse
import csv
import datetime
import difflib
import json
import os
import shutil
import sys
import unicodedata

from openpyxl import load_workbook

import check_reading_conventions as chk
import ds03_states as d

XLSX = "data/ds03/owner/prosodic_emirati_pronunciation.xlsx"
DS01 = "data/ds01/DS01_poems.xlsx"
OUT = "data/ds03/prefill"
CONVENTIONS = "docs/conventions/reading-marking.md"
MODEL = "claude-sonnet-5-5"
BATCH = 20
EXTRA_WORDS = 2
SHEETS_OK = ("val", "train")


def split_of_poems():
    ws = load_workbook(DS01, read_only=True)["poems"]
    rows = list(ws.values)
    h = {n: i for i, n in enumerate(rows[0])}
    return {r[h["poem_id"]]: r[h["split"]] for r in rows[1:]}


def read_sheet(ws):
    head = [c.value for c in ws[1]]
    col = {h: i for i, h in enumerate(head)}
    rows = []
    for r in ws.iter_rows(min_row=2):
        v = {h: r[i].value for h, i in col.items()}
        if v.get("hemistich_id"):
            v["_row"] = r
            rows.append(v)
    return col, rows


def has_marks(text):
    return any(ch in d.MARKS for ch in unicodedata.normalize("NFC", text or ""))


def letters(text):
    return "".join(ch for ch in unicodedata.normalize("NFC", text or "") if ch in d.LETTERS)


def lock_check(xlsx):
    lock = os.path.join(os.path.dirname(xlsx), "~$" + os.path.basename(xlsx))
    if os.path.exists(lock):
        raise SystemExit(f"{xlsx} is open in Excel (lock file {lock}). Save and close it, then run again.")


def backup(xlsx):
    os.makedirs("data/backup", exist_ok=True)
    shutil.copy2(xlsx, f"data/backup/{os.path.basename(xlsx)[:-5]}_{datetime.datetime.now():%Y%m%d_%H%M%S}.xlsx")


def examples(wb):
    """the owner's hand-marked rows that pass the checker: the standard the model learns from"""
    out = []
    for name in wb.sheetnames:
        if name not in d.SHEETS:
            continue
        _, rows = read_sheet(wb[name])
        out += [(v["original_text"], v["reading"]) for v in rows
                if v.get("marks_source") == "hand" and (v.get("reading") or "").strip() and not chk.check(v["reading"])]
    return out[:20]


def max_changes(exs):
    return max((len(d.align(o, r)) for o, r in exs), default=0)


def prepare(a):
    if a.sheet == "test":
        raise SystemExit("REFUSED: test rows are marked by hand only (LLM bias must not leak into the gold).")
    if a.sheet not in SHEETS_OK:
        raise SystemExit(f"sheet must be one of {SHEETS_OK}")
    wb = load_workbook(a.xlsx)
    split = split_of_poems()
    exs = examples(wb)
    if not exs:
        raise SystemExit("no hand-marked example rows (marks_source = hand) pass the checker yet")
    todo = []
    for v in read_sheet(wb[a.sheet])[1]:
        if split.get(v["poem_id"]) == "test":
            raise SystemExit(f"REFUSED: {v['poem_id']} is a test-split poem.")
        if (v.get("reading_suggested") or "").strip():
            continue
        reading = (v.get("reading") or "").strip()
        if not reading:
            todo.append({"hemistich_id": v["hemistich_id"], "mode": "full", "original_text": v["original_text"]})
        elif not has_marks(reading):
            todo.append({"hemistich_id": v["hemistich_id"], "mode": "marks-only", "original_text": v["original_text"],
                         "typed_letters": reading})
    if a.gold_only:                       # only the poems the gold allocation counts (config/ds03_gold_allocation.tsv)
        import apply_gold_allocation as alloc
        gold = {r["poem_id"] for r in alloc.read_allocation()}
        have = {v["hemistich_id"]: v["poem_id"] for v in read_sheet(wb[a.sheet])[1]}
        todo = [t for t in todo if have[t["hemistich_id"]] in gold]
    todo = todo[:a.limit] if a.limit else todo
    os.makedirs(OUT, exist_ok=True)
    conventions = open(CONVENTIONS, encoding="utf-8").read()
    lines = ["# Task: write the pronounced form of each given line, with marks",
             "",
             "You only re-write the given line as it is pronounced in the Emirati dialect, with the owner's marks. You never write a line "
             "of your own, never add words, never add a line. Output one JSON object {\"hemistich_id\": \"reading\"} with exactly the "
             "ids of the batch, and nothing else.",
             "",
             "- mode `full`: `reading` is empty; propose the pronounced form from `original_text`.",
             "- mode `marks-only`: the owner typed the pronounced letters (`typed_letters`); add marks only, keep the letters exactly.",
             "- The owner's examples below are the standard, deliberate in every choice. Copy their pattern.",
             "",
             "## Conventions", "", conventions, "", "## The owner's examples (original_text -> reading)", ""]
    lines += [f"{o}  ->  {r}" for o, r in exs]
    open(os.path.join(OUT, "prompt.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    for n, i in enumerate(range(0, len(todo), BATCH), 1):
        json.dump(todo[i:i + BATCH], open(os.path.join(OUT, f"batch_{n:02d}.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    json.dump({"max_changes": max_changes(exs), "n_examples": len(exs)},
              open(os.path.join(OUT, "meta.json"), "w"))
    print(f"{len(todo)} rows of {a.sheet} in {-(-len(todo) // BATCH)} batch(es); {len(exs)} examples "
          f"(most changes in an example: {max_changes(exs)}) -> {OUT}/prompt.md")


def validate(row, out, limit):
    """-> (reject reason or None, warning or None)"""
    if not isinstance(out, str) or "\n" in out:
        return "not a single line", None
    src = row["original_text"]
    if len(out.split()) > len(src.split()) + EXTRA_WORDS:
        return "more words than the input + 2 (verse-leak guard)", None
    problems = chk.check(out)
    if problems:
        return "convention checker: " + "; ".join(problems), None
    if row["mode"] == "marks-only":
        if letters(out) != letters(row["typed_letters"]):
            return "letters differ from the owner's letters", None
        return None, None
    n = len(d.align(src, out))
    return None, (f"{n} changes against the book, more than the most in an example ({limit})" if n > limit else None)


def apply(a):
    meta = json.load(open(os.path.join(OUT, "meta.json")))
    wb = load_workbook(a.xlsx)
    lock_check(a.xlsx)
    split = split_of_poems()
    sheets = {n: read_sheet(wb[n]) for n in SHEETS_OK if n in wb.sheetnames}
    by_id = {v["hemistich_id"]: (n, col, v) for n, (col, rows) in sheets.items() for v in rows}
    flags, written = [], 0
    for res_path in a.results:
        batch_path = res_path.replace("result_", "batch_")
        batch = {r["hemistich_id"]: r for r in json.load(open(batch_path, encoding="utf-8"))}
        result = json.load(open(res_path, encoding="utf-8"))
        for hid in sorted(set(result) - set(batch)):
            flags.append((hid, "REJECTED", "id not in the batch"))
        for hid, row in batch.items():
            sheet, col, v = by_id[hid]
            if sheet == "test" or split.get(v["poem_id"]) == "test":
                raise SystemExit("REFUSED: test-split row")
            if hid not in result:
                flags.append((hid, "REJECTED", "missing from the result"))
                continue
            bad, warn = validate(row, result[hid], meta["max_changes"])
            if bad:
                flags.append((hid, "REJECTED", bad))
                continue
            if warn:
                flags.append((hid, "WARNING", warn))
            r = v["_row"]
            r[col["reading_suggested"]].value = result[hid]
            if not (v.get("reading") or "").strip():
                r[col["marks_source"]].value = f"llm-fewshot:{a.model}"
            r[col["reading_status"]].value = "draft"
            written += 1
    backup(a.xlsx)
    wb.save(a.xlsx)
    with open(os.path.join(OUT, "flags.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hemistich_id", "level", "reason"])
        w.writerows(flags)
    print(f"{written} suggestions written; {sum(1 for f in flags if f[1] == 'REJECTED')} rejected, "
          f"{sum(1 for f in flags if f[1] == 'WARNING')} warnings -> {OUT}/flags.csv")
    for f in flags:
        print("  ", *f)


def sync(a):
    lock_check(a.xlsx)
    wb = load_workbook(a.xlsx)
    n = 0
    for name in d.SHEETS:
        if name not in wb.sheetnames:
            continue
        col, rows = read_sheet(wb[name])
        for v in rows:
            reading, sug = (v.get("reading") or "").strip(), (v.get("reading_suggested") or "").strip()
            if not reading or not sug:
                continue
            if reading == (v.get("reading_expert") or "").strip():
                continue                      # still Bu Nasser's marks copied in (expert_marks_to_reading.py): not hand-typed
            src = v.get("marks_source") or ""
            if src == "owner-corrected" or not src.startswith("llm-fewshot"):
                continue
            model = src.split(":", 1)[1].split("+", 1)[0] if src.startswith("llm-fewshot:") else a.model
            new = f"llm-fewshot:{model}" if reading == sug else "owner-corrected"
            if new != src:
                v["_row"][col["marks_source"]].value = new
                n += 1
    backup(a.xlsx)
    wb.save(a.xlsx)
    print(f"marks_source updated on {n} rows")


def fill(a):
    """reading_suggested -> `reading` where `reading` is empty (train and val only). Back up first; lock check; refuses test.
    Compares every cell that had text with the backup afterwards: none may have changed."""
    import ds03_sync as sy
    lock_check(a.xlsx)
    backup(a.xlsx)
    before = {}
    wb = load_workbook(a.xlsx)
    for name in ("train", "val", "test"):
        sy.place_expert_column(wb[name])
        sy.place_expert_column(wb[name], "prefilled", "reading_expert")
        col, rows = read_sheet(wb[name])
        before[name] = {v["hemistich_id"]: (v.get("reading") or "") for v in rows}
        filled = 0
        for v in rows:
            r = v["_row"]
            if name != "test" and not (v.get("reading") or "").strip() and (v.get("reading_suggested") or "").strip():
                src = v.get("marks_source") or ""
                r[col["reading"]].value = v["reading_suggested"]
                r[col["marks_source"]].value = src if src.startswith("llm-fewshot") else f"llm-fewshot:{a.model}"
                r[col["reading_status"]].value = "draft"
                filled += 1
            elif v.get("marks_source") == "bu-nasser-marks":
                r[col["reading_status"]].value = "confirmed"          # his text as supplied: correct unless the owner changes it
            now = {k: (r[col[k]].value or "") for k in ("reading", "reading_suggested", "marks_source", "reading_status")}
            r[col["prefilled"]].value = "yes" if sy.is_unchanged_prefill(now) else "no"
        print(f"{name}: {filled} cells pre-filled" + (" (test is never pre-filled)" if name == "test" else ""))
    import load_expert_marks as lem
    lem.fix_poem_formulas(wb)
    wb.save(a.xlsx)
    after = load_workbook(a.xlsx, read_only=True)
    changed = 0
    for name in ("train", "val", "test"):
        rows = list(after[name].iter_rows(values_only=True))
        h = rows[0].index("reading"), rows[0].index("hemistich_id")
        for r in rows[1:]:
            old = before[name].get(r[h[1]])
            if old and old != (r[h[0]] or ""):
                changed += 1
    print(f"typed cells compared with the backup: {sum(1 for n in before for t in before[n].values() if t)}; changed: {changed}")
    if changed:
        raise SystemExit("A typed cell changed: restore the backup in data/backup/")


def levenshtein(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def edit_split(sug, final):
    """letter edits and mark edits between a suggestion and the owner's final reading"""
    us, uf = d.units(sug), d.units(final)
    ls, lf = [u[0] for u in us], [u[0] for u in uf]
    letter = marks = 0
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ls, lf, autojunk=False).get_opcodes():
        if tag == "equal":
            marks += sum(us[i1 + k][1] != uf[j1 + k][1] for k in range(i2 - i1))
        else:
            letter += max(i2 - i1, j2 - j1)
    return letter, marks, len(lf)


def measure(a):
    wb = load_workbook(a.xlsx, read_only=True)
    out = []
    for name in d.SHEETS:
        if name not in wb.sheetnames:
            continue
        rows = list(wb[name].values)
        h = {n: i for i, n in enumerate(rows[0])}
        for r in rows[1:]:
            sug, final = (r[h["reading_suggested"]] or "").strip(), (r[h["reading"]] or "").strip()
            if sug and final:
                le, me, n = edit_split(sug, final)
                out.append([r[h["hemistich_id"]], name, n, le, me, levenshtein(unicodedata.normalize("NFC", sug),
                            unicodedata.normalize("NFC", final)), sug == final])
    os.makedirs("results", exist_ok=True)
    with open("results/prefill_edit_rates.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hemistich_id", "sheet", "letters_in_final", "letter_edits", "mark_edits", "char_edit_distance", "exact_match"])
        w.writerows(out)
    if out:
        t = lambda k: sum(r[k] for r in out)
        print(f"{len(out)} rows compared: exact {sum(r[6] for r in out)}, letter edits {t(3)}, mark edits {t(4)}, "
              f"over {t(2)} letters -> results/prefill_edit_rates.csv")
    else:
        print("no row has both a suggestion and the owner's reading yet")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", default=XLSX)
    ap.add_argument("--model", default=MODEL)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare"); p.add_argument("--sheet", required=True); p.add_argument("--limit", type=int)
    p.add_argument("--gold-only", action="store_true", help="only the poems of the gold allocation")
    sub.add_parser("fill")
    p = sub.add_parser("apply"); p.add_argument("results", nargs="+")
    sub.add_parser("sync"); sub.add_parser("measure")
    a = ap.parse_args()
    {"prepare": prepare, "apply": apply, "sync": sync, "measure": measure, "fill": fill}[a.cmd](a)
