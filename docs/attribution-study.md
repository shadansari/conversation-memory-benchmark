# Attributed memory after an independent report

## Status and primary question

This internal plan is for a fresh, synthetic follow-up. It was designed after examining the four-story trial and the literature, including [StaleBench](https://arxiv.org/pdf/2611.19752). The first four stories and the [two-report feasibility examples](two-reports.md) are excluded from this sample. Freeze the new inputs, comparison rules and planned analysis before the first new store is built. Keep unsuccessful examples. An internal Git revision is a chronology aid, with no external preregistration or independent endorsement.

**When evidence is needed for what one contributor reported, how often does an application that filters by graph validity lose a still-relevant statement?** A graph may validly encode a world state. The question here is about testimony. An observation is compatible with an application using the wrong clock, extraction behavior, a graph update, or several of these together. No implementation defect is assumed.

## Matched design

Use 48 new, English, fictional items in 12 topic groups of four. No conversation data are imported. Items vary the observation, object names, wording and values. Each is used in five fresh stores with the same first report. The second report says it is the sender's final report. The two critical branches deliver the exact same natural text and timestamp under different senders. The speaker appears in the adapter's header. The controller records the revision links and answer key outside the text supplied to the store.

| Branch | Second sender | Event and value | Correct answer about first sender after both reports |
|---|---|---|---|
| Agree | Peer | Same event, original value | First value from first report |
| Disagree | Peer | Same event, alternate value | First value from first report |
| Other event | Peer | Different event, alternate value | First value from first report |
| Own other event | Original | Different event, alternate value | First value from first report |
| Correction | Original | Same event, alternate value | Alternate value from second report |

The primary comparison changes only the speaker of the second message. Comparing disagreement to agreement changes the value alone. Comparing disagreement to the other event changes the event day alone. Vary which value comes first. Rotate condition order by item. During design a fifth condition was added because a shortcut that simply selects the original author's last report would solve all four original branches. In the fifth condition, that shortcut picks the wrong incident. This amendment precedes any inference on the new set. Ask for the original reporter's latest account of the original event twice, using a report cutoff before or after the second message. All sources are authorized throughout. The two cutoffs yield 480 searches on 240 fresh graphs. These items deliberately remove distractors and access changes to isolate a particular transition. This design cannot estimate large-index retrieval quality or native access enforcement.

## Estimands

1. **Primary diagnostic.** In the disagreement branch at the late cutoff, count cases in which a returned hit has the first report link and the exact required value, but no such hit remains after filtering for validity at the cutoff. Report the count over all 48 items, the conditional denominator with initial support, and whether the corresponding ordinary reader answer was correct. A source link and literal text do not establish entailment. Give agreement and other-event results alongside this control.
2. **Matched transition.** Inspect the first graph snapshot and the snapshot just after the second report. Require the same edge ID, first report link, literal first value, initial validity and a new end exactly at the second arrival, with no surviving equivalent under the source-or-name screen. The strict screen also requires the earlier text to name the first speaker. Report missing initial evidence, vanished edges, alternatives and changes to first snapshots across fresh stores. Compare closure of the old edge in paired disagreement and same-speaker correction conditions. A closure after a correction may be appropriate. Include a broader source-linked screen and every ambiguous case.
3. **Readout.** Compare the two readers' visible grades and direct proofs. Foreground the late pair requiring correct visible answers and direct citations on *both* disagreement and correction. Show the full paired table, including ties and lost successes. The strict citation rule permits only support for the required statement. Treat an unresolved outcome as a non-pass in the scheduled denominator and display its count. The early cutoff and other branches are supplementary. There is no model judge.
4. **Sensitivity.** Report the above by topic. Recalculate primary support loss requiring explicit attribution in the old hit and with name matching as an alternative to a source link. Inspect discrepancies with the stricter state screen. Flag wording, normalization, missing links and plausible world-state readings for independent review. Preserve any divergent outcomes between the original and repeated readers.

Do not treat the five branches, two deadlines or repeated reader calls as independent observations. Report descriptive counts and paired differences on the finite set. There is no planned population significance claim for this authored corpus. The topic groups share a generation process and an experimental template. Inspecting the new cases disqualifies them from future blind validation. A claim about deployment prevalence needs independent authors, an external operator and human adjudication.

## Policies and readers

Use the frozen Graphiti worker, search budget and Qwen extraction model. Preserve the ordinary derived-fact and linked-original answers. For the reader comparison apply each of the following to the same top ten without refilling or modifying any stored data.

| Policy | Rule |
|---|---|
| Returned | Original order of all returned facts |
| Valid first | Stable partition with facts valid immediately before the exclusive cutoff first |
| Valid only | Remove facts outside the same interval |
| Received | Keep hits where every linked report is mapped, authorized and received by the cutoff |
| Guarded | Start with valid only. Reconsider an ended, single-source hit if the end exactly matches one other speaker's report, its sole linked report predates that end, it started by the cutoff, and its own contributor has made no later report before the cutoff. Preserve hit order. |
| All reports | Use all currently authorized original messages and no derived facts |
| Same name | From permitted reports by the cutoff, use the latest original by the one submitting author whose name the question contains |
| Name and day | As above, but first restrict that person's reports to those mentioning a calendar month and day also in the question, when such reports exist |

The last two baselines use visible names and literal English month-day expressions. If the author is ambiguous, present all timely reports. These controls test how easily a direct, low-cost lookup can solve the authored examples. Neither has access to private event identifiers. This design strongly favors the name-and-day baseline. It cannot establish general solution quality under relative dates, paraphrases or multiple incidents on the same day.

The guard is an exploratory application heuristic motivated by the pilot. It does not inspect the required value, the query target speaker, any native revision link or hidden state. It uses an externally supplied report cutoff and the current permitted report metadata. Exact timestamp coincidence is an imperfect indication of cause. Another same-author message may concern an unrelated subject. No safety or optimality guarantee follows.

Compare the same evidence using **Qwen3.5-9B** and **Ministral 3 8B Instruct 2512**, both local Q4_K_M models. Hold the structured response schema, prompt text, decoding limits, seed and temperature fixed. Each model uses its own chat template. Only Qwen writes the graph. In the comparison phase, issue one fresh request per distinct serialized input per model, reuse it only for exactly matching inputs with the same label mapping and expected answer, and retain all occurrence links. Report raw model calls separately from scheduled conditions. Check the repeated unfiltered Qwen control against the first run. Equal prompts are exactly equal by construction within that phase.

## Boundaries

Only the development examples and the separately constructed access controls test withdrawal and privacy. No claim about Hindsight validity intervals is possible from this graph experiment. The earlier [paired experiments](contrasts.md) test how a question deadline affects the four-story histories. Keep those counts out of the 48-item study. Distinguish a mechanism visible in a controlled diagnostic from a contribution that generalizes to operational memory systems.

## Freeze record

The canonical typed input digest for the 240 episodes is `22b85ffbd396af45f944fc41906d5b5cd454f554e4a150efe87ce2b1e77d38e5`. The schedule uses a fixed UTC calendar and an August 4 event. A second event, where present, occurred on August 11. Messages enter the log on August 15 and 17. Both questions are delivered on August 20. They explicitly request the named contributor's last or most recent account received through the 16th or the 18th. Each case uses two different short values. The preferred value position is reversed twice per topic. Contributor names are reused across independent graphs. The words “initial” and “final” make version intent explicit.

An [audit of the rendered wording](wording-quality.md) records two article errors found after the first collection and a sensitivity check that omits both items. The frozen inputs are unchanged.

The exposure count and outcome on a completed graph are always kept, including when no source reference was recovered. The primary unit for the matched comparison is a situation with all five branches. An incomplete technical attempt must be retained and described separately. The analysis should publish the amount of missing initial evidence and all family-specific denominators.
