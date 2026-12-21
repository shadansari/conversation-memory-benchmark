# Robustness to the wording of the second message

**Secondary and exploratory.** This plan follows the four-history and two-report pilots and the [text-only shortcut](paired-adapter.md). It was prepared during primary graph collection, after learning of the failed agreement write, before reviewing the main aggregate results and before any inference on this wording variant. It is an internal record. The original [main question](attribution-study.md), coding, timestamps, grade and planned writer checks stay in force.

## Why run this comparison?

In the original 48 situations both speakers use exactly the same sentence frame. A procedure that compares word positions can locate the answer without understanding what was said. Similar syntax may also affect which relationships a graph stores or ends. A second set of words should probe dependence on this particular construction without changing the two possible correct values.

Use all 240 scheduled branches. Leave the original report and question untouched. Keep the second report's version cue, exact value, calendar day, underlying claim, author assignment, message ID, permissions, receipt time, query ID and correction semantics. Change just the sentence after “This is my final report.” All five branches in each situation reuse that revised sentence with the same substitutions for event and value as before. The independent and self-correction branches still differ only by sender. The controller checks every answer and proof against the original schedule. Independent review is needed to detect any inadvertent change in meaning, evidential strength or clarity. The edits can affect syntax, length, token order and the prominence of names or objects together.

The prior difference adapter returns no value on any of the reworded pairs. They still all contain an explicit date and a named person. A calendar and name match can still locate the right report. Removing one known shortcut is insufficient evidence of general reasoning.

## Report every attempt

* Use the primary runtime and Qwen writer. Build 240 fresh graphs and retain both snapshots, both queries, and ordinary Qwen responses. Apply the same [failed-write accounting](collection.md). Use the two [reader configurations](readers.md) and all eight evidence policies in a separate phase. Do not reuse model outputs across runs.
* For the late disagreement, report support present before filtering, lost under filtering, the scheduled denominator, missing searches and conditional denominator. Cross-tabulate the loss flag with the original wording per situation observed in both. Show gains, losses and ties. Show all five branches, the first-snapshot agreement between runs, strict closures and literal checks. Treat a match on this screen as direct text plus a report link. No semantic judgment is implied.
* Compare late paired answer and direct-proof success and all-five success for each reader under each policy. Show results over 48 scheduled situations, over the intersection of observed critical pairs, and over situations with all branches available in both. Each unmatched situation and every response-format error stays visible. Inspect the answers that changed. Keep reader prompts, policies and grades fixed.
* These are the same situations. Do not combine counts to obtain 96 observations. Run order, fresh graph writes and possible inference variation are confounds. Compare to the separate [unchanged Qwen repeat](sensitivity.md) and report cases with first-snapshot differences. A difference cannot be attributed to a single edited word. A stable effect can still depend on the template family.

## Inputs and replay

The substitutions are in [wording_cases.json](../integrations/wording_cases.json). Their file SHA-256 is `d1b40c1787163958024fce898f36a6132f1a8aeebbb55c9b6e7007c4964b87c9`. The 240 typed episodes have canonical digest `8555443091c65d47ca6289803c97bdabebdc2c88227439d673c0320d563a39c7`.

```sh
python3.11 -ISB integrations/wording.py --plan
python3.11 -IB integrations/collect.py --phases wording --runtime .runtime \
  --out .runs/wording-collection --bundle .runs/reports
python3.11 -ISB integrations/wording.py --out .runs/reports/wording
python3.11 -IB integrations/crossread.py --experiment wording --reports .runs/reports \
  --runtime .runtime --alt-dir .runtime/assets --out .runs/wording-readers \
  --bundle .runs/reports/readers-wording
python3.11 -ISB integrations/crossread.py --experiment wording --reports .runs/reports
```

Omit the inference steps to verify existing reports. Use `--scope wording` with the [reviewer tools](review.md) for a separate, system-blind human check. All materials are synthetic.

## Follow-up after viewing the main reader totals

On the main wording, Ministral gave 50 correct, directly cited answers out of the 96 late disagreement and correction questions with both returned and filtered facts. Forty individual questions switched between scored success and failure. We noticed the equality after collection. We do not predict exact equality on another run.

Before the revised statements were written to fresh stores, we recorded the following descriptive checks. Apply the same definitions to the new wording in addition to the original analyses above.

1. Count both branch changes separately for both readers. Does filtering again hurt the disagreement count and help the correction count? Report every direction, including zeros.
2. Count individual scored gains and losses and compare their sum with the net change. Report open comparisons and missing questions separately. For the sum over the two branches use only situations where both branches are observed. For each reader count the situations in which a disagreement regresses while the correction improves. In how many of those did the correct disagreement label disappear? Give both denominators and the overlap of situations across wordings.
3. Check whether every pass on the visible-only criterion still passes with precise proof on these two late branches. Retain the [additional criteria](secondary.md) and report any differences. The original check on all eight presentations was descriptive.

These additional comparisons were chosen in response to the first results. The second test changes phrasing and uses the same underlying situations. Neither phase is an independent sample of users.

## Results on the stored facts

We completed all 240 fresh graphs, 480 searches and 2,430 model calls including the ordinary Qwen answers. All 48 disagreement and correction pairs have observations in both runs. The failed agreement in the original run leaves 47 situations with all five branches in common. A linked value requires the expected string and its source on the same search hit. Read “lost” as a change between two presentations of an existing search.

| Rephrased second message | Observed | Linked value before | After | Lost | Strict end of first edge | Lost and followed that strict path |
|---|---:|---:|---:|---:|---:|---:|
| Agreement | 48 | 46 | 46 | 0 | 0 | 0 |
| Disagreement | 48 | 46 | 16 | 30 | 28 | 28 |
| Correction | 48 | 48 | 48 | 0 | 37 | 0 |
| Peer on a different day | 48 | 46 | 34 | 12 | 11 | 11 |
| First author on a different day | 48 | 46 | 20 | 26 | 25 | 25 |

When the target stayed with the first report, `drive` and `fossil` lacked that linked value to start with, as in the original run. No early query lost the target. The strict check follows the first relationship through both stored snapshots and requires the speaker name. On the correction branch the later question targets the second message, even when this first edge ends. The [individual paths](../reports/wording/path.json) distinguish the two checks.

On disagreements, 19 situations lost the value with both wordings, five only in the original, eleven only when rephrased and 13 in neither. The last cell includes the two initial absences. Every rephrased loss involved a recorded end equal to the receipt of the second report. Of the 30, 28 lost the required citation label as well. Before filtering the ordinary reader gave a correct answer with the required citation in 25 of the 30, including 23 of those 28. This is the answer collected with the search. The separate matched reader experiment controls which facts reach the reader.

### Did the first message stay fixed?

The first message stayed the same in every input. We also compared the writer calls for that message, before it could see any edit. On 239 paired graphs, the 493 corresponding requests matched byte for byte by digest. They represented 99 distinct requests. One of those 99 produced different recorded choices across runs. It occurred five times, once per branch of `soundcheck`. The corresponding first snapshot changed in each. In the original run one fact said “Rina heard the flute at Moss Stage”. In the new run it said “Rina heard the flute first in the sound check at Moss Stage on August 4”. The first edge met the strict end test after correction only in the second run. Neither disagreement lost the linked value. Removing this situation leaves 24 and 30 losses on the other 47. This control does not explain the remaining differences or separate rephrasing from possible variation in the subsequent writes.

[First-write check](../reports/wording/first-write.json) · [Unchanged repeat on a subset](sensitivity.md) · [Writer intervals](../reports/wording/dates.json) · [Coverage under different budgets](evidence-budget.md#other-writers-and-wording)

~~~sh
python3.11 -ISB integrations/wording.py
python3.11 -ISB integrations/evidence_path.py --experiment wording --check
python3.11 -ISB integrations/wording_audit.py --first-only --check
python3.11 -ISB integrations/writer_dates.py --experiment wording --check
python3.11 -ISB integrations/check_stalebench.py --experiment wording --check
python3.11 -ISB integrations/evidence_budget.py --experiment wording --check
~~~

## Reader results

The same tension recurred with Ministral. Removing ended hits cost 25 directly cited answers on disagreement and gained 20 on correction. The total fell by five. Qwen’s correction total held steady with three gains and three losses. Each reader received 3,840 presentations through 1,488 fresh calls. Only records with exactly the same model request, scoring key and source map shared a call within a run. All 480 ordinary returned Qwen replies matched the new Qwen control. Qwen had one empty answer and one blank value across its calls. Ministral had four blank values and five duplicate citations. All remain in the results.

| View | Possible pair | Qwen peer | Self | Pair | Five | Ten | Ministral peer | Self | Pair | Five | Ten |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Returned | 48 | 41 | 40 | 37 | 25 | 17 | 36 | 16 | 15 | 10 | 1 |
| Valid first | 48 | 41 | 38 | 35 | 26 | 19 | 36 | 11 | 9 | 5 | 1 |
| Valid only | 20 | 16 | 40 | 13 | 8 | 8 | 11 | 36 | 9 | 5 | 5 |
| Received | 48 | 41 | 40 | 37 | 25 | 25 | 36 | 16 | 15 | 10 | 9 |
| Guarded | 48 | 41 | 40 | 37 | 13 | 13 | 36 | 36 | 33 | 9 | 9 |
| All reports | 48 | 42 | 45 | 42 | 28 | 23 | 33 | 37 | 31 | 16 | 0 |
| Name | 48 | 42 | 43 | 40 | 0 | 0 | 38 | 44 | 38 | 0 | 0 |
| Name and day | 48 | 42 | 43 | 40 | 40 | 40 | 38 | 44 | 38 | 38 | 38 |

These are counts out of 48. Peer asks the late disagreement. Self asks the late correction. Pair requires both, Five all five late branches and Ten every question. A possible pair meets the [label and input criterion](reader-limits.md). It need not provide semantically adequate evidence. With the guard, Ministral passed 33 pairs but only nine sets of five. That difference matters when the author supplies a new observation about a different incident.

### Which individual questions changed?

| Reader and set | Disagreement | Correction | Both correct in a pair | Total | Gains | Losses | Open | Opposite changes in one situation |
|---|---|---|---|---|---:|---:|---:|---:|
| Ministral original, common 47 | 35 → 17 | 14 → 33 | 13 → 14 | 49 → 50 | 20 | 19 | 0 | 11 |
| Ministral rephrased, common 47 | 36 → 11 | 16 → 35 | 15 → 9 | 52 → 46 | 19 | 25 | 0 | 14 |
| Ministral original, all 48 | 36 → 17 | 14 → 33 | 13 → 14 | 50 → 50 | 20 | 20 | 0 | 11 |
| Ministral rephrased, all 48 | 36 → 11 | 16 → 36 | 15 → 9 | 52 → 47 | 20 | 25 | 0 | 14 |
| Qwen original, common 47 | 40 → 20 | 39 → 40 | 38 → 20 | 79 → 60 | 2 | 20 | 1 | 1 |
| Qwen rephrased, common 47 | 40 → 16 | 39 → 39 | 36 → 13 | 79 → 55 | 3 | 26 | 1 | 1 |
| Qwen original, all 48 | 41 → 20 | 40 → 41 | 39 → 20 | 81 → 61 | 2 | 21 | 1 | 1 |
| Qwen rephrased, all 48 | 41 → 16 | 40 → 40 | 37 → 13 | 81 → 56 | 3 | 27 | 1 | 1 |

Arrows show returned → valid only. Gains, losses and open outcomes count individual questions out of 94 or 96. A joint pass can change even if the total stays similar. On the 48 rephrased situations, Ministral gained four pairs and lost ten. Qwen gained two, lost 25 and had one unresolved comparison. All ten lost pairs for Ministral and 23 of 25 for Qwen lost the required disagreement label.

Ministral lost the disagreement and gained the correction in seven of the same situations in **both** runs. Four did so only with the original text and seven only after rephrasing. Of the 11 original reversals, ten lost the disagreement label. For the 14 rephrased reversals it was eleven. Five lost this label in both runs and reversed in both. Excluding `soundcheck`, which had a different first write across runs, leaves the reversal counts unchanged. Qwen reversed on `chime` originally and on `roof` after rephrasing. Its ungraded filtered responses were `roof` originally and `bloom` after rephrasing. These two stay outside the four definitive overlap cells.

Of 25 rephrased disagreement regressions for Ministral, 22 ended in clarification and three gave the peer’s value with its source. Qwen gave that value and citation in 21 of its 24 scored regressions. Eighteen of the 21 left the speaker field empty and three named the peer. For `tune`, the surviving ambiguous claim in the [wording audit](wording-quality.md) led to different grades. Ministral asked for clarification and Qwen gave the required word with the expected source. A passing grade cannot reveal how the reader interpreted the fact.

In both runs the visible answer check agreed case by case with all three [citation and linked-text checks](secondary.md) for both readers and all eight presentations of these two late branches. This observation does not extend to the other branches. Allowing an article changes the rephrased Ministral total from 55 to 52 across the two policies. The word-only rule gives 62 to 58. The direction persists while the magnitude varies.

[Explore the two wordings](../reports/paired.html) · [Switch reader and grading rule](../reports/transitions.html) · [Matched populations](../reports/wording/comparison.json) · [Individual gains and losses](../reports/wording/exchanges.json) · [Changes in response](../reports/readers-wording/actions.json) · [First-source subsets](../reports/readers-wording/first_source.json)

~~~sh
python3.11 -ISB integrations/verify_primary.py --experiment wording
python3.11 -ISB integrations/verify_readers.py --experiment wording --brief
python3.11 -ISB integrations/reader_matrix.py --experiment compare --check
python3.11 -ISB integrations/wording_audit.py --check
python3.11 -ISB integrations/question_mix.py --experiment wording --check
~~~
