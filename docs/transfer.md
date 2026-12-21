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

## What changed with Hindsight?

All 240 banks completed. Their 480 searches returned at least one note containing the requested word, the expected speaker’s name and a link to the required message. The speaker's role can still be wrong. In the first example one generated note calls Ilia the recipient of a report that Ilia actually submitted. The [complete results](../reports/transfer/analysis.json) retain each branch and family. We made 1,440 Qwen calls in collection, including 960 reader calls. Each matched reader used 1,017 distinct requests for 1,440 presentations. Qwen reproduced all 960 initial responses. Three Ministral requests had a duplicate source and were ungraded.

### Changing which messages are in time

[Try the two deadlines](../reports/when.html) on the chime. Select **Both messages**. When you move from August 16 to August 18, the original messages stay the same. The correct answer changes. The [generator](../integrations/show_deadline.py) rebuilds each view from the journals.

Both messages had arrived by the time we asked the question. For the early deadline the answer has to come from a report received by August 16. The second message arrived on August 17. Filtering by receipt time kept the required word and link together and excluded the second label in all 240 early cases. Applying this same test at the later deadline left the two reports eligible. This comparison supplies the parsed deadline directly.

| Reader and evidence | Late disagreement | Late correction | Both late | All five late | Early correction | All five early | All ten |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen · returned | 41 | 41 | 41 | 28 | 39 | 38 | 26 |
| Qwen · received | 41 | 41 | 41 | 28 | 40 | 40 | 28 |
| Qwen · linked originals | 42 | 42 | 42 | 36 | 27 | 26 | 24 |
| Ministral · returned | 38 | 36 | 34 | 14 | 4 | 1 | 1 |
| Ministral · received | 38 | 36 | 34 | 14 | 39 | 38 | 13 |
| Ministral · linked originals | 38 | 34 | 33 | 17 | 0 | 0 | 0 |

Each column counts situations out of 48. A pass needs the exact value and direct citation on every question in that column. For each early correction one author had sent two different accounts about one event. On the returned facts, Ministral gave 4 cited passes, cited the later report with its changed value 13 times and asked for clarification 31 times. With both original reports it used the later report 30 times and asked for clarification 18 times. With the receipt cutoff, 35 returned-fact misses became successes and no success regressed. The nine remaining replies gave the expected term and citation in a longer phrase. Qwen gained two and lost one. We chose to highlight this branch after inspecting the outcomes. The deadline and the five-branch comparison were part of the plan. With all five early answers required, Ministral gained 36, retained one and went from unresolved to a pass in one further situation. It lost none. Qwen gained two and lost none.

For the chime, the initial report arrived August 15 and the correction on August 17. Asked what Ilia had said by August 16, Ministral requested clarification on the returned notes, answered “bronze” with the timely notes and “copper” with both originals. Asked about August 18, it still said “bronze” on the returned facts. The original messages then gave the correct response. One example cannot establish the reason.

### Comparing stores on the same situations

Use the [comparison matrices](../reports/readers-transfer/comparison.json) for the matched changes. Read each cell as Graphiti → Hindsight. Pair uses all 48 observed disagreement and correction pairs. The other columns use the 47 situations completing every history on both stores. Each entry requires every indicated direct answer.

| Same reader and policy | Pair, 48 | Pair, 47 | All five late | All five early | All ten |
|---|---:|---:|---:|---:|---:|
| Qwen · returned | 39 → 41 | 38 → 40 | 29 → 27 | 29 → 37 | 23 → 25 |
| Qwen · received | 39 → 41 | 38 → 40 | 29 → 27 | 40 → 39 | 29 → 27 |
| Ministral · returned | 13 → 34 | 13 → 33 | 8 → 13 | 5 → 1 | 1 → 1 |
| Ministral · received | 13 → 34 | 13 → 33 | 8 → 13 | 33 → 38 | 7 → 13 |

On the 48 returned pairs Ministral gained 23 and lost two. Qwen gained three and lost one. Requiring all ten answers leaves Ministral with a single pass on either store, in **different** situations, with one comparison involving an unresolved grade. Linked originals reproduced the full input on all 480 Hindsight questions. For each model all 478 inputs shared with the Graphiti full-original control gave identical responses. The only absence is the original Graphiti agreement. The same model and synthetic inputs do not fix the extraction, ranking, date encoding or evidence wording. These results test how portable the question is. They do not establish which store is better or measure a Hindsight invalidation rule.

### Misses, dates and wording

The [graded alternatives](../reports/readers-transfer/values.json) keep the original grades and all added phrases. Counts below are for late questions on unfiltered returned facts. Additional values include articles. “Other” means one claim citing the other report alone. All such cases also used the competing word without the expected one.

| Store and reader | Questions | Exact | Additional values | Other | Further misses | Ungraded |
|---|---:|---:|---:|---:|---:|---:|
| Graphiti · Qwen | 239 | 194 | 26 | 12 | 7 | 0 |
| Hindsight · Qwen | 240 | 192 | 34 | 14 | 0 | 0 |
| Graphiti · Ministral | 239 | 140 | 25 | 12 | 62 | 0 |
| Hindsight · Ministral | 240 | 164 | 30 | 5 | 39 | 2 |

When the same speaker described a second event, Hindsight showed both date phrases with the corresponding words, links and names in all 48 cases. Qwen still cited the later event in 13 answers and Ministral in three. With a peer reporting that other event, 47 of 48 Hindsight lists met the same date check. Neither reader cited that other event alone. On Graphiti, 33 of 48 same-speaker and 31 of 48 peer cases had both such clues. Of the nine same-speaker errors of this kind for Qwen, one had both clues. Neither of Ministral’s two did. This pattern motivated a closer look at the supporting material. It cannot tell us what any reader attended to.

Under the word check Qwen’s joint late disagreement and correction score on returned facts moves from 43 to 47 across systems, compared with 39 to 41 under exact grading. For Ministral these counts are 14 to 39 and 13 to 34 respectively. Requiring all five late answers on the 47 common cases changes the question again. The word test gives 34 to 33 for Qwen and 8 to 14 for Ministral. No alternative here is a human semantic judgment.
