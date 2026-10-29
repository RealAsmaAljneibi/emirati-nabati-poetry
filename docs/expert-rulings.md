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
