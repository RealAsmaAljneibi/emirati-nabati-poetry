# Classical (Fuṣḥā) prosody tools on Emirati Nabati poetry

Written by `pipeline/eval/classical_tools.py` (24 Nov 2026). Question: can the tools built for classical Arabic poetry do this task? Three tests; none is trained or tuned on our data, nothing is sent to a hosted service, no verse is reproduced. Tools: Fine-Tashkeel as published (ByT5 trained on the classical Tashkeela corpus), Bohour (github.com/MagedSaeed/Bohour, commit 350ea73, the classical meter library inside Ashaar: 885 hemistich patterns of the 16 classical meters with their classical deviations) and the classical meter classifier Yah216/Arabic_poem_meter_classification (BERT, 23 labels).

## A. A classical diacritizer as the pronunciation step (632 development lines)

Same lines, same metrics and same pronunciation score as every model in `results/metrics_guide.md`.

| row | n | pronunciation score (higher is better) | mark error (lower) | sukun recall (higher) | tolerant letter error (lower) [interval] | long beat recall (higher) | short beat recall (higher) | tolerant metrical distance (lower) [interval] | beat distance (lower) | rhyme sound (higher) [interval] | metrical edit distance (lower) | MCC (higher) | verdict accuracy (higher) [interval] | sound share (higher) | rhyme verdict accuracy (higher) | rhyme letters (higher) | class metrical distance (lower) | CER as scored (lower) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| byt5 + LoRA r16, out-of-fold, 3 seeds | 632 | 0.839 [0.836–0.842] | 0.062 [0.060–0.065] | 0.906 [0.904–0.908] | 0.022 [0.021–0.022]  [0.018, 0.026] | 0.928 [0.928–0.930] | 0.809 [0.791–0.825] | 0.067 [0.064–0.070]  [0.058, 0.076] | 0.122 [0.119–0.125] | 0.759 [0.747–0.767]  [0.657, 0.848] | 0.071 [0.069–0.073] | 0.15 [0.14–0.17] | 0.492 [0.478–0.511]  [0.427, 0.545] | 0.458 [0.443–0.476] | 0.960 [0.957–0.962] | 0.842 [0.834–0.853] | 0.076 [0.074–0.080] | 0.124 [0.121–0.126] |
| Fine-Tashkeel as published (classical diacritizer, no adapter) | 632 | 0.621 | 0.305 | 0.324 | 0.039  [0.034, 0.045] | 0.796 | 0.901 | 0.175  [0.165, 0.185] | 0.340 | 0.144  [0.087, 0.198] | 0.178 | -0.01 | 0.027  [0.011, 0.040] | 0.024 | 0.650 | 0.222 | 0.182 | 0.362 |
| print as is (no change) | 632 | 0.281 | 0.698 | 0.017 | 0.036  [0.032, 0.040] | 0.028 | 0.015 | 0.937  [0.925, 0.946] | 0.958 | 0.000  [0.000, 0.000] | 0.937 | 0.00 | 0.030  [0.013, 0.050] | 0.000 | 0.247 | 0.000 | 0.894 | 0.510 |
| gold reading (what a perfect model scores) | 632 | 1.000 | 0.000 | 1.000 | 0.000  [0.000, 0.000] | 1.000 | 1.000 | 0.000  [0.000, 0.000] | 0.000 | 1.000  [1.000, 1.000] | 0.000 | 1.00 | 1.000  [1.000, 1.000] | 0.941 | 1.000 | 1.000 | 0.017 | 0.000 |

On the 100 validation lines of the hosted-model table the classical diacritizer scores 0.624 (ByT5 + LoRA 0.841, print as is 0.280). Fit for use (the owner's weights, on the device, 0 USD): 0.737 (ByT5 + LoRA 0.889). Decoding 0.08 s per hemistich.

## B. Classical meters on a perfect reading

The owner's gold prosodic string (`/` = 1, `0` = 0) matched against every classical hemistich pattern. *Exact*: the string is a classical pattern. *Up to the last letter*: equal if the final letter is lengthened, stilled or dropped, the classical convention at the end of a hemistich. Higher means the classical meters cover more of the Nabati data.

| what is matched | exact (higher is better) | up to the last letter (higher is better) |
|---|---|---|
| gold hemistichs (1326) | 391 of 1326 (29.5%) | 760 of 1326 (57.3%) |
| class references, one per first and second hemistich of each poem (116) | 35 of 116 (30.2%) | 75 of 116 (64.7%) |
| poems whose two references both have a classical pattern (58) | | 34 of 58 (58.6%) |

By the poem's Nabati meter (the expert's name), poems whose references both match a classical pattern up to the last letter:

| Nabati meter | poems | covered by a classical pattern |
|---|---|---|
| الردح | 33 | 19 |
| المسحوب | 7 | 7 |
| (not yet named) | 7 | 2 |
| الونة | 4 | 2 |
| الصخري | 1 | 1 |
| اللعبوني | 1 | 1 |
| الرمل | 1 | 1 |
| الهجيني | 1 | 0 |
| الرجز | 1 | 1 |
| الهجيني القصير | 1 | 0 |
| الردح / الخبب | 1 | 0 |

Classical meters that the matched references fall into: الكامل 46, الطويل 13, الرجز 6, المتقارب 6, الوافر 4, الرمل 4, المجتث 4, المنسرح 4, الهزج 2, السريع 1, البسيط 1, المتدارك 1.

Against the engine's verdict on the same gold lines (up to the last letter):

| engine verdict on the gold line | lines | a classical pattern accepts it |
|---|---|---|
| sound | 1234 | 728 of 1234 (59.0%) |
| break candidate or open flag, listed for the expert | 92 | 32 of 92 (34.8%) |

## C. The full classical chain

- **Diacritizer → Bohour's prosodic writing → classical meter** on the 632 development lines: Bohour's string equals the owner's gold string for 15 of 632 (2.4%); mean normalised edit distance to the gold string 0.582 (lower is better); Bohour gave no string for 322; a classical meter accepts 90 of 632 (14.2%) (up to the last letter).
- **Classical meter classifier** on 664 verse lines of the 58 gold poems (labels it gives, most frequent first): موشح 179, الكامل 88, عامي 80, الرمل 53, الرجز 45, السريع 40, الخفيف 30, البسيط 25, الوافر 24, المتقارب 22, الطويل 19, المديد 15, المواليا 11, المنسرح 9, المجتث 8, المتدارك 7, الهزج 4, الدوبيت 2, شعر التفعيلة 2, السلسلة 1.
- Per poem (majority label): موشح 26, الكامل 9, عامي 7, الرمل 6, الرجز 4, السريع 2, المتقارب 2, الوافر 1, البسيط 1.

## Reading

- **Pronunciation (A).** A classical diacritizer is far from the Emirati pronunciation: score 0.621 against 0.839 for the adapted model on the same 632 lines; it misses most still letters (sukun recall in the table), the marks the meter hears.
- **Meter inventory (B).** Even with the owner's perfect reading, a classical pattern accepts 57% of the gold hemistichs and both references of 34 of 58 poems; the rest have no classical pattern at all. Where a pattern matches, it carries a classical name (most often الكامل), not the poem's Nabati meter.
- **Breaks (B).** Matching is a yes / no per line with no poem context: it rejects 506 of 1234 (41.0%) lines the engine finds sound and accepts 32 of 92 (34.8%) lines the engine lists as break candidates. None of these tools compares a line with its own poem, which is what finds a break.
- **Full chain and classifier (C).** Chained end to end, the classical tools reproduce the owner's prosodic string for 2.4% of the lines. The classifier labels 80 of 664 (12.0%) verse lines as colloquial («عامي»); the rest get a classical or strophic label.

