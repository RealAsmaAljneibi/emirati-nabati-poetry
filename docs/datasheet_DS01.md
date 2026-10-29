# DS01 poem corpus — datasheet note (corpus-v1 + owner review, 2026-10-24)

Built by `pipeline/extract_poems.py` from 4 of the 8 cleared books (see `RIGHTS.md`). Counts are checked by
`make check-counts` against `docs/knowledge/Poem_Counts_by_Book.xlsx`.

| Book | Poems | Phase 1 rhythm gold (`phase1_use`) | Notes |
|---|---|---|---|
| BK-001 Zayed vol. 2 | 227 | yes | clean docx text; 4 short one-column poems (ZAY-0062/0063/0091/0092) kept line by line, sadr/ajuz split TODO(expert) |
| BK-007 Bin Mitrif | 127 | yes | text layer; word gaps restored; 11 poems replaced by the owner's transcription (split at the PDF's own columns); footnote markers moved to `footnote_refs` |
| BK-005 Al-Majidi | 22 | no (retrieval index only) | OCR; 1.2% of hemistichs have joined words after repair; footnotes in `footnotes` |
| BK-006 Tannaf | 112 | no | OCR; 22 poems replaced by the owner's transcription, 10 non-poem rows dropped; see issues below |

`normalised_text` only strips tatweel. `original_text` keeps the source text, except that footnote
markers ((1), (((, ))) ) are removed and listed in sheet `footnote_refs` (hemistich_id, marker): they are
the links for the future glossary. OCR symbol noise (© | # digits ...) is removed from Tannaf and
Al-Majidi only. A word of 13+ letters is split only when every piece is a word seen in the clean books
or in the owner's transcriptions (`pipeline/fix_text.py`); otherwise it is left and flagged.

## Owner review of the recitations and the one-column Zayed poems (2026-10-28)
- **ZAY-0062/0063/0091/0092:** owner ruling: each printed line is a hemistich, so the lines are paired in order. 0062, 0063, 0091 and 0092 have 7, 13, 3 and 3 lines, so each has a last hemistich with no partner.
- **Recordings:** the owner transcribed 19 recordings herself.
  - KHA-0034, 0060, 0083 and 0099 are the same poems as TAN-0063, 0030, 0094 and 0068, already transcribed from the book. They are dropped from DS01.
  - KHA-0076 is an exchange of an opening poem (البدع) and a reply (الرد). It is now KHA-0076 and KHA-0076-R, sharing one `group_id`. The reply's poet is unknown; the owner kept it as the recording's poet, علي الغنامي (28 Oct 2026).
  - KHA-0050 stays automatic.
  - For recordings, `raw_text` is the owner's text exactly as typed. Her ".." between halves is read as the ṣadr/ʿajuz split.
  - The owner fixed the line breaks of KHA-0006, 0039, 0046, 0095 and 0096 (28 Oct 2026). In KHA-0096, ـقى and ـقاء count as one rhyme (owner).
  - KHA-0050 is the only recording still grouped automatically.
- **Result:** 20 Emirati recited poems in DS01.

## Emirati recited poems (KHA-, added 2026-10-27)
- **What:** 23 Emirati poems from the owner's Nabat-AI recordings (PUB-001, public). They were read from the DL project's `master_dataset_full.xlsx` by `make extract`, using `--khaleeji`.
- **Bayt grouping is automatic (`pipeline/khaleeji.py`):**
  - A bayt ends at a clip that ends on the poem's rhyme. Where the ṣadr and ʿajuz share the rhyme, clips are paired in order instead.
  - 4 poems group regularly. 19 are "needs check", because of spoken narration before the poem or several bayts merged into one clip.
- **Corrections:** the owner can paste a correct text in `data/manual/to_transcribe_khaleeji_uae.xlsx`. It is optional, and it overrides the grouping.
- **Links to the book:** 5 recordings are poems also printed in BK-006, and they share its `group_id`:
  - KHA-0034 → TAN-0063
  - KHA-0042 → TAN-0058
  - KHA-0060 → TAN-0030
  - KHA-0083 → TAN-0094
  - KHA-0099 → TAN-0068
- **Not used for gold:** all 23 have `phase1_use=false`, so they are not part of the rhythm/rhyme gold set.
- **Excluded from DS01:** audio and the DL labels.

## Owner review — complete (2026-10-27)
The owner finished the whole review list and `to_transcribe.xlsx` (112 of 112 rows): 155 owner entries are applied
(transcriptions and drops). The `review` sheet is gone. `extraction_log` keeps informational notes only:
44 "owner reviewed", 4 "TODO expert" (the one-column Zayed poems). `make extract` now copies every file in
`data/manual/` to `data/manual/backup/` before it runs, and `pipeline/build_transcription_queue.py` never overwrites a filled file.

## Owner review (2026-10-24)
Aidha's review of the review sheet: 33 poems are now her own transcription (11 Mitrif, 22 Tannaf) and
10 Tannaf rows are dropped (book cover, non-poems, titles printed under another poem). Her text wins
over the extractor and survives every re-run (`pipeline/manual_review.py`, files in `data/manual/`, git-ignored;
a test checks the match). Poem ids are not renumbered. Her teaching: a poem can run over several pages,
and the editor's context text sits before or around it and is not verse. Not yet extracted:
BK-001 vol. 1, BK-002 (proposed for v1.1), BK-003, BK-004, BK-008.

## Footnotes and glossary (2026-10-25)
Sheets `footnotes` and `glossary` in DS01_poems.xlsx; code in `pipeline/footnotes.py`. Text is copied from the books.
* **Zayed (docx):** all 262 Word footnotes, each linked to its poem (261) and, when the marker sits in a
  verse table, to its bayt and side (22). Kinds: citation, variant reading, related poem (مجاراة),
  attribution, definition?, other. Almost none are term definitions.
* **Bin Mitrif (PDF):** the notes at the foot of the page are the glossary: 107 notes -> 154 term/meaning
  rows, 103 linked to a bayt. `term_in_bayt` says whether the term occurs in that bayt (false = the
  text layer spells it differently, or the marker covers several terms: check). Numbers in the reversed
  text layer are un-reversed (0991 -> 1990). The term/meaning split is automatic: TODO(expert).
* **Tannaf (OCR):** the notes are the small-print lines (14 pt per the PDF's own character sizes):
  969 notes -> 1694 term/meaning rows (glossary), linked to the first bayt of the poem that contains the
  term as a whole word (1213 linked; the rest say "term not found in the poem"). OCR text: 36 rows have
  no meaning ("meaning missing (OCR)") and 1 is flagged "possible joined words".
* **Al-Majidi (OCR):** the notes are a critical apparatus (manuscript sources and variant readings
  between collections, not term definitions): 251 notes in `footnotes`, linked to the poem only, kinds
  source / variant_or_source / other.
* Poems transcribed by the owner: their footnote markers carry no number, so Bin Mitrif glossary rows for
  them link to the poem only.
* **Fix found on the way:** Al-Majidi poems had 150 bayts that were really footnote lines (small print
  read as verse). They are removed; Al-Majidi joined-word rate is now 1.2% and Tannaf's 2.7%.

## Known issues
1. **Tannaf (BK-006) OCR:** 2.7% of hemistichs still contain a token longer than 12 letters, and many
   letters are misread (the scan font defeats Tesseract at 200-400 dpi). The vocabulary repair cannot
   split a word whose letters are wrong. Fix: the owner's transcription (`data/manual/to_transcribe.xlsx`
   lists the remaining poems, worst first, with page images).
2. **Al-Majidi (BK-005) OCR:** 1.2% joined-word hemistichs after repair (footnote lines removed from the verse), same cause.
3. **Tannaf column split:** 343 of 1649 ajuz (21%) are still empty, mainly in poems not yet transcribed.
4. **Tannaf extra titles:** 112 poems against 110 expected (was 122). Accepted in
   `docs/knowledge/count_exceptions.csv`; the 2 extra rows are not yet located.
5. **Al-Majidi count:** 22 against 20 expected; the 2 extra numbered poems (pdf pp. 351, 353) are not
   in the counts file (accepted exception). The editor's introductory prose before each poem is
   stripped; poems where this was by vocabulary or uncertain are noted in the extraction_log sheet.
6. **Al-Majidi verse counts** differ from the editor's stated counts in places (OCR line splitting).
7. Owner poems written one bayt per line, where the extractor never saw the same bayt, are split at the
   middle word and flagged "verify" (Mitrif: none left; Tannaf: a few).
8. **Zayed** poems with a poet in a footnote (ZAY-0062 set to Mohammed bin Rashid by the owner; ZAY-0092
   not by Shaikh Zayed) and ZAY-0194 (not found in the book) stay flagged.
9. Tannaf and Al-Majidi are excluded from the Phase 1 rhythm gold set (`phase1_use=false`); the gold
   set is Zayed + Bin Mitrif only.

## Book and page (added 2026-10-29)
- `poems` has `book_id`, `page_start`, `page_end`; `footnotes` and `glossary` have `book_id` and `page`.
- **PDF books (Bin Mitrif, Tannaf, Al-Majidi):** the pdf page, as in `source_ref` ("BK-006, pdf p.106"). Tannaf and Al-Majidi print a page number equal to the pdf page (checked on pp. 40, 106, 210, 216). Bin Mitrif prints none I could find: TODO(owner) compare one poem with the printed book. Bin Mitrif and Tannaf take the range from the page of each bayt. Al-Majidi: first and last page that carries verse; it can run past the poem when appendix pages follow (MAJ-0022: 30 abyat over pp.353-364).
- **Bin Mitrif:** the pdf page matches the printed book (owner checked, 29 Oct 2026).
- **Zayed vol. 2 (BK-001):** printed page numbers, taken from the printed book's contents list (pp. 457–463, photographed by the owner, 29 Oct 2026) and stored in `docs/knowledge/zayed_page_anchors.csv` for all 227 poems (checked against the owner's reads: ZAY-0001 p.167, ZAY-0101 p.279, ZAY-0227 p.451). `page_end` is the page before the next entry. The Word file's own pagination drifts from the printed book, so it is never used. A Zayed footnote takes the page of its poem. The same contents rows confirm the poet of every Zayed poem.
- **Bin Mitrif and Tannaf exchanges:** where the context lines say one poem answers the one printed just before it, the two are linked (`EXCHANGE_PAIRS` in `pipeline/manual_review.py`: 15 pairs, 13 replies and 2 مجاراة). The builder checks that they are adjacent and share the ending; mismatches and doubtful cases carry a `needs_review` note (MIT-0099 and MIT-0115 differ in rhyme as the book says; TAN-0087 and TAN-0097 have no named poet for the first or second poem). Linked pairs are whitelisted for the echo check.
- **Bin Mitrif and Tannaf poets:** the poet is named in the context line before the poem. Poems whose context line names another poet as the author carry that poet (`POET_FIX` in `pipeline/manual_review.py`; MIT-0111 "بومحمد" is kept as a person of its own, identity unknown). Poems the diwan poet "يسندها على" (directs to) another poet (`ADDRESSEE`: MIT-0050, TAN-0033, 0035, 0036, 0042, 0048, 0074, 0094, 0095, 0100) are listed in `DS01_dialogue_links.csv` as `initiates_dialogue` with an `addressee` column; the addressee's answer is expected (same meter and rhyme) and whitelisted for the echo check, but not linked.
- Zayed vol. 1 and BK-002 footnotes (836) have no page: vol. 1 has no contents list with pages.
- Recitations (KHA-, PUB-001) have no page.

## Dialogues: المشاكاة, المردّة and المجاراة (added 2026-10-29)
Built by `pipeline/build_dialogue_links.py` into `data/processed/DS01_dialogue_links.csv` (also `.xlsx` with a `poets` sheet) and `DS01_poets.csv`.
- **المشاكاة:** Sheikh Zayed opens every exchange (`initiates_dialogue`) and the other poet's answer, printed right after, is `is_reply_to` it. 21 Zayed poems, 20 answers. ZAY-0062 is Zayed's poem (owner ruling) and ZAY-0063 answers it.
- **المردّة:** the opposite. The other poet sends (`initiates_dialogue`) and Zayed's poem printed right after is `is_reply_to` it. 44 sent poems, 44 answers.
- Each opening poem has at most one answer (tested).
- **المجاراة** (homage or emulation, not a conversation): poems of the section that end on the same rhyme form a family. The poem printed first is the original (`has_mujarah`, 13 of them) and each later one is `is_mujarah_of` it (`emulates_poem_id`, 19 poems). It is not a reply: `reply_to_poem_id` stays empty. 34 poems in the section; ZAY-0194 and ZAY-0195 have no partner.
- **How a link is found:** the book prints the poems of an exchange one after the other. `rhyme_check` compares the last two letters of the ajuz (a rough check, not the rhyme module). `thread_id` is the opening or original poem.
- **Echo rule (committee view, UC6):** replies and mujarah poems keep the meter and rhyme of the poem they answer or emulate and echo its words. `expected_echo = True` marks every poem in a link; search must never report such a pair as copying, plagiarism or a stolen duplicate.
- **15 rows have a `needs_review` note for the expert:**
  - ZAY-0078, 0105, 0108, 0114, 0156, 0192, 0193 (see the maraddah and mushakah notes in the file);
  - families with three or more poems, where the first printed poem is taken as the original: ZAY-0202, 0206, 0217, 0220, 0225;
  - ZAY-0227, by the same poet as the original ZAY-0225.
- **Not done:** the book sections الشكوى والمجاراة (Bin Mitrif, 35 poems) and الشكاوى والمجاريات (Tannaf, 26) mix complaints and mujarah and do not name the poet of the other side, so they are not linked. `group_id` and `split` are unchanged: linked poems can sit in different splits. TODO(owner): decide whether a family should share one split.
- **Poets:** 24 names (`DS01_poets.csv`), with how many poems each opens, answers, has emulated or emulates. A poet printed under several spellings takes the longer one (`manual_review.POET_SAME`).
