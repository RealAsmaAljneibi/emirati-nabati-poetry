# What the owner's readings do (development pool)

Counted on train + val only. Letter-level counts, no verse.

## Marks

| letter kind | sukun | vowel mark | no mark |
|---|---|---|---|
| consonant | 2760 | 4921 | 4 |
| long-vowel letter | 2005 | 838 | 39 |

Words written three or more times: share of letters whose mark class (sukun, vowel, none) differs from that word's usual one.

| position | letters | differ |
|---|---|---|
| first letter | 726 | 0.006 |
| inside | 376 | 0.040 |
| last letter | 738 | 0.045 |

## Letters dropped or added against the print (396 lines with equal word counts)

| letter | position | dropped | of printed | added |
|---|---|---|---|---|
| ا | start | 182 | 221 | 14 |
| ل | mid | 102 | 488 | 56 |
| ا | mid | 103 | 473 | 10 |
| ل | end | 0 | 70 | 65 |
| ن | end | 0 | 144 | 48 |
| ي | mid | 3 | 280 | 34 |
| ن | mid | 0 | 212 | 32 |
| ر | mid | 3 | 204 | 27 |
| م | mid | 0 | 140 | 24 |
| ب | mid | 0 | 116 | 17 |
| د | mid | 1 | 82 | 16 |
| ا | end | 14 | 220 | 2 |
| و | start | 12 | 192 | 3 |
| ي | end | 4 | 218 | 10 |

Reading of the table (contexts counted in the analysis of 10 Nov 2026):

- A word-start alif is dropped 82 % of the time, almost always before a lam (the article).
- Article words (191; third letter a sun or moon letter). Moon letters (138): the lam is never dropped in the middle of a line. It is written on the end of the previous word with its sukun (71, the previous word's alif is dropped), or kept on its own word with a sukun after a vowelled previous letter (34). At the start of a line the article stays whole (8). Doubling never happens (1 case).
- Sun letters (53): two readings. The lam is replaced by the doubled sun letter, first copy sukun, second a vowel, previous letter a vowel (14): the same metrical string as a lam. Or the lam is dropped and the previous word's last letter takes the sukun, the sun letter a vowel (27 on its own word, 5 with the lam on the previous word): one symbol fewer. Sun or moon only decides whether doubling is possible.
- The 50 added last-letter lams are all the article lam of the next word moved onto the previous word; with spaces ignored this is no edit.
- Last-letter mark variation among repeated words (33 cases): 3 before an article word, 20 before an ordinary consonant-initial word, 6 before a word starting with a vowel letter, 3 sukun to none, 1 at the end of a hemistich. So it is a per-line metrical choice, not a spelling habit.
- An alif inside a word before a lam, after a consonant (prefix + article) is dropped 59 % of the time.
- A letter written twice (a shadda spelled out) is the biggest group of additions; 178 of 258 have a shadda in the print.
- A last-letter nun is added to tanwin words almost always (37 of 38 without a printed nun).

## The penalty scheme that follows (letters.py)

Principle: a spelling that keeps the Khalili string is free; a change that adds, removes or moves a metrical symbol is an error.

| cost | letter added or dropped |
|---|---|
| 0 | edge long-vowel letters the owner often adds or drops (ruling 8); a doubled letter (shadda written out); the article's alif after a prefix; the article lam before a sun letter (lam and doubled letter are one sound) |
| 1 | the article lam before a moon letter; a tanwin nun; any other letter |

| cost | mark difference (gold vs model, same letter) |
|---|---|
| 0 | which vowel mark (fatha, damma, kasra, tanwin) |
| 0.5 | an extra sukun on a moving letter; a vowel mark against no mark |
| 1 | a gold sukun the model does not give, on any letter including the last |

Not seen by the letter metric: a doubled letter reduced to one letter without a shadda (a missed gemination). The metrical edit distance catches it.
