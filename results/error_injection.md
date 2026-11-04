# Rhythm error detection (T6, val)

Controls: 296 val lines the scanner calls سليم. One variant per line and error type, made on a copy of the reading with seed 11. Detection means the scanner's wazn verdict is not سليم. Precision counts a control as a false positive when the unmodified line is itself flagged (zero by construction here, because the controls are سليم); so P is 1.0 whenever anything is detected, and the informative numbers are recall and the split by whether the injection changed the Khalīlī string at all.

| error type | variants | detected | missed | false pos. | P | R | F1 | variants that change the Khalīlī string | recall on those |
|---|---|---|---|---|---|---|---|---|---|
| swap_harakah | 296 | 190 | 106 | 0 | 1.000 | 0.642 | 0.782 | 193 | 0.984 |
| drop_letter | 296 | 227 | 69 | 0 | 1.000 | 0.767 | 0.868 | 295 | 0.769 |
| swap_word | 288 | 232 | 56 | 0 | 1.000 | 0.806 | 0.892 | 258 | 0.899 |
| **all** | 880 | 649 | 231 | 0 | 1.000 | 0.738 | 0.849 | | |

A vowel-quality swap (fatha, damma, kasra among themselves) does not change moving / still letters, so a rhythm scanner cannot see it by design; that is why recall on swap_harakah is bounded by the share of swaps that flip a vowel to sukun or back.

## Real flagged lines (val)

The val gold has 20 lines the scanner does not call سليم (kasr or review). The scanner flags 20 of them, which holds by construction: these verdicts come from the same scanner. This row is a consistency check, not independent evidence of detection quality. Whether each such line is a real error or an allowed Nabati variant is for Bu Nasser and the owner.
