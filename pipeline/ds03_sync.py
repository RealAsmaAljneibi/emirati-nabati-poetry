#!/usr/bin/env python3
"""
ds03_sync.py - moves DS03 (prosody gold) between the owner's workbook and the JSONL tables in data/ds03/.

  pull    workbook -> readings.jsonl   `reading` -> source owner; `reading_suggested` -> llm_draft (marks_source is the
                                       author); `reading_status` -> status; `disputed` -> status disputed
  scan    rebuild scans.jsonl, verdicts.jsonl, hemistich_labels.jsonl, letters.jsonl, poem_analysis.jsonl, poem_labels.csv with
          the DS03-v3 engine (Expert Rules v3.2, ADR-0007: Khalili string, R1/R2/F1, asbab and awtad, baḥr templates, ṣadr with
          ṣadrs and ʿajuz with ʿajuz). All DERIVED; delete and rebuild any time.
  push    retired (3 Nov 2026): the workbook no longer receives scan columns. The review workbook is written by rescan_ds03.py.
  export  data/ds03/exports/ (next to tables/): poems_master.jsonl, lexicon_variants.json, poem_locks.json, train_seq2seq.jsonl
  all     pull, scan, push, export

Every reading is an unconfirmed draft until the owner confirms it (ruling 3): nothing is "fixed", no line is dropped for
failing to scan. Only the owner's / expert's own readings are scanned into the gold columns (owner rulings 1 and 2,
docs/expert-rulings.md); LLM drafts are scanned as drafts only. Which reading is scanned: expert confirmed > owner confirmed > expert draft > owner draft > llm_draft
> model. Readings that exist only in readings.jsonl (expert, model) survive a pull. File names follow
Emirati_Poetry_Datasets_Spec3.xlsx (DS03); readings, scans and verdicts are additions to it.

Usage: python pipeline/ds03_sync.py {pull,scan,push,export,all} [--xlsx ...] [--ds01 data/ds01/export] [--out data/ds03/tables]
"""
import re, argparse, collections, csv, datetime, difflib, json, os, shutil, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import ds03_states as st
from export_ds01 import write_jsonl
import ds03_scan_v3 as v3

XLSX = "data/ds03/owner/prosodic_emirati_pronunciation.xlsx"
SHEETS = ("train", "val", "test")
RECHECK = os.path.join(HERE, "..", "src", "emirati_poetry", "config", "owner_recheck_lines.txt")
LINKS = "data/ds01/DS01_dialogue_links.csv"
YES = {"نعم", "yes", "true", "1", "x", "y", "✓"}
RANK = {("expert", "confirmed"): 0, ("owner", "confirmed"): 1, ("expert", "draft"): 2, ("owner", "draft"): 3}
RECHECK_COL = "recheck_why"         # legacy column of the workbook (2/3 era); no longer written
EXPERT_COPY = st.EXPERT_COPY      # marks_source of a `reading` that is still his text copied in (expert_marks_to_reading.py)
EXPERT_MARKS = "expert_marks"      # the expert marks only where the harakah is in doubt: a hint, never scanned (see expert_check)
def is_expert_copy(v):
    """a `reading` that is still exactly Bu Nasser's marks (copied in, not yet edited by the owner): not her reading yet"""
    return (v.get("marks_source") or "").strip() == EXPERT_COPY and (v.get("reading") or "").strip() == (v.get("reading_expert") or "").strip()


def is_unchanged_prefill(v):
    """a `reading` that is still exactly the LLM draft pre-filled into it (owner ruling 31 Oct 2026): it stays an LLM draft until
    the owner changes the text or sets the status to confirmed"""
    reading, sug = (v.get("reading") or "").strip(), (v.get("reading_suggested") or "").strip()
    status = (v.get("reading_status") or "draft").strip().lower()
    return bool(reading) and reading == sug and (v.get("marks_source") or "").startswith("llm-fewshot") and status != "confirmed"


def has_unmarked(text):
    """True when a reading has a letter with no mark that is not sākin by default (state '?')"""
    try:
        return any(s == "?" for s, _ in st.letter_states(text))
    except ValueError:
        return False


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def read_jsonl(path):
    if not os.path.exists(path) or not os.path.getsize(path):
        return []
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def rank(r):
    if (r["source"], r["status"]) in RANK:
        return RANK[(r["source"], r["status"])]
    if r["status"] == "disputed":
        return RANK.get((r["source"], "draft"), 4 if r["source"] == "llm_draft" else 5)
    return 4 if r["source"] == "llm_draft" else 5


def chosen_readings(readings):
    best = {}
    for r in readings:
        if r["source"] == EXPERT_MARKS:
            continue
        if r["text"] and (r["hemistich_id"] not in best or rank(r) < rank(best[r["hemistich_id"]])):
            best[r["hemistich_id"]] = r
    return best


def lock_check(xlsx):
    lock = os.path.join(os.path.dirname(xlsx), "~$" + os.path.basename(xlsx))
    if os.path.exists(lock):
        raise SystemExit(f"{xlsx} is open in Excel (lock file {lock}). Save and close it, then run again.")


def backup(path, tag=""):
    os.makedirs("data/backup", exist_ok=True)
    base, ext = os.path.splitext(os.path.basename(path))
    dest = f"data/backup/{base}{tag}_{datetime.datetime.now():%Y%m%d_%H%M%S}{ext}"
    shutil.copy2(path, dest)
    return dest


def place_expert_column(ws, name="reading_expert", after="reading"):
    """Make sure the sheet has `name` (default `reading_expert`) directly after `after` (default `reading`; the owner completes the
    expert's marks next to it; `prefilled` goes after `reading_expert`).
    An existing column of that name elsewhere is moved there. Shifts cells, column widths, the filter and the validation
    ranges with it. -> the column number."""
    from copy import copy
    from openpyxl.utils import get_column_letter as L, column_index_from_string as N
    head = {c.value: c.column for c in ws[1] if c.value}
    want = head[after] + 1
    if head.get(name) == want:
        return want
    widths = {N(k): v.width for k, v in ws.column_dimensions.items() if v.width}
    values = [ws.cell(r, head[name]).value for r in range(1, ws.max_row + 1)] if name in head else None
    if name in head:
        ws.delete_cols(head[name])
        widths = {(c - 1 if c > head[name] else c): w for c, w in widths.items() if c != head[name]}
        if head[name] < want:
            want -= 1
    ws.insert_cols(want)
    for c in list(ws.column_dimensions):
        del ws.column_dimensions[c]
    for c, w in widths.items():
        ws.column_dimensions[L(c + 1 if c >= want else c)].width = w
    ws.column_dimensions[L(want)].width = 40
    src = ws.cell(1, want - 1)
    for r in range(1, ws.max_row + 1):
        cell, ref = ws.cell(r, want), ws.cell(r, want - 1)
        cell.font, cell.fill, cell.alignment, cell.border = copy(ref.font), copy(ref.fill), copy(ref.alignment), copy(ref.border)
        cell.number_format = ref.number_format
    ws.cell(1, want).value = name
    for r, v in enumerate(values or [], 1):
        if r > 1:
            ws.cell(r, want).value = v
    if ws.auto_filter.ref:
        first, last = ws.auto_filter.ref.split(":")
        col = "".join(ch for ch in last if ch.isalpha())
        ws.auto_filter.ref = f"{first}:{L(N(col) + 1)}{last[len(col):]}" if N(col) >= want else ws.auto_filter.ref
    for dv in ws.data_validations.dataValidation:
        for rng in dv.sqref.ranges:
            if rng.min_col >= want:
                rng.shift(col_shift=1)
    return want


# ------------------------------------------------------------------------------------------------ workbook rows
def workbook_rows(xlsx):
    from openpyxl import load_workbook
    wb = load_workbook(xlsx, read_only=True)
    for sheet in SHEETS:
        if sheet not in wb.sheetnames:
            continue
        rows = list(wb[sheet].iter_rows(values_only=True))
        head = list(rows[0])
        for r in rows[1:]:
            v = dict(zip(head, r))
            if v.get("hemistich_id"):
                yield sheet, v


# ------------------------------------------------------------------------------------------------ pull
def pull(xlsx, out, ds01):
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "readings.jsonl")
    old = read_jsonl(path)
    if old:
        backup(path, "_readings")
    old_by_id = {r["reading_id"]: r for r in old}
    id_map = {r["old_id"]: r["new_id"] for r in read_jsonl(os.path.join(ds01, "id_map.jsonl")) if r["new_id"]}
    known = {h["hemistich_id"] for h in read_jsonl(os.path.join(ds01, "hemistichs.jsonl"))}
    fresh, unknown = [], []
    for sheet, v in workbook_rows(xlsx):
        hid = id_map.get(v["hemistich_id"], v["hemistich_id"])
        if hid not in known:
            unknown.append(v["hemistich_id"])
            continue
        status = (v.get("reading_status") or "draft").strip().lower()
        status = status if status in ("draft", "confirmed", "disputed") else "draft"
        if str(v.get("disputed") or "").strip().lower() in YES:
            status = "disputed" if status != "confirmed" else status
        for column, source in (("reading", "owner"), ("reading_suggested", "llm_draft"), ("reading_expert", EXPERT_MARKS)):
            text = (v.get(column) or "").strip()
            if not text:
                continue
            if column == "reading_expert" and is_expert_copy(v):
                continue                  # his text already sits in `reading`, stored there as source expert
            if column == "reading" and is_unchanged_prefill(v):
                continue                  # an unchanged pre-filled draft is not hers: reading_suggested carries it as llm_draft
            author = "Bu Nasser" if source == EXPERT_MARKS else v.get("marks_source") or source
            row_status = "draft" if column == "reading_suggested" else status          # a draft stays a draft whatever the row says
            if column == "reading" and is_expert_copy(v):
                source, author, row_status = "expert", "Bu Nasser", "confirmed"      # his text as supplied: correct unless she changes it
            elif column == "reading" and (v.get("marks_source") or "").startswith("llm-fewshot"):
                author = "owner-corrected"
            rid = f"{hid}~{source}"
            fresh.append({
                "reading_id": rid, "hemistich_id": hid, "text": unicodedata.normalize("NFC", text), "source": source,
                "author_or_model": author, "status": row_status, "owner_note": v.get("owner_note"),
                "expert_note": v.get("expert_note"),
                "created_at": old_by_id.get(rid, {}).get("created_at") or now()})
    mine = {r["reading_id"] for r in fresh}
    kept = [r for r in old if r["reading_id"] not in mine and r["source"] not in ("owner", "llm_draft", EXPERT_MARKS)
            and not (r["source"] == "expert" and r.get("author_or_model") == "Bu Nasser")]    # his workbook copy is rebuilt each pull
    rows = sorted(fresh + kept, key=lambda r: r["reading_id"])
    write_jsonl(path, rows)
    c = collections.Counter((r["source"], r["status"]) for r in rows)
    print(f"pull: {len(rows)} readings {dict(c)}" + (f"; {len(unknown)} workbook rows not in DS01: {unknown[:5]}" if unknown else ""))
    return rows


# ------------------------------------------------------------------------------------------------ reading <-> book
def letter_map(original, reading):
    """{index in the reading: index in original_text} for every pronounced letter that has a counterpart in the book
    (same alignment as pipeline/ds03_states.align: fewer edits of the two alif / yaa readings of ى wins)."""
    o, r = st.skeleton(original), st.skeleton(unicodedata.normalize("NFC", reading or ""))
    best = None
    for eq in (st._EQ_AS_ALIF, st._EQ_AS_YA):
        sm = difflib.SequenceMatcher(None, [c.translate(eq) for c, _ in o], [c.translate(eq) for c, _ in r], autojunk=False)
        ops = sm.get_opcodes()
        n = sum(1 for t, *_ in ops if t != "equal")
        if best is None or n < best[0]:
            best = (n, ops)
    mapping = {}
    for tag, i1, i2, j1, j2 in best[1]:
        if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
            for k in range(i2 - i1):
                mapping[r[j1 + k][1]] = o[i1 + k][1]
    return mapping


def original_span(original, reading, reading_span):
    """a [start, end) span in the reading -> the [start, end) span of the same letters in original_text, or None."""
    m = letter_map(original, reading)
    hit = [m[i] for i in range(*reading_span) if i in m]
    return [min(hit), max(hit) + 1] if hit else None


# ------------------------------------------------------------------------------------------------ scan
def load_corpus(ds01):
    hem = {h["hemistich_id"]: h for h in read_jsonl(os.path.join(ds01, "hemistichs.jsonl"))}
    poems = {p["poem_id"]: p for p in read_jsonl(os.path.join(ds01, "poems.jsonl"))}
    return hem, poems


def recheck_ids():
    return {l.strip() for l in open(RECHECK, encoding="utf-8") if l.strip() and not l.startswith("#")}


IGNORED = {"ـ"} | set("\"“”„‟«»‹›'‘’")
_BASE = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي"})


def marked_letters(text):
    """[(base letter, frozenset of its marks)] for every letter of a reading (spaces, tatweel and quotes skipped)."""
    out = []
    for ch in unicodedata.normalize("NFC", text or ""):
        if unicodedata.combining(ch):
            if out:
                out[-1][1].add(ch)
        elif not ch.isspace() and ch not in IGNORED:
            out.append((ch.translate(_BASE), set(), ch))
    return [(b, frozenset(m), orig) for b, m, orig in out]


def expert_check(owner_text, expert_text):
    """Where the expert wrote a mark and the owner's reading of the same letter has a different mark or none:
    -> {"differ": n, "owner_unmarked": n, "agree": n, "at": [letter positions in the owner's reading]}. Letters the expert
    left unmarked are not compared (his convention: only a doubtful harakah is written)."""
    o, e = marked_letters(owner_text), marked_letters(expert_text)
    sm = difflib.SequenceMatcher(None, [x[0] for x in o], [x[0] for x in e], autojunk=False)
    res = {"differ": 0, "owner_unmarked": 0, "agree": 0, "at": []}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            continue
        for k in range(i2 - i1):
            em, om = e[j1 + k][1], o[i1 + k][1]
            if not em:
                continue
            if not om:
                res["owner_unmarked"] += 1
            elif om != em:
                res["differ"] += 1
            else:
                res["agree"] += 1
                continue
            res["at"].append(i1 + k)
    return res


def is_gold(r):
    """Rule 1 (owner, 30 Oct 2026): only the owner's / expert's own tashkeel reaches the gold columns. An LLM draft
    (reading_suggested) or a model reading is scanned into separate, labelled draft columns."""
    return r["source"] not in ("llm_draft", "model", EXPERT_MARKS)


def scan_all(out, ds01):
    """DS03-v3 scan (pipeline/ds03_scan_v3.py): owner and expert readings only; LLM drafts and Bu Nasser's partial marks are not scanned."""
    hem, poems = load_corpus(ds01)
    readings = read_jsonl(os.path.join(out, "readings.jsonl"))
    chosen = chosen_readings([r for r in readings if is_gold(r)])
    anchors, bad = v3.load_anchors()
    if bad:
        print("anchors: unknown taf'ila labels, rows skipped:", bad)
    results = v3.scan_poems(chosen, hem, poems, recheck_ids(), anchors)
    links = {}
    scans, verdicts, poem_rows = v3.write_tables(out, hem, poems, results, links)
    checks = []
    expert = {r["hemistich_id"]: r for r in readings if r["source"] == EXPERT_MARKS and r["text"]}
    for hid, e in sorted(expert.items()):
        o = chosen.get(hid)
        checks.append({"hemistich_id": hid, "reading_id": e["reading_id"], "owner_reading_id": o["reading_id"] if o else None,
                       **(expert_check(o["text"], e["text"]) if o else {"differ": None, "owner_unmarked": None, "agree": None, "at": []})})
    write_jsonl(os.path.join(out, "expert_check.jsonl"), checks)
    strict = sum(1 for v in verdicts if v["fit_strict"])
    lic = sum(1 for v in verdicts if v["fit_with_licences"])
    print(f"scan (DS03-v3): {len(verdicts)} owner readings scanned in {len(poem_rows)} poems; strict fit (v3 only) {strict}, "
          f"fit with the allowed licences {lic}; {sum(1 for v in verdicts if v['status'] == 'review')} lines for review")
    return scans, verdicts, poem_rows


# ------------------------------------------------------------------------------------------------ push
def push(xlsx, out, ds01):
    """Retired (ADR-0007, 3 Nov 2026): the owner's workbook no longer receives scan columns (rule zero). Columns written by the
    2s/3s scan stay as they are, as history. The review workbook is written by pipeline/rescan_ds03.py."""
    print("push: retired - the workbook is not written; see data/reports/rescan_*/ for the review workbook")


# ------------------------------------------------------------------------------------------------ export
_SHADDA = re.compile("([\u0621-\u064a])([\u064b-\u0650\u0652\u0670]*)\u0651([\u064b-\u0650\u0652\u0670]*)")


def split_shadda(text):
    """Owner 31 Oct 2026 (rule F): a doubled letter is written as two letters, first sākin, second with its vowel.
    Older lines typed with a shadda stay as typed in the workbook; the training export normalises them to this form."""
    return _SHADDA.sub(lambda m: m.group(1) + "\u0652" + m.group(1) + ((m.group(2) + m.group(3)) or "\u0652"), text)


def _num(x):
    try:
        return float(x) if x not in (None, "") and "." in str(x) else int(x) if x not in (None, "") else None
    except ValueError:
        return None


def export(out, ds01, include_drafts=False):
    hem, poems = load_corpus(ds01)
    readings = read_jsonl(os.path.join(out, "readings.jsonl"))
    scans = {r["reading_id"]: r for r in read_jsonl(os.path.join(out, "scans.jsonl"))}
    chosen = chosen_readings(readings)
    labels = {r["poem_id"]: r for r in csv.DictReader(open(os.path.join(out, "poem_labels.csv"), encoding="utf-8"))} \
        if os.path.exists(os.path.join(out, "poem_labels.csv")) else {}
    links = {}
    if os.path.exists(LINKS):
        for l in csv.DictReader(open(LINKS, encoding="utf-8")):
            links[l["poem_id"]] = {k: l[k] or None for k in ("exchange_type", "relationship", "reply_to_poem_id",
                                                              "emulates_poem_id", "thread_id", "addressee", "follow_up_of_poem_id")}
    ex = os.path.join(os.path.dirname(os.path.normpath(out)), "exports")      # data/ds03/exports, next to tables/
    os.makedirs(ex, exist_ok=True)
    confirmed = [r for r in readings if r["status"] == "confirmed" and r["text"] and r["source"] != EXPERT_MARKS
                 and not (r["source"] == "expert" and has_unmarked(r["text"]))]      # his unmarked letters have no state yet
    use = confirmed if not include_drafts else [r for r in readings if r["text"] and r["source"] != EXPERT_MARKS]

    # lexicon variants + poem locks (confirmed readings only)
    variants = collections.defaultdict(lambda: collections.defaultdict(list))
    per_poem = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for r in sorted(use, key=lambda r: rank(r)):
        h = hem.get(r["hemistich_id"])
        if not h:
            continue
        for w, s in st.word_pairs(h["original_text"], r["text"]):
            variants[w][s].append(r["hemistich_id"])
        o, sp = h["original_text"].split(), r["text"].split()
        if len(o) == len(sp):
            for a, b in zip(o, sp):
                per_poem[h["poem_id"]][a][b] += 1
    lex = {w: {"readings": {s: {"count": len(ids), "hemistich_ids": ids} for s, ids in v.items()}}
           for w, v in variants.items() if len(v) > 1}
    locks = {}
    for pid, words in per_poem.items():
        chosen_words = {w: c.most_common(1)[0][0] for w, c in words.items() if sum(c.values()) > 1}
        if chosen_words:
            locks[pid] = chosen_words
    json.dump(lex, open(os.path.join(ex, "lexicon_variants.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(locks, open(os.path.join(ex, "poem_locks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # poems_master: guideline 5.2 shape + meter / qafiya / exchange fields
    by_poem = collections.defaultdict(lambda: collections.defaultdict(dict))
    for h in hem.values():
        by_poem[h["poem_id"]][h["bayt_no"]][h["position"]] = h

    def unit(h):
        r = chosen.get(h["hemistich_id"]) if h else None
        s = scans.get(r["reading_id"]) if r else None
        return {"raw_book_text": h["original_text"], "vocalized_emirati_text": r["text"] if r else None,
                "reading_status": r["status"] if r else None, "khalili": s and s["khalili"],
                "khalili_divided": s and s.get("khalili_divided"), "syllabic": s and s.get("khalili_syllabic"),
                "division_origin": s and (s.get("division") or {}).get("origin"),
                "units": s and s["units_ar"], "mapped_tafilat": s and [t["label"] for t in s["tafilat"]],
                "wazn": s and s["verdict"]["wazn"], "disambiguation_notes": ""}

    master = []
    for pid, p in poems.items():
        lab = labels.get(pid)
        verses = []
        for n, parts in sorted(by_poem[pid].items()):
            if "mashtour" in parts:
                verses.append({"bayt_number": n, "is_mashtour_full_bayt": True, "sadr": unit(parts["mashtour"]), "ajuz": None})
            else:
                verses.append({"bayt_number": n, "is_mashtour_full_bayt": False, "sadr": unit(parts.get("sadr")),
                               "ajuz": unit(parts.get("ajuz"))})
        master.append({
            "poem_id": pid, "poet": p["poet"], "source_book": p["book_id"], "source_ref": p["source_ref"],
            "split": p["split"], "group_id": p["group_id"], "verse_structure": p["verse_structure"],
            "meter_classification": {"bahr": (lab or {}).get("bahr") or None, "bahr_expert": (lab or {}).get("bahr_expert") or None,
                                     "alternatives": (lab or {}).get("alternatives") or None,
                                     "meter_category": (lab or {}).get("meter_category") or None,
                                     "tarooq_sadr": (lab or {}).get("tarooq_sadr") or None, "tarooq_ajuz": (lab or {}).get("tarooq_ajuz") or None,
                                     "bayt_form": (lab or {}).get("bayt_form") or None,
                                     "reference_sadr": (lab or {}).get("reference_sadr") or None,
                                     "reference_ajuz": (lab or {}).get("reference_ajuz") or None,
                                     "reference_line": (lab or {}).get("reference_line") or None,
                                     "reference_sadr_syllabic": (lab or {}).get("reference_sadr_syllabic") or None,
                                     "reference_ajuz_syllabic": (lab or {}).get("reference_ajuz_syllabic") or None,
                                     "reference_line_syllabic": (lab or {}).get("reference_line_syllabic") or None,
                                     "reference_sadr_divided": (lab or {}).get("reference_sadr_divided") or None,
                                     "reference_ajuz_divided": (lab or {}).get("reference_ajuz_divided") or None,
                                     "reference_line_divided": (lab or {}).get("reference_line_divided") or None,
                                     "origin": "engine", "status": "draft"},
            "qafiya": {"rhyme_structure": (lab or {}).get("rhyme_structure") or None, "poem_kind": (lab or {}).get("poem_kind") or None,
                       "origin": "engine", "status": "draft"},
            "balance": {"pct_lines": _num((lab or {}).get("balance_pct_lines")), "pct_bayts": _num((lab or {}).get("balance_pct_bayts")),
                        "bayts": _num((lab or {}).get("bayts")), "bayts_clean": _num((lab or {}).get("bayts_clean")),
                        "broken_bayts": [int(x) for x in ((lab or {}).get("broken_bayts") or "").split()], "band": (lab or {}).get("balance_band") or None,
                        "origin": "engine", "status": "draft"},
            "exchange": links.get(pid),
            "poem_dialect_profile": {"locked_lexical_choices": locks.get(pid, {})},
            "verses": verses})
    write_jsonl(os.path.join(ex, "poems_master.jsonl"), master)

    # train_seq2seq: input = raw line + raw neighbouring lines; target = the reading only. No blueprint, meter, locks
    # or sub_dialect in the input (they would teach the model to pick readings that scan and hide real kasr).
    order = collections.defaultdict(list)
    for h in sorted(hem.values(), key=lambda h: (h["poem_id"], h["bayt_no"], h["position"] != "sadr")):
        order[h["poem_id"]].append(h["hemistich_id"])
    rows = []
    target = {}
    for r in sorted(use, key=lambda r: -rank(r)):
        target[r["hemistich_id"]] = r
    for pid, ids in order.items():
        for k, hid in enumerate(ids):
            r = target.get(hid)
            if not r:
                continue
            rows.append({"hemistich_id": hid, "input_line": hem[hid]["original_text"],
                         "context_before": [hem[i]["original_text"] for i in ids[max(0, k - 2):k]],
                         "context_after": [hem[i]["original_text"] for i in ids[k + 1:k + 3]],
                         "target": split_shadda(r["text"]), "reading_status": r["status"]})
    write_jsonl(os.path.join(ex, "train_seq2seq.jsonl"), rows)
    print(f"export: {len(master)} poems; {len(lex)} words with more than one confirmed reading; locks for {len(locks)} poems; "
          f"{len(rows)} training rows from {'all' if include_drafts else 'confirmed'} readings ({len(confirmed)} confirmed readings)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("pull", "scan", "push", "export", "all"))
    ap.add_argument("--xlsx", default=XLSX)
    ap.add_argument("--ds01", default="data/ds01/export")
    ap.add_argument("--out", default="data/ds03/tables")
    ap.add_argument("--include-drafts", action="store_true", help="export: also use unconfirmed readings (inspection only)")
    a = ap.parse_args()
    if a.command in ("pull", "all"):
        pull(a.xlsx, a.out, a.ds01)
    if a.command in ("scan", "all"):
        scan_all(a.out, a.ds01)
    if a.command in ("push", "all"):
        push(a.xlsx, a.out, a.ds01)
    if a.command in ("export", "all"):
        export(a.out, a.ds01, a.include_drafts)


if __name__ == "__main__":
    main()
