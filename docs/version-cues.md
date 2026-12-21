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
