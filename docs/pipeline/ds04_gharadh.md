# DS04 — poem labels (gharadh, age bands)

**Status: parked until Dec 2026 (capstone).** Not part of Phase 1 (Nov 2026). No further matching
or labelling work until then.

What exists (all in `data/processed/`, git-ignored, regenerated with `make gharadh`):
- `DS04_gharadh_taxonomy.csv`, `DS04_gharadh_labels.csv`, `DS04_gharadh_unmatched.csv` — built by
  `pipeline/build_ds04_gharadh.py` from the books' own section headers.
- `DS04_age_bands.csv` — headers only.

Why and how: `docs/decisions/0001-ds04-gharadh-from-book-sections.md`.

Since ADR-0002 (29 Oct 2026) the Zayed vol. 2 sections are not labels here: they are written to `DS01_sections.csv` and the exchange type is a `link_type` on the group. DS04 now covers 221 poems under 9 raw labels (Bin Mitrif, Tannaf, Al-Majidi).
