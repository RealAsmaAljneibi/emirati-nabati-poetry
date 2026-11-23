# Segmenting a paragraph into shaṭrs by the meter

Development poems only (29 of 29; test not read). Each poem is turned into one run of reading words with no breaks and no gaps; the segmenter (`src/emirati_poetry/segment_meter.py`, no model, no LLM) sees only the words and the baḥr library. It scans every candidate run of words, takes the edit distance of its Khalīlī string to the nearest baḥr form as the cost of calling it one hemistich, and picks the cheapest cuts by dynamic programming; the variants add a second pass that charges a second hemistich for not ending on the poem's most common last letter (the rhyme) and for being far from the poem's median metrical length (equal weight of sadr and ʿajuz). A cut counts as right only if it is on the exact word. **Reading source:** the owner's reading is the upper bound (the reading is right). The ByT5 prediction is the out-of-fold seed-1 output, flattened; it is what a pipeline would hand over. In both, the words are the *reading's* words, not the printed ones: a real paragraph must be read first (ByT5 reads one hemistich at a time today, so reading a whole paragraph is the open step).

| reading | method | hemistich boundary F1 | within ±1 word F1 | WindowDiff (lower is better) | bayt boundary F1 (WindowDiff) |
|---|---|---|---|---|---|
| owner reading | meter only | 0.761 | 0.908 | 0.156 | 0.665 (0.192) |
| owner reading | meter + rhyme | 0.808 | 0.918 | 0.131 | 0.776 (0.139) |
| owner reading | meter + rhyme + equal size | 0.845 | 0.926 | 0.111 | 0.781 (0.133) |
| owner reading | fixed cut every 4 words | 0.273 | 0.769 | 0.458 | 0.141 (0.450) |
| ByT5 prediction | meter only | 0.489 | 0.769 | 0.315 | 0.319 (0.375) |
| ByT5 prediction | meter + rhyme | 0.591 | 0.822 | 0.253 | 0.443 (0.344) |
| ByT5 prediction | meter + rhyme + equal size | 0.562 | 0.794 | 0.276 | 0.440 (0.320) |
| ByT5 prediction | fixed cut every 4 words | 0.249 | 0.740 | 0.483 | 0.156 (0.429) |

Means are weighted by the number of hemistichs of each poem. No single baḥr is chosen: every run is compared with every form (owner, 10 Nov 2026). Not used here: the vocative and intro-phrase cues and the dialect-word density, which find where a poem starts inside prose; these poems are already poem-only.

## Per poem (hemistich boundary F1, owner reading / ByT5 prediction, meter + rhyme + equal size)

| poem | hemistichs | owner reading | ByT5 prediction |
|---|---|---|---|
| MIT-0016 | 28 | 1.00 | 1.00 |
| MIT-0017 | 24 | 1.00 | 0.96 |
| MIT-0035 | 20 | 1.00 | 0.56 |
| MIT-0043 | 28 | 1.00 | 0.19 |
| MIT-0055 | 28 | 0.39 | 0.36 |
| MIT-0063 | 14 | 0.40 | 0.35 |
| MIT-0084 | 28 | 1.00 | 0.29 |
| TAN-0012 | 26 | 1.00 | 1.00 |
| TAN-0046 | 22 | 1.00 | 0.26 |
| TAN-0060 | 20 | 1.00 | 0.24 |
| TAN-0064 | 24 | 1.00 | 0.29 |
| TAN-0065 | 24 | 0.93 | 0.68 |
| ZAY-0001 | 20 | 1.00 | 1.00 |
| ZAY-0016 | 14 | 1.00 | 0.88 |
| ZAY-0018 | 10 | 0.38 | 0.38 |
| ZAY-0024 | 20 | 1.00 | 0.24 |
| ZAY-0036 | 16 | 0.37 | 0.76 |
| ZAY-0037 | 16 | 1.00 | 0.55 |
| ZAY-0038 | 22 | 1.00 | 0.95 |
| ZAY-0040 | 24 | 0.65 | 0.21 |
| ZAY-0042 | 16 | 0.25 | 0.55 |
| ZAY-0044 | 22 | 1.00 | 0.83 |
| ZAY-0045 | 22 | 1.00 | 0.95 |
| ZAY-0058 | 22 | 1.00 | 1.00 |
| ZAY-0059 | 20 | 0.64 | 0.43 |
| ZAY-0136 | 34 | 0.20 | 0.19 |
| ZAY-0182 | 26 | 1.00 | 0.23 |
| ZAY-0196 | 22 | 1.00 | 0.32 |
| ZAY-0219 | 20 | 1.00 | 0.95 |

## Limits

- The cost of a run depends on the library: a poem in a form the library lacks, or a heavily broken poem, is cut badly. A broken line is cut where its meter is closest to a form, which can move the cut to the wrong side of a word.
- The meter alone does not know where one bayt ends and the next begins when both hemistichs have the same form; bayts are taken as every second hemistich, so one wrong cut shifts all later bayts. The rhyme at the end of every second hemistich is not yet used as a second cue.
- Mashtour poems have no pairing; their bayt boundary equals the hemistich boundary.
- Poem-level choice of the baḥr by majority is a design choice, not a ruling; the cuts are a proposal for the owner to confirm, never an edit.
