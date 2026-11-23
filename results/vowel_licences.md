# Vowel letters added or dropped at word edges (learnt from the owner's readings)

Development pool only (train + val, 632 lines). For each long-vowel letter at the start or end of a word, how often the owner's reading drops it (relative to the printed text) or adds it. A (letter, position) pair is **licensed** when it happens at least 10 times in total; the reading metric then treats adding or dropping that letter there as free. Mid-word vowel changes are never free. Printed letters per position: how many such letters the print has.

| letter | position | dropped | added | printed letters there | licensed |
|---|---|---|---|---|---|
| ا | end | 60 | 1 | 368 | yes |
| ا | start | 293 | 19 | 406 | yes |
| و | end | 3 | 0 | 42 | no |
| و | start | 1 | 2 | 251 | no |
| ى | end | 20 | 0 | 67 | yes |
| ي | end | 34 | 18 | 351 | yes |

Licensed pairs: [('ا', 'end'), ('ا', 'start'), ('ى', 'end'), ('ي', 'end')]
