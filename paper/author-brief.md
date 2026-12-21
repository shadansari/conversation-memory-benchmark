# Decisions for a human author

This is an internal research aid. It records what evidence is available and what a researcher still needs to decide. The [working paper](memory-benchmark.pdf), [one-page explanation](explained.pdf) and [technical report](technical-report.pdf) include AI-generated text and figures. It has not been submitted. Keep this document separate from blinded review materials.

## The narrowest useful question

Suppose a service can already retrieve both versions of a report. Which sources should a reader still be able to cite? Replacing a person’s own statement about an incident can be appropriate. Replacing it on receipt of another person’s independent statement changes the answer to a question about the first person. This distinction matters even for two messages.

Use an example that can be checked by hand. In the [paired explorer](../reports/paired.html), find **chime**. Read the actual question, the first two messages and their headers in the disagreement and correction histories. Write down the required source on each side before inspecting the graph. Look for the ended edge after the second write, its appearance in the search list and the labels shown after filtering. Check the replies against the messages. Then inspect **stamp**, where a correction loses the new answer, and **window**, where an unfiltered reader cannot distinguish two histories.

To inspect the input outside the demo, [print the verified request and replies](../docs/analysis-data.md#see-exactly-what-the-ai-received). Check the display before looking at the answer key. The output separates literal evidence positions, citation labels, the recorded replies and grades.

## Questions a reviewer can reasonably ask

| Question | Evidence to evaluate | Limit |
|---|---|---|
| Is the small net change the contribution? | [Goyal §4.2](https://aclanthology.org/2026.nora-1.10.pdf#page=4), [CoMMA §3.4](https://aclanthology.org/2026.aacl-long.88.pdf#page=5) and [the topic check](../docs/concentration.md) | Goyal already traced offsetting gains and losses after introducing false speaker links. CoMMA already conditions read-time resolution on the question. Emphasize how changing the actual sender changes which source must remain usable, then trace the fate of that source. |
| Is retrieving ended edges a discovery? | [StaleBench, Table 20](https://arxiv.org/pdf/2611.19752v1#page=26) and the [selector comparison](../integrations/check_stalebench.py) | This is prior work. The new test varies the sender on a report whose replacement depends on identity. The store, backend, model and questions differ from the original study. |
| Have others tested disagreements? | [GroupAssistBench, Appendix A.4](https://arxiv.org/pdf/2611.04867v2#page=16), [SocialMemBench](https://arxiv.org/abs/2605.17789v2) and [MemoryLACE](https://arxiv.org/abs/2609.03201v1) | The question here remains answerable while a dispute is open. The [comparison with prior work](../docs/position.md) gives specific overlaps. |
| Does a tight context limit force the loss? | [Two-report coverage](../docs/evidence-budget.md) on the same lists, comparing a single slot with five | In the main experiment, one hit cannot carry both accounts. At five, keeping all candidates allows both in 46 of 48. This is a ceiling for a literal screen on a fixed pool. |
| Why call anything impossible? | [Citation limits](../docs/reader-limits.md) and the [independent recount](../integrations/verify_primary.py) | The demonstrated impossibility is supplying a required direct citation through the given labels. The answer could still be guessed or inferred. Stored text may survive. |
| Is the result an artifact of grading? | [Original and permissive answer screens](../reports/matched.md#how-strict-is-the-answer-rule), paired gains and losses, and [all 47 complete cases](../reports/transitions.html) | The exact tie on the 48 observed pairs is fragile. The simpler evidence counts precede answer grading. Human judgments are pending. |
| Can a trivial system pass? | [Transparent controls](../docs/paired-adapter.md) and the same-speaker, other-day branch | Yes. A simple lookup solves the initial schedule. The controlled examples diagnose a particular implementation decision. They cannot justify a general leaderboard. |
| Does the result depend on searching graph notes? | [Original messages](../docs/log-search.md#reader-results) and [which other reports reached the reader](../docs/log-search.md#both-accounts-in-view) | A simple lexical search supplied every required source. Readers still had trouble selecting the latest report. The selections change other messages, lengths and citation numbers. This is a separate check on the readers. |
| Is this a privacy evaluation of the stores? | [Development protocol](../docs/protocol.md) and [four histories](../reports/README.md) | Access is constant in the matched study. Seeded failures and controller-enforced scope cannot establish native enforcement or leakage in either product. |

## Decide which claims survive

* Lead with the [originally specified source-loss outcome](design-history.md) and show what the decision means for an attributed answer. Keep a primary 48-disagreement analysis distinct from the 47 complete five-branch reader comparisons. Give all missing or ungraded results.
* Identify every analysis added after the results. The two-key ranking study, grading alternatives and observed offset in total scores are exploratory. Repetitions of a situation test robustness. They do not increase the number of independent situations.
* Run the [offline replay](README.md#check-and-rebuild). Trace at least one failure, one unaffected case and one result that cuts against the proposed explanation using the actual records. A byte-identical replay establishes internal consistency only.
* Obtain independent [question and evidence judgments](../rating/README.md) before showing raters model answers. Keep the original labels, disagreements and explanations. Use the [joint organizer check](../docs/review.md#connecting-question-judgments-to-the-evidence-result) to see which losses have two clear question judgments and agreement on both sets of notes. Where a reported example has another defensible answer or the link misrepresents the evidence, qualify the interpretation and report the sensitivity. Do not silently repair inputs after inference.
* Have someone outside the authoring process devise a separate, sealed set of fictional situations with paraphrases, indirect corrections and distractors. Freeze the decision rule and planned comparisons first. Keep the existing items available for debugging.

## Contribution record

The project owner defined the problem, required exclusively fictional inputs and independence, prioritized a publication and directed the focus on earlier research. An AI assistant helped select and interpret literature, design experiments, generate the synthetic inputs, implement and run the software, analyze outcomes and prepare draft text and figures. This record does not establish human verification, individual authorship, consent to publish or eligibility for a particular venue.

The prospective author should keep their own record of specific research decisions, verification, writing, sources consulted, corrections and independent contributions. Check the [venue and disclosure requirements](../docs/publishing.md) against the live call before submission. The workshop discussed there requires a primarily human-authored paper. Its rules apply to the actual conduct and contributions, including the use of generated material. Rewording this draft alone cannot establish authorship.
