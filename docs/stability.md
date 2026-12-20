# Repeat the same evidence comparison

This check was chosen **after** seeing the two-reader primary results, action categories, grading sensitivity, and the unchanged Qwen writer subset. It was prompted by prior work during the alternative-writer run. There is no external preregistration. The primary evidence-loss outcome, the original reader results, and the other collection schedules stay fixed.

[Yan et al.](https://arxiv.org/abs/2011.09161v3) study losses on formerly correct predictions. [RAGFlip, §3.2](https://arxiv.org/pdf/2610.07266v1#page=3) separates changes in retrieval support on the same queries. [Fang et al., Table 3 and Appendix F](https://arxiv.org/pdf/2611.39847v2#page=8) show why changes after a memory-system edit need a comparison to what changes without the edit. We apply that caution to the observed answers. Our intervention affects the view of a fixed search list. There is no training, memory evolution or retriever replacement in this comparison.

## Predefined scope

Use all 48 late disagreement and correction pairs from the primary run. Repeat each question with returned evidence and validity-filtered evidence. Use both original readers. Do two more invocations per model in separate fresh local server sessions. This produces three evaluations of each question and presentation, counting the first matched run. There are 192 scheduled calls per reader per repeat and 768 new calls total. Replay exactly the original request for each combination of question and presentation, including the same source-label map. Hold runtime, weight digests, templates, temperature zero and seed 42 constant. Verify the actual input digest for each model against the first run.

Within each repeat, give even identical requests their own calls. This deliberately removes within-phase answer reuse for the control. Order the requests by a digest of the repeat label, the original job token and the occurrence identity. Do not select cases or order by the first answer or its grade. No stability token is sent to the model. Leave the two graphs and their searches unchanged. Keep failures and unknown outcomes separately. If execution fails, preserve the incomplete session outside the complete records.

## Checks

1. For each model, compare unchanged presentations across all three runs. Check raw output digests, parsed replies, values, citation grades and the combined decision. Preserve per-item disagreement records. Distinguish a change of serialization or whitespace from a change in grade. Report within-repeat differences when returned and filtered requests are identical.
2. For each branch and for the pair, measure passing before and after filtering in each run. Count a stable gain only when the unfiltered answer fails in all three evaluations and the filtered answer passes in all three. Reverse those predicates for a stable loss. A pair passes only if both components pass. A scored failure on either component rules out the pair. No unresolved individual score is a scored failure.
3. Show the original gains and losses that meet these stability conditions, unresolved comparisons and any inconsistent grades. Count situations with a stable loss on disagreement and stable gain on correction. Do not pool repeats into a larger sample of situations.

These are repeatability checks at fixed decoding settings on one computer. They cannot establish sampling stability, the model's causal use of any single fact, the accuracy of the synthetic answer key, or transfer to other systems. A stable grader error will also repeat.

## Run and inspect

The 192 presentations in each repeat cover 164 distinct original requests per model. In 28 of 96 comparisons the two policies had identical reader inputs. In the initial run those two views shared an answer. Both extra sessions make separate calls on all of them, including those 28. Each repeat's order and job tokens have their own hash. The [script](../integrations/stability.py) derives them from inputs alone.

~~~sh
python3.11 -ISB integrations/stability.py --plan
python3.11 -ISB integrations/crossread.py --experiment stability-a --plan
python3.11 -ISB integrations/crossread.py --experiment stability-b --plan
~~~

For local inference, follow the [reader procedure](readers.md) with `--experiment stability-a` and then `--experiment stability-b` in different new destinations. Keep the original study reader results. Use the default reports tree with the two new portable directories `readers-stability-a` and `readers-stability-b`. The comparison requires all four new sets of calls. Use a new output path if a comparison already exists.

~~~sh
python3.11 -ISB integrations/stability.py --out reports/readers-study/stability.json
python3.11 -ISB integrations/stability.py --check
~~~

The comparison treats the server choice object, decoded reply, ordered raw value strings, visible correctness, citation correctness and cited pass as distinct. A change in model text can leave all grades unchanged. A stable blank or otherwise ungraded field is reported as open.

## Outcomes

The [comparison](../reports/readers-study/stability.json) verifies 768 new calls. All requests matched the earlier bytes and source maps. All 768 returned the same model choice digest as the corresponding original. The parsed responses, values, visible scores, direct proof scores and combined grades were unchanged too. Both repeat sessions made separate calls for the 28 comparisons whose two presentations were identical within each model. Neither model changed any of those outputs.

| Reader | Late comparison | Pass both ways | Gained | Lost | Miss both ways | Ungraded | Inconsistent |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen | Disagreement | 20 | 0 | 20 | 7 | 1 | 0 |
| Qwen | Correction | 39 | 2 | 1 | 6 | 0 | 0 |
| Qwen | Both questions | 19 | 1 | 19 | 8 | 1 | 0 |
| Ministral | Disagreement | 17 | 0 | 19 | 12 | 0 | 0 |
| Ministral | Correction | 13 | 20 | 1 | 14 | 0 | 0 |
| Ministral | Both questions | 6 | 8 | 7 | 27 | 0 | 0 |

Rows use all 48 observed pairs. A gain or loss here requires a scored change from returned evidence to filtered evidence in **all three** evaluations. The same disagreement loss and correction gain coincided in one situation with Qwen and eleven with Ministral. On the roof disagreement Qwen again produced a blank value after filtering. That comparison stays ungraded.

The control establishes repeatability on this hardware for these prompts and decoding settings, with cache reuse across presentations disabled at the comparison layer in the repeat runs. It leaves uncertainty about model sampling, other hardware and the grading rule. In particular it cannot rule out an error repeated consistently. The [presentation control](fixed-positions.md) asks a different question about keeping citation options fixed.
