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
