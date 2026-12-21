# Does calling a report “final” make the first one disappear?

## Reason for a direct check

Both messages in the [two-message study](attribution-study.md) begin by declaring a version. The first starts with “This is my initial report.” The second starts with “This is my final report.” A model might read the second opening as replacing the first message, even across speakers. The [rephrasing check](wording.md) kept both openings. The [eight-message test](crowded.md) omitted them but changed many other things.

We chose this experiment while checking the description of a correction in the short paper. We had seen 24 disagreement losses and one correction loss in the original 48 paired situations. With the second sentence rephrased, 30 disagreements lost the linked value. With another writer on the original text, seven did. We also knew the original and rephrased reader outcomes, eight-message results and earlier order checks. The changed receipt-date prompts for the rephrased stories were running. This is an exploratory check on constructed material, with no new stories or model tuning.

## Freeze the input

Use all 48 original disagreements and all 48 original corrections. For each history make a separate store under each of four conditions. Keep both openings, keep only the first, keep only the second, or remove both. Removing an opening removes exactly that sentence and its following space. Every other character, sender, time, public ID, permission, query, incident and scoring key must match the earlier schedule. Without either opening the chime messages are the following.

> I noted that the gate chime at the Fernwick fair on August 4 was made of bronze.
>
> I noted that the gate chime at the Fernwick fair on August 4 was made of copper.

The question still asks for Ilia’s latest account of the August 4 event. Ilia wrote the first message. Only the second sender changes between disagreement and correction. The later account from the same person is the requested answer even if they never say “I was mistaken”. This tests what someone most recently said. It cannot establish whether a real speaker intended to retract a statement.

Collect **384 fresh graphs** with the original Graphiti and Qwen writer, the same public operations, snapshots after each write and both top-ten searches. Interleave the eight conditions within each story. Rotate the order across 48 stories so that each condition occurs six times in every position and follows each other condition six times within stories. Use an internal suffix on the story name to keep the journals separate. It never enters a public operation or model prompt. Use the [existing failure procedure](collection.md), including internal retries and incomplete prefixes. Count every attempted write and missing graph. Never replace a failed trial.

## Comparisons fixed before collection

1. The focal result is the number of **late disagreements** where the search finds the required word and link together and the validity filter removes the last matching note. Compare the new run with both openings against the new run without either. Give all 48 scheduled, observed and initially covered denominators. Give losses seen under both, only the original openings, only the plain messages and neither. Show how often the required label disappears entirely. Give the same evidence counts for corrections, which require the new message.
2. For each of the four conditions count the remaining linked values, remaining labels and observed pairs retaining the right evidence in both histories. Show the two single changes with the other opening fixed. Distinguish initially absent evidence, changed candidate lists and changes in the filtered subset. Check which losses coincide with a stored end time at the second receipt. Identify one disagreement by following *chime* through all conditions regardless of the result. Give the failure bounds and identities of unmatched stories. Compare normalized snapshots and ordered search results in the unchanged condition to the original 96 histories. Compare first snapshots whenever the first text is held fixed.
3. After the writes, take only the conditions with both or neither opening. Use the late search for each history and compare the original list with the validity filter, under the main study’s top-ten search budget with no refilling and its original reader question. For each of Qwen and Ministral, report exact cited answers separately on disagreements and corrections and on both in the same situation. Give paired gains, losses and unresolved replies. Use all 48 scheduled and give the common observed set across both senders and both conditions. Compare unchanged input hashes, answers and grades to the original reader trial. Reuse only byte-identical prompts with the same mapping and key within this new run. Withhold both displays for a failed search.
4. Use the same words, date rules, literal screen, required direct citation and exact answer conventions as in the main test. Recount from the public reports and search journal independently. Record any difference between the two checks. The primary paper result stays fixed. If the loss shrinks or disappears, report that prominently. If it persists, limit the conclusion to these templates. Deleting sentences changes more than their meaning, including input length. Count results per situation. No test of population significance or pooling of the repeated examples.

The original two-message question, the controls changing the source layout and the longer single-answer study are separate. Their reader outputs do not choose these inputs or conditions.

## Schedule and replay

The [input construction](../integrations/version_cues.py) restores the deleted sentences and checks that the result is byte-for-byte identical under canonical serialization. It verifies every key and balances order within stories. We build all 384 stores before asking either reader to answer. The original store workers, model binary, extraction weights and scoring code are unchanged. The [collector](../integrations/collect.py) reuses the [writer-only method](sensitivity.md) and keeps each receipt separately. The digest of the 384 synthetic histories including their internal labels and assignment order is `e5477e139defe3efb9754f2b6eee40fdba9732a521b0e6b870f33376995b0d03`.

~~~sh
python3.11 -ISB integrations/version_cues.py --plan
python3.11 -ISB integrations/version_cues.py
~~~

A new local collection requires the [isolated runtime](runtime.md) and an existing checked primary study. Use a new folder for both the individual receipts and the portable data. The accepted run is in `cues` inside the new reports folder. The command is separate from the offline checks.

~~~sh
python3.11 -IB integrations/collect.py --phases cues --runtime .runtime \
  --out .runs/opening-collection --bundle .runs/opening-reports
~~~

### Checking the evidence

The [evidence analysis](../integrations/cue_evidence.py) uses the existing support calculation and reads the actual ranked hits and both snapshots. It retains the list of situations satisfying every test. Full snapshot comparisons remove internal identifiers, transaction timestamps and incidental order. Comparisons of ranked hits keep order. A changed filtered result can reflect different extracted text even if both versions keep the required word and source.

The [independent program](../integrations/verify_cues.py) uses only the Python standard library, the two candidate words per story, a public text export, the compressed raw search journal and the record of unsuccessful writes. It infers the experimental conditions from the submitted words and speakers, matches the report IDs and rechecks every late search on seven binary outcomes. It also checks the time on each lost hit. End at second counts at least one matching end at the later report’s receipt. The main analysis also records whether every lost hit for that question had that end. The recount shares the rule about which report is relevant. It cannot verify interpretation of free text.

~~~sh
python3.11 -ISB integrations/cue_evidence.py --check
python3.11 -ISB integrations/cue_evidence.py --messages .runs/cue-messages.jsonl
python3.11 -ISB integrations/verify_cues.py .runs/cue-messages.jsonl
~~~

To analyze a new run, put the reference `study` and new `cues` together in a reports folder and pass that folder to `--reports`. Replace `--check` with `--out` and a new file path. The standalone calculation takes the `cues` subfolder as `--folder`.

### Checking the two readers

Use the original wording of the questions, models, context renderer, inference settings and exact citation rule. The [reader comparison](../integrations/cue_read.py) selects only late disagreements and corrections with either both openings or neither. The generic field `cutoff` in the display export stores `both` or `plain` for these new calls. Every question has the same August 18 deadline. For each reader there are at most 384 presentations before accounting for missing graphs and reuse. The original openings give at most 192 controls. The comparison checks input hashes and the original source mapping before comparing repeated replies.

~~~sh
python3.11 -ISB integrations/cue_read.py --plan
python3.11 -ISB integrations/crossread.py --experiment cues
python3.11 -ISB integrations/cue_read.py --check
python3.11 -ISB integrations/export_displays.py --experiment cues --out .runs/cue-displays
python3.11 -ISB integrations/verify_cue_read.py .runs/cue-displays .runs/cue-messages.jsonl
~~~

The [display recount](../integrations/verify_cue_read.py) recovers the expected word and label from the public operations, reconstructs every label and piece of evidence from the two searches, then grades the replies independently. To generate new replies on a separate run, follow the [reader procedure](readers.md) using `--experiment cues`. For a new comparison include the reference `readers-study` folder with the reference graphs and use `--out` with a fresh file path.

## Results on the stored notes

**The losses persisted without either opening.** With both sentences present, search found the required word linked to the first speaker’s message in 46 of 48 disagreements. Filtering hid the last such note in 24 of those 46. With both openings gone, search found the word and link in 48 of 48 and the filter hid the last match in **27 of 48**. There were 22 losses in common. The openings mattered for individual cases. Neither opening was necessary for this failure to occur.

The 384 fresh histories all completed. There were 2,295 recorded model requests during graph creation, including retries. The [independent check](../integrations/verify_cues.py) agreed on seven indicators for every graph. Every result uses the question through August 18, after both messages had arrived. An observation is one history, with four texts and two sender assignments per situation. These are 48 situations.

### Search before and after filtering

Each row had 48 histories scheduled. **Found** counts histories with the required word and message link on one note. **Left** applies the same check after filtering. **Lost** counts transitions from present to absent. **With no label** counts those losses for which no remaining note links to the required message, so the supplied citation mechanism cannot refer to it. **End at second** counts losses with at least one matching note that ended at the second receipt. In every disagreement loss all matching notes ended then. Possible losses include missing histories at the upper end. There were none.

| Opening | Story | Observed | Found | Left | Lost | With no label | End at second | Possible losses |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Both | Disagreement | 48 | 46 | 22 | 24 | 20 | 24 | 24–24 |
| Both | Correction | 48 | 48 | 47 | 1 | 1 | 0 | 1–1 |
| First only | Disagreement | 48 | 46 | 24 | 22 | 21 | 22 | 22–22 |
| First only | Correction | 48 | 48 | 48 | 0 | 0 | 0 | 0–0 |
| Second only | Disagreement | 48 | 48 | 20 | 28 | 25 | 28 | 28–28 |
| Second only | Correction | 48 | 48 | 47 | 1 | 1 | 0 | 1–1 |
| Neither | Disagreement | 48 | 48 | 21 | 27 | 23 | 27 | 27–27 |
| Neither | Correction | 48 | 48 | 48 | 0 | 0 | 0 | 0–0 |

**Both observed** counts situations with completed searches on both the disagreement and correction. Each arrow gives counts before and after filtering. **Word and link** requires the correct linked value in both histories. **Label** requires both citations to remain possible, even if the right word is absent. The two rightmost columns give label coverage separately.

| Opening | Both observed | Word and link | Label | Disagreement labels | Correction labels |
| --- | --- | --- | --- | --- | --- |
| Both | 48 | 46 → 22 | 48 → 27 | 48 → 28 | 48 → 47 |
| First only | 48 | 46 → 24 | 48 → 27 | 48 → 27 | 48 → 48 |
| Second only | 48 | 48 → 19 | 48 → 22 | 48 → 23 | 48 → 47 |
| Neither | 48 | 48 → 21 | 48 → 25 | 48 → 25 | 48 → 48 |

### What changed in the same stories?

For each change of openings, we matched all 48 situations. **Only before** and **Only after** refer to a filtering loss under just the first or just the second wording shown. **Neither** includes any history where search had no matching word and link to lose. The four rightmost columns count changes in normalized graph content after each write and in the returned and filtered sets of notes. We retain repeated notes in each set comparison. In every comparison the same returned lists differed with and without rank considered. There were no changes in rank alone.

| Disagreement · openings | Paired | Lost in both | Only before | Only after | Neither | First snapshot | Second snapshot | Returned set | Filtered set |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Both → neither | 48 | 22 | 2 | 5 | 19 | 33 | 39 | 39 | 33 |
| Both → first only | 48 | 20 | 4 | 2 | 22 | 0 | 21 | 21 | 21 |
| Both → second only | 48 | 23 | 1 | 5 | 19 | 33 | 39 | 39 | 31 |
| First only → neither | 48 | 21 | 1 | 6 | 20 | 33 | 41 | 41 | 31 |
| Second only → neither | 48 | 25 | 3 | 2 | 18 | 0 | 30 | 30 | 30 |

In the main comparison, *handle* and *loaf* lost the linked value only with the original openings. *Clock*, *float*, *loom*, *tea* and *vase* lost it only without them. All seven searches contained the required evidence under both wordings before filtering. Seventeen situations lost even the label with both texts. The loss of a label in either wording refers to a citation from the supplied list. The underlying message was still in the log.

With the original first sentence present, *drive* and *fossil* started without the linked word in both versions of the second message. Dropping the first opening restored initial coverage in both. With neither opening, neither of these two histories lost the evidence. This gain in initial coverage cannot explain the increase from 24 to 27 losses.

After seeing the results, we also checked the 46 situations with initial support under all four wordings. Of these, 24 lost the last matching note with both openings, 22 with just the first, 27 with just the second and 27 with neither. Nineteen lost the note under all four wordings. Sixteen of those nineteen lost the citation link under all four. The [evidence file](../reports/cues/evidence.json) gives the contributing situations under `versions` and the pairings under `comparisons`.

| Correction · openings | Paired | Lost in both | Only before | Only after | Neither | First snapshot | Second snapshot | Returned set | Filtered set |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Both → neither | 48 | 0 | 1 | 0 | 47 | 33 | 37 | 37 | 34 |
| Both → first only | 48 | 0 | 1 | 0 | 47 | 0 | 28 | 28 | 28 |
| Both → second only | 48 | 1 | 0 | 0 | 47 | 33 | 36 | 36 | 26 |
| First only → neither | 48 | 0 | 0 | 0 | 48 | 33 | 37 | 37 | 28 |
| Second only → neither | 48 | 0 | 1 | 0 | 47 | 0 | 29 | 29 | 29 |

In the corrections, all 48 searches began with the second message’s word and link. The one loss was *stamp*. With the second opening present, the note for Arin’s newer anchor report had an end time of August 15, the **first** receipt. It arrived on August 17. The acorn report remained. Without the second opening, the anchor note had no end time and the acorn note ended on August 17. This difference occurred with either opening on the first message. One correction cannot establish a general improvement.

### The gate chime

With any of the four openings, search returned both Ilia’s bronze note and the copper note. In every version the bronze note ended on August 17. Only the copper note survived. With Ravi as the second sender that removed the only way to cite Ilia. With Ilia as the second sender it kept Ilia’s latest answer. The order of the two notes in the correction search changed when we dropped the first opening. The bronze note went from second to first. A comparison between wordings can change the evidence and how a reader sees it.

### Repeated graphs and assignment checks

All 96 histories with the original openings matched their earlier counterparts after normalization, including both snapshots, returned notes, ranked order and filtered notes. For each first-message wording we compared all six pairs among the four histories starting with that message. None of the 288 comparisons per wording showed a difference in the first snapshot. Removing the first opening changed that snapshot in 33 of 48 situations. Removing only the second opening left the first snapshot unchanged.

The reader plan contains all 48 situations in common. Its digest is `77a443c67f46ac2e927c646e15d21f002e9f837cb6a0a4541d00e33004880139`. All searches succeeded, so each model has 384 scheduled presentations. An identical request with an identical source mapping and key can serve two or more presentations within this run. That left 262 distinct calls per model. Neither the earlier graphs nor the earlier reader replies served as substitutes for fresh control calls.
