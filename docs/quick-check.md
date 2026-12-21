# When is a new message a correction?

## A small, offline check of the main result

Ilia reported a bronze chime. The next message said copper. Did Ravi send it, or did Ilia? The answer to “What did Ilia last report?” should depend on who sent that second message.

This folder checks how often a rule for hiding out-of-date notes removes the only way to cite the report we need. It also checks the answers that two AI readers gave with and without the rule. All 48 situations are fictional. No model, library installation, account, network or benchmark checkout is needed once you have the ZIP.

### Try it

Extract the ZIP. In the `memory-check` folder run the following commands with Python 3.11 or newer. On some systems the program is called `python3`.

~~~sh
python3.11 -ISB check.py --story chime
python3.11 -ISB check.py
~~~

First follow Ilia’s report in the two versions. With a second reporter, the filter removes Ilia’s bronze note. R1 then identifies Ravi. If Ilia sent both messages, R1 after filtering identifies Ilia’s later copper report. Look at the headers alongside the answer. Report numbers only have meaning within the displayed list.

The second command counts the results across all stories. The original search returned a note containing the required word and its source in 46 of 48 disagreements. The filter left 22. In 20 of the 24 losses the reader could no longer cite the first report at all. A person may still be able to guess the answer.

For the planned comparison, 47 stories have all five histories. Ministral gave 35 → 17 correct cited answers after disagreements and 14 → 33 after corrections. Its total rose from 49 to 50 of 94. Behind that difference were 20 gains and 19 losses. Getting *both* questions right in a story is a different measure. All 48 critical pairs are also available, including *weather*, whose separate agreement run failed. The checker prints both groups and keeps a blank Qwen response on *roof* ungraded.

### Inspect all the records

~~~sh
python3.11 -ISB check.py --json
python3.11 -ISB check.py --rows
~~~

The first command includes the names of the affected stories. The second prints one JSON object per evidence display, with its labels and the two replies. There are 48 stories × 2 senders × 2 displays = 192 rows. A stored reply cites original message IDs. The `labels` object translates those IDs into the R numbers visible to the reader. An absent label is `null`. A missing grade is also `null`. A scored miss is `false`.

### How the check works

1. `public.json` contains the two reports, audience and queries for each of 240 scheduled histories. It contains no answer keys. Both main histories concern August 4. Strip the first sentence of each report and compare the bodies. The single differing word supplies the two candidates. The later question asks about the first reporter. Use the second word and source only when the same reporter sent both messages.
2. `graphiti.jsonl.gz` is the recorded graph journal. Check each operation ID against the public text. Select the late search. Keep each returned note in order, then separately keep only notes valid at the end of August 18 UTC. A note must have started before August 19 and have no end earlier than that boundary. Missing bounds are open. No replacement notes are added. `run.json` records the schedule and failed attempt.
3. Rebuild the reader’s display and its complete request using `requests.json`. Find the matching input digest in each model’s `calls.jsonl.gz` and the same ordered report IDs in `answers.jsonl.gz`. In 12 of 384 uses, two calls match. Both give identical decoded replies. The checker lists both and counts that presentation once. It stops if the matching replies disagree.
4. Check the single answer against the required word, any supplied speaker and exactly the required source. Count changes only if both outcomes are gradable. Compute the two questions jointly within each story. No stored analysis, grade table or benchmark scoring module is used.

### Limits

This is an alternative calculation by the same project. It verifies recorded displays and counts. It cannot prove what the model relied on, whether an edge carried the intended meaning, or whether another run would agree. It uses decoded replies and the original synthetic templates. It covers only the later question, these two branches and the two display rules. The full research archive includes other conditions, all worker settings, sensitivity analyses and the code to collect new trials. An AI assistant helped write the examples, software, checks and documentation. No independent human ratings are included.

The local `SHA256SUMS` list checks for accidental changes to the bundled files. It does not establish who created the archive. See [LICENSE](../LICENSE) for code and [DATA-LICENSE.md](../DATA-LICENSE.md) for synthetic inputs and documentation.
