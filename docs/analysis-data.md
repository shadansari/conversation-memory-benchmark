# Reanalyzing the paired graph experiments

For a fast inspection of individual examples, open [paired testimony](../reports/paired.html) locally. To work with rows in an analysis tool, generate CSV files from the verified journals. These materials show answers and diagnoses. Use the separate [blind forms](review.md) for independent annotation.

```sh
python3.11 -ISB integrations/export_results.py --experiment pilot --out .runs/tables-pilot
```

Select `study` for the original 48 situations or `wording` for their phrasing variants. Use `repeat` or `alternate` for the store-only writer checks. Add `--graph-only` to generate just the first two tables without needing reader journals. Use `--reports` with an alternative root and choose an unused output directory. No inference, network or third-party packages are required. The export records exact file sizes in rows and SHA-256 hashes in `manifest.json`.

## A small archive for the main comparison

From the project root run `python3.11 -ISB integrations/quick_archive.py --out memory-check.zip` with a new filename. The [guide inside the ZIP](quick-check.md) explains the commands. The [standalone script](../integrations/quick_check.py) uses the 240 public histories, one raw graph journal, a run manifest, model request settings and both paired reader journals. It reconstructs 192 displays from the raw notes. It compares the source map as well as the serialized request. When more than one request matches, their parsed replies must agree. It handles only the two later critical histories, the two main evidence displays and the reply formats present here.

On export, the [builder](../integrations/quick_archive.py) compares all 384 outcomes against the complete analysis. In the extracted archive the checker can run without the full checkout. It has no access to the original grade table or the call assignments for the presentations. It calculates the grades from the decoded replies. The ZIP contains answers and should stay separate from materials for blind judgments.

## Observational units

| File | One row per | Key |
|---|---|---|
| `graphs.csv` | Scheduled graph attempt | Study, situation, branch |
| `questions.csv` | Scheduled question including those without a search | Graph key plus deadline |
| `answers.csv` | Scheduled evidence presentation for each reader | Question key plus reader and policy |
| `reader_calls.csv` | Distinct comparison call referenced by the answer rows | Study, reader, call |

Keep study labels when joining tables. Rewordings and repeats use the same underlying situations. A reader call can serve more than one presentation. The `uses` column gives the number of matching answer records within this export. The pilot exports only the two-report examples within a larger comparison bank. A gap in its call sequence is expected. No reader or presentation rows are created for experiments that have no reader stage.

All CSV files are UTF-8. For true and false the cells contain 1 and 0. Empty measurement cells indicate unavailable or inapplicable values. Do not silently turn missing observations into successful searches without literal support. Import all opaque IDs and SHA-256 digests as text. A leading apostrophe protects strings that a spreadsheet might interpret as formulas. The underlying JSON records retain exact strings.

## Graph records

* The writer creates the memory representations. The reader interprets an evidence presentation to answer a question. The writer is fixed across reader comparisons within one experiment.
* `observed` indicates completion of both writes and both searches. If a write failed, `failure` records its category and `failed_write` the message number. The [collection note](collection.md) explains how these cases stay in the scheduled denominator.
* `first_state` fingerprints the normalized first snapshot. `strict` and `broad` refer to the transition tests in the [study plan](attribution-study.md), independently of the downstream question.
* `missing_initial` means that the first snapshot lacked a first-source literal. `unnamed_initial` means there was initially active support but no such fact contained the first speaker's name. `vanished` records that at least one initially active matching edge ID disappeared. `alternatives` indicates that some matching account remained active under the source-or-name screen. None of these indicators establishes what an entire memory system knows.

## Question records

* `target` and `required_source` are the reference value and the only accepted direct report. Each question concerns a single named contributor. The pilot has four branches. The primary and wording studies add a fifth same-speaker, different-incident control.
* `returned` and `valid` indicate whether one hit combines the target value and the required source before and after validity filtering. `lost` is one only for a transition from present to absent. `loss_kind` distinguishes loss of a value, link, both, or their co-occurrence. `exclusion` identifies which recorded time bounds removed matching hits. The exact timestamps remain in the graph journals.
* `strict_path` requires that the original report is still the target, a strictly closed first relationship was among the returned supports, and no linked occurrence survives the filter. `ordinary_visible` and `ordinary_cited` concern the fresh ordinary Qwen response before the separate matched reader phase.

## Answer and call records

* `status` distinguishes scored answers, ungraded formats and `no_search`. For a failed graph the comparison withholds every presentation, including the direct originals. There is no call ID in this case. The graph-independent [adapter tests](paired-adapter.md) use the complete schedule.
* `direct_literal` describes the selected evidence. `visible` and `proof` are the separate answer and direct citation verdicts. `cited` requires both. `explicit_pass` also requires the name to appear in the structured speaker field. `mentions_both` means two different input values occur as whole claim values. The `rendered` column contains only what the structured profile displays.
* Call costs count the prompt and generated tokens for one actual request. No cost should be multiplied by `uses`. A request digest includes model identity, so cross-model input equivalence must be checked with the paired presentation builder.

## Minimal check

This example reconstructs the late paired outcome from the exported pilot. Changing the folder to a new study requires no changes to the grouping rule. A disagreement or correction without a cited pass prevents joint success.

```python
import csv
from collections import defaultdict
from pathlib import Path

rows = defaultdict(dict)
with Path(".runs/tables-pilot/answers.csv").open(encoding="utf-8", newline="") as f:
    for row in csv.DictReader(f):
        if row["deadline"] != "late" or row["branch"] not in {"disagree", "correction"}:
            continue
        group = (row["study"], row["reader"], row["policy"])
        unit = rows[group].setdefault(row["situation"], {})
        assert row["branch"] not in unit
        unit[row["branch"]] = row["cited"] == "1"

for group, units in sorted(rows.items()):
    assert all(set(pair) == {"disagree", "correction"} for pair in units.values())
    print(group, sum(all(pair.values()) for pair in units.values()), "of", len(units))
```

The pilot gives 0 of 4 for the returned facts and 1 of 4 for validity filtering with each reader. Use the [secondary analysis](secondary.md) to distinguish malformed output from known misses and to recompute results on complete stores only.

## See exactly what the AI received

The [presentation exporter](../integrations/export_displays.py) shows a matched reader request, including the evidence in display order, the citation labels and the recorded replies. The command checks every request for both models against the original input digest before displaying any example. It uses local files only.

~~~sh
python3.11 -ISB integrations/export_displays.py --experiment study --example chime disagree late valid_only
python3.11 -ISB integrations/export_displays.py --experiment goal-study --example roof any late returned
python3.11 -ISB integrations/export_displays.py --experiment goal-study --example roof any late valid_first
~~~

Read `display` first. This is the content of the user message, including the source headers in the order seen by the model. `request_template` holds the system message and settings. `labels`, `uses`, `target`, `readers` and `scores` are for the researcher and stay outside the input. In the roof example, both orders give Ada the label R2. Her tile note moves from second to first. Both readers switch to slate and R1. The records contain the structured responses with citations mapped to report IDs. They cannot reconstruct the exact whitespace of model-generated text.

Replace `--example` and its four arguments with `--out` and a fresh directory to export the full comparison. The arguments for `--example` are the four identifying columns below. They reflect the names used in the analysis journals, so **branch and cutoff have different meanings across experiments**.

| Experiment | Story | Branch | Cutoff | Policy |
|---|---|---|---|---|
| `study`, `wording`, `transfer` | Situation | History | Early or late deadline | Evidence selection |
| `positions-study`, `positions-wording` | Situation | History | Late deadline | Presentation of older text |
| `goal-study`, `goal-wording` | Situation | Requested contributor | Late deadline | Evidence selection |
| `crowded`, `log`, `depth` | Situation | History | Named speaker or any | Evidence selection and length |
| `receipt-study`, `receipt-wording` | Situation | Requested contributor | Recorded or exchanged dates | Note order |
| `single` | Situation | Named speaker or any | Original or explicit single answer | Evidence selection |
| `layout` | Two-note situation | Latest or later speaker named | Recorded or exchanged dates | Later report’s note position, source list position and number |
| `cues` | Situation | Disagreement or correction | Both openings or neither | Returned or filtered |

* `presentations.csv` has one row per observed presentation per reader. `cited` checks the answer with its citation. `citation_only` checks for exactly one claim with exactly the required source, regardless of the answer word. Both are empty for an ungraded response. `label` is empty if the necessary source was unavailable. `first_link` gives the first displayed evidence entry with the source and `first_linked_word` the first with the word and that link. Both count from one. `chosen` identifies the labels of a single answer claim with `?` for unmapped citations. A blank can reflect an unknown, multiple claims or no source. See the structured record to distinguish these.
* `calls.jsonl` has one record per scheduled call **index**, each with the same input content for two separately executed readers. A record can have multiple uses. Match using the experiment and call number, then select the reader. Do not treat multiple uses as independent observations. Model costs should be summed over calls per reader.
* `manifest.json` gives the request template and table hashes. Reconstruct a request by setting the template’s `model` to the chosen reader’s model and `messages[1].content` to `json.dumps(record["display"], ensure_ascii=False)`. Preserve field order, then encode the whole request the same way in UTF-8. The test compares this to the model-specific input SHA-256. A digest match shows which request the client recorded. It says nothing about how the model made its decision.

The export describes matched reader calls. It omits questions that never produced a reader input. Use the [scheduled tables](#observational-units) and failure records to count missing searches. For example, the original agreement in *weather* has no study presentation. The absence is checked separately from any wrong reply.

## Recount the date and instruction comparisons

The [standalone display check](../integrations/verify_displays.py) takes the request export above. It uses the full original messages, the two competing candidate words per situation, receipt times, the question, the label map and the replies. It ignores the exported answer key and the grades in the CSV. It checks the exact wording or date manipulation, reconstructs both client inputs and lists every situation that passes each test. A correct value in one claim and a correct source in another get no joint credit.

For the date comparison use the earlier full-message view to recover the original values, then select a source using the displayed dates. With `receipt-wording` use `goal-wording` for the originals. For the instruction comparison the full-message controls are part of the same export. These commands require the corresponding saved reader run. Use fresh output directories.

~~~sh
python3.11 -ISB integrations/export_displays.py --experiment goal-study --out .runs/original-displays
python3.11 -ISB integrations/export_displays.py --experiment receipt-study --out .runs/changed-dates
python3.11 -ISB integrations/verify_displays.py .runs/changed-dates --originals .runs/original-displays

python3.11 -ISB integrations/export_displays.py --experiment single --out .runs/changed-question
python3.11 -ISB integrations/verify_displays.py .runs/changed-question
~~~

This calculation shares the same exports, fictional cases and assumptions about the two values. It checks joins, date comparisons, individual grades and grouping. The templates make event matching unusually easy. The check cannot establish that a shorter note preserves the meaning of the original message.

The [layout study](source-layout.md) makes a separate change to which source is R1, which source comes first in the list of dates, and which note appears first. Use the original displays exported above. The [opening comparison](version-cues.md) has its own public messages and source map. The graph check includes all four sets of openings. The reader check covers only the original and fully shortened messages. All these commands operate on saved journals.

~~~sh
python3.11 -ISB integrations/export_displays.py --experiment layout --out .runs/layout-displays
python3.11 -ISB integrations/verify_layout.py .runs/layout-displays --originals .runs/original-displays

python3.11 -ISB integrations/cue_evidence.py --messages .runs/cue-messages.jsonl
python3.11 -ISB integrations/verify_cues.py .runs/cue-messages.jsonl
python3.11 -ISB integrations/export_displays.py --experiment cues --out .runs/cue-displays
python3.11 -ISB integrations/verify_cue_read.py .runs/cue-displays .runs/cue-messages.jsonl
python3.11 -ISB integrations/cue_values.py --check
~~~

## Check the reader tables

The [Markdown table generator](../integrations/reader_tables.py) rebuilds counts and paired changes from the saved comparisons. It checks the rows, question names, column order and headings. For the eight-report analyses it covers the original six displays, the message search, the change in list length and the [single-answer comparison](one-report.md#results). The [additional diagnostic](../integrations/answer_choice.py) tests every Latest reply against the earlier author’s separate answer key. It checks the complete claim using each report’s permanent identifier. For the receipt comparisons it covers the two wordings, the position of each note, which questions the reader could answer consistently and all four-choice patterns. Seven [additional tables](source-layout.md#what-changed-when-we-moved-the-notes) vary the header and label too. The chime table reads values and labels from the archived answer records. The last layout table pairs requests with fixed note positions across receipt dates. The opening tables cover evidence availability, wording comparisons, both readers and both populations. To inspect just one set of tables, use the corresponding print command.

~~~sh
python3.11 -ISB integrations/reader_tables.py --check
python3.11 -ISB integrations/reader_tables.py --print depth
python3.11 -ISB integrations/reader_tables.py --print pairs
python3.11 -ISB integrations/reader_tables.py --print single
python3.11 -ISB integrations/reader_tables.py --print layout
python3.11 -ISB integrations/reader_tables.py --print cue-graphs
python3.11 -ISB integrations/reader_tables.py --print cue-answers
~~~

This is a check of transcription from the archived comparisons. Use the independent recounts above to check the analysis behind the counts. The Markdown comparison cannot establish that the surrounding prose interprets the effect correctly.
