# Sensitivity to who writes memory

This is a separate test of the [attribution study](attribution-study.md). It was planned locally after seeing the development stories and paired contrasts, while the small feasibility run was in progress, before building any of the 240 main graphs. Use the tests below even if the main endpoint is null. Neither study has external preregistration.

## Why another writer?

Holding the writer fixed and swapping the reader isolates one source of variation. An apparent store effect can also reflect what the writing model extracts, ends or links. Use the same Graphiti integration with the **Ministral 3 8B Instruct 2512** quantization already designated for the reader comparison. The main study still uses Qwen alone to write all graphs. Only the model, tokenizer, chat template and resulting work vary deliberately on the write path. There are new physical graphs and potentially stochastic ordering. Do not attribute between-run differences solely to the writer.

## Planned comparison

* Use all 48 situations and five branches. Hold opinion wording, speaker header, report order, reference times, embeddings, graph implementation, search request, cutoff rule and answer key fixed. Do not fit any policy or prompt on these results.
* Query both cutoffs without a reader. Keep snapshots, raw top ten, model request and response digests and per-operation timing. The worker has no access to the target labels. Any write failure must remain visible in the report, with fully completed episodes preserved and technical retries flagged. A missing initial value or a missing link counts in the denominator.
* The endpoint is the same loss of a required source-linked literal under a validity filter on the late disagreement query, over all 48 examples and conditional on initial retrieval. Cross-tabulate the two writers per situation. In addition, report direct coverage before and after filtering in *every* branch, each writer's paired transitions, and the same sensitivity screens. Compare exact coverage on both the late disagreement and late correction query in one situation. Separate losses of a link from changes of text.
* To check ordinary run-to-run variability, repeat the unchanged Qwen writes on the first item of each topic in the disagreement and correction branches only. These 24 paired stores are descriptive controls. Compare normalized first and second snapshots, invariance of the primary loss indicator and of the closure screen, and rank-order changes in the two searches. Use exactly the same graph calls as in the main run. Omit the downstream reader as in the alternative-writer phase. With no answer write-back, this changes the intervening inference requests between successive graphs.
* Report item names, agree/disagree cells and opposing outcomes. There are no planned significance tests. Avoid pooling a second run on the same stories as independent evidence. An incomplete run may inform debugging, with the planned and achieved coverage made explicit.

This diagnostic is secondary to completing the primary graph and both reader runs. It requires local loopback infrastructure. It cannot validate the generality of an answer change under a different writer, or substitute for multiple storage implementations and independently authored episodes.

## Commands

Use the runtime and second model file described in the [reader study](readers.md). Generate a fresh output folder. The script verifies the completed main bundle before either control. The ordinary model service must be closed before continuing in the same resource budget. No reader answer is manufactured for these experiments.

```sh
python3.11 -ISB integrations/writer_check.py --plan
python3.11 -IB integrations/writer_check.py --runtime .runtime --alt-dir .runtime/assets \
  --out .runs/writers --bundle .runs/reports/writers
python3.11 -ISB integrations/writer_check.py --out .runs/reports/writers
```

The default study input is `reports/study`. Use `--study .runs/reports/study` for an independent primary run. The schedules are 24 episodes for `repeat` and 240 for `alternate`. Their canonical SHA-256 digests are `226a5b74a2db527c01f803d30921dc02aab141e3640ae309bbff3aae3e434d39` and `22b85ffbd396af45f944fc41906d5b5cd454f554e4a150efe87ce2b1e77d38e5`. Use `--modes repeat` or `--modes alternate` for exactly one phase. Fresh runs accept `--stop-at` in UTC.

For each arm, the first coordinate of the cross-tabulation in `comparison.json` is the original Qwen study. The second coordinate is the named sensitivity run. First and second snapshots compare multisets of the text, edge type, mapped sources, count of unmapped sources, validity start and validity end. Ignore generated IDs and the transaction timestamp. A search with the same multiset and a different order counts as an ordering change alone. These comparisons do not count different identifiers for equivalent content as differences between writers.

## Unchanged Qwen results

All 24 scheduled control graphs completed. The [comparison](../reports/writers/repeat/comparison.json) matches both snapshots for each graph and both ordered searches to the corresponding primary record. Normalization preserves relation type, fact text, links, unmapped counts and validity bounds. It ignores generated unit IDs, transaction timestamps and snapshot order. For a ranked comparison it preserves search order. The [offline verifier](../integrations/reproduce.py) additionally compares all 145 model input and output digests in the 48 writes by phase and position. They matched exactly.

| Late query | Searches | With linked value before | After | Lost in both runs | Lost in only one run | Strict closure in both runs |
|---|---:|---:|---:|---:|---:|---:|
| Disagreement | 12 | 12 | 4 | 8 | 0 | 7 |
| Correction | 12 | 12 | 12 | 0 | 0 | 11 |

The disagreement losses again occurred for chime, jam, marbles, mascot, roof, route, sign and terminal. Clock, gauge, prop and vase retained the required linked value. The sign's ended edge did not pass the stricter name requirement. Every strict closure decision repeated. The correction requires the newer message, so closure of the earlier relationship need not cost the target.

The repeat covers the first item per topic in two branches, on one machine with the same runtime and deterministic settings. Repeated outputs under those conditions do not establish stability on untested cases, at other decoding settings, across hardware or over other possible implementations. The eight losses are a repeat of previously counted situations. See the [evidence paths](../reports/writers/repeat/path.json) for each item.

~~~sh
python3.11 -ISB integrations/writer_check.py --modes repeat
python3.11 -ISB integrations/evidence_path.py --experiment repeat --check
~~~

## Alternative writer results

The writer produces the notes in memory. The reader answers using selected notes. Changing the writer markedly changed which histories lost the requested evidence. We observed searches on 239 of 240 fresh graphs. All 48 disagreement and correction pairs completed. The failed item was the same-speaker other-day branch of `case`. Four calls during the second write reached 8,192 tokens with identical output digests, followed by a JSON decoding failure. The journal keeps nine calls for this graph and 1,946 for the others. The failed agreement in the primary run involved a different situation. There are 238 graph pairs with both writers observed.

| Second report | Observed | Linked value found | Kept after filter | Lost | Strict end at receipt | Lost with the same strict edge retrieved |
|---|---:|---:|---:|---:|---:|---:|
| Agreement | 48 | 47 | 45 | 2 | 2 | 2 |
| Disagreement | 48 | 47 | 40 | 7 | 3 | 3 |
| Correction | 48 | 48 | 46 | 2 | 9 | 0 |
| Peer, other day | 48 | 47 | 25 | 22 | 4 | 4 |
| Original speaker, other day | 47 | 46 | 16 | 30 | 9 | 9 |

The first three evidence columns concern the target value. The strict check follows the first edge even after a correction, which calls for the second source. On the last row the scheduled count of losses is bounded by 30 and 31. The [evidence paths](../reports/writers/alternate/path.json) include alternate screens and the per-topic observations. Every initial absence in a branch still targeting the first report involved `soup`.

In each of the 47 complete situations the five first snapshots matched within this alternative run after normalization. All 238 common first snapshots differed across the two writers. Both the normalized final snapshots and the early and late sets of returned candidates differed on all common graphs. This comparison changes the model, template and tokenizer and rebuilds the graphs. It cannot identify the effect of a single component.

| Late loss under the filter | Both writers observed | Both lost | Qwen only | Ministral only | Neither lost |
|---|---:|---:|---:|---:|---:|
| Agreement | 47 | 0 | 6 | 2 | 39 |
| Disagreement | 48 | 6 | 18 | 1 | 23 |
| Correction | 48 | 0 | 1 | 2 | 45 |
| Peer, other day | 48 | 2 | 2 | 20 | 24 |
| Original speaker, other day | 47 | 18 | 5 | 12 | 12 |

For disagreement, `blade`, `chime`, `handle`, `loaf`, `mascot` and `roof` lost the linked value with both writers. The only Ministral-only disagreement loss was `drive`. Qwen’s list never supplied that value. On the 45 disagreements supported initially in both, Qwen lost 24 and Ministral lost six. The [comparison](../reports/writers/alternate/comparison.json) names every item in each cell. Initially and after filtering, the new writer supplied both required linked values on 47 and 39 of 48 disagreement/correction pairs, respectively.

All seven disagreement losses had ends at the second receipt. Three lost both the value and its link. Four kept the source link on other text. Requiring the speaker name alongside the correct link and value gives three losses among 36 initially supported. Accepting either name or link gives seven among 47. Strictly ending the first relationship occurred on both branches in one situation, only after disagreement in two, only after correction in eight and in neither in 37. Four pairs of different required answers produced identical reader requests for unfiltered correction and same-speaker other-day histories. They involved `cargo`, `fastener`, `flag` and `ribbon`. We recorded the [input collisions](../reports/writers/alternate/patterns.json) without running any reader.

**A failed generalization.** Putting active facts first increased the rank-one coverage of the latest submission and reduced it for the named source in the original writer run. With Ministral, coverage stayed at 25/48 for the named source with three gains and three losses, and 14/48 for the latest submission with two gains and two losses. There were two direct exchanges from named to latest. At five, either ordering retained both linked values on 47/48 disagreements. Removal left 38/48. The [selector check](../reports/writers/alternate/stalebench.json) compares all 478 searches with the released functions. At the late cutoff, the lists agreed with the interval rule for all 239 searches. At depth five some differed from presenting the full list. See the [capacity analysis](evidence-budget.md) and the [audit of event and receipt dates](writer-dates.md).

~~~sh
python3.11 -ISB integrations/writer_check.py
python3.11 -ISB integrations/evidence_path.py --experiment alternate --check
python3.11 -ISB integrations/check_stalebench.py --experiment alternate --check
python3.11 -ISB integrations/branch_patterns.py --experiment alternate --check
python3.11 -ISB integrations/evidence_budget.py --experiment alternate --check
python3.11 -ISB integrations/writer_dates.py --experiment alternate --check
~~~
