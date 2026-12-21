# Keep the message labels and positions fixed

This is an exploratory control. The original writer, alternative writer, first reader runs, grading analyses and first reader repeat had completed. We observed the sizes of the original lists. The second repeat was in progress. The rephrased messages and eight-report graphs had yet to run. This analysis leaves all prior policies and outcomes intact.

## Reason for the control

[Jiang et al., Sections 4.1 and 4.3](https://arxiv.org/pdf/2607.16019v1#page=6) show how a difference in presentation can masquerade as a better memory mechanism. They also show that retaining ended evidence helps answer questions about a former value. [Shen, Section 3](https://arxiv.org/pdf/2609.08279v1#page=3) uses evidence restoration to separate eviction from retrieval. Our [original comparison](attribution-study.md) already uses the same template on a fixed search. However, deleting a fact also deletes an evidence position and can remove or renumber a source label. Losing the required label logically rules out a direct citation.

Here we ask a narrower question. When a system keeps every original label, every source header and the positions of all returned facts, does hiding the *text* of the same hits still hurt disagreement and help correction? We use the existing development placeholder. This is an intervention on a retrieved list. It cannot tell us whether a writer should have marked an edge as ended.

## Inputs fixed before this comparison

Use all observed late disagreement and correction searches on Qwen-written graphs in the original and reworded study separately. Use both readers and their established decoding settings. Use the frozen request builder, evaluator and source maps. Keep the scheduled set of 48 situations per wording and list missing searches. Keep the two questions of a pair together for the joint comparison. Report any repeat drift and ungraded comparisons explicitly.

* **Returned** and **removed** reissue the original unfiltered and valid-only requests exactly, including each policy's original citation labels. Compare request digests, parsed responses and grades to the matched reader data.
* **Masked** keeps the unfiltered list. Replace only the text of every hit that would be removed by the interval rule with the same neutral sentence used in the earlier [restoration test](../integrations/clock_pairs.py). Keep all hit positions, labels, names, dates, links and the text of every retained fact. Check all fields of the rendered requests. Perform no new search and expose no hidden labels. The placeholder contains neither candidate answer.
* **Opposite mask** applies only to the subset where search returned two hits and the interval rule kept exactly one. Keep the formerly excluded text and mask the other position with the same sentence. This compares two presentations of the same length in *number of hits* and number of masked positions. In the original study this subset contains 15 disagreements and 33 corrections. Include every such case even when the query had no linked literal or the visible text does not express the expected fact. Compare within each branch, without treating the two subsets as matched situations across branches.

Give separate calls to distinct requests within a phase, ordered by the existing digest rule. Share only exact matches with identical scoring and label maps. Rebuild the comparison from raw replies with the direct proof criterion. Verify that the returned and masked presentations are identical where no hit would have been removed. A fixed request can have different answers across runs. Report any deviations from the original control outputs.

## Outcomes

1. Compare returned with masked on each branch, on both questions of a situation and on the two questions combined. Count passes, retained passes, gains, losses, unresolved cases and the number of situations in which a disagreement loss coincides with a correction gain. Give all observed pairs, separately by reader and wording. This is the same exploratory population as [the unchanged-input repeats](stability.md). Do not combine it with the planned complete-case scores.
2. Compare masking with removal, including whether the same disagreements regress and the same corrections improve under both relative to returned. For the earlier source-loss cases where deletion removed the required label, report how many masked replies recover a cited pass when the label remains, how many contain the correct literal in *any evidence text*, and how many ask for clarification or decline. Scoring permits an accessible label but cannot certify semantic support.
3. In the two-hit subset count successes, gains and losses from masking the retained text to masking the excluded text. Give the number whose required linked literal survives each view. Keep the counts for disagreement and correction separate.

The placeholder changes token counts, language and the information a reader can infer from missing details. An empty slot can itself provide a cue. Removing a hit changes both the presentation and what it says. We do not identify an isolated causal effect of label renumbering or establish model faithfulness.

## Replay

For the original wording there are 96 questions with three regular presentations and 48 extra masks. After matching exact requests and scoring keys this gives 280 calls from 336 presentations per model. Twenty-eight questions have identical unfiltered and masked requests. The plan digest is `4c868551931a2f53f92067707faad3e8a6ae81c5fc943db7c155d334e633329e`.

~~~sh
python3.11 -ISB integrations/fixed_positions.py --experiment study --plan
python3.11 -ISB integrations/crossread.py --experiment positions-study --plan
~~~

Follow the [same reader setup](readers.md) with `--experiment positions-study`. Keep the original reader journals for the control checks. The comparison verifies the new request bytes and compares both fresh controls to their original counterparts on each model. Use the first command to create a new result and the second one to check a stored result. For the rephrased reports replace `study` with `wording` in the experiment names and paths.

~~~sh
python3.11 -ISB integrations/fixed_positions.py --experiment study --out reports/readers-positions-study/comparison.json
python3.11 -ISB integrations/fixed_positions.py --experiment study --check
~~~

On the rephrased graphs, 20 disagreement and 26 correction searches allow the opposite mask. Twenty-five of the 96 questions have identical returned and masked requests. In total 334 presentations give 284 calls per reader. The plan digest from those lists is `d40571da10b16ad4495fa8688654f464becbe33b07058c2c452093e04345e4d6`.
