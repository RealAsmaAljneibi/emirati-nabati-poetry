# Rights and redistribution

Full per-book detail lives in `docs/rights/Emirati_Poetry_Capstone_Tracker.xlsx` (Rights
Tracker sheet) and the permission emails alongside it. This file states the standing rule.

**Books, book photos, and any raw or extracted text must never be committed, pushed, or
shared outside this project.** `data/`, `docs/diwans/` (the book source files), and
`docs/rights/photos/` are all git-ignored for that reason — see `.gitignore`.

## Status: all 8 books cleared (Oct 2026)
All 8 books (BK-001 to BK-008) are **cleared** for retrieval, training and fine-tuning,
non-commercial research/education. The holders confirmed this in Oct 2026; the project owner
holds the emails (they are not in the repo). Cite book and page. Confirmation date for all books:
Oct 2026.

Still excluded, for every book: sale, redistribution, publication or any commercial use. The
standing rule above (never commit or share books or extracted text) is unchanged.

Hosted LLMs: book text may be sent to hosted LLMs only for evaluation baselines and user-facing
explanations, on test samples, non-commercial. No bulk upload of books.

The earlier Tier 1 / Tier 2 / Tier 3 split is retired. The old tier of each book is kept for
history in the "Previous tier" column of the Rights Tracker.

| Source | Previous tier | Source files in `docs/diwans/` |
|---|---|---|
| BK-001 | 1 | vol. 1 and vol. 2 (docx) |
| BK-002 | 1 | parts 1-3 (docx) |
| BK-003 | 2 | not yet supplied (photos only so far) |
| BK-004 | 2 | not yet supplied (photos only so far) |
| BK-005 | 1 | PDF (OCR) |
| BK-006 | 1 | PDF (OCR) |
| BK-007 | 1 | PDF |
| BK-008 | 2 | not yet supplied (photos only so far) |

## Public sources
| Source | What | Status |
|---|---|---|
| PUB-001 | Khaleeji recited poems: 106 poems by 36 Gulf poets, transcribed from publicly available recordings for the owner's Nabat-AI project (Mar 2026). Emirati poems are in DS01; the rest form the originality database. | public: no permission needed (owner, 27 Oct 2026). Audio files are not used. |

The never-commit rule above applies to this text too: it stays in `data/`.

Public domain: none claimed. Copyright term used for any future check is 50 years after the
author's death — **TODO(verify): confirm the current UAE term with MBZUAI's legal office**.

## Citation issue — fixed 2026-09-29
`pipeline/extract_poems.py`'s `zayed` source (`BK001_dirasa-tahliliya-vol2.docx`) previously labelled
its output `ref="BK-002 (vol. 2)"`. Per the Rights Tracker and
`docs/knowledge/Poem_Counts_by_Book.xlsx`, that file is **BK-001** vol. 2, not BK-002. The
script now emits `ref="BK-001 (vol. 2)"`; verified against a fresh extraction run. Any
previously generated export (e.g. an old copy of `DS01_poems_sample.xlsx`) that still cites
`BK-002` for ZAY-prefixed poems predates this fix and should be regenerated.
