# ADR-0001: Build DS04 gharadh labels from the books' own section headers

Date: 2026-09-29
Status: Accepted (provisional — open TODO(expert) items below)

**Status: parked until Dec 2026 (capstone).** DS04 is outside the Phase 1 (Nov 2026) scope approved by the
professor. No further matching work until then; the open TODO(expert) items below stay open.

## Context
DS04 (`docs/inputs/Emirati_Poetry_Datasets_Spec2.xlsx`, sheet "DS04 Poem labels") calls for
gharadh (theme) labels per poem, sourced from "your expert." Independently,
`docs/knowledge/Poem_Counts_by_Book.xlsx` already has a hand-curated `Section` column per
book, taken from each book's own printed section headers (Zayed vol.2, Bin Mitrif, Tannaf,
Al-Majidi). Rather than ask the expert to label ~500 poems from a blank taxonomy, we can
bootstrap real, cited categories directly from the books and let the expert review/refine
that list instead of inventing it.

## Decision
`pipeline/build_ds04_gharadh.py` joins `data/ds01/DS01_poems.xlsx` poem_ids to
`Poem_Counts_by_Book.xlsx`'s per-book `Section` values by title (exact match for BK-001;
fuzzy title match, cutoff 0.6, for BK-007/BK-006; positional order for BK-005 — see script
docstring for why). It writes three CSVs to `data/processed/` (git-ignored):

- `DS04_gharadh_taxonomy.csv` — one row per distinct raw section label found in a book, with
  an `axis` field (see below), source book, poem count, and an empty `gharadh_label_en`
  column marked `TODO(expert)`.
- `DS04_gharadh_labels.csv` — one row per matched poem_id with its raw section + taxonomy id.
- `DS04_gharadh_unmatched.csv` — Poem_Counts rows that couldn't be matched to a DS01 poem_id,
  for manual review (not necessarily an error — could be a poem the extractor dropped or
  merged; cross-check against DS01's `review` sheet).

**Three axes emerged from the books, kept separate rather than merged into one taxonomy:**
1. `gharadh` — genuine topical/thematic sections. Only Bin Mitrif (BK-007) and Tannaf
   (BK-006) have these: الوطنية/الاجتماعية (national/social), الغزل (ghazal), الشكوى
   والمجاراة (complaint & exchange).
2. `exchange_type` — Zayed vol.2 (BK-001)'s Heading-1 sections classify poems by
   relationship (own poem / مشاكاة / مردة / مجاراة), not by topic. **Open question:**
   should this collapse into the `gharadh` axis (Mitrif/Tannaf bundle "mujārāh" together
   with "complaint" as one gharadh section) or stay a separate dimension? TODO(expert).
3. `textual_status` — Al-Majidi (BK-005)'s sections describe manuscript
   comparison/completeness (compared across manuscripts / from his youth / incomplete /
   fragmentary / attributed), **not** a topic genre at all. Included per request, but this
   book currently contributes no topical gharadh data — its `gharadh_label_en` is
   TODO(expert) for every row, and matching uses `order` (positional), the weakest of the
   four methods — verify before trusting it.

## Match confidence (poems matched / total Poem_Counts rows)
- BK-001 (Zayed): 224/227, exact title match
- BK-007 (Mitrif): 126/127, fuzzy title match
- BK-006 (Tannaf): 48/114 — OCR noise on this book is significant; the other 66 need
  manual reconciliation before this book's gharadh labels can be trusted
- BK-005 (Al-Majidi): 20/20 assigned, but by position, not verified against titles —
  lowest-confidence of the four; DS01 has 36 MAJ poems total vs. 20 titled ones in
  Poem_Counts, so 16 DS01 poems currently have no gharadh/textual_status row at all

## Consequences
- Nov 2026 (M1.5) can plausibly get real gharadh coverage for BK-001/BK-007 poems (~350 of
  ~511) essentially for free; BK-006 needs either better OCR or manual review to close the
  gap; BK-005 needs title-level verification before the "order" matches are trusted.
- `gharadh_label_en` (a human-readable label per taxonomy id, e.g. "ghazal / love poetry")
  is intentionally left `TODO(expert)` — translating/naming these categories, and deciding
  the exchange_type/gharadh merge question above, is expert judgment, not something to guess.
- `DS04_age_bands.csv` (`excerpt_id, poem_id, excerpt_span, age_band, rater, rater_role,
  date, notes`) is scaffolded with headers only — no source in the books gives
  age-appropriateness, per the spec this needs a teacher or the expert directly.


> Update 29 Oct 2026 (ADR-0002): the Zayed vol. 2 sections (`exchange_type` axis above) are no longer DS04 labels; they are a `link_type` on the group and live in `data/ds01/DS01_sections.csv`.
