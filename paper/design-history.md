# What was decided before the results?

This is an internal record of decisions, amendments and the main analysis. It is useful for preparing a paper. The project has **no external preregistration, sealed test, independent replication or completed human ratings**. A commit records a saved version. Commit order cannot prove what a researcher had already inspected. The descriptions below distinguish those facts.

## Map from plan to results

| Question in the [original study plan](../docs/attribution-study.md#estimands) | Original unit | Where to check it |
|---|---|---|
| Does the last source-linked occurrence disappear? | 48 scheduled late disagreements, with a second denominator restricted to those supported before filtering | The graph journal and [independent recount](../integrations/verify_primary.py) give 24/48 and 24/46. Twenty-one of the affected answers originally passed with direct citations. Table 4 also shows every branch. |
| Did the very same relationship end at the second receipt? | Each observed graph, with the matched comparison on situations completing five branches | [Study records](../reports/study/analysis.json), [path analysis](../reports/study/path.json), Table 4 and Appendix G. The strict screen ends the earlier edge in both branches of 18 complete situations, after disagreement only in three, correction only in 19 and neither in seven. |
| What can readers answer and cite on both branches? | Complete five-branch situations. The post-failure amendment additionally retains all observed pairs. | [Comparison](../reports/matched.md#which-situations-count), Figure 3, Tables 6–7 and Appendix K. On 47 complete situations, Qwen passes 38 → 20 pairs, Ministral 13 → 14. Including the extra pair changes the first count to 39. All 48 pairs appear in Appendices H–J. |
| What changes by topic and evidence criterion? | Same questions, grouped in 12 topic sets | [Population and topic tables](../reports/readers-study/populations.json), [sensitivity checks](../docs/secondary.md) and Appendix K. Each topic has four scheduled cases. The outdoors set has three complete cases. |

The published selector comparison and the pooled change in reader scores are **exploratory**. The plan specified the underlying validity policies, question contrast and pair scoring. It did not predict a tie, prescribe the two alternative relevance keys on fixed searches, or predict that the same situation would lose one answer while gaining another. The exact tie holds on the 48 observed pairs only under a particular grading rule. It disappears on the 47 complete situations. That distinction is important to the abstract.

The table and appendix numbers above refer to the [technical report](technical-report.pdf). The shorter [paper](memory-benchmark.pdf) tells the same story with its own figure and reference numbering.

## Local development sequence

These are short identifiers for this checkout. The first author metadata was corrected locally after the early designs were saved. That changed the commit identifiers of earlier versions. The trees and timestamps were preserved. Use the versions below in a full local checkout. The anonymous export omits Git history. Do not use these identifiers as a timestamp certification or a substitute for an external registration.

| Point of decision | Revisions | What was available |
|---|---|---|
| Development trial and explicit correction pilot | `270811c`, `64b243a` | Separate synthetic experiments. Early results and related work informed the matched study. |
| Matched study and models | `1c40d96`, `94a6af3`, `b10ec1e` | Main design, canonical inputs, two-reader comparison and alternative writer plan before the main graphs. The pilot was still being analyzed. |
| Completion amendment | `ba7bc4c`, `e96a8a5` | One agreement had exhausted retries. Preserve the failed prefix, report scheduled counts, analyze complete situations and keep observed pairs. Do not repeat selected failures. |
| Further specifications during collection | `906d094`, `5ed89b4`, `c310557`, `5eb587f` | Rephrasing, additional evidence and deadline checks, citation ceiling, second store. The initial failed agreement was known. These are exploratory. |
| Main graph observations | `88ee12a` | All 240 attempts archived. The following stages had access to the graph counts and ordinary answers. |
| After graph outcomes | `d3d6cb4`, `6ce7256`, `6d57389`, `178b234`, `8044216` | Four sender-by-day patterns, released selector comparison, changed question on fixed evidence, and eight-report extension with independently issued searches. |
| Further reader and retrieval checks | `4326973`, `e8aca4c`, `7ee0de0` | Additional proof criteria and lexical search. The decision to run the matched original-log readers followed inspection of the lexical rankings. |
| Main reader outcomes | `fba1c21`, `3745cd6` | The wording check on aggregate cancellation was specified **after seeing the original matched scores**. The first commit and the results commit have the same timestamp. Neither is a prediction for the original run. |
| After both reader results | `5ab50be`, `c4fa57e`, `1f3bcfd`, `21941cb` | Alternative value screens, unchanged-input repeats, following the original source on both branches, and optional reply review. The two additional value rules followed inspection of the replies. |
| Reconciliation with the original plan | `0cea392` | Earlier summaries emphasized 48 critical pairs. The manuscript now leads the matched analysis with all 47 complete situations and gives both sets by topic. No question, reply or score changed. |
| Shared evidence budget | `cee4f61` | The [two-target coverage check](../docs/evidence-budget.md) followed the observed first-rank exchanges. The alternative writer was still running. We specified the categories before examining its graph results and before the rephrased and eight-report experiments. |
| After both writers | `bdd3525` | The [date audit](../docs/writer-dates.md) followed inspection of both writers’ date patterns and the offsets between peer branches. It preceded collection of the rephrased histories. |
| Fixed evidence positions | `b58f6f4` | We read Jiang et al. after both writers’ results and the first unchanged reader repeat. The [presentation comparison](../docs/fixed-positions.md) specifies the conditions and the two-hit subset before the inference for it and before the rephrased graphs. |
| Rephrased graph results | `d57d0ba` | We compared the first writes and graph coverage before examining the second reader run. Only one distinct first-write request gave different recorded output, across five branches of one situation. |
| Question mix | `b995eea` | We specified a [weighting sensitivity](../docs/mix.md) for disagreement and correction after inspecting original reader scores and both Qwen graph runs. Rephrased reader calls were in progress. |
| Rephrased reader results and short paper | `5e50337`, `33c9e2a` | The report follows the same situations through two wordings. The shorter paper and the older technical draft use the same recorded results. |
| Second store and grading | `fe40010`, `3d7ad5e` | The [wording audit](../docs/transfer.md#follow-up-on-answer-wording) followed the ordinary Qwen bank responses. We inspected all its late misses before specifying this comparison. The matched reader requests were in progress. |
| Visibility of dates | `96963c4`, `2c53ba2` | We inspected the chime example and other wrong-day answers before specifying and running [the date check](../docs/transfer.md#could-the-reader-see-both-event-dates). No change to the primary grades. |
| Second store and text masking | `5c205b7`, `9688abe`, `0ecd25d` | Both store runs precede the new masking results. We chose to highlight the early correction branch after reading the second store results. The fixed-position schedule used all observed late pairs. |
| Three questions | `f7a3c0b`, `b01c380`, `c79a8ff` | We read the original answers to the [three questions](../docs/objectives.md) before specifying the comparison of answers with *changes* in rank. At that point we knew which four latest-submission answers each model lost on reordering. The second wording was running. We selected *roof* to illustrate a shared loss. |
| Citation wording | `fe39084` | We added [alternative answer and source criteria](../docs/objectives.md#does-the-answer-wording-explain-the-ranking-result) for these questions after reading both sets of replies. Two longer Ministral phrases prompted the check. |

## Check the historical files

Run `python3.11 -ISB paper/check_history.py` in the full Git checkout. It reads the specific historical blobs locally and compares them with the main worker digests, unchanged code and input files. It also checks the study functions for the planned evidence, grading screens and branch summaries. The collection and analysis driver intentionally changed to support failure accounting and the other schedules. Inspect `git diff 1c40d96 HEAD -- integrations/study.py docs/attribution-study.md` for that distinction. Neither the optional history check nor the [ordinary reproduction](README.md#check-and-rebuild) can certify that the experimental plan was followed outside the recorded artifacts.
