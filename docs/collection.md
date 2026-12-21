# Collection and failed writes

The [48-situation protocol](attribution-study.md) was fixed before model inference. This collection amendment was written **after a write failed** on the 39th scheduled graph, before continuing. It resolves technical failure accounting without changing the stories, questions, grading, model settings, library retry behavior, evidence selection or primary endpoint. Apply it to both writers and to the repeat control.

## What happened

During the peer agreement branch of the outdoor weather item, the first write completed and the second failed. The local Qwen endpoint returned four completions for the same request, each at the 4,096-token cap. All four input hashes matched, as did their output hashes. The Graphiti client raised a JSON parsing error. There was no subsequent query. The first run therefore contains 38 completed graphs with 380 calls and a prefix with six calls. Two of the six produced the first snapshot. This failed branch cannot inform the late disagreement endpoint. It can affect agreement controls and the five-branch outcome.

## Response to the failure

1. Preserve every finished graph and the exact prefix. Do not repeat a case merely because of an unfavorable answer or a missing edge. A failed write after internal retries stays a failed attempt in the primary analysis. No edited statement, salvaged JSON fragment, inferred edge, guessed reply or increased token limit may stand in for that write.
2. Start a fresh worker after an exhausted model-response error. Continue with the next scheduled case. The command must stop on infrastructure failures, sampling errors outside a write, or corrupt records. Each graph is fresh by design. The new collector writes per-episode receipts before consolidating. Preserve model sessions and call numbers or a reversible mapping to them. No queries or receiver calls are simulated for a failed graph.
3. Give both scheduled and observed denominators. For support loss, separate failure of the store from a successful search with no literal. Give the number of observed losses over the 48 scheduled situations, the range allowing each failed graph to have lost or preserved support, and the fraction among observed searches that had support initially. Treat missing answers as non-passes on the scheduled task. For paired comparisons, show results on pairs with both graphs observed and on the stricter set with all five. An unrelated failed branch does not remove an otherwise observed pair.
4. The matched reader phase uses the same observed searches for all eight policies. This deliberately withholds the three direct-original presentations at missing searches too. They could have run without a graph. Report that restriction alongside the source-only analysis over all 240 story variants. A completely missing search receives no model response and no imputed grade. Cross-writer comparisons use the intersection of available rows and list unmatched items. Keep calibration repeats separate.

The first worker failure motivated collecting independent item receipts. The [eight-report comparison](crowded.md) applies the same rule to any of its eight pre-query writes. A preserved failure must have a reset, zero or more completed writes in order and one recognized failed write. A failure after a query cannot enter through this path.

This record is an internal account. It is neither an external registration nor a statement that production failures occur at a particular rate.

## Running and verifying the collector

The [runtime](runtime.md) and the [reader instructions](readers.md) give the exact local assets. From a checkout, the following commands use per-graph receipts from the start. Keep the initial comparison data at `reports/trial`. Use a fresh output folder and a new location for every published bundle.

```sh
python3.11 -IB integrations/collect.py --runtime .runtime --phases main \
  --out .runs/collection --bundle .runs/reports
python3.11 -ISB integrations/study.py --out .runs/reports/study
python3.11 -IB integrations/collect.py --runtime .runtime --alt-dir .runtime/assets \
  --phases repeat alternate --out .runs/collection --reports .runs/reports --bundle .runs/reports
python3.11 -ISB integrations/writer_check.py --out .runs/reports/writers --study .runs/reports/study
```

For the specific failure encountered with the earlier serial study launcher, these are the separate import and continuation steps. A stopped run needs an actual confirmed worker error and an intact prefix.

```sh
python3.11 -ISB integrations/collect.py --phases main --adopt .runs/original --prepare \
  --out .runs/collection --bundle .runs/reports
python3.11 -IB integrations/collect.py --phases main --resume \
  --runtime .runtime --out .runs/collection --bundle .runs/reports
```

The import checks the worker configuration, data digest, episode order, call phases, contiguous call sequence and missing operation. It reconstructs and compares the complete prefix, then checks the worker error category. The portable run header records the attempted schedule, session index, completed subset digest and each failed prefix with all its calls. The uncompressed first run remains a local operational record. The compact call journal covers completed cases. Recover original session-local order by traversing the schedule, inserting failed calls at the listed zero-based indices and counting within each session. The completed marker authenticates no individual and provides no record of unobserved model deliberation.

The offline analyses verify that completed and failed cases are disjoint and cover the original schedule exactly once. The result field `partial` describes coverage of attempts. Always inspect `planned`, `completed` and `failed` when reporting technical success. A complete schedule of attempts may contain unavailable searches.

## When the collection finishes before the analysis stops

The [eight-message analysis](crowded.md#analysis-amendment-after-collection) stopped at a rank assertion after completing every graph. We verified every original call and result against the 64 separate receipts and exported the original collection without starting another service. To reproduce this recovery, the collector now accepts an existing completed `accepted` folder only when its header, finish marker, engine journal and call journal match a fresh consolidation of the individual receipts. It will leave the original files intact and stop on an incomplete or changed record. Point the command at the original run root and a **fresh** bundle directory. When all attempts are accounted for, omit `--runtime` so the command cannot launch a model.

~~~sh
python3.11 -ISB integrations/collect.py --phases crowded --out .runs/collection \
  --bundle .runs/replay --resume
python3.11 -ISB integrations/evidence_budget.py --experiment crowded --reports .runs/replay \
  --out .runs/replay/crowded/budget.json
~~~

We tested these commands on the completed run. The reconstructed portable files and separate budget summary matched the archived copies byte for byte. A regression test alters the call journal on a simulated collection and checks rejection before any report is written.
