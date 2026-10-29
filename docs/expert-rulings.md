# Expert rulings

Dated rulings from Prof. Aidha Masoud / Bu Nasser (or other named experts), and what each
one changed (a rule, a dataset label, a test, a skill Gotcha). Log every session, even if
the answer was "no change needed."

<!-- Format:
## YYYY-MM-DD — <topic>
Question asked:
Ruling:
Changed: <file/skill/dataset + commit or link>
-->

## 2026-10-29 — Zayed vol. 2 exchanges and poet spellings
Question asked: who opens an exchange in المشاكاة and المردّة, and how are poets named that appear under several spellings?
Ruling (owner): in المشاكاة Sheikh Zayed opens every poem and the answer is printed right after it; ZAY-0062 is Zayed's poem (the earlier remark that it is Muhammad bin Rashid's is withdrawn), ZAY-0063 answers it. المردّة is the opposite: the other poet sends, Zayed answers, one answer per poem. A poet printed under several spellings takes the longer spelling.
Changed: `pipeline/manual_review.py` (POET_FIX emptied, POET_SAME), `pipeline/build_dialogue_links.py`, `docs/datasheet_DS01.md`.

## 2026-10-29 — Zayed vol. 2 printed pages; المجاراة
Question asked: are the page numbers computed from the Word file's contents list right?
Ruling (owner): no. In the printed book ZAY-0001 is on p.167, ZAY-0101 on p.279 and ZAY-0227 on p.451 (the last is in the section المجاراة). Bin Mitrif's pdf page matches the printed book. A mujarah is an homage that keeps the meter and rhyme of an earlier poem; it is linked to the poem it emulates, is not a conversational reply, and is never reported as plagiarism.
Changed: `docs/knowledge/zayed_page_anchors.csv`, `pipeline/zayed_pages.py`, `pipeline/build_dialogue_links.py`, `docs/datasheet_DS01.md`.

## 2026-10-29 — Zayed pages from the printed contents; poet names for Bin Mitrif and Tannaf
- The owner photographed the printed contents list (pp. 457–463) of Zayed vol. 2. Every Zayed poem now has its printed start page in `docs/knowledge/zayed_page_anchors.csv` (227 rows; checked against the owner's pages 167, 279, 451). `last_page` is the page before the next entry.
- The same rows confirm the poet of all 227 Zayed poems (4 differ only in spelling; the longer name is kept).
- Bin Mitrif and Tannaf: the poet is named in the context line before the poem. 25 poems whose context line names another poet as the author now carry that poet (`POET_FIX` in `pipeline/manual_review.py`). Left with the diwan poet and flagged for the owner: MIT-0050, MIT-0111, TAN-0094, TAN-0100 (ambiguous wording).

## 2026-10-29 — owner's comments on the flagged Zayed dialogue rows
- ZAY-0078: Zayed's poem to الشيخ عبدالرحمن بن علي المبارك; no answer is printed. Stored as the addressee.
- ZAY-0105: Mohammed bin Rashid wrote first (0103), Zayed answered (0104), then he answered again: 0105 is a follow-up of 0104 (`follow_up_of_poem_id`), in the same thread.
- ZAY-0114: the poet wrote to Zayed first (0112), Zayed answered (0113), then this poem; it is a follow-up of 0113 and Zayed's 0115 answers it.
- ZAY-0108 (Zayed's answer follows on p.289) and ZAY-0156 (his answer is on the next page): the already linked answers are right; flags cleared.
- ZAY-0192: Zayed opens and Mohammed bin Rashid answers on the next page (ZAY-0193), inside the maraddah section.
- Other notes that only restated what the book or the owner said (MIT-0099, 0111, 0114, 0115, 0125, TAN-0089, 0091) are no longer flags.

## 2026-10-29 — owner's comments on mujarah families and Tannaf pairs
- ZAY-0194 → 0195 (p.414–415): the same rhyme; 0195 follows 0194 (my rough ending check said "different", the owner's reading wins).
- Mujarah families (ZAY-0202, 0206, 0217, 0220, 0225): the first printed poem is the original and each next poem follows the one printed before it (a chain, `emulates_poem_id` = the previous poem, `thread_id` = the original). The footnotes name no relation.
- ZAY-0227 (p.451) is a follow-up of ZAY-0226 (p.450, Zayed's mujarah of the 448 poem), not a mujarah of the original.
- TAN-0087 (p.141) is الكوس's answer to TAN-0086 (p.139); TAN-0096 (p.164) is الكوس's poem that Tannaf answers in TAN-0097 (the poem that left Tannaf out of the poets named). Both poets changed.
- No comment on the ten "يسندها على" poems: they stay expected-answer rows.

## 2026-10-29 — "يسندها على" poems confirmed
The owner checked the ten poems the diwan poet directs to another poet (MIT-0050, TAN-0033, 0035, 0036, 0042, 0048, 0074, 0094, 0095, 0100) and confirmed the addressee names. The answers cannot be identified in the book, so they stay as opening mushakah rows with an expected, unlinked answer (still whitelisted for the echo check).
