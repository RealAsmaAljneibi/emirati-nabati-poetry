# extract_poems.py — build the DS01 poem corpus from your permitted books

## 1. One-time setup (Mac)
```bash
brew install tesseract tesseract-lang poppler
pip3 install pdfplumber python-docx openpyxl pytesseract pillow
```

## 2. Folder layout
Put the script next to your `diwans/` folder (default names are used):
```
emirati-poetry/
  extract_poems.py
  diwans/
    دراسة تحليلية٢.docx        # Zayed vol. 2 poems (BK-002)
    02 Bin Mitrif Poetry.pdf   # BK-007
    01 Bin Tannaf Poetry.pdf   # BK-006  (OCR)
    The Poems of Al-Majidi.pdf # BK-005  (OCR, experimental)
```

## 3. Run
```bash
python3 extract_poems.py --src diwans --out DS01_poems.xlsx                 # everything
python3 extract_poems.py --only zayed mitrif --out DS01_poems.xlsx          # fast, no OCR (seconds)
python3 extract_poems.py --only tannaf --pages tannaf=17-60                 # test OCR on a page range
```
Full Tannaf OCR takes roughly 20–40 min (≈ 8 s per page). Run it once, then keep the workbook.

## 4. Output (one workbook, DS01 structure)
| sheet | columns |
|---|---|
| `poems` | poem_id, group_id, title, poet, era, region, source_type, source_ref, permission, raw_text, n_abyat, split |
| `hemistichs` | hemistich_id (`ZAY-0001_3_S` / `_A`), poem_id, bayt_no, position (sadr/ajuz), original_text |
| `review` | poems the script is unsure about (missing ajuz, odd line count, empty title) — check these by hand |

* `source_ref` = book id + PDF page of the poem's start (cite book and page, per the permissions).
* `permission` = `Tier1-RAG-only` (no redistribution, non-commercial) — change if the tracker changes.
* `group_id`: poems with identical text share one id, so duplicates never straddle train/test.
* `split`: deterministic hash of group_id → ~10 % val, ~20 % test, rest train (re-running gives the same split).
* Text is kept as extracted (tatweel/kashida included); clean it later in a separate column.

## 5. Known limits
* Zayed docx: exact (table cells). A few poems are stored as plain paragraphs — pair by line order and are flagged in `review`.
* Bin Mitrif: text layer; ligatures repaired; verified against the TOC count (127 poems).
* Tannaf / Al-Majidi: OCR, so expect spelling noise; the Tannaf column split works, Al-Majidi (a study with manuscript comparisons) is best-effort — use `--pages` and `review`.
* Poet is the book's main poet; exchange poems written by the counter-poet need the counter-poet column from `Poem_Counts_by_Book.xlsx`.
