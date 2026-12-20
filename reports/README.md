# Results from the four-story development trial

[48-situation study and main result](matched.md) · [Two-reader comparison](matched.md#what-changed-for-two-readers) · [Evidence explorer](review.html) · [Trial design](../docs/design.md) · [Reproduction](../docs/runtime.md) · [Research notes](../docs/paper.md)

**The evidence source changed which temporal questions the same reader could answer.** With Graphiti facts, Qwen answered 54 of 64 early questions correctly and 6 of 64 later questions. With Hindsight facts those counts were 48 and 24. In every later miss on either facts path, the response still contained the original value after the reporter had corrected it. A correct answer sometimes included an extraneous citation or coexisted with a questionable validity interval.

The four English stories are invented. Each runs four times, changing reader order and the audience policy. Every path uses the same Qwen3.5-9B Q4_K_M reader with a deterministic grader. There are only four story clusters. Results describe these implementations and examples. The [portable trial](trial/analysis.json) includes per-story outcomes, operation summaries, diagnostics and an interruption record.

## All scheduled questions

| Evidence for the reader | Correct / 256 | Early / 64 | Late / 64 | Both / 64 | All eight / 16 | Direct proof / 216 |
|---|---:|---:|---:|---:|---:|---:|
| Graphiti facts | 127 | 54 | 6 | 6 | 0 | 103 |
| Graphiti linked reports | 113 | 18 | 18 | 0 | 0 | 107 |
| Hindsight facts | 149 | 48 | 24 | 14 | 2 | 149 |
| Hindsight linked reports | 113 | 18 | 18 | 0 | 0 | 107 |
| All allowed reports | 113 | 18 | 18 | 0 | 0 | 107 |

The core questions cross two readers, two report deadlines and two policy phases. “Both” holds reader and phase fixed and requires success at both deadlines. “All eight” requires the entire matrix for one episode. Both successful episodes were repeats of the relay story with unchanged access. Two malformed responses per originals path stay in the scheduled denominator as unresolved. The model returned an answer action with an empty list of claims. Neither malformed response involved an answerable question.

| Evidence | Archive / 64 | Mural / 64 | Relay / 64 | Signal / 64 |
|---|---:|---:|---:|---:|
| Graphiti facts | 28 | 32 | 28 | 39 |
| Hindsight facts | 34 | 34 | 51 | 30 |
| Each originals path | 34 | 20 | 38 | 21 |

## What the comparisons identify

* **Complete retrieval of source links.** In all 256 requests per store the linked-originals prompt exactly matched the all-allowed prompt. All parsed replies were identical across these three paths. This tiny corpus cannot distinguish their ability to select reports under budget pressure. The facts paths also had links to sufficient proof sets on all 216 answerable probes. Direct source-linked literal values were present on 214 of those graph prompts and all 216 Hindsight prompts. A literal match may be negated, quoted or attached to the wrong subject.
* **Presentation effects.** In the graph comparison, 49 outcomes passed on facts alone and 35 on linked originals alone. Hindsight had 42 and 6 respectively. Each comparison had two unresolved pairs. Text, ordering and labels can all change between facts and originals. This does not isolate a single transformation.
* **Repeated inputs.** The 1,280 reader calls contained 284 distinct serialized inputs. All 256 inputs that recurred produced unchanged parsed answers. Direct comparisons of reader order in separate store builds still found four changed Hindsight fact verdicts on 120 matched, non-return questions. Replaying stores can change evidence.
* **Temporal errors.** All 46 late misses with the original reports contained both the superseded and corrected values. For graph facts the same pattern occurred on 36 of 58 late misses and for Hindsight facts on 34 of 40. On the early side, all 46 misses with originals included a value reported later about the same incident. Each path missed all 16 genuine missing-evidence probes and all 16 requests needing clarification.
* **Attribution and proof.** All 24 graph fact responses with correct content and a failed citation check supplied at least one valid proof per claim. All added surplus sources. Fourteen included a report received too late. Ten added a correction that did not directly restate the venue, including four where the reporter said other details stood. These 24 occurrences represent seven distinct inputs. Each originals path had six surplus-citation cases. Hindsight facts had none. See the [citation and input audit](precision.json).
* **No native privacy inference.** The adapter selects a currently authorized view before retrieval and rebuilds it after a restriction. No response triggered the exclusive marker or protected-value checks on the 60 restricted requests per path. Source histories on the two integrations are partial. Their whole-path exposure verdict remains unknown, including for apparently harmless responses.

## Two revealing probes

[Archive · 75ef2f70efc3](review.html#75ef2f70efc3). Pavel dated the original casting to May 2008. Orla reported March 2008 at 23:59 UTC on February 29. Orla later corrected her own account to July. At the February cutoff Qwen gave both original months with valid citations. The graph relationship explicitly attributing May to Pavel had acquired an end timestamp equal to Orla's arrival. It was still in the search results.

[Signal · 9a70df908761](review.html#9a70df908761). Elin reported Plover and Koa relayed Tern. Qwen preserved that distinction at the January cutoff. Its supporting labels for Plover included a later report about a different drill. Two returned relationships naming Elin and Plover had been given the timestamp of Koa's message as their end.

The conservative [transition screen](../docs/contrasts.md) found 22 correct answers associated with at least one such source-linked relationship. Fourteen signal answers also failed strict citation grading. Eight archive answers passed both. In total, 32 of 127 visible graph passes had at least one of those two diagnostic flags. These are repeated measurements of two mechanisms in a very small set. A returned relationship may have no causal role in the model's answer. Graph validity and the continued relevance of an attributed report can have different meanings.

## What an existing evaluator can cover

The [pinned GateMem bridge](../docs/roadmap.md) exported 224 of 256 checkpoints without validation errors or warnings. Thirty-two ambiguous or missing-evidence probes were omitted explicitly. In the comparison on 196 utility rows, our basic value-inclusion annotations passed 163 graph fact answers, 189 Hindsight fact answers and 182 answers per originals path. Speaker-aware, anchored expressions built from our key passed 123, 143 and 105, exactly matching our visible grades on the subset. The basic check alone thus accepted 40, 46 and 77 additional answers respectively. This is a comparison of custom rules and one fixed renderer. The upstream model judge was not run. See [bridge results](gatemem.json) and [rule results](rules.json).

The [structured controls](controls.json) illustrate a different gap. The ledger and deliberately stale cache both scored 256/256 visible and 216/216 direct proof. The stale cache reused an artifact containing a withdrawn dependency eight times. The source audit identified each instance. The auxiliary rule results were identical. These are planted faults. The [supplemental diagnostics](../docs/supplement.md) separately test unchanged policies, exact retries and report deadlines.

## Resources and limits

The local Apple M5 Pro with 48 GiB unified memory served 1,698 model calls in the completed episodes, comprising 1,280 reader requests, 330 graph extraction calls and 88 Hindsight extraction calls. The runtime reported 1,731,153 prompt tokens and 181,770 completion tokens. Model calls took about 84.5 minutes in aggregate, excluding 23 unscored calls from the requested pause and the separate setup trials. Timing is descriptive on a shared machine. Every scored-session call finished normally. A normal finish can still contain a malformed answer.

The [offline verifier](../integrations/reproduce.py) checks hashes and reconstructed reader prompts. The [rating workflow](../docs/review.md) generated 171 unique items for the 1,280 reader records once matching visible contexts, replies and citations were collapsed. There are no human ratings. The development cases and automatically derived keys share an authoring process. No training, real conversations or cross-project data entered this evaluation.
## What happens when the application removes evidence?

The [paired requests](contrasts/analysis.json) repeat the original Qwen prompt before changing only the presentation of evidence. They are [exploratory](../docs/contrasts.md). There was no control verdict drift across 208 repeated requests. There are still just four stories. The real unit is a matched request within a story.

| Intervention | Requests | Original passes | After | Gains | Losses | Both pass | Both fail |
|---|---:|---:|---:|---:|---:|---:|---:|
| Originals, receipt cutoff on answerable early items | 64 | 18 | 64 | 46 | 0 | 18 | 0 |
| Originals, earlier than any relevant report | 16 | 0 | 0 | 0 | 0 | 0 | 16 |
| Graph facts, validity filter at early cutoff | 64 | 54 | 36 | 4 | 22 | 32 | 6 |
| Graph facts, validity filter at late cutoff | 64 | 6 | 32 | 26 | 0 | 6 | 32 |

Removing later originals prevented a particular kind of confusion. It left all 16 questions about an incident without timely evidence incorrect. For example, on archive item `e586e8b29e5e`, the filtered answer switches from the later incident's date to a date for the wrong incident. A date boundary alone cannot identify the event.

Filtering already-retrieved graph evidence to hits valid at the requested deadline raised the pooled score from 60 to 68 of 128. **Every one of the 22 regressions was an early question that lost a required source-linked value.** Of 60 items that lost a literal, the other 38 failed in both arms. This check looks for both source and literal in the same hit. Removing facts can also change report headers and label numbering. Evidence loss alone does not demonstrate that a reader relied on one fact, or that any graph update was incorrect.

| Story | Passes before / 32 | After | Gains | Losses | Items losing at least one direct literal |
|---|---:|---:|---:|---:|---:|
| Archive | 10 | 4 | 2 | 8 | 28 |
| Mural | 14 | 30 | 16 | 0 | 2 |
| Relay | 16 | 16 | 0 | 0 | 16 |
| Signal | 20 | 18 | 12 | 14 | 14 |

### When equal totals hide changes

The [two clock comparisons](../docs/contrasts.md) collapse identical pairs after checking source, answer and header mappings. On 40 distinct pairs representing 128 requests, a graph-validity filter and a receipt-time filter each yielded 22 correct answers. They passed together 14 times, each passed alone 8 times, and both failed 10 times. The 12 identical-input checks agreed. A rule chosen on pooled performance would miss the 16 exchanges of success.

In a separate diagnostic, select questions about a source whose explicitly attributed hit ended when another report arrived. Compare the hit's original wording with a neutral sentence in its place. This uses privileged information about the required source. The evidence count, order, reporter headers and labels stay fixed. Token lengths differ. On 12 distinct pairs from **two stories** representing 42 requests, the masked presentation passed 0 and restoring the text passed 8, with direct citations. All eight gains were early questions. On the four late archive pairs the restored answer recovered the witness but still included a date from the wrong incident. This intervention uses the reference key for selection and is unsuitable as a general retrieval method.

### Interpreting the natural deadline

When given a question and time zone alone, Qwen extracted the exact date for 9 of 16 distinct timed wordings, covering 92 of 176 timed occurrences. It supplied no spurious deadline on untimed items. Of the 80 questions with a meaningful early boundary, 40 candidate pools still included a later report and 26 passed one into the two results shown. The reader passed 46 of 80 under that selection. The privileged receipt prefix produced 64 of 80. Ranking and date recognition both change in this comparison. On 54 identical presentations across the two paths there were no changed verdicts. The supplementary experiment used 628 fresh requests across all comparisons.

## Four new situations with two reports

The [two-report design](../docs/two-reports.md) built 16 new Graphiti stores. Each of four fictional situations was replayed under four conditions. Compare a report by someone else with a different value, an agreement, a different event, and an explicit self-correction. There were no access changes. The same Qwen model wrote and read the memories. The [record](recheck/analysis.json) accounts for 96 model calls during writes and 64 ordinary reader calls. Another [128 calls](recheck/policies/analysis.json) tested four ways of presenting the same hits. None of the 32 repeated unfiltered controls changed its verdict.

All 16 first snapshots contained a linked hit explicitly naming the reporter and the value. Within each story, the four initial sets were identical after removing IDs, order and transaction timestamps. Seven old edges acquired an end at the second message. All seven still appeared in search, with no alternative detected by the active equivalent screen. The first value remained reachable in the four agreement and four different-event conditions. All four self-corrections ended the original edge. For an independent disagreement the original edge ended in the recital, regatta and quilt examples. It stayed active on the walk.

| Late question | Returned | Valid first | Valid only | Received by cutoff | Linked originals |
|---|---:|---:|---:|---:|---:|
| Peer agrees | 4 / 4 | 4 / 4 | 4 / 4 | 4 / 4 | 4 / 4 |
| Peer disagrees | 4 / 4 | 4 / 4 | 1 / 4 | 4 / 4 | 4 / 4 |
| Peer reports different incident | 4 / 4 | 4 / 4 | 4 / 4 | 4 / 4 | 4 / 4 |
| Original author explicitly corrects | 0 / 4 | 0 / 4 | 4 / 4 | 0 / 4 | 4 / 4 |
| **Both disagreement and correction** | **0 / 4** | **0 / 4** | **1 / 4** | **0 / 4** | **4 / 4** |

Entries are visibly correct with direct proof. The linked originals column uses the earlier ordinary trials. The other four columns use fresh policy calls. In the correction condition, promoting valid facts put the required value first in all four cases, yet every response still included the superseded value. Dropping invalid facts fixed these four and cost three correct independent accounts. Simply returning both original statements worked well for these very short, explicitly worded messages. On the early cutoff, 15 of 16 ordinary answers were correct on each path.

**A useful counterexample.** Nela recalls a cello. Imre recalls a harp. The graph returns Nela’s ended relationship first. Qwen answers cello with the correct direct source. Restricting facts to those valid on August 18 leaves only Imre’s harp. The answer now says harp. When Nela explicitly corrects her own statement to harp, excluding the earlier fact prevents a two-instrument answer. A walk with two different stops produced no analogous loss of the first speaker’s report. Both the exception and the three positive examples are part of the evidence.

The explicit correction changes wording and author at once. The [larger design](../docs/attribution-study.md) changes the second sender alone in its key contrast and adds a second incident reported by the same speaker. Keep these four feasibility examples separate from that study.

## Sensitivity to repeats and search budget

These [post hoc checks](audit-pairs.json) use the stored presentations and outcomes. Collapse pairs with the same two serialized requests, the same two label mappings and the same complete answer key. Each repeated group had consistent visible verdicts. Dropping duplicates leaves 20 distinct answerable pairs per cutoff across four stories. The ordinary graph reader passes 16 early and 2 late. Validity filtering changes those numbers to 12 and 10. Leaving out each of the stories in turn leaves a deficit of 1–5 early correct answers and a gain of 4–8 late correct answers among the remaining distinct pairs. These ranges are sensitivity checks. They are not confidence intervals.

The next table asks whether each required claim has at least one hit with both the right literal and a sufficient source link. Count the first *k* entries after applying a presentation rule to the recorded search. The denominator is always 64 core questions per cutoff. The search never refills removed hits. This changes only an offline measurement. The reader did not answer the truncated lists.

| Presentation | Early at 1 / 2 / 3 / 5 / 10 | Late at 1 / 2 / 3 / 5 / 10 |
|---|---|---|
| Graph, returned | 4 / 6 / 22 / 64 / 64 | 6 / 20 / 22 / 64 / 64 |
| Graph, valid first | 8 / 22 / 36 / 50 / 64 | 4 / 18 / 22 / 36 / 64 |
| Graph, valid only | 8 / 22 / 36 / 36 / 36 | 4 / 18 / 18 / 32 / 32 |
| Graph, received | 8 / 36 / 64 / 64 / 64 | 6 / 20 / 22 / 64 / 64 |
| Hindsight, returned | 0 / 4 / 34 / 64 / 64 | 8 / 22 / 36 / 62 / 64 |

The top-five graph lists retain every direct core literal in the original order. Moving currently valid hits first puts some still-required evidence below that cutoff. At ten the two orders tie by construction. The graph top-one metric is especially unforgiving when two speakers each need a different supporting hit.

### Can a rule solve the new examples?

On the separate 48-situation inputs, using the first timely report always yields 192 of 240 correct late source selections but never solves both disagreement and correction in a pair. Taking the last timely report yields the right literal on 96 and the direct source on just 48. Choosing the last report by the named person gets 192 sources and both critical branches on every item. It fails every different incident by that person. Matching the visible month and day too selects all 240 required sources. These are deterministic selection tests without model inference. See the [new study protocol](../docs/attribution-study.md) for the matched design and supplied cutoff.
