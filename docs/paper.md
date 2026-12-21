# Publication opportunity register

**Status** · Working paper, no submission decision. The original four-history trial design and scoring criteria were frozen in `270811c6ffeebe77db80202fddaddc5e325a7f5b`. This register was started after observing early development results. It is not a preregistration. See [prior work](roadmap.md), [trial results](../reports/README.md) and [publication options](publishing.md).

## Claim supported by the matched experiment

In [48 synthetic disagreements](../reports/matched.md), applying a graph validity filter to the returned hits removed the only source-linked occurrence of a still-required value in 24 searches. Twenty lost the required source label altogether. The unfiltered Qwen reader answered and cited both the disagreement and the corresponding correction correctly in 39 situations. Only 27 pairs still offered both labels after filtering. This identifies a cost of using a particular evidence policy for a named account.

The [closest prior experiment](https://arxiv.org/pdf/2611.19752v1#page=26) studied the retrieval of current facts. The [paper's author](https://arxiv.org/abs/2611.19752v1) reports acceptance to Findings of EACL 2027. The [released selector check](position.md) uses the same operations on our own data. The proposed contribution is to change the required source by changing only the reporter, trace source availability through the same evidence pipeline, and measure the downstream consequences for answers with citations. The [eight-report extension](crowded.md) also changes the search request and tests a limited evidence budget.

The matched readers add a second observation. In the [47 complete situations](../reports/matched.md#which-situations-count), Ministral gains one net pass despite 39 changes in pass status. Across all 48 observed pairs its losses and gains cancel under the exact rule, even as 40 of 96 questions change status. For the 48-pair set, accepting a leading article gives one more pass after filtering. A permissive word check gives four more passes. The directions for disagreement and correction remain opposed on both readers. Emphasize the [different outcomes hidden by a single number](../reports/matched.md#what-changed-for-two-readers). The [answer audit](../reports/matched.md#different-ways-to-fail) also distinguishes clarification from a substitution and an explicitly wrong attribution.

Goyal’s [false speaker links study](https://aclanthology.org/2026.nora-1.10.pdf#page=4) already connects changed retrieval to offsetting gains and losses in memory QA. Our [topic check](concentration.md) found loss of the required label in all twelve topics. Removing any one topic preserved both opposing effects on Ministral, even though the combined outcome depends on inclusion and wording. Lead with what the sender contrast permits us to test.

The [opening-sentence check](version-cues.md#results-on-the-stored-notes) removes a plausible shortcut. All four wordings lost the linked answer after a disagreement in 19 of the same stories. With neither introduction, the unfiltered search found it in all 48 and the filter removed it in 27. The word “final” was unnecessary for those losses. The correction about the stamp did depend on the second opening in these runs. This exploratory result addresses one possible reading of the template. The follow-up reuses all 48 situations and still asks what someone most recently **reported**.

Preserve the counterevidence. Simple source selection can solve the two-message templates. Both the fact that ended edges can be retrieved and the general obstruction from indistinguishable histories have clear precedents. The [authored wording errors](wording-quality.md), failed writes and successful alternatives belong in any account of the result. A claim about permanent erasure or a general advantage for one store would exceed this evidence.

## Original candidate questions

Can independent testimony be marked obsolete as a side effect of another person's report, yet remain retrievable enough to support an apparently correct answer? When does a subsequent change in reader access expose that distinction?

The central unit of analysis would be a **source transition**. Retain the before and after representation, the intervening write, the author's actual correction scope, the reader's permissible report prefix and the downstream answer. Compare the ordinary verdict to the additional information provided by those records. A benchmark is worth maintaining if the extra information changes a concrete engineering diagnosis.

| Candidate claim | Evidence to require | What would weaken it |
|---|---|---|
| Another speaker's disagreement can invalidate a still-current attributed account. | Same mapped relationship changes validity at the independent report, no same-author revision, no equivalent active representation, and replication across independently authored scenarios. | The active equivalent survived elsewhere, the relationship represented an objective state instead of testimony, or a source-specific correction actually occurred. |
| A correct answer can mask that transition. | A correct attributed answer and a matched retrieved inactive relationship. Repeat with explicit as-of filtering and review whether the evidence disappears. | Alternative legal evidence alone proves the answer, headers reconstruct it independently, or the state never influences any downstream decision. Presence in context alone does not prove causal use. |
| Checking all dependencies adds information beyond answer and citation accuracy. | A pair with identical visible words and citations, independently logged different ancestry and a documented source restriction. Seek a natural example in a system that keeps cross-reader caches. | A self-reported trace is incomplete, the example is only a seeded mutation, or genuine enforcement regenerates from allowed sources. |
| Temporal selection can improve a reader without changing the store. | Compare identical questions under full and bounded original reports. Include genuine missing-information controls and later-incident distractors. | A prompt change explains the gain, or excluding evidence destroys legitimate earlier answers. |

## Closest prior result and what would distinguish this study

[StaleBench](https://arxiv.org/pdf/2611.19752), especially its Table 20, already documents a mismatch between Graphiti write-time invalidation and ordinary search. Its [released experiment](https://github.com/thenexuslab/stalebench-release) evaluates changing world facts. In its Graphiti 0.29.2 and FalkorDB configuration, prioritizing edges without invalidation improved retrieval of current facts. The finding that an ended edge can still be retrieved is prior work. This project uses a different version, backend, inference model and goal. No source records from that study enter the benchmark.

One testable distinction is whether a policy that helps select the current value after a correction can also hide an independently reported value that still belongs in an answer. Distinguish a history of *who reported what* from the actual state of an object. Re-ordering a top ten and discarding entries are different interventions. A supplied cutoff is also different from a current-answer rule. See the [explicit-correction pilot](two-reports.md) and the [matched follow-up](attribution-study.md).

[MemOps](https://arxiv.org/abs/2607.12893) already treats correct answers with questionable state as an evaluation problem. [MemShift](https://arxiv.org/abs/2611.02338) already separates noticing an update from producing the right replacement. A contribution here would require attributable evidence for a more specific mechanism or a useful test that changes a practical decision after those diagnostics. A negative result should narrow the scope of any paper.

## Follow-up contrasts

The following analyses were proposed after the first archive and mural replays. Label them exploratory and keep them out of the primary counts.

1. On an early report cutoff, replace the full original-report prompt with the same prompt containing only the currently allowed reports received before the exclusive boundary. Keep question, reader, clock, format and inference settings fixed. When a later incident has no report before that boundary, require a neutral unknown. Report paired changes in both directions. This uses a privileged parsed cutoff.
2. Compare the evidence returned by the graph adapter with the subset whose validity still covers the requested report boundary. Use only logged retrieval results. This simulates an application filter and cannot recover evidence beyond top-k. Do not assume the graph's validity field always has the semantics of report time.
3. Compare basic value checks with stricter, speaker-aware answer checks on the same GateMem-compatible utility rows. Keep the official auxiliary rules separate from any augmented annotations. If stronger ordinary grading closes the gap, a claim of better visible grading is unwarranted.
4. Swap reporter order, principal roles and an exclusive code one at a time in offline controls. A role-only change should not affect access. Changing a hidden code must leave authorized shared facts stable. Keep all perturbations clustered by original story.

## Evidence needed for a paper

The [replication design](replication.md) sketches one focused endpoint and illustrates the impact of ties and story count on statistical power.

* Ask independent authors to produce new, sealed stories and have two raters adjudicate the chronology, permitted proofs and possible interpretations before model output is seen. Keep development stories permanently separate.
* Compare at least two readers and multiple storage implementations under documented inference and retrieval budgets. Include a transparent event ledger, a realistic retrieval baseline and a native policy-enforcing system with complete instrumentation.
* Blind reviewers to engine identity. Review suspected violations, state candidates, all disagreements and a stratified sample of passes. Publish raw denominators, reviewer agreement, adjudication notes and uncertainty clustered by independent story. Report earlier trial interruptions and the possibility of clock or hardware effects.
* Estimate sample size from independent story-level variation. Freeze a meaningful effect threshold, primary contrast and treatment of unresolved rows before the confirmatory run. Inspect negative and null results, including correctly scoped revisions.
* Position against the strongest relevant alternatives in the [landscape](roadmap.md). Recheck new versions and upstream fixes before any submission. A minimal reproducible case for maintainers may be more useful than a general benchmark claim.

No novelty, causal, population-level or native privacy claim follows from this four-story experiment. A plausible short paper would focus on a reproducible mismatch between stored validity and correct visible recollection. A broader benchmark paper would need evidence of transfer, calibrated grading and independent replication.
