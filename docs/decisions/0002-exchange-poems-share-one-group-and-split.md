# ADR-0002: Exchange poems share one group and one split; the exchange type is a `link_type`, not a gharadh

Date: 2026-10-29
Status: Accepted (owner, 29 Oct 2026); definitions TODO(expert)

## Context
Poems linked by an exchange (a reply, an emulation, another version of the same poem) share the rawī, the
qāfiya and usually the rhythm of the original. If one poem of such a set is in train and another in test, the
test measures memorised rhyme and rhythm, and retrieval evaluation finds its own answer. The book also prints
these sets as sections of Zayed vol. 2, which `build_ds04_gharadh.py` had put on a separate `exchange_type`
axis of the DS04 gharadh taxonomy, although they say how poems relate, not what a poem is about.

## Decision (owner, 29 Oct 2026)
1. Linked exchange poems get **the same `group_id` and share one split**, chains included (A answered by B and
   B answered by C is one group). `group_id` is the `poem_id` of one member.
2. Every poem stays a **separate record** with its own `poem_id`, poet and attribution. A reply by another
   poet is a different poem: never merged, never treated as a duplicate.
3. `link_type` on each grouped poem (empty for a poem alone), exactly these four spellings in code, schemas
   and docs: `riwaya` (versions of the same poem), `mujarah` (مجاراة), `mushakah` (مشاكاة), `maradda` (مردّة).
   One type per group.
4. The split script keeps each `group_id` on one side (`pipeline/assign_groups.py`, `make groups`, after
   `make extract` and `make dialogue`). If that puts a poet in train and test, keeping the group together wins;
   each case is reported in `data/interim/logs/groups_report.txt` together with the groups per `link_type`, the
   largest group and the change in split sizes.
5. Groups of type `mujarah`, `mushakah` or `maradda` are never plagiarism positives: they are the "similar but
   legitimate" cases of the echo/authenticity evaluation (`similar_but_legitimate` in
   `data/ds01/DS01_groups.csv`).
6. The exchange types are a `link_type` on the group, **not part of the DS04 gharadh taxonomy**. The Zayed
   section labels moved to `data/ds01/DS01_sections.csv`; `DS04_gharadh_*` keeps Bin Mitrif, Tannaf and
   Al-Majidi only.
7. Tests fail if a `group_id` appears in more than one split, or if a `link_type` is outside the four values.

How a group gets its type: from the book section of Zayed's poems (the section where Zayed opens is `mushakah`,
where the other poet opens `maradda`, `mujarah` for the مجاراة section); for Bin Mitrif and Tannaf pairs from
who opens (the diwan's poet: `mushakah`; the other poet: `maradda`; an emulation: `mujarah`); `riwaya` for the
same text printed or recorded twice. These are working readings of the owner's definitions.

TODO(expert): ask Bu Nasser, in plain Arabic, what each type means and how to tell them apart:
«ما الفرق بين المشاكاة والمردّة والمجاراة والرواية؟ وكيف أعرف كل نوع عندما أقرأ القصيدة في الكتاب؟»
This ADR does not define them; the meanings used so far come from the owner's own notes
(`docs/expert-rulings.md`) and wait for his confirmation.

## Consequences
- Result on 29 Oct 2026: 95 groups (mushakah 26, maradda 51, mujarah 16, riwaya 2), largest group 4 poems, 200
  poems grouped; split sizes train/val/test 359/56/92 → 339/64/104; 53 poems changed split. The poems the owner
  already typed in the DS03 workbook keep their split (the group id is chosen among its members to hash to it).
- Five groups put a poet on a side where none of that poet's other poems are (listed in the report).
- A gharadh model no longer sees the Zayed exchange sections as labels (DS04: 221 poems, 9 raw labels).
