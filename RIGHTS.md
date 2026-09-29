# Rights and redistribution

Full per-book detail lives in `docs/rights/Emirati_Poetry_Capstone_Tracker.xlsx` (Rights
Tracker sheet) and the permission emails alongside it. This file states the standing rule.

**Books, book photos, and any raw or extracted text must never be committed, pushed, or
shared outside this project.** `data/`, `docs/diwans/` (the book source files), and
`docs/rights/photos/` are all git-ignored for that reason — see `.gitignore`.

## Tier system
- **Tier 1 (permitted):** signed consent on file. Permitted use, across all current Tier 1
  books: digitize and use as RAG input for non-commercial research/education; excerpts only,
  cited by book and page, in answer to specific queries. Excluded: sale, redistribution,
  publication, full-text browsing, or any commercial use.
- **Tier 2 (pending):** no signed permission yet. Not usable for data until a swap date and
  fallback source are set in the tracker and permission is confirmed.
- **Tier 3 (public domain):** none populated yet. Copyright term used for this check is
  50 years after the author's death — **TODO(verify): confirm the current UAE term with
  MBZUAI's legal office** before relying on any Tier 3 classification.

## Current Tier 1 sources
BK-001, BK-002 (زايد بن سلطان آل نهيان collections, دار/مؤسسة نبطي للنشر), BK-005 (الماجدي
ابن ظاهر, منشورات القاسمي), BK-006, BK-007 (دار التراث الشعبي diwans).

## Current Tier 2 (pending) sources
BK-003 (dictionary), BK-004 (ديوان أحمد بن علي الكندي), BK-008 (ديوان فتاة العرب).

## Citation issue — fixed 2026-09-29
`extract_poems.py`'s `zayed` source (`BK001_dirasa-tahliliya-vol2.docx`) previously labelled
its output `ref="BK-002 (vol. 2)"`. Per the Rights Tracker and
`docs/knowledge/Poem_Counts_by_Book.xlsx`, that file is **BK-001** vol. 2, not BK-002. The
script now emits `ref="BK-001 (vol. 2)"`; verified against a fresh extraction run. Any
previously generated export (e.g. an old copy of `DS01_poems_sample.xlsx`) that still cites
`BK-002` for ZAY-prefixed poems predates this fix and should be regenerated.
