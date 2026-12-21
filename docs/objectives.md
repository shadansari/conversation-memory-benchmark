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
