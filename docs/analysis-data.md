# Reanalyzing the paired graph experiments

For a fast inspection of individual examples, open [paired testimony](../reports/paired.html) locally. To work with rows in an analysis tool, generate CSV files from the verified journals. These materials show answers and diagnoses. Use the separate [blind forms](review.md) for independent annotation.

```sh
python3.11 -ISB integrations/export_results.py --experiment pilot --out .runs/tables-pilot
```

Select `study` for the original 48 situations or `wording` for their phrasing variants. Use `repeat` or `alternate` for the store-only writer checks. Add `--graph-only` to generate just the first two tables without needing reader journals. Use `--reports` with an alternative root and choose an unused output directory. No inference, network or third-party packages are required. The export records exact file sizes in rows and SHA-256 hashes in `manifest.json`.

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
