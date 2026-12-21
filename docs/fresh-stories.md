# Collecting new fictional stories

This optional exercise addresses one limitation of the paper. The original cases came from a single authoring process. A separate writer can invent the messages, and two other people can work out the answer and required citation independently **before any AI sees the stories**. The tool stops at interpretation. No independent cases or judgments have been collected.

## For the organizer

Give each writer only the blank [writing page](../integrations/write-story.html). It works offline in a browser. It contains no sample exchange, scoring key, model replies or findings. Agree on a private return channel and permitted uses of the work. Keep writer identities outside the case data. Record any previous exposure to the study and assistance with the writing separately.

The writer chooses two fictional names and two receipt dates, writes an initial message, three alternative second messages and one question. One alternative gives a different account of the same event. The page shows what happens when either writer sends **those exact words**. The others supply an agreement and a different incident. The display can show either of two inclusive receipt deadlines. Only the entered text, names, days, file format and declaration of fictional origin appear in the downloaded file.

For this exercise the two reports arrive at noon UTC on different days. The question is asked at noon the day after the second message arrives. It uses reports received through the end of either receipt day. Either writer’s messages are readable. The same incident can be identified by words other than a date. Unlike the original templates, these stories need no fixed opening phrase, single-word answer, particular topic or August date.

Before transferring the files, check that the writer invented the whole exchange. A checked box cannot verify this. Keep the original files private and record uncertain provenance, repeated templates, related variants, withdrawals and rejections. Keep each writer’s related stories together when designing splits. A writer or template shared across cases can also make outcomes dependent.

## Independent interpretations

Run the following on the organizer’s machine, from the repository root. Supply just the approved fictional input files. Use an unused output directory outside the checkout. The paths below are examples.

~~~sh
python3.11 -ISB integrations/fresh_review.py \
  ../private-study/story-a.json ../private-study/story-b.json \
  --out ../private-study/forms
~~~

The form checks name, date and text fields. The organizer command also checks for repeated stories and identical presentations. It stops for inspection if two inputs yield a duplicate. It cannot tell whether the writers describe the same incident or whether a question gives away an answer. Neither the browser nor the organizer tool makes a model call. Files and manuscripts from the existing experiments are unnecessary for this procedure.

There are five histories per story and two questions per history. In each pair of questions only the deadline changes.

| Second message | Who sends it |
| --- | --- |
| A conflicting account of the original incident | Other writer |
| The conflicting account in the same words | First writer |
| Matching account, same incident | Other writer |
| An account of a second incident | Other writer |
| The second incident in the same words | First writer |

Each reviewer receives only `interpret-a.html` or `interpret-b.html`. They see the same questions in separately determined orders, with no condition label or suggested answer. The reviewer chooses a source, assesses clarity and writes a short answer or states why there is no unique answer. The forms allow an uncertain choice and alternative interpretations. Use **Save CSV** and **Resume from CSV** in the assigned page. Keep `organizer.json` private. It maps item codes to story digests, branches and days. Related scenarios may be recognizable despite the ordering.

After both reviewers finish, retain both original CSVs and use the same inputs to compare them. Put the A file first. The program checks each question, code, order and judgment before counting agreement. It omits the free text from its output.

~~~sh
python3.11 -ISB integrations/fresh_review.py \
  ../private-study/story-a.json ../private-study/story-b.json \
  --compare ../private-study/interpret-a.csv ../private-study/interpret-b.csv
~~~

## Before running a model

Read **both written answers for every question**, even if the reviewers agree on the source. Keep alternative answers, explanations, uncertainties and differences of opinion. The counts of agreement on source and clarity offer no verdict on the text. Decide how to handle ambiguous or incomplete cases before inference. Record the rationale, acceptable values, direct proofs and any exclusions in a separate dated key. Keep each original unchanged. The tool cannot determine whether people worked independently.

Use the [replication plan](replication.md) to specify the research question, population, split, scoring rule, sample size and comparison before an evaluation. Ten presentations of one story still represent one story. The invented exercise in the software tests is for testing the code only. Keep it out of every evaluation. The existing development examples and results stay separate.
