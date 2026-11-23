# Proposal: a "fit for use" score that counts cost and privacy (13 Nov 2026, not yet calculated)

Asma's instruction of 13 Nov 2026: "regarding the score for me it is better if it is not costly and not leaving the person's
device ... let me agree on methodology before calculating". Nothing below is computed; the pronunciation score of
`results/metrics_guide.md` §2 stays as it is (quality only, higher is better). This file records the options so that she can pick one.

## What the reader needs to decide

Three things matter to a reader choosing a model, and they are not on one scale: how well it reads (the pronunciation score,
higher is better), what it costs per 1,000 hemistichs (lower is better), and whether the poem leaves the reader's device
(no is better; a hosted model also needs five of her readings per line in few-shot mode). Any single number that mixes them
hides a weight choice, so the weights must be hers and must be printed beside the number.

## Option A (recommended): constraints first, then quality

The reader states the constraints that matter to them, and the table answers with the best row under each. No weights.

| use case | constraint | answer is the highest pronunciation score among rows that satisfy it |
|---|---|---|
| private, offline (a reader's own poems, a school, an archive) | text never leaves the device | ByT5 today |
| cheap at scale (a diwan of 10,000 hemistichs) | at most 1 USD per 1,000 hemistichs | ByT5 today (GPT few-shot and Haiku few-shot are the hosted runners-up) |
| best reading regardless of cost or privacy | none | Gemini few-shot or Opus few-shot today |
| no readings of hers available at run time | zero-shot or learned only | ByT5 today |

Why first: it answers the reader's real question ("which one for me") without an arbitrary weight, and it is what the guide already
prints as three bullets. It becomes a small table and a chart with the constraint regions shaded.

## Option B: Pareto front

Plot every row on (score, cost, on-device) and mark the rows that no other row beats on all three at once. A reader then picks
along the front. Today the front would be ByT5 (on device, 0 USD), Haiku few-shot and GPT few-shot (under 1 USD), Opus few-shot,
Gemini few-shot. Rows off the front (Sonnet, Qwen, all zero-shot rows) are dominated and can be set aside. No weights either;
it pairs well with A as the chart.

## Option C: one weighted "fit for use" number (only if she wants a single column)

fit = w_q × pronunciation score + w_c × (1 − cost term) + w_p × privacy

- cost term = log10(1 + USD per 1,000 hemistichs) / log10(1 + 100), so 0 USD gives 0, 100 USD gives 1 (lower cost is better)
- privacy = 1 if the text stays on the device, 0 if it leaves; few-shot rows that need her readings at run time could lose a further 0.5
- weights to be chosen by her; a starting point that reflects "not costly and not leaving the device": w_q 0.5, w_c 0.25, w_p 0.25
- higher is better; the equal-weight variant is printed beside it, as for the pronunciation score

With those weights ByT5 would lead by construction (score 0.841 + full cost and privacy credit); the hosted few-shot rows would
lose about 0.25–0.5 of the available 0.5. The number is only as meaningful as the weights, which is why A and B are offered first.

## What is needed from her

1. Which option (A, B, A+B, or C). My recommendation: A as the table and B as the chart; C only if the capstone wants one column.
2. If C: the three weights and whether the few-shot "needs your readings" penalty applies.
3. Whether seconds per hemistich joins the constraints (ByT5 0.09 s against 5–50 s hosted).

Once agreed, `pipeline/eval/metrics_report.py` gets the table (and the chart) in §2 of the guide, with the direction of every column
stated in its header.

## Decision (Asma, 13 Nov 2026, later)

"B+C; for C: 0.7 for quality and sukun placement, 0.2 for privacy, 0.1 for cost." Implemented in `pipeline/eval/metrics_report.py`
(`FIT_WEIGHTS`, `fit_score`, `pareto_front`) and printed in `results/metrics_guide.md` §2 and `results/figures/score_vs_cost.png`.
Quality is the pronunciation score, in which mark error (0.25) and sukun recall (0.10) already carry sukun placement; if she wants
sukun recall counted again on its own, split the 0.7 (for example 0.5 score + 0.2 sukun recall) and re-run. No extra penalty for
few-shot rows needing her readings; that stays a column. Seconds per hemistich stays a column, not a term.
