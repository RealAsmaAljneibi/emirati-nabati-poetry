# How the `reading` column is marked (الكتابة الصوتية)

> **Merged into `docs/knowledge/METHODOLOGY.md` §3 on 6 Nov 2026.** The rules below are kept as history and for the tool list; if this
> file and METHODOLOGY ever differ, METHODOLOGY is right. New rules go there, not here.

Source: the owner's instructions sheet (اقرأني in `data/ds03/owner/prosodic_emirati_pronunciation.xlsx`), her 19 hand-marked hemistichs of MIT-0016, and her decisions of 29 Oct 2026. These rules are decided. The owner's hand-marked rows are the standard: a script that disagrees with them is wrong. See ADR-0003 for why there are two text layers. Dialect questions stay with Bu Nasser through the `disputed` column.

1. **Write what is pronounced.** `reading` holds only pronounced letters, including letters pronounced but not written in the book.
2. **Mark every pronounced consonant** with fatḥa, ḍamma, kasra or sukūn. No shadda mark (owner, 31 Oct 2026): a doubled letter is written twice, the first with sukūn and the second with its vowel; older lines with a shadda stay as typed and the training export splits them. A tanween sign counts as vowel + sākin nūn (`1 0`, TODO(expert)); where the nūn is really pronounced, write the letter ن with its sukūn.
3. **Long-vowel letters (ا و ي) are sākin by default.** A sukūn on them is optional and both forms are correct: دُوْنْ and خَالِقْ. The encoder reads an unmarked ا و ي ى as `0`. Never flag either form.
4. **Waṣl alef: write it only where it is pronounced.** Drop it where it is silent: شَمْسِلْشْرَاْقْ، وُشْتَاق. Write it where it is pronounced, for example before a sun-letter lām: ادُّوْلَهْ، ارِّيفْ. The same holds for initial alefs such as اِمْنِلْ، ابْثِمَرْهَا.
5. **ى stays ى as the book prints it** (owner, 31 Oct 2026; replaces the earlier ى → ا rule) and is read as a sākin madd letter. Lines typed before that decision with ا stay as typed.
6. **Names keep quotation marks:** "بُوْخَالِدْ". The aligner and the encoder ignore quotation marks like spaces.
7. **Spaces follow connected speech.** The lām of al- may join the previous word: فَرْحَتِل خِيْرْ.
8. **The added -n is written where pronounced:** وَقْتِنْ، شِيْخِنْ.
9. **Forbidden characters:** no tatweel, no hyphens, no Latin letters, no digits.
10. **The last letter of a word is sākin by default** in the Emirati dialect (owner, 29 Oct 2026). Leave it unmarked or put a sukūn on it: both are correct and give the state `0`. A consonant inside a word still needs its mark.

11. **A line never starts with a sākin:** write اِ before it (owner, 31 Oct 2026).

## General patterns (not strict rules)

The owner's own observations after annotating DS03 (2 Nov 2026), merged with the patterns measured across her 1,328 confirmed lines.
**These are tendencies, not rules.** She chooses what suits the structure and rhythm of each poem, so breaking a pattern is
expected. No checker flags a line for not following one; they guide drafts and help a reviewer, nothing more. Counts are
from her confirmed lines (3 Nov 2026); "her rule" means she named it, "observed" means it was found in her lines.

| # | Pattern | Source | How often she follows it |
|---|---|---|---|
| P1 | على before an article with a sun letter: the article is not pronounced, the sun letter is written twice (عَلَدْ + the doubled letter) | her rule | 7 of 8 |
| P2 | ة before an article with a moon letter: تِلْ joined to the word, or تِ then لْ on the next word | her rule | 5 of 11 joined; both forms occur |
| P3 | A doubled (shadda) letter is written twice: first sākin, second voweled | her rule (= rule 2) | always in lines typed after 31 Oct |
| P4 | Tanwin is written as ن (شيخِنْ) | her rule (= rule 8) | 119 of 132 |
| P5 | Hamzat al-waṣl is not written where it is not pronounced | her rule (= rule 4) | the most frequent change, about 500 alefs |
| P6 | ة is mostly pronounced ه; she leaves it ت where it is pronounced so | her rule | ة is also kept as printed in some lines |
| P7 | Some verbs take a pronounced hamzat waṣl prefix (اتعود) | her rule | rare (4 lines) |
| P8 | An unwritten alif is written (هاذا) | her rule | 16 of 17 |
| P9 | If one rhyme word ends in a madd letter, the whole poem's rhyme likely ends in it, even where the book prints the word sākin | her rule | every poem-half with 4+ lines ends on one letter (110 of 110) |
| P10 | Dialect consonants are not respelled: ق ك ج keep their letters; only marks and pronounced/silent letters change | observed | 2 exceptions (ج → ي) |
| P11 | The suffix ك after a consonant: kasra on the letter before (لِكْ) | observed | 96 kasra, 78 sukūn, 7 fatha |
| P12 | Verb prefixes ي and ت mostly take kasra; ن is mixed | observed | ي 126 kasra / 81 fatha; ت 74 / 58; ن 35 / 42 |
| P13 | Verbs in ـيت: kasra before the ي | observed | 29 of 38 |
| P14 | The pronoun ه mostly follows a fatha | observed | 451 fatha, 85 sukūn, 47 kasra |
| P15 | في is فِيْ; before an article it becomes فِلْ, sometimes فِ | observed | 71 / 18 / 12 |
| P16 | The article's lām moves to the end of the word before it | observed | 130 times at a word end |
| P17 | ما stays مَاْ; the short مَ is rare | observed | 88 / 6 |
| P18 | و (and ف) join the next word | observed (she joins و 96% of the time) | — |
| P19 | A line never starts with a sākin: اِ is added | her rule (= rule 11) | always |

## Tools
- `pipeline/ds03_states.py` (`make ds03-states`) turns each reading into letter states and aligns it with `original_text`.
- `pipeline/check_reading_conventions.py` flags only a consonant with no mark (long-vowel letters and the last letter of a word exempt) and the forbidden characters. It never judges a pronunciation choice.
- Model output is a draft (`reading_status = draft`, `marks_source` says who wrote the marks). A reading becomes gold only after Bu Nasser's review, logged in `docs/expert-rulings.md`. Test-split rows are marked by hand only.
- `pipeline/prefill_reading.py` (`prepare`, `apply`, `sync`, `measure`) drafts `reading_suggested` from the owner's examples; the model is Claude Code in-session, no API. Results of a pilot are measured in `results/prefill_edit_rates.csv`.
