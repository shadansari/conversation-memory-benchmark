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

## Original wording

The [recorded comparison](../reports/readers-positions-study/comparison.json) covers all 48 pairs. Each model repeated 192 original control presentations with no observed changes in the responses or grades. The identical 28 requests when there was nothing to mask use shared calls within this experiment. In a masked slot the only text is “The reporter submitted an account.”

| Reader and condition | Disagreement | Correction | Total out of 96 | Both out of 48 | Same story loses disagreement and gains correction | Ungraded questions |
|---|---:|---:|---:|---:|---:|---:|
| Qwen · returned | 41 | 40 | 81 | 39 | — | 0 |
| Qwen · masked | 20 | 40 | 60 | 19 | 1 | 6 |
| Qwen · removed | 20 | 41 | 61 | 20 | 1 | 1 |
| Ministral · returned | 36 | 14 | 50 | 13 | — | 0 |
| Ministral · masked | 17 | 35 | 52 | 16 | 12 | 0 |
| Ministral · removed | 17 | 33 | 50 | 14 | 11 | 0 |

Masking and removal cost Ministral the same 19 disagreements. Masking gained 22 corrections and lost one relative to returned. All 20 corrections gained through removal also improved under masking. Going from masked to removed gained one and lost three corrections, with no change of disagreement grades. These are the same 48 pairs as in the exploratory all-pairs analysis. The main answer analysis uses 47 complete situations.

Qwen had six blank values after masking and one after removal. With masking, 17 definite disagreement losses and four previously correct answers going ungraded account for the decline from 41 to 20. Sixteen scored losses were shared with removal. For corrections, masking gained two and lost two. Removal gained the same two and lost one.

On 20 disagreements deletion removed the required label and its linked word. Masking kept all 20 labels. None of the displayed note texts in those cases still had the word. Neither model earned a pass there. Qwen returned 14 scorable answers and six blank values. Ministral asked for clarification in 18 and attempted answers in two. Before hiding the text, 17 of those Qwen replies and 16 of the Ministral replies had passed.

### Which one of two texts was left visible?

Both inputs had the same two source positions, the same headers and one placeholder. In the opposite mask only the text from the ended note remained. In the regular mask only the retained note's text remained. These are separate subsets of 15 disagreements and 33 corrections.

| Reader | Disagreement, ended → retained | Correction, ended → retained |
|---|---:|---:|
| Linked word present | 15 → 0 | 0 → 33 |
| Qwen | 12 → 0 | 0 → 27 |
| Ministral | 12 → 0 | 0 → 25 |

Four Qwen disagreement outputs with just the retained text were ungraded. Ten definite losses and two passes going ungraded explain the drop of 12. All other changes in this table were scorable. Showing the same number of positions and preserving the labels did not preserve performance. Visible words, their location and their token lengths all vary in this comparison.

## Rephrased reports

On the [second wording](../reports/readers-positions-wording/comparison.json), all 192 repeated controls per reader again matched the saved replies and grades. Across the two wordings each reader had 280 + 284 fresh calls. A repeated presentation can share one of those calls.

| Reader and condition | Disagreement | Correction | Total out of 96 | Both out of 48 | Same story loses disagreement and gains correction | Ungraded questions |
|---|---:|---:|---:|---:|---:|---:|
| Qwen · returned | 41 | 40 | 81 | 37 | — | 0 |
| Qwen · masked | 16 | 40 | 56 | 12 | 1 | 9 |
| Qwen · removed | 16 | 40 | 56 | 13 | 1 | 1 |
| Ministral · returned | 36 | 16 | 52 | 15 | — | 0 |
| Ministral · masked | 12 | 35 | 47 | 10 | 13 | 0 |
| Ministral · removed | 11 | 36 | 47 | 9 | 14 | 0 |

Ministral lost 24 disagreements and gained 19 corrections with the text hidden. All of those changes recurred when the notes were removed. Deletion also cost the *tune* disagreement and gained the *tracks* correction. Those two further changes cancel in the total. The *tune* history also stopped passing both questions.

Qwen's disagreement count fell by 25 with either intervention. In the masked condition 17 were definite losses, 8 previously passing answers became ungraded and one more answer was ungraded. Sixteen of the definite losses also appeared on deletion. On corrections, masking gained four and lost four. Deletion gained three and lost three. Each of those three wins and each of those three losses also occurred under masking.

Masking retained the 28 labels lost alongside the linked word under removal. No note text in those 28 cases retained the requested literal. Neither reader earned a pass there. Ministral requested clarification on all 28. Qwen attempted to answer, including nine blank values. Before masking the notes, 22 of those cases had passed for Ministral and 23 for Qwen.

| Reader | Disagreement, ended → retained | Correction, ended → retained |
|---|---:|---:|
| Linked word present | 20 → 0 | 0 → 26 |
| Qwen | 16 → 0 | 0 → 21 |
| Ministral | 16 → 0 | 0 → 18 |

Twelve Qwen disagreements became definite misses and four became ungraded. No other comparison in this two-note subset involved an ungraded result. Keeping headers and positions fixed does not rescue the old answer when the words describing it are gone. A placeholder changes how the request reads, including its token count. This comparison cannot isolate the effect of a particular name or token.
