# Can the paired test run on a second store?

**Exploratory, separate from the graph endpoint.** This plan was recorded during primary collection, after the earlier four-history and explicit-correction results, the shortcut checks and a failed agreement write. It precedes review of the main aggregate and any inference on the 48 items with this store. The existing comparison of validity intervals, the two writing models and the two wordings stays fixed. An internal revision is the only timing record.

A policy on a graph interval has no direct counterpart for every memory implementation. Test the same speaker and time decisions on the other open-source store already used in the development experiment, **Hindsight 1.3.2**. This can show whether the benchmark reveals a useful distinction outside an edge filter. Do not interpret these observations as a replication of an interval transition, use a fabricated validity field or rank systems by a pooled score.

## Fixed inputs and collection

Use the 48 situations, all five branches, two report deadlines, original wording, order, direct citation contract and Qwen writing model from the [main study](attribution-study.md). Build a new, independent bank per episode with the [existing worker](runtime.md). Use the same receipt timestamps, request text and user permissions. Cap the results at ten. Use the existing verbose extraction, local embeddings, rank fusion, query analyzer and disabled automatic consolidation. Record the fact lists after each write and at each search. Run the ordinary Qwen reader on both the derived facts and their linked original reports. No answer is written back. Retain failures and the original schedule. Withhold all reader conditions if no search exists.

## Comparison

1. Apply three views to each observed search. **Returned** uses the actual fact list and all its mapped report headers. **Received** filters to facts with a nonempty, fully mapped set of links to reports received by the deadline. **Linked** uses the unfiltered list to select the authorized original reports, ordered by receipt. Give the same views to the same two readers as in the main study. Run a fresh comparison request for each distinct input and scoring map within this phase. Keep the first Qwen results separately and check for drift.
2. For every view and reader count correctly cited answers on the late disagreement, late correction, both together, all late, all early and all ten. Include the planned 48 situations, observed pairs, complete five-branch situations, unknowns and paired changes in both directions. Compare direct label availability with answered pairs. Count source-linked literal coverage separately. Give each branch and topic in the data. A world description alone may contain the correct literal.
3. Compare the **returned** and **received** results of the two stores over the same situations observed on both sides. Compare the same reader under the same policy. Report ties, gains, losses and ungraded cases on the critical pair and the complete groups. Disclose missing cases even if only one side failed. Check how often linked originals produce exactly the full original-report input. Do not attribute differences to a library alone. Date handling, extraction, ranking, prompts, backend and configuration can all matter.
4. Analyze within this finite authored set. Report the change under a second store as an application of the paired test. It cannot establish the cause of a failure, estimate production rates, test another store's native permission enforcement or turn the two views of the same situations into independent observations.

The second-store test uses exclusively synthetic inputs, private loopback services and a disposable local database. No hosted model or service account is required.

## Replication

Keep the original trial metadata at `reports/trial`. Use the [same assets](runtime.md) as the first Hindsight test and the additional model described in the [reader instructions](readers.md). The collection and comparison readers run sequentially. A fresh replay also needs the ordinary matched study journals and reader outputs at the chosen reports root for the last comparison.

~~~sh
python3.11 -ISB integrations/transfer.py --plan
python3.11 -IB integrations/collect.py --runtime .runtime --phases transfer \
  --out .runs/collection --bundle .runs/reports
python3.11 -ISB integrations/transfer.py --out .runs/reports/transfer
python3.11 -IB integrations/crossread.py --runtime .runtime --alt-dir .runtime/assets \
  --experiment transfer --reports .runs/reports --out .runs/transfer-readers \
  --bundle .runs/reports/readers-transfer
python3.11 -ISB integrations/transfer_compare.py --reports .runs/reports \
  --out .runs/reports/readers-transfer/comparison.json
python3.11 -ISB integrations/transfer_values.py --reports .runs/reports \
  --out .runs/reports/readers-transfer/values.json
~~~

To inspect the recorded outcomes with no new inference, use the following commands from a checkout that contains the corresponding reports.

~~~sh
python3.11 -ISB integrations/transfer.py
python3.11 -ISB integrations/crossread.py --experiment transfer
python3.11 -ISB integrations/transfer_compare.py --check
python3.11 -ISB integrations/transfer_values.py --check
~~~

In `comparison.json`, `across` uses Graphiti as the first coordinate, Hindsight as the second. For `within` both coordinates use Hindsight, with the returned facts first. Each matrix lists rows then columns in the named order. A gain requires a scored miss followed by a scored pass. An ungraded reply with a known error elsewhere in the same group cannot change that group's failure. An ungraded reply with no known miss leaves the group unresolved. Group counts always treat unresolved and missing cases as non-passes.

## Follow-up on answer wording

**Exploratory, after seeing the bank results.** All 240 banks and the ordinary Qwen replies had completed. We had observed both Graphiti reader runs. The new Hindsight reader run had started. We had not examined its answers. On the ordinary returned bank facts all 240 late questions had the target word, correct link and speaker name together somewhere in the returned list. Qwen earned 192 exact passes. Checking the other 48 responses revealed 34 that contained the right word and pointed to the expected source, such as “North terminal” for “North”. The other 14 pointed to a different message, 13 about another incident and one superseded version. The [original plan](#comparison) stands.

Apply the [two existing answer screens](secondary.md#are-tiny-wording-differences-driving-the-answer-counts) to all five branches, both deadlines and both readers in the original Graphiti and Hindsight experiments. Keep the original exact answer and direct citation test primary. Compare the shared returned and received policies. Keep Hindsight’s linked originals and Graphiti’s complete originals as a check. Preserve each additional accepted phrase, message attribution, call number and unresolved answer. For agreement, the two reports share a value. Use the other candidate word for that situation from the disagreement branch as the exclusion in the permissive word check. This changes no grade used in the original results.

For each view separate exact passes, newly admitted values, single answers citing only the other message, further misses and ungraded outputs. Among single answers citing the other report check whether its distinct value also occurs without the requested one. Retain counts for the same speaker describing a second incident. Compare the paired outcomes, late and early sets of five and all ten questions across the two stores on matched cases. Reconcile every exact result against the main analysis. A matching citation does not establish that the answer is correct or supported. A longer phrase can reverse the meaning. No model or human has adjudicated the added phrases.

The follow-up uses the [verified answer jobs](../integrations/transfer_values.py). In `deadlines` each question is counted once, under the first passing test in the order `exact`, `article`, `term`. The `groups` scores are cumulative. `wrong_report` counts one claim with a citation to the other source alone. `other_value` counts the subset that also used the other report’s distinct word and omitted the expected word. `further` covers the rest of the scored misses. `audit` lists all non-passes with call numbers, including ungraded responses. Each group comparison includes missing cases separately. The `full` comparison pairs the original reports in Graphiti with linked originals in Hindsight. Check the actual prompt matches before interpreting any change.

On the initial Qwen responses to the returned Hindsight facts, the 34 extra late acceptances under the word test came from eight situations. For example, the reader said “plum jam” in four versions and “fig jam” for the correction. The strict answer keys are “plum” and “fig”. The five grades are related. Treating them as independent estimates of failure would exaggerate the evidence.

## Could the reader see both event dates?

The source audit raised a specific question about same-speaker errors on different days. Did the notes omit the original event date? In the first example, the chime, both dates were visible, though a generated note described a reporter as receiving an account. We also inspected the first few examples with this error. This is a follow-up after the ordinary answers and example inspection. The matched Hindsight readers were in progress. We had not inspected their responses.

Check the late searches about distinct incidents in both stores, separately for the original speaker and a peer. Use the returned lists in the original wording. For each report require an evidence item linked to that source, containing the report's word and the exact month and day phrase from its text but neither the competing word nor the competing event date. Check the same criterion with the specific speaker's name also required in that item. The headers contain names as well. Record positions and check both original messages as a control without requiring names. No date parser or semantic scorer is involved.

Count each combination of the two date matches. Among the single answers that cited the other report, give both-match counts, including for the initial Qwen responses on Hindsight. Keep the different-speaker control. A note can mention a date without describing the intended event correctly. When a date is absent in this format, a different representation may still express it. This check can identify individual errors in the presence of explicit clues. It cannot explain their cause.
