# Segmentation (O1) scored against DS12

Segmenter: `src/emirati_poetry/segment.py` (line breaks, runs of three or more spaces, pairing or balanced cut for transcripts; no model). Gold: DS12 boundaries, which come from DS01's lines. Document-level means (each document counts once). **Headline: WindowDiff** (0 is perfect, window = half the mean gold segment); Pk beside it. Boundary F1 is for hemistich boundaries exact and within 2 characters, and for verse-line (bayt) boundaries exact; **exact match** = every hemistich boundary of the document right.
The book documents carry the extractor's own layout (four spaces between hemistichs), so their scores show that the layout rule reads it back; the **transcripts** (typed by hand, layout varies) are where the rules are really tested. Rules were developed on train + val documents only; the test documents are scored below, once (the test split holds only 3 transcripts, so a perfect test score says little about the hand-typed layouts).

## train+val

| group | docs | WindowDiff | Pk | hemistich F1 | hemistich F1 (±2) | bayt F1 | exact match |
|---|---|---|---|---|---|---|---|
| KHA | 17 | 0.0171 | 0.0171 | 0.937 | 0.937 | 1.000 | 0.647 |
| MAJ | 20 | 0.0000 | 0.0000 | 1.000 | 1.000 | 1.000 | 1.000 |
| MIT | 98 | 0.0000 | 0.0000 | 1.000 | 1.000 | 1.000 | 1.000 |
| TAN | 89 | 0.0000 | 0.0000 | 1.000 | 1.000 | 1.000 | 1.000 |
| ZAY | 173 | 0.0000 | 0.0000 | 0.977 | 0.977 | 0.994 | 0.977 |
| all | 397 | 0.0007 | 0.0007 | 0.987 | 0.987 | 0.998 | 0.975 |
| book | 380 | 0.0000 | 0.0000 | 0.989 | 0.989 | 0.997 | 0.989 |
| transcript | 17 | 0.0171 | 0.0171 | 0.937 | 0.937 | 1.000 | 0.647 |

## test

| group | docs | WindowDiff | Pk | hemistich F1 | hemistich F1 (±2) | bayt F1 | exact match |
|---|---|---|---|---|---|---|---|
| KHA | 3 | 0.0000 | 0.0000 | 1.000 | 1.000 | 1.000 | 1.000 |
| MAJ | 2 | 0.0000 | 0.0000 | 1.000 | 1.000 | 1.000 | 1.000 |
| MIT | 29 | 0.0000 | 0.0000 | 1.000 | 1.000 | 1.000 | 1.000 |
| TAN | 17 | 0.0000 | 0.0000 | 1.000 | 1.000 | 1.000 | 1.000 |
| ZAY | 52 | 0.0000 | 0.0000 | 1.000 | 1.000 | 1.000 | 1.000 |
| all | 103 | 0.0000 | 0.0000 | 1.000 | 1.000 | 1.000 | 1.000 |
| book | 100 | 0.0000 | 0.0000 | 1.000 | 1.000 | 1.000 | 1.000 |
| transcript | 3 | 0.0000 | 0.0000 | 1.000 | 1.000 | 1.000 | 1.000 |

## Documents where a hemistich boundary is wrong

10 of 500: ZAY-0062 (0.0), ZAY-0063 (0.0), ZAY-0091 (0.0), ZAY-0092 (0.0), KHA-0024 (0.031), KHA-0038 (0.035), KHA-0039 (0.075), KHA-0049 (0.052), KHA-0076 (0.056), KHA-0076-R (0.042)
