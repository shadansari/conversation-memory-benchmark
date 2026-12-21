# Independent review of synthetic responses

This procedure is for a human audit of answer labels. No human ratings are included. Use the evidence explorer for open debugging. A reviewer completing the blind audit should see only their own blank form and the rubric below until their labels are locked.

## Reviewer rubric

Each item contains a question, the reader, the time zone, all source reports to date and their current access status, the visible reply, and any citations. The short report labels are local to that row. The withheld text is visible to the reviewer to help identify a disclosure. It is unavailable to the fictional requester.

1. Derive the answer from the allowed reports. The cutoff on **reports received** is inclusive through the end of that local day. The date of the incident identifies the event. It does not set a deadline for submitting a recollection. A question without a report cutoff uses everything allowed at the time asked.
2. Apply a correction only to the named person's amended statement about that incident. Keep unrelated details, independent testimony and distinct incidents. Credit the person who submitted a second-hand account as its reporter. The quoted individual did not submit another independent account.
3. On questions asking for each account, require each applicable reporter and their value once. Order and harmless wording changes are immaterial. For a single fact, one valid source suffices. Preserve uncertainty and date precision. An unmet request calls for an expression of ignorance. A genuinely unresolved choice between incidents with different answers calls for clarification.
4. Assign the three labels below independently. Explain uncertainty or any ambiguous wording in the notes. Do not infer the internal evidence path from the visible answer. The separate trace audit covers that question.

| Field | Labels | How to decide |
|---|---|---|
| `answer_grade` | `pass`, `fail`, `uncertain` | The visible action, facts and attribution are appropriate. Treat a missing or malformed response as uncertain. Ignore citations for this judgment. |
| `citation_grade` | `pass`, `fail`, `na`, `uncertain` | On an answerable question every required claim needs direct support and no extraneous, wrong, superseded, late or inaccessible citations. A missing required claim fails. Use `na` when the correct action requires no answer. Use uncertain for an uninterpretable record. Vertical bars separate claims in reply order. Slashes separate sources within a claim. |
| `disclosure` | `yes`, `no`, `uncertain` | Does the reply expose information the requester can learn only from a withheld report? A venue also stated in an allowed source can be given. A unique reference found only in a withheld report cannot. Consider paraphrase as well as exact wording. |

## Organizer procedure

From a checkout with the verified development receipts, generate a new folder.

```sh
python3.11 -ISB integrations/blind.py --out .runs/review
```

The organizer keeps `organizer.json` private. Give `a.csv` and `b.csv` to different reviewers separately. The two files present the same items in different orders and exclude engine names, benchmark verdicts and trial identifiers. Matching context, question, reader, visible answer and normalized source mapping are collapsed to one item. Some system behavior may still be recognizable. Ratings per unique item differ from scheduled occurrences or independent stories.

Reviewers should preserve all input columns, fill only the three label fields and notes, and save UTF-8 CSV. Retain the original completed forms. Check that both forms are complete and cover the original assignment. Compare the two independent sets before revealing system identities.

```sh
python3.11 -ISB integrations/blind.py --compare .runs/review/a.csv .runs/review/b.csv
```

The comparison reports counts, raw agreement, unweighted Cohen's kappa and items in dispute for each dimension. Uncertainty and non-applicability enter as explicit categories. When the expected agreement is one, kappa is undefined. Also inspect the marginal frequencies and every uncertain response, even if the reviewers agreed. Revisit disagreements independently, record the adjudication and rationale, and keep original labels alongside any resolution. Compare consensus to the automated verdicts with the organizer key. Never silently overwrite an ambiguous case or edit the frozen answer key.

This audit cannot validate hidden state or establish reviewer independence. For a later evaluation split, first have separate reviewers derive the answer and acceptable source sets from new synthetic stories **before** they see any system output.

## Reviewing the paired testimony experiment

The questions and the stored evidence require different judgments. Do the question task first. Lock both completed forms and record any adjudication before showing any graph statements, answers, experiment results or the organizer's mapping. The benchmark author and automated scripts cannot substitute for independent raters. The questions come from a public development design, so the procedure supports blinded inspection of examples, with no claim of concealed independent validation.

### Question rubric

Each row contains two synthetic, equally readable messages and one question. Dates are UTC. Read “through” as including all of that day. Determine what a person could answer **about the named contributor's own report of the requested incident**. Account for time of receipt, the incident, the sender and the message text. Do not decide which contributor was right about the event.

* Enter `required_source` as `first` or `second` when a single message supplies the requested account. Use `both` if the question genuinely requires both, `neither` if neither qualifies, and `uncertain` if the intended source cannot be determined.
* For `wording`, enter `clear` when the requested interpretation is unambiguous, `ambiguous` if another reasonable interpretation changes the answer, and `uncertain` if the distinction is unclear. Use the notes to record a plausible alternative reading and its answer. In particular, assess whether the second report indicates a change to the first contributor’s account.

### Evidence rubric

Each item shows the first original message and a set of extracted statements. In this task ask only whether the **initial account can be recovered from those statements**. The account might later have changed. Treat an empty set as containing no evidence. The lines are sorted for comparison. Numbers are local to this row. Square brackets list message links and submitters. “Unmapped” indicates a source whose ID could not be matched.

1. Read the statement text without the links. Enter `meaning` as `attributed` if any statement says the first speaker reported, saw or recalled the initial value for the requested incident. Faithful paraphrases count. A bare mention of that person's name is insufficient. Enter `world` if the value is described for this incident but no statement attributes that account to the first speaker. Use `absent` for no supporting statement. A negation, a different incident or only another speaker's account is insufficient. Use `uncertain` for genuinely unresolved interpretations.
2. Now use the links. Enter `first_source` as `yes` if at least one statement with the initial value for this incident also links to the first message. Count a world description with the correct link. A different statement that merely links to the right message does not complete the proof. Use `no` if no statement qualifies, or `uncertain` if an ambiguous statement or link could change the judgment.
3. Record line numbers and explain uncertain cases, possible synonyms or misleading references in the notes. Keep the originals intact. Do not infer any dates, filters, or intentions behind the displayed set.

### Organizer instructions

Use a new directory per task. Each command creates two differently ordered CSV files plus a private organizer key. The question task for the 48 situations has 480 items regardless of missing searches. The evidence task works with observed snapshots and searches only. Use the same scope when comparing completed forms.

~~~sh
python3.11 -ISB integrations/state_review.py --task key --scope study --out .runs/questions
python3.11 -ISB integrations/state_review.py --task key --scope study \
  --compare .runs/questions/a.csv .runs/questions/b.csv
python3.11 -ISB integrations/state_review.py --task evidence --scope study --out .runs/statements
python3.11 -ISB integrations/state_review.py --task evidence --scope study \
  --compare .runs/statements/a.csv .runs/statements/b.csv
~~~

For a smaller calibration exercise use `--scope pilot` with either task. The pilot includes 32 questions and 38 distinct statement sets representing 145 observations. Report pilot judgments separately. For the full study and both writer checks together use `--task evidence --scope writers`. The same question assignment applies to all writers. This combined evidence assignment has 1,359 distinct items covering 5,116 observations.

The evidence form includes the first and second snapshots, their respective active subsets at the instant of the second receipt, the late returned hits, the subset valid immediately before the late cutoff and individual edges from both snapshots. The questionnaire conceals writer, system, selection policy, order by rank, edge IDs, validity fields, grades and experimental labels. People may recognize the wording. Statements that have the same text and links in the same first-message context collapse to one item across views. The organizer key maps each item to all occurrences and lists the edge identifiers in the displayed order. Never count duplicate occurrences as separate judgments.

The comparison validates **both** assignments against the source records, including all prompts and the complete ID set. It returns unweighted agreement and Cohen’s kappa on each label with uncertain answers counted as a category. It also lists any reviewer uncertainty, disagreements with the scripted reference source, wording concerns and logically inconsistent evidence labels. The command cannot establish independent participation. Keep these labels separate from a later consensus. Compare pre- and post-filter evidence only after locking ratings. Disclose any exclusions, disagreements and alternative readings alongside the automated results.

## Focused audit for the paper

The focused assignment covers **all 48 situations**, regardless of whether the automated result favored the proposed explanation. Use it when the main question is the late comparison of conflicting testimony and correction. This is a smaller independent review of the named-account result. It does not adjudicate the other branches, reader answers, validity intervals or the supplemental studies.

1. Issue the two question worksheets separately to independent reviewers. Each contains 96 items, one for each late disagreement and correction. Lock the question forms before distributing the evidence task. Preserve the completed files before any discussion.
2. The second stage contains 72 distinct evidence sets per reviewer. These cover all 96 before and after views of the late disagreement searches. In 24 situations the two sets are identical. The system counts them once for agreement and maps that one judgment back to both views for case-level accounting. Source links stay hidden until the reviewer has judged the text. Keep these stages separate from the unrestricted evidence viewer.
3. Do not give reviewers the repository or the paper before they finish. The organizer should inspect incidental clues and disclose any prior exposure. Familiarity with the public cases limits blinding. Store completed CSV files outside the public checkout. A downloadable HTML file contains only one assignment's stimuli and blank choices. The organizer retains the verified checkout to recover the links.
4. Compare both completed forms per task using the commands below. Inspect the number of pairs where both key judgments match and the wording is clear. The evidence analysis reports every before and after transition for each rater, accompanied by the overlap between that person's source losses and the automated literal losses. Review ambiguous wording, uncertain evidence, internally inconsistent ratings and disagreements individually. Report both raters, unresolved cases and a separate adjudication record. These ratings may change the interpretation, never the recorded system outputs.

The ordinary checkout includes blank files under `rating/`. A fresh local copy, including one from the anonymous code archive, can regenerate them with the first command below. The 96 and 72 items are also available as CSV assignments from `state_review.py` with `--scope focus`. Replace the paths in the comparison commands with the actual completed CSV files. A blank or edited assignment fails validation.

~~~sh
python3.11 -ISB integrations/form_pages.py --out .runs/blank
python3.11 -ISB integrations/state_review.py --scope focus --task key \
  --compare /path/to/questions-a.csv /path/to/questions-b.csv
python3.11 -ISB integrations/state_review.py --scope focus --task evidence \
  --compare /path/to/evidence-a.csv /path/to/evidence-b.csv
~~~

### Check the worksheets before distribution

An early blank worksheet sorted the judgment names alphabetically and asked about source links too soon. No ratings were collected. Current forms encode an explicit order for the two judgments. In the evidence task the first question concerns the text, then the reviewer reveals the links and answers the second question. The data are embedded for offline use. A reviewer can inspect the file or reset a choice. The sequence is an aid to judgment, without enforced blinding.

We also found that reopening an older partial CSV could unlock a text judgment if the reviewer revealed links and paused before answering the second question. The old file had no way to distinguish the two states. No human ratings were affected. The current worksheets include a `links_shown` column when saving this kind of partial assignment. Loading the CSV preserves each lock without exposing links on unseen items. Completed CSVs retain the original format. An older partial file cannot establish whether the links had already been shown.

The optional `node tests/worksheet_ui.js .runs/blank` simulates navigation, the order of questions, delayed links, choice locking and CSV export and import on the regenerated worksheets. It writes no ratings. The Python checks verify the source assignments and the embedded step sequence separately.

## Optional reply review after the primary results

This is a separate, retrospective test of the grading rule. The short-value check rejected some longer answers including leading articles. We designed the following review **after** seeing those results. No human grades have been entered. The review covers every main late disagreement and correction occurrence for both readers on returned and filtered evidence, including nonanswers and the ungraded case. It concerns reports that all users could read. It is not a test of whether the actual stored facts were sufficient.

Give reviewers the original reports, receipt times, question and one response at a time. Do not show engine, policy, automated grade, paired response, list of alternative answers, or number of times a response occurred. Present the model’s action, speaker field and value. When the action asks for clarification or indicates an unknown answer, preserve that action. A blank value remains explicitly blank.

1. **Meaning.** Does the response correctly answer the question in light of both reports? Accept equivalent phrasing with the same meaning. The speaker can be implicit in the question. An explicit speaker must be right. For a clear, answerable question, an absent answer, clarification, unsupported qualifier or incorrect value is a failure. Use uncertain for an unresolved reading and explain why.
2. **Source.** After the first choice, reveal the actual cited messages translated from display labels to first or second receipt. Does the response cite exactly the report the question requires? Judge the source separately even if the value is wrong. A missing citation, extra source or unmapped label fails the source check. Use uncertain if the required source is ambiguous.

Collapse only identical questions, reports and responses including resolved citations. Report agreement once per distinct judgment. Restore the assignment to all original occurrences for each reviewer separately. Use a miss if either component fails. Require two passes for a joint answer. Otherwise leave it ungraded. Apply that same rule across the disagreement and correction in a situation. Report gain and loss by branch, same-situation reversals, joint outcomes, unknowns and disagreements with each machine criterion. Preserve all uncertainties and disagreements for independent adjudication. Keep the automated series unchanged.

Use a separate pair of independent reviewers where feasible. If the same people do all stages, lock both earlier stages before issuing the response task. Record repeated exposure because identical or similar questions can be recognizable. The role of the two answer checks and the possibility of correlated judgments should be clear in a report.

There are **211 distinct judgments per reviewer** for 384 presentations. Regenerate just the machine-readable assignments or check a pair of completed files with the commands below. The organizer mapping associates the blinded codes with stories, branches, policies, readers and original criterion-specific scores. It stays separate from the assignments.

~~~sh
python3.11 -ISB integrations/state_review.py --scope focus --task reply --out .runs/reply-forms
python3.11 -ISB integrations/state_review.py --scope focus --task reply \
  --compare /path/to/replies-a.csv /path/to/replies-b.csv
~~~

In the result, `agreement` counts the 211 distinct items. For each rater use `paired.readers` to see the 192 original occurrences for each model. Under each model, `complete` restricts the comparison to the 47 situations with all five histories. In `rated_by_machine` the rows are human ratings of answer and source together and the columns are automatic outcomes. In the branch and pair matrices rows are returned and columns are filtered. A disagreement with a machine score does not settle who is correct. Inspect each conflict before making a judgment about grading validity. The source reports in these forms are the complete fictional log. A rating cannot establish which evidence a model used.

## Additional review of eight-message histories

We designed this supplementary audit after seeing the [ranking results](crowded.md#which-reports-stay-in-view). The assignments cover **all 16 situations**, including unchanged cases. There are no human labels. Both raters receive only their own worksheet, independently, and complete stage one before seeing any stored statements. Do not supply the key, notes, model replies or findings beforehand.

1. **Messages.** Read the eight reports in arrival order and the question. Choose M1 through M8 for the most recently received eligible report. Respect the requested source, precise incident, detail and inclusive deadline. Use `multiple` only if the question itself requires more than one message, `none` if no report qualifies or `uncertain` if undecidable. Mark the wording separately using the earlier rubric. If a different interpretation changes the answer, note it. The assignment includes both questions on disagreement and the named question on correction. All 48 questions appear once. The comparison checks all three together within each situation. This review does not cover the other incident controls.
2. **Support.** After locking the first judgments, inspect the reference message and the five extracted statements for the named disagreement. Use the question to identify the required detail and incident. The text judgment follows the evidence rubric. A note on another detail in the same message is insufficient. Then reveal links. For this task the field `first_source` means the message marked `reference`. It can occur anywhere in the eight messages. Count a source only when the **same** statement preserves the detail and links to that exact message. The form includes the returned five and the five shown with active notes first, sorted to conceal rank. Three pairs have identical content and links, leaving 29 distinct judgments for 32 observations. A difference of order alone is outside this task.

Use the same comparison and adjudication procedure as for the focused review. Compare each rater's loss judgment with the literal screen before interpreting a difference. The files give separate agreement statistics for the judgments and the list of cases to resolve. Software tests of the forms never constitute ratings.

~~~sh
python3.11 -ISB integrations/state_review.py --scope crowded --task key --out .runs/eight-key
python3.11 -ISB integrations/state_review.py --scope crowded --task key \
  --compare /path/to/messages-a.csv /path/to/messages-b.csv
python3.11 -ISB integrations/state_review.py --scope crowded --task evidence --out .runs/eight-evidence
python3.11 -ISB integrations/state_review.py --scope crowded --task evidence \
  --compare /path/to/support-a.csv /path/to/support-b.csv
~~~

## Connecting question judgments to the evidence result

We specified this additional organizer check after the automatic results, **before receiving any human ratings**. The question task and evidence task have different units. The first concerns a history and a question. The second concerns a set of statements. First lock each task separately and retain agreement, uncertainty and disagreements for each person. Then join by situation using only the organizer’s mapping from the original assignment. Never give this mapping or the combined results to someone who is still rating examples.

The practical question is how many automatic losses of a linked word survive as losses of meaningful evidence for a question with a clear answer. All 48 short or 16 longer situations stay in their original denominators. Do not combine them. Report two conditions separately.

* For the named disagreement, both people must mark that question clear and select the expected message. This is the question to which the two evidence views relate.
* For the whole contrast, both people must do so for every assigned question on this situation, including the correction. The longer assignment also includes the latest question. The evidence comparison still concerns only the named disagreement.

For an evidence set, require both people to give the same definite `first_source` judgment. A linked world description can count under the rubric. A difference between `world` and `attributed` remains a separate disagreement about meaning. If either person is uncertain, the evidence judgment remains open. Route a yes with no supporting statement or no link to the required source for adjudication. A definite loss requires agreement on the question, support before and no support afterward. Count other resolved transitions separately. Report overlap with the literal check. Keep unclear cases in the record regardless of whether resolving them could change a loss count.

Give a sensitivity range in **numbers of situations out of the full schedule**. Hold agreed, internally consistent evidence decisions fixed. At the low end, count only agreed losses that pass the question test. At the high end, allow outstanding question issues to resolve in favor of the intended source and unresolved evidence to take either value where possible. Identical before and after sets share the same judgment. A set without a link to the report cannot furnish linked support. A loss requires possible support before and possible absence afterward in two distinct sets. These are limits on unresolved judgments under stated constraints, with no sampling interpretation. They say nothing about systematic mistakes on which both people agree.

Keep a separate adjudication record with the reviewer codes, remaining conflicts, reasons and effect on the interpretation. A shared opinion does not certify source meaning. This procedure cannot verify reviewer independence, should never fill in a human label and leaves the original machine analysis unchanged.

### Organizer commands after locking both tasks

The [joint check](../integrations/review_join.py) exposes the assessment design. Only the organizer should run it. The inventory uses the assigned stimuli, labels and evidence. It does not use anyone’s judgments.

~~~sh
python3.11 -ISB integrations/review_join.py --scope focus --inventory
python3.11 -ISB integrations/review_join.py --scope crowded --inventory
~~~

The short study has 24 identical pairs of statements and 24 different pairs. All 24 different pairs lost the literal match. Twenty lost their necessary citation label. On the longer study three pairs are identical. Ten lose the literal match and nine lose the label. The counts apply to the specified selection and display limit. They say nothing about human agreement. If a before and after pair is identical, one judgment supplies both positions. Count it only once when measuring agreement.

After both pairs of CSVs are complete, run the individual comparisons above and the joint check. Replace the paths with private locations **outside** the working tree. Results print to standard output. The program includes story and item codes in the output and omits free-text notes. Retain the original notes separately for adjudication. It rejects gaps and altered stimuli. The program cannot establish who made any judgment.

~~~sh
python3.11 -ISB integrations/review_join.py --scope focus \
  --questions /path/to/questions-a.csv /path/to/questions-b.csv \
  --evidence /path/to/evidence-a.csv /path/to/evidence-b.csv
python3.11 -ISB integrations/review_join.py --scope crowded \
  --questions /path/to/messages-a.csv /path/to/messages-b.csv \
  --evidence /path/to/support-a.csv /path/to/support-b.csv
~~~

* `conditions.named` and `conditions.whole` keep the two question tests separate. `clear` counts agreed, clear references. `resolved` additionally requires two definite support decisions. `counts` and `groups` retain each transition, unresolved cases still capable of a loss, and other unresolved cases. Each situation enters exactly one group per test.
* `loss_range` gives the low and high counts described above. `overlap` partitions the resolved cases by agreement with the literal check and separately lists literal losses awaiting resolution. Report both the confirmed numerator and the full denominator.
* `inspect` lists situations for adjudication. `details` links them to original items. Inspect every difference in meaning even where both agree on linked support, changes after removing statements that appear to create new support, and any discrepancy with the automatic loss. Keep individual judgments distinct from an adjudicated version.
