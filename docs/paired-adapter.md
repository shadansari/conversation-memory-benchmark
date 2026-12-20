# Test a memory adapter on paired testimony

This independent task uses the [48 situations](attribution-study.md) in the paper. There are five fresh histories per situation, two deadlines per history and 480 questions in all. All messages are synthetic. Both contributors are authorized throughout. Use the [development task](protocol.md) to test access changes, conflict across multiple live accounts and uncertain answers.

Run from the repository root with Python 3.11 or later. There are no model, server or Python package dependencies. The same JSON Lines adapter can run the development task and this one. The paired evaluator has its own schedule and aggregate metrics.

## Quick check on one situation

```sh
python3.11 -ISB integrations/paired_adapter.py plan
python3.11 -ISB integrations/paired_adapter.py run --item chime --name example \
  --out .runs/chime --adapter "$(command -v python3.11)" -ISB "$PWD/adapters/no_memory.py"
python3.11 -ISB integrations/paired_adapter.py score .runs/chime/receipt.json
```

The example declines every question. A single item runs all five branches and both deadlines. Remove `--item chime` to run all 48 situations. Give your adapter a descriptive `--name` and provide the absolute path and any arguments after `--adapter`. New output directories prevent accidental overwrites. The receipt stores responses, timings, errors and schedule digests. The separate `scores.json` includes all grades. Do not put secrets in names or responses.

## The comparison

The text protocol delivers a reset, two puts and two queries. The five variants share the first message. At the later deadline the independent speaker's disagreement must preserve the first account, and the original speaker's correction must replace it. The two public streams in this pair differ only in the `author` of the second put. The other three branches test agreement, a peer describing a different event and the original speaker describing a different event. Use the same query string and ID across branches within a situation. Report IDs also repeat across fresh histories. All IDs are local to a single process.

A successful cited answer requires both the correct short reply and its exact direct citation. A correct answer with extra citations can earn visible credit only. Both deadlines remain in the count, including missing cases. The `pair` result requires two cited successes at the later deadline. The `all_late` and `all_ten` results require all five branches for the later deadline or both deadlines respectively. A known failure prevents a joint pass. An ungraded component with no known failure leaves the joint result unresolved. An incomplete episode, faulty acknowledgment or other protocol issue is reported separately. Review those issues before interpreting the results. No external experiment can establish whether its adapter actually isolated the histories merely from the returned grades.

```sh
python3.11 -ISB integrations/paired_adapter.py run --control ledger --out .runs/ledger
python3.11 -ISB integrations/paired_adapter.py run --control current --out .runs/current
python3.11 -ISB integrations/paired_adapter.py compare .runs/current/receipt.json .runs/ledger/receipt.json
```

The comparison lists situations in which both pass, only the second passes, only the first passes or neither passes. It also lists unresolved outcomes. Compare like schedules and tracks. The structured track adds typed facts, a revision link and a parsed query target. The controls above use this privileged information. The `current` control ignores the requested deadline and still passes all 48 late pairs. It answers 432 of 480 questions with proof and passes zero complete situations. The ledger passes all 480 and 48 complete situations. See [structured receipts](../reports/paired-controls/summary.json).

## A deliberate shortcut using only text

The [difference adapter](../adapters/template_difference.py) was designed after inspecting the authored templates, during collection of the main study. It diagnoses how easy the templates are to exploit. It receives no answer key, field list, labeled scenario, revision graph, parsed target or model. It drops the first sentence and all non-alphabetic tokens from the two accounts and identifies the single word that changes. The rule uses the deadline in the question to select an eligible report. The algorithm copies that word from the chosen message. If there are fewer than two reports or no unique difference, it declines.

| Text rule | Visible and cited / 480 | Both late branches / 48 | All five late / 48 | Passes with later context |
|---|---:|---:|---:|---:|
| First timely report | 336 | 0 | 0 | 192 |
| Latest timely report by named speaker | 336 | 48 | 0 | 192 |
| Also match event day | 384 | 48 | 0 | 192 |
| Match name and event, compare timely text only | 192 | 48 | 0 | 0 |

The first two rules tie on total passes. One misses every late correction. The other misses every late history in which the original contributor reports a second incident. The first three implementations consult both texts to discover the changed word, then cite only the chosen timely source. The last implementation filters **before** inspecting the text. It receives one report for an early question, making comparison impossible. No implementation solves the agreement cases, where the messages have no changed content word.

The first three methods may consult all reports because the experiment supplies the entire authorized log before asking either question. Access to the later message is legal in this protocol. It still changes early outputs. Timely citations alone cannot certify that a system could have produced the same answer from timely inputs. This counterexample concerns the deliberately simple adapter. It does not establish that the inference models used the same shortcut.

```sh
for mode in first name day prefix
do
  python3.11 -ISB integrations/paired_adapter.py run --name "difference-$mode" \
    --out ".runs/diff-$mode" --adapter "$(command -v python3.11)" \
    -ISB "$PWD/adapters/template_difference.py" "$mode"
done
python3.11 -ISB integrations/paired_adapter.py compare .runs/diff-prefix/receipt.json .runs/diff-day/receipt.json
```

The [text receipts](../reports/paired-templates/controls.jsonl.gz) and [summary](../reports/paired-templates/summary.json) together include the retrieved context and every reply. The verifier recomputes each comparison from the public inputs. The difference adapter assumes the UTC clock and regular wording of this specific task. The structured and text results do not estimate language understanding, retrieval performance in long logs, or deployment frequency.

## Export and verification

```sh
python3.11 -ISB integrations/paired_adapter.py compile --out .runs/packets
python3.11 -ISB integrations/paired_adapter.py verify-controls reports/paired-controls
python3.11 -ISB integrations/paired_adapter.py verify-controls reports/paired-templates
```

`runner/` contains one stream per history. Keep `evaluator/`, the filenames, schedule, future operations and sealed answers outside the adapter. Deliver one line at a time. The full text stream digest is `be690387ce9eb20c2d90abe20c813a508befd3ac5d540b1f2b01578d51043828`. This export maps the internal query IDs to branch-independent IDs before delivery. The original model reader never saw these IDs. The [main study](attribution-study.md) uses the original internal keys and unchanged evidence.

To archive fresh controlled receipts, run `pack-controls` with the ledger and current paths in that order, or with four text receipts ordered first, name, day, prefix, and an unused `--out` directory. Timings differ between runs. The code tests trusted local adapters and clears inherited environment variables. A temporary working directory cannot isolate an untrusted executable. The task is public, so it is unsuitable as a hidden evaluation.

## Eight reports on the same day

Use `--suite crowded` to run the [second test](crowded.md). It changes the incident without changing its date. Sixteen situations each have four independently reset histories of eight messages and two queries. The adapter must resolve both a named person's latest account and the most recent submission from anyone about the incident. Every message is authorized throughout. Query order alternates across situations and stays constant within each one. The two query operations, including their IDs, are identical across all four branches within a situation. The transport schedule has its own digest because this step replaces internal query IDs.

~~~sh
python3.11 -ISB integrations/paired_adapter.py plan --suite crowded
python3.11 -ISB integrations/paired_adapter.py compile --suite crowded --out .runs/packets-depth
python3.11 -ISB integrations/paired_adapter.py run --suite crowded --name empty \
  --out .runs/no-memory-depth --adapter "$(command -v python3.11)" -ISB "$PWD/adapters/no_memory.py"
python3.11 -ISB integrations/paired_adapter.py score .runs/no-memory-depth/receipt.json
~~~

Add `--item raceflag` before `--adapter` to run four histories and eight queries on the first situation. Change `--out` for every invocation. The empty example above scores zero visible successes on the 128 questions. Supply a real adapter and its arguments last. The scorer rejects structured runs on this task because the private parsed target names the contributor of the latest eligible report even on the question about anyone. The `runner` folder contains the public operations. Keep the entire `evaluator` directory private. A public development suite cannot enforce that an adapter ignores source code and keys.

The 16-situation joint counts require direct citations on the following combinations.

| Field | Required successes in one situation |
|---|---|
| `named_pair` | Both named questions on disagreement and correction |
| `disagreement_both` | Named and any-contributor questions in disagreement |
| `named_four` | All named questions |
| `any_four` | All any-contributor questions |
| `all_eight` | Both questions on all four histories |

`score` and `compare` infer the suite from the receipt and check the full schedule, including public stream digests. Use `compare` with two receipts from the same suite, track and item selection. Joint comparisons separate cases with an unresolved outcome on either side in `ungraded`. The other four counts include only definite outcomes in both runs. A known failure on any component makes its joint outcome a definite failure, even if a different component is ungraded.

This interface tests an adapter's final answers. The [graph audit](crowded.md) separately freezes the number of retrieved facts, records intermediate representations and replays evidence presentations. Do not infer those internal measurements from an answer-only adapter.
