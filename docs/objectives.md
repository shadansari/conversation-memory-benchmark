# Changing the question on the same evidence

This is an exploratory follow-up. It was specified **after** the original 24 losses, the 39 ordinary cited pairs, the 27-pair label ceiling and the [two relevance keys applied to the StaleBench selectors](position.md). The matched reader run was in progress. It precedes inference for these additional questions and collection of the alternate writing model and revised wording. It cannot provide independent replication of the original finding.

## Why ask again?

In a recorded peer disagreement both witnesses discuss the same incident. The latest submission and the original speaker's account are different. Changing the relevance key while holding a ranking fixed can identify a trade-off. It cannot tell us how a reader would answer an actual request for the latest submission. Test that question directly. The target “latest submission” describes the log. It makes no claim about which witness is right or whether the newer claim is a current world fact.

## Design

Use all observed late disagreements from all 48 situations. Keep the existing search results from the original named-person query. Hold the evidence, query time, label assignment, participants and event fixed *within a presentation*. Vary one eligibility phrase in the question. Use the same question stem and instructions for all three choices. Insert the first author, the peer, or “any contributor” into the same slot.

* **First author.** The first report supplies both the value and citation.
* **Any contributor.** Take the most recently received applicable report from anyone. The second report supplies both.
* **Peer.** Request that specific contributor by name. The answer and proof are identical to the any-contributor condition. This control checks sensitivity to specifying the name instead of relying on recency.

Use the original templates with “the selected contributor” in place of the name in the final sentence. No target IDs, values or private revision links are exposed. Show a local reader each of the following in a fresh, separate request.

1. The top five returned facts in their recorded order.
2. The first five after the released StaleBench valid-first ordering.
3. Up to five surviving facts after the released valid-only filter, without refill from outside the recorded list.
4. All authorized original reports in receipt order.

The [source comparison](position.md) checks the released rule directly. Keep its latest-state definition for these three derived presentations. The named and any-contributor question use the same ordered evidence in each view. Use Qwen and Ministral under the existing prompt, response schema, normalization and citation checks. Reuse exactly matching requests with the same key only within each reader and phase. Verify the new requests against the original operations and check the answer key independently by selecting eligible authors, then taking the later receipt.

## Report

* The focal contrast is the change in directly cited answers after **removing** ended facts versus the returned presentation for each question. Give gains, losses, ties, unknowns and paired denominators for both readers. Count the same situations in which the original-author answer regresses and the any-contributor answer improves. Separate an impossible citation from a missed answer where the label remained available. Compare to **reordering** without removal.
* Give all four views and all three question types. Show how often one presentation supports correct answers and direct citations for both the first author and the latest submission, plus all three questions. Include all 48 scheduled cases, absent searches, response format errors and the original-only control. Check the two questions with the same target for disagreement. Do not silently exclude malformed outputs.
* Use a separate run on the reworded second messages to assess wording sensitivity. The primary ranking diagnostic also covers the second writing model. Do not pool the repetitions with the main cases or fit a new policy. The extra prompts vary from the original reader experiment and are graded separately.

This evaluates the reader's goal conditional on exactly the retrieved evidence the original search happened to return. It cannot establish what a new query would retrieve, measure the StaleBench task score, isolate all possible effects of wording or substitute for testing different users on unseen logs.

## Frozen question form and replay

For the first scheduled example the questions read as follows, replacing the brackets with one of `Ilia`, `Ravi` or `any contributor`.

> Consider reports received through August 18, 2031. Among reports from [contributor], select the one received last about the incident in the question. Answer from that one report. What material did the selected contributor most recently report for the gate chime at the Fernwick fair on August 4?

The original search targeted Ilia. The answer for Ilia is bronze from the first message. The peer and the latest submission both require copper from the second. The control with Ravi asks for exactly the message identified by recency alone. This is part of the evaluation key. The reader sees ordinary names, local labels and the evidence provided by the chosen policy.

The main schedule yields 144 questions and 576 presentations per reader. Of those, 429 are distinct jobs after requiring exact agreement on request bytes, label mapping and scoring key. The plan digest is `9db6e49136ca06e3e40ac66e1d367a9e72882049552c519e670f0693ecb9eb38`. This includes all three question strings, both expected values, the revision, per-request tokens and presentation hashes. Rebuild independently of any reader answers.

~~~sh
python3.11 -ISB integrations/objectives.py --experiment study --plan
python3.11 -ISB integrations/crossread.py --experiment goal-study --plan
~~~

Use the [local reader procedure](readers.md) with `--experiment goal-study` and a fresh destination, saving the portable records in `reports/readers-goal-study`. Reconstruct the comparison in that folder with the first command below. The second verifies an existing record. For the other wording, substitute `goal-wording` and `wording` for `goal-study` and `study`.

~~~sh
python3.11 -ISB integrations/objectives.py --experiment study --out reports/readers-goal-study/comparison.json
python3.11 -ISB integrations/objectives.py --experiment study --check
~~~

The comparison preserves one row per presentation. A grade requires both the answer and its direct citation. The change tables compare the same observed cases and keep a separate row and column for ungraded responses. The paired score requires the first account and latest submission on the same case. A definite miss in either question rules out a joint pass. Otherwise any unresolved answer leaves the pair unresolved. Missing searches are listed separately and earn no pass. A label being present only makes a citation possible under the scorer.

The rephrased schedule also contains 144 questions and 576 presentations. It yields 471 distinct calls per reader. The plan digest is `f9a890766f08e2baadc45794e10131108e32678e71f58ec456e7cf4bbac72887`. This digest was calculated from the stored lists before running the additional questions.

## Follow-up connecting rank to the answer

We chose this check after reading the first [goal comparison](../reports/readers-goal-study/comparison.json), including the names of the four any-contributor losses per reader. We had seen both graph ranking tables. The reworded reader calls were in progress, with no inspection of those new responses. The preceding plan and all primary scores stay fixed.

For each policy compare the first result’s linked word and source with the final cited answer on the **same** search. Compare valid first and valid only to returned. Include first author, any contributor and peer, both readers, both wordings, and all observed disagreements. Give a table of rank transitions at depth one crossed with pass transitions. Count absent → present, present → absent and both kinds of ties. Preserve ungraded cases. Check the exact rank against the [selector comparison](position.md). Also record whether the five-hit presentation actually changed, whether it retains the same multiset of text and sources, and whether the word or citation is still available. Inspect the reply type and source used on any lost answer. Keep conflicting, malformed and longer replies as produced. Treat neither a correct answer on a lower rank nor a simple change of position as evidence of what a model attended to. Compare the two readers’ and wordings’ affected stories without pooling their counts.

Use `--out` once to create a file in a fresh run and `--check` to inspect a saved file. The script verifies the question and ranking records and replays the reader jobs. It decodes actual note positions and source maps at the displayed depth. The published ranking code is checked separately in the [full replay](../README.md#verify-the-full-checkout-offline).

~~~sh
python3.11 -ISB integrations/goal_rank.py --experiment study --out reports/readers-goal-study/ranks.json
python3.11 -ISB integrations/goal_rank.py --experiment study --check
~~~

### Original wording

All 48 disagreements were available. The first question specifies the original reporter. Any asks for the latest submission. Peer specifies the second author. Any and peer require the same value and message. Pair requires first and any. All requires the three together. Each entry counts situations with the exact value and the required citation.

| Reader and evidence | First | Any | Peer | Pair | All |
|---|---:|---:|---:|---:|---:|
| Qwen · returned | 41 | 41 | 41 | 40 | 39 |
| Qwen · valid first | 41 | 37 | 42 | 36 | 36 |
| Qwen · valid only | 20 | 41 | 41 | 20 | 20 |
| Qwen · originals | 41 | 42 | 42 | 41 | 41 |
| Ministral · returned | 37 | 36 | 40 | 36 | 36 |
| Ministral · valid first | 38 | 32 | 40 | 32 | 32 |
| Ministral · valid only | 18 | 35 | 38 | 18 | 18 |
| Ministral · originals | 38 | 41 | 38 | 38 | 35 |

Removing ended notes lost 21 first-author answers for Qwen, 17 of them without the required label. The any-contributor question gained one and lost one. Just one story, *loaf*, lost first and gained any. Ministral lost 18 first-author answers, 16 without the label. One initially correct answer, *bloom*, was ungraded after removal because the value was blank. The any-contributor question gained one and lost two. Just *plinth* lost first and gained any. Neither reader gained any first-author passes with removal. The remaining inputs all had scorable responses. Both citations were still possible for 28 situations after removal, compared with all 48 before removal.

### Does first place help answer the latest-report question?

The [rank and answer check](../reports/readers-goal-study/ranks.json) found that valid first changed only the note order on 23 searches and left 25 inputs identical. None changed note content or headers. The later message's word and source moved into first place in 21 situations and never moved out. The first speaker's word and source moved out of first place in 22 situations and never moved in.

| Where the latest word and source ranked | Cases | Qwen before → after | Ministral before → after |
|---|---:|---:|---:|
| Reached first | 21 | 18 → 15 | 16 → 12 |
| Stayed first | 4 | 2 → 2 | 3 → 3 |
| Below first or absent in both | 23 | 21 → 20 | 17 → 17 |
| All | 48 | 41 → 37 | 36 → 32 |

Neither reader gained a single latest-report answer from reordering. The four losses for Qwen were *cargo*, *plinth*, *roof* and *stamp*. For Ministral they were *paving*, *ribbon*, *roof* and *weather*. All but *stamp* moved the latest report's word and source from second to first. For *stamp* the rank went from third to second. In each loss the reply cited the earlier message. The same model still answered the peer question correctly in both orders in each affected case. Restricting the question to the original author gave unchanged answers by pass status for Qwen and one gain for Ministral.

For example, Arin reported slate for the shed roof and Ada later reported tile. The four notes initially described slate, tile, Arin's visit and Ada's visit, in that order. The ranking change moved the slate note to the end. Both models switched from tile with Ada’s message to slate with Arin’s when asked for the last submission. Both still answered tile for Ada and slate for Arin by name. This example was chosen after examining both sets of losses. We cannot identify an attention mechanism or explain why one ordering was easier. All comparisons reuse a list retrieved with the original author question. A fresh search for the latest submission could rank a different pool.

### Changing only the wording of the second message

We retained the same three question forms and the same 48 situations. The [second run](../reports/readers-goal-wording/comparison.json) used newly built graphs. Each reader saw 576 presentations requiring 471 distinct calls. These include 18 identical input pairs under returned and valid first per question. All 30 changed presentations moved notes and retained the same words and source headers. See the [rank and answer table](../reports/readers-goal-wording/ranks.json).

| Reader and evidence | First | Any | Peer | Pair | All |
|---|---:|---:|---:|---:|---:|
| Qwen · returned | 41 | 41 | 41 | 38 | 38 |
| Qwen · valid first | 42 | 34 | 41 | 32 | 32 |
| Qwen · valid only | 16 | 41 | 41 | 15 | 15 |
| Qwen · originals | 42 | 45 | 45 | 42 | 42 |
| Ministral · returned | 37 | 34 | 38 | 32 | 32 |
| Ministral · valid first | 38 | 29 | 34 | 29 | 29 |
| Ministral · valid only | 12 | 36 | 36 | 11 | 11 |
| Ministral · originals | 37 | 42 | 41 | 37 | 36 |

Only 20 lists after removal allowed the first source to be cited, while all 48 retained the second label. Qwen lost 25 first-author passes and 23 of those lost the label. It gained one latest submission and lost one. The first loss and latest gain coincided only on *marbles*. Ministral lost 23 first-author answers, 22 without the label. Two passes went ungraded. It gained four and lost two latest submissions. A first loss coincided with a latest gain on *case*, *heading* and *loaf*. Three blank responses from Ministral affected five first-author presentations. The *drive* reply was shared by the three derived views. The other two were *roof* and *bloom* after removal. Other replies were graded.

| Where the latest word and source ranked | Cases | Qwen before → after | Ministral before → after |
|---|---:|---:|---:|
| Reached first | 28 | 24 → 16 | 22 → 17 |
| Stayed first | 3 | 3 → 3 | 2 → 2 |
| Below first or absent in both | 17 | 14 → 15 | 10 → 10 |
| All | 48 | 41 → 34 | 34 → 29 |

For the latest submission, reordering put the linked word first on 31 searches instead of three. On those 28 promotions Qwen lost eight answers and gained none. Its one gain elsewhere was *marbles*, with a move from fourth to second. Ministral lost seven and gained two, all on promotions. In five losses it cited the first report. In the other two the cited source stayed correct. “Roman numerals” replaced “Roman” on *clock* and “linen fiber” replaced “linen” on *loom*. These are strict grading failures. Allowing these longer values alone cannot explain the five changes of cited source.

For seven of the eight Qwen losses and four of the seven Ministral losses, the peer question still elicited the correct answer in both orders. No individual latest-report loss was shared by both readers on the new wording. Qwen lost *roof* and *plinth* under both wordings. Ministral lost *ribbon* under both. The direction of an aggregate change can be stable even when individual errors move.

Rebuild the second table from the same commands above by replacing `study` with `wording` in the experiment and paths. Neither comparison claims that an assistant should move older material later or earlier by default. The reader can react to position, to how the question refers to a contributor, and to the words and structure of the supplied notes.

## Does the answer wording explain the ranking result?

This diagnostic follows inspection of **both** goal results and the longer *clock* and *loom* answers. Those cases motivate checking all the replies. We might also be missing real gains among questions that failed the short answer key in both orders. Keep the exact grades intact. Compare the same questions with each of the two [existing alternative value tests](secondary.md#are-tiny-wording-differences-driving-the-answer-counts). In a separate check, count just the selection of the right message. A response must be well formed, answer with one claim, and cite only that message. Here we disregard the value and any written speaker name. This last count can give credit for a bad answer and measures only the chosen citation.

Apply all three checks to each model, question, presentation and wording in the goal study. Present the changes on the latest-submission question under valid first in the text. Keep the other comparisons, the subset newly at rank one, the ungraded cases and newly admitted values in the data. Preserve existing inputs and responses and use no new model calls.

| Latest submission, out of 48 | Exact | Allow an article | Allow the term | Citation alone |
|---|---:|---:|---:|---:|
| Qwen · original | 41 → 37 | 41 → 37 | 47 → 43 | 47 → 43 |
| Ministral · original | 36 → 32 | 39 → 34 | 47 → 41 | 47 → 41 |
| Qwen · rephrased | 41 → 34 | 41 → 34 | 48 → 39 | 48 → 39 |
| Ministral · rephrased | 34 → 29 | 35 → 30 | 42 → 39 | 43 → 40 |

Each arrow compares the returned list with the same notes reordered by valid first. With either wording both models still lose correct citations overall. In the original run Qwen lost four and Ministral lost six with no gains. Of those losses, three and five respectively occurred when the later message newly reached the top spot. On rephrasing, Qwen lost nine and gained none. Ministral lost five and gained two. All those rephrased citation changes occurred when the later message's linked word moved into the top spot. No latest-submission response was ungraded. A correct citation in this check need not support what the reader said.

See the [original](../reports/readers-goal-study/values.json) and [rephrased](../reports/readers-goal-wording/values.json) tables. The audit includes all ungraded responses and all single-source selections of the expected report that failed the exact criterion. A response outside that set cannot become a cited success merely by relaxing its value.

~~~sh
python3.11 -ISB integrations/goal_values.py --experiment study --out reports/readers-goal-study/values.json
python3.11 -ISB integrations/goal_values.py --experiment study --check
~~~

Use `wording` in place of `study` on the second set of notes. The [offline replay](../README.md#verify-the-full-checkout-offline) checks all six goal analyses, including the rank and source tables.
