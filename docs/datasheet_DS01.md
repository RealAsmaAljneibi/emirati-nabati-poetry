# DS01 poem corpus — datasheet note (corpus-v1, 2026-10-23)

Built by `extract_poems.py` from 4 of the 8 cleared books (see `RIGHTS.md`). Counts are checked by
`make check-counts` against `docs/knowledge/Poem_Counts_by_Book.xlsx`.

| Book | Poems | Phase 1 rhythm gold (`phase1_use`) | Notes |
|---|---|---|---|
| BK-001 Zayed vol. 2 | 227 | yes | clean docx text; 4 poems have no verse table (review sheet) |
| BK-007 Bin Mitrif | 127 | yes | text layer; word gaps restored; 4-column rows (MIT-0063, MIT-0072) split at the left gap and flagged |
| BK-005 Al-Majidi | 22 | no (retrieval index only) | OCR; 5.3% of hemistichs have joined words |
| BK-006 Tannaf | 122 | no | OCR; see issues below |

`original_text` is never altered. `normalised_text` only strips tatweel. Not yet extracted:
BK-001 vol. 1, BK-002 (proposed for v1.1), BK-003, BK-004, BK-008.

## Known issues
1. **Tannaf (BK-006) OCR joined words:** 8.2% of hemistichs contain a token longer than 12 letters
   (words run together). No fix: OCR reads the image, there are no character positions to repair from.
2. **Al-Majidi (BK-005) OCR joined words:** 5.3% of hemistichs, same cause. Poems with such tokens are
   flagged "possible joined words" in the review sheet.
3. **Tannaf column split:** about 30% of ajuz hemistichs are still empty (the two columns are not always
   separated). Footnote lines and the repeat printings were removed; the first printing is kept.
4. **Tannaf extra titles:** 122 poems against 110 expected. OCR still reads some large-type prose lines
   as titles. Accepted in `docs/knowledge/count_exceptions.csv`.
5. **Al-Majidi count:** 22 against 20 expected; the 2 extra numbered poems (pdf pp. 351, 353) are not
   in the counts file (accepted exception). The editor's introductory prose before each poem is
   stripped; poems where this was by vocabulary or uncertain are flagged in the review sheet and should
   be checked. Titles damaged by OCR are repaired from position and flagged.
6. **Al-Majidi verse counts** differ from the editor's stated counts in places (OCR line splitting).
7. Tannaf and Al-Majidi are excluded from the Phase 1 rhythm gold set (`phase1_use=false`); the gold
   set is Zayed + Bin Mitrif only.
