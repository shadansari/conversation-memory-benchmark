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
