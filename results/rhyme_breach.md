# Rhyme (qāfiya) breach detection (O4)

Rule-based, nothing trained, so every line of the 56 poems whose rhyme structure the engine classes as madmouma is scored; the 2 unclassified poems are skipped (MIT-0119, ZAY-0036). **Negatives** = the real lines as the owner left them (legitimate variants included). **Positives** = copies of a poem with one line's last word swapped for the last word of a line of another poem (known breach); type rawi = other rawī, type radf = same rawī, other radf. Seeds 1-3, up to two lines per poem, seed and type; the donor words are used in memory only.
The prevalence of breaches below is set by this design, so AP is only comparable inside this table; the false-alarm rate at recall 0.9 is independent of it. Intervals: bootstrap over poems, 500 draws, **sampling noise only**. The score is the ordinal severity of the engine's rhyme reason (0 ok … 3 rawī differs).

## Engine rhyme check (phonetic, from the owner's readings)

| set | legit lines | breaches | prevalence | AP | false-alarm rate at recall 0.9 | recall (any flag) | false alarms (any flag) |
|---|---|---|---|---|---|---|---|
| full | 1298 | 630 | 0.327 | 0.989 [0.977, 0.998] | 0.008 [0.003, 0.013] | 1.000 | 0.008 |
| clean | 533 | 266 | 0.333 | 0.984 [0.960, 1.000] | 0.008 [0.000, 0.017] | 1.000 | 0.008 |
| full minus weak poems | 1254 | 606 | 0.326 | 0.989 [0.977, 0.998] | 0.007 [0.002, 0.012] | 1.000 | 0.007 |

- type rawi: 336 breaches, AP 0.988 [0.971, 1.000], false-alarm rate at recall 0.9 0.003 [0.000, 0.007]
- type radf: 294 breaches, AP 0.960 [0.918, 0.992], false-alarm rate at recall 0.9 0.008 [0.003, 0.013]

## Baseline: printed last letter differs from the class's usual (spelling only)

| set | legit lines | breaches | prevalence | AP | false-alarm rate at recall 0.9 | recall (any flag) | false alarms (any flag) |
|---|---|---|---|---|---|---|---|
| full | 1298 | 630 | 0.327 | 0.778 [0.738, 0.817] | 1.000 [1.000, 1.000] | 0.684 | 0.032 |
| clean | 533 | 266 | 0.333 | 0.777 [0.716, 0.828] | 1.000 [1.000, 1.000] | 0.692 | 0.038 |
| full minus weak poems | 1254 | 606 | 0.326 | 0.778 [0.737, 0.817] | 1.000 [1.000, 1.000] | 0.688 | 0.033 |

- type rawi: 336 breaches, AP 0.889 [0.832, 0.947], false-alarm rate at recall 0.9 0.032 [0.014, 0.052]
- type radf: 294 breaches, AP 0.404 [0.335, 0.487], false-alarm rate at recall 0.9 1.000 [1.000, 1.000]

## Where the engine's false alarms on legitimate lines sit

| severity | lines |
|---|---|
| 0 | 1288 |
| 2 | 6 |
| 3 | 4 |

## Limits of this test

- Breaches are synthetic and single (one swapped last word in a poem of about two dozen lines), and the donor words come from the same corpus. A poem with many deviant endings would shift the class reference itself; the engine would then flag the minority, which is a design property, not a finding.
- A radf difference counts as a breach here because the engine reports it as a reason; whether Bu Nasser rules it a breach in Nabati is not settled (`TODO(expert)`). The rawī type is the clear one.
- Repeated rhyme words (دوس) and rhyme strain (عسف) are not tested: the first is evidence for a human only, the second is not machine-detectable in Phase 1.
- The 2 poems with an unclassified rhyme structure and all mashtour/taghrouda poems (none in the gold) are outside this test.
