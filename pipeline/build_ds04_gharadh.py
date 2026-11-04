#!/usr/bin/env python3
"""
build_ds04_gharadh.py — DS04 gharadh taxonomy + labels, from the books' own sections

Does NOT invent a gharadh taxonomy. It reads the "Section" columns already
hand-curated in docs/knowledge/Poem_Counts_by_Book.xlsx (one row per book, one
sheet per source) — these are the books' own printed section headers — and
joins them onto data/ds01/DS01_poems.xlsx poem_ids by title.

Two different axes show up in the source books; kept separate, not merged:
  - "gharadh"         : topical/thematic sections (e.g. الغزل, الوطنيات, الشكوى).
                        Present in Tannaf (BK-006) and Bin Mitrif (BK-007).
  - Zayed vol.2 (BK-001)'s Heading-1 sections (خاصة / مشاكاة / مردّة / مجاراة) are NOT gharadh: since ADR-0002
                        (29 Oct 2026) the exchange types are a link_type on the group. Their section labels go to
                        data/ds01/DS01_sections.csv (read by build_dialogue_links.py), not to the DS04 files.
  - "textual_status"  : manuscript/completeness status, NOT a topic genre.
                        Present in Al-Majidi (BK-005). Included per request, but
                        flagged — see docs/decisions note in the README this writes.

Al-Majidi (BK-005) has no topical gharadh in the source material; its "sections"
describe manuscript comparison / completeness, so its poems get axis
"textual_status" and gharadh_taxonomy_id is left TODO(expert).

Matching:
  - BK-001 (zayed):  exact, normalised-title match (matches 224/227; see review CSV)
  - BK-007 (mitrif):  fuzzy title match, cutoff 0.6 (matches 127/127)
  - BK-005 (majidi):  exact, normalised-title match (numbered titles like
                       "القصيدة الأولى" repeat across sections in the source sheet,
                       so this is matched by section row order instead)
  - BK-006 (tannaf):  fuzzy title match, cutoff 0.6 — OCR noise means this book's
                       titles are less reliable; unmatched rows are left for
                       manual review, not guessed.

Outputs (data/processed/, git-ignored — see RIGHTS.md):
  DS04_gharadh_taxonomy.csv : one row per raw section label found in the books
  DS04_gharadh_labels.csv   : one row per DS01 poem_id, with its matched section
  DS04_gharadh_unmatched.csv: Poem_Counts_by_Book rows that could not be matched
                             to a DS01 poem_id — needs manual review, not a bug
                             necessarily (could be a poem dropped/merged during
                             extraction; check against the `review` sheet too).
"""
import csv
import difflib
import re
import unicodedata

import openpyxl

DS01_PATH = "data/ds01/DS01_poems.xlsx"
COUNTS_PATH = "docs/knowledge/Poem_Counts_by_Book.xlsx"
SYNONYMS = "docs/knowledge/gharadh_synonyms.csv"   # raw heading -> canonical gharadh (TODO(expert))
OUT_TAXONOMY = "data/ds04/DS04_gharadh_taxonomy.csv"
OUT_LABELS = "data/ds04/DS04_gharadh_labels.csv"
OUT_UNMATCHED = "data/ds04/DS04_gharadh_unmatched.csv"
OUT_SECTIONS = "data/ds01/DS01_sections.csv"      # BK-001 exchange sections, outside the gharadh taxonomy

# sheet -> (prefix, ref, axis, title_col, match_mode)
BOOKS = [
    ("Zayed vol2", "ZAY", "BK-001", "exchange_type", 2, "exact"),
    ("Bin Mitrif", "MIT", "BK-007", "gharadh", 3, "fuzzy"),
    ("Tannaf", "TAN", "BK-006", "gharadh", 3, "fuzzy"),
    ("Al-Majidi (BK-005)", "MAJ", "BK-005", "textual_status", 2, "order"),
]


def norm(s):
    if not s:
        return ""
    s = unicodedata.normalize("NFKC", str(s))
    s = re.sub(r"[ً-ٰٟـ]", "", s)
    s = re.sub("[إأآا]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    return re.sub(r"[^ء-ي]", "", s)


def main():
    wb_ds01 = openpyxl.load_workbook(DS01_PATH, data_only=True)
    wb_counts = openpyxl.load_workbook(COUNTS_PATH, data_only=True)
    ds01_rows = list(wb_ds01["poems"].iter_rows(values_only=True))[1:]

    taxonomy = {}  # raw_label -> dict(axis, ref, poem_count, taxonomy_id)
    labels = []  # rows for DS04_gharadh_labels.csv
    sections = []  # BK-001 exchange sections (DS01_sections.csv)
    unmatched = []  # rows for DS04_gharadh_unmatched.csv
    tid_counter = 0

    for sheet, prefix, ref, axis, title_col, mode in BOOKS:
        ds01_items = [(norm(r[2]), r[0]) for r in ds01_rows if r[0].startswith(prefix)]
        ds01_by_norm = {}
        for nt, pid in ds01_items:
            ds01_by_norm.setdefault(nt, []).append(pid)
        used_pids = set()

        pc_rows = list(wb_counts[sheet].iter_rows(values_only=True))[1:]
        for i, r in enumerate(pc_rows):
            raw_section = r[1]
            if not raw_section:
                continue
            if mode == "order" and r[0] is None:
                continue  # Al-Majidi ch.2 cross-reference notes, not individually counted poems
            title = r[title_col]

            pid = None
            if mode == "exact":
                cands = [p for p in ds01_by_norm.get(norm(title), []) if p not in used_pids]
                pid = cands[0] if cands else None
            elif mode == "fuzzy":
                pool = [nt for nt, pids in ds01_by_norm.items() if any(p not in used_pids for p in pids)]
                best = difflib.get_close_matches(norm(title), pool, n=1, cutoff=0.6)
                if best:
                    cands = [p for p in ds01_by_norm[best[0]] if p not in used_pids]
                    pid = cands[0] if cands else None
            elif mode == "order":
                # Al-Majidi titles repeat ("القصيدة الأولى" etc. under each section) —
                # match by position among not-yet-used MAJ poem_ids instead.
                remaining = [p for _, p in ds01_items if p not in used_pids]
                pid = remaining[0] if remaining else None

            if axis == "exchange_type":                      # ADR-0002: not a gharadh label
                if pid:
                    used_pids.add(pid)
                    sections.append(dict(poem_id=pid, source_ref=ref, raw_section=raw_section, match_method=mode))
                else:
                    unmatched.append(dict(source_ref=ref, row_num=i + 1, raw_section=raw_section, title=title,
                                          reason="no DS01 poem_id matched"))
                continue
            key = (ref, raw_section)
            if key not in taxonomy:
                tid_counter += 1
                taxonomy[key] = dict(
                    taxonomy_id=f"GHARADH-{tid_counter:03d}",
                    axis=axis,
                    ref=ref,
                    raw_label=raw_section,
                    poem_count=0,
                )
            taxonomy[key]["poem_count"] += 1

            if pid:
                used_pids.add(pid)
                labels.append(dict(
                    poem_id=pid,
                    source_ref=ref,
                    axis=axis,
                    raw_section=raw_section,
                    taxonomy_id=taxonomy[key]["taxonomy_id"],
                    match_method=mode,
                ))
            else:
                unmatched.append(dict(
                    source_ref=ref,
                    row_num=i + 1,
                    raw_section=raw_section,
                    title=title,
                    reason="no DS01 poem_id matched",
                ))

    with open(SYNONYMS, encoding="utf-8", newline="") as f:
        synonyms = {(r["source_ref"], r["raw_heading"]): r["canonical_gharadh"] for r in csv.DictReader(f)}

    with open(OUT_TAXONOMY, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["taxonomy_id", "axis", "source_ref", "raw_label", "canonical_gharadh", "poem_count", "gharadh_label_en"])
        w.writeheader()
        for t in taxonomy.values():
            w.writerow(dict(
                taxonomy_id=t["taxonomy_id"], axis=t["axis"], source_ref=t["ref"],
                raw_label=t["raw_label"], poem_count=t["poem_count"],
                canonical_gharadh=synonyms.get((t["ref"], t["raw_label"]), ""),
                gharadh_label_en="TODO(expert)",
            ))

    with open(OUT_LABELS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["poem_id", "source_ref", "axis", "raw_section", "taxonomy_id", "match_method"])
        w.writeheader()
        w.writerows(labels)

    with open(OUT_SECTIONS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["poem_id", "source_ref", "raw_section", "match_method"])
        w.writeheader()
        w.writerows(sections)

    with open(OUT_UNMATCHED, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["source_ref", "row_num", "raw_section", "title", "reason"])
        w.writeheader()
        w.writerows(unmatched)

    print(f"taxonomy: {len(taxonomy)} raw labels -> {OUT_TAXONOMY}")
    print(f"labels:   {len(labels)} poems matched -> {OUT_LABELS}")
    print(f"sections: {len(sections)} Zayed poems -> {OUT_SECTIONS}")
    print(f"unmatched:{len(unmatched)} rows -> {OUT_UNMATCHED}")


if __name__ == "__main__":
    main()
