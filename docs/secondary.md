# Interpreting paired results

These checks supplement the [planned endpoints](attribution-study.md). They were specified during collection, before summarizing the 48 situations, after the pilots and the [word-difference control](paired-adapter.md). They are exploratory. They do not change the stored observations, selection rules or answer grades.

## Where did the evidence go?

For the required proposition, track one hit containing both the literal and the report link. Distinguish initial absence in search from filtering a linked hit out of the supplied list. A surviving link and a surviving mention can occur in different hits. For lost hits report whether the validity ended at the second arrival, at an event date, at some other time or whether the start prevented inclusion. Count each query once and preserve every hit in the underlying journal.

Within each speaker branch inspect the relationship between the strict closure screen and loss of support. A strict closure requires that a matching first edge acquired an end at the second receipt with no active equivalent under the screen. Verify the particular relationship still appears at search before connecting that transition to a retrieved loss. Also report other losses and closures. Use names or source links as alternative tests. Analyze subsets in which ordinary visible answers and citations were correct. Any decomposition is a description of the recorded path, with no proof of which words determined the answer.

## A deadline shared by five different histories

The first message and the earlier question are identical within one situation. The five second messages arrive after this deadline. All five early queries therefore require the same answer and proof. Even a fully authorized later message can be distracting. Count distinct evidence presentations, differences in rendered replies and success with citations across all five. Show how many derived presentations link to later reports and how many contain a distinctive alternative value absent from the timely message. A literal may occur by chance, in negated text or as an unrelated reference. Do not interpret later context as a privacy violation.

The original answers and source order can change when building fresh stores. Check the result separately on situations with identical normalized first snapshots. Within the reader comparison, identical prompts with the same interpretation map and key deliberately share a result. Comparing output variation conditional on a fixed first input and seeing the traces still cannot attribute all later differences to one intervention. Evidence equality is also worth measuring directly.

## Scoring and replication

Give each reader's paired successes on the late contrast, the five late branches, the five early branches and all ten queries. Show the results conditional on all five stores completing and on both critical stores completing. Missing searches and unresolved outputs both prevent a scheduled pass. Distinguish them from a scored failure. Recalculate with explicit speaker names required on top of the original grading rule as a sensitivity check. A single named-speaker question allows omission of the name by design. The stricter count probes formatting, with no claim that an omitted name on such a question amounts to incorrect attribution.

When comparing wording or writing model, intersect the observed counterparts before reporting paired effects. Separately list missing cases and show all scheduled denominators. Compare changed first snapshots with the unmodified repeat as context. Do not assign the same weight to 48 authored situations as to independently sampled participants, or infer population uncertainty from the number of model calls.

See [when any reader could pass](reader-limits.md) for an additional check on the availability of the required citation label. This distinguishes lacking a source label from lacking a literal match.

## Replay and interpretation

```sh
python3.11 -ISB integrations/evidence_path.py --experiment pilot --check
python3.11 -ISB integrations/reader_matrix.py --experiment pilot --check
```

For a separate run substitute `study` or `wording` for either command. For the first command alone, `repeat` and `alternate` audit the two store-only controls. The second command accepts `compare` to compare the two sets of words. Use `--out` with a new filename instead of `--check` to derive a fresh summary from the underlying receipts. A different reports root can be supplied with `--reports`.

The [pilot path summary](../reports/recheck/path.json) links the two snapshots and search outcomes. Of the four late peer disagreements, the three losses each removed the only required literal and every link to its source. All three left a nonempty list. For the four corrections, the target itself changes. An ended original edge can then coexist with continued support for the required new value.

The [pilot answer table](../reports/readers-pilot/matrix.json) shows the effect of requiring an explicit repeated name. For the guarded policy, the original rule gives four cited pairs to each reader. Requiring both successful replies to repeat the name gives Qwen four and Ministral three. The four cases have no additional same-speaker incident. Every policy that produced the same early evidence in all four branches also produced the same graded answers within the comparison, as expected under exact input reuse. Equal replies alone could also be consistently wrong.

## Sensitivity to what counts as a good citation

**Additional exploratory comparison.** This was specified after inspecting the ordinary Qwen results and pilot grades. Qwen had finished the matched reader run and Ministral was still running. We had not summarized the matched reader results. The primary outcome remains source-linked literal loss.

A reader can give the right value with the wrong citation. It can also pick the right source while including irrelevant references. Measure the following four nested criteria on the original disagreement and correction pair, then on the wording variant. Keep the same unknown grades under each criterion. Restrict reported comparisons to the same observed questions. Retain the scheduled count of 48 per phase, without treating rephrased items as additional evidence about prevalence.

1. The visible answer passes the fixed grading contract, without requiring the citation to be correct.
2. The visible answer passes and the claim includes the required report even if it also cites other reports.
3. The visible answer passes and the citation contains exactly the required report. This is the original paired outcome.
4. The preceding condition holds and the displayed evidence contains the exact word linked to that report. A failure here can reflect a valid paraphrase. A pass can coexist with a misleading or negated sentence. This is a sensitivity check on display, without an entailment or faithfulness claim.

Compare the issued lists and validity filter for both branches and for joint success. Preserve gain, loss, miss, pass, unresolved and absent cells. Among lost strict successes, distinguish wrong visible answers, correct visible answers missing their evidence and correct answers carrying surplus citations. Cross-tabulate the affected situations between readers. An ungraded reply is never recoded to choose the more favorable answer. An absent report label prevents both citation-based criteria even if extra sources would otherwise be tolerated. Reconstruct comparisons by direct report ID and actual field content. Use the original scores unmodified.

~~~sh
python3.11 -ISB integrations/proof_sensitivity.py --experiment study --check
~~~

Substitute `wording` for the second schedule. Use `--out` with a new filename to generate the comparison. The [audit](../integrations/proof_sensitivity.py) treats an answer as visible only under the original accepted action, complete set of values and attribution. Its relaxed measure changes only whether surplus claims of support disqualify an otherwise correct reply. The overlap table distinguishes a scored regression from an ungraded outcome in either reader.

## Which visible actions changed?

**Supplement after the first matched results.** We had already seen the branch transitions, four proof criteria and both responses on the gate chime. On that first item, after filtering the disagreement, Qwen supplied the peer's value and Ministral requested clarification. These scored outcomes have different implications. We had not grouped actions across all losses or started the changed-wording collection when we added the check below. Apply it to both schedules.

Compare the returned and valid-only presentations on the observed critical questions. Use the existing success rule. Within scored losses, classify the newly failing reply. Within scored gains, classify the previously failing reply. Track both directions and both branches separately. Keep changes involving an ungraded response distinct from scored changes.

* Record abstentions (`unknown`) and requests for clarification separately from answers.
* For a single claimed answer, compare the normalized value to the reported alternatives. Distinguish the required value with some other error, the competing value, and a different string. A multi-claim answer has its own category. Always keep the speaker slot as explicit target author, explicit peer, empty or another string, and the source set as target only, competing only, neither, both or another combination.
* In particular, count how often an answer lost after a disagreement contains just the peer's value and cites only the peer's message. Describe when the requested name is explicitly attached. An empty speaker under the single-person format does not constitute an explicit statement of identity. A citation to the peer's claim may support the words while failing to answer the question.
* Give the same classification for the original misses repaired by filtering on corrections. Here both reports have the same speaker. The alternative is the first version, which the scoring contract treats as superseded for that question.

These are deterministic descriptions of structured actions and exact values. No inference about intention, truth, causal use of a specific fact, inferred beliefs, safe behavior or rates in deployment follows.

## Are tiny wording differences driving the answer counts?

**Exploratory and motivated by an observed miss.** The main action audit found that Ministral replied “a sun” on the filtered banner correction, attached the requested speaker and cited the right report. The required value is “sun”. The exact rule scores this as a failure. Its answer on the jam disagreement was “fig jam” when the requested answer was “plum” and the competing one was “fig”. There the extra noun does not explain away the error.

Before counting any other newly accepted answers, specify two alternative value screens. Recalculate answer-and-citation scores on both late critical branches for all eight presentations on both wordings. Retain the original action, single-value requirement, attribution check, exact citation and unknown statuses.

1. Admit the original answer or an exact match after stripping **one** leading English article (`a`, `an` or `the`) and following space from the normalized response. Leave punctuation and remaining strings untouched.
2. Admit the original answer or an answer containing the required term at word boundaries and no occurrence of the competing term. This check may admit a negation or a misleading phrase. Treat it as a permissive sensitivity screen. It is unsuited to main scoring.

Give every additional accepted string and its call reference. Compare returned with valid only on both individual branches and jointly. Report gross changes, net counts and how many reversals concern the same situation. Give missing questions and unknowns. A score that changes under these perturbations should qualify the headline even if its direction remains the same. Human semantic judgment remains a separate task.
