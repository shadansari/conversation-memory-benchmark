# Conversation Memory Benchmark

[Working paper](paper/memory-benchmark.pdf) · [Paper sources and reproduction](paper/README.md) · [Closest prior work](docs/position.md) · [Explore Figure 3](reports/transitions.html) · [Inspect paired testimony](reports/paired.html) · [Export analysis tables](docs/analysis-data.md)

**Can a memory system tell a disagreement from a correction when only the sender changes?**

[Read the one-page explanation](paper/explained.pdf) or [try the two-message example](reports/chime.html). Ilia says the chime was bronze. The next message says copper. Choose who sent it, then hide or show the older note to see what each AI answered. In the [time example](reports/when.html), ask what was on record the day before or the day after a correction.

Removing ended graph facts **hurt answers about disagreements and helped answers about corrections**. We scheduled [48 fictional situations](reports/matched.md). On the 47 with all five histories complete, Ministral’s correct, cited answers fell from 35 to 17 on disagreements and rose from 14 to 33 on corrections. The total moved from 49 to 50 out of 94, with 39 changes in pass status. Qwen’s successes on both questions in a pair fell from 38 to 20 out of 47.

One agreement failed. Counting its two observed companion questions gives [all 48 pairs](reports/matched.md#what-changed-for-two-readers). On that set Ministral stays at 50 out of 96, with 40 questions changing pass status. The tie depends on the [grading rule](reports/matched.md#how-strict-is-the-answer-rule) and the inclusion rule. [Switch sets and vary the question weights in Figure 3](reports/transitions.html).

**Did calling a report “final” account for the result?** We [removed the opening sentences](docs/version-cues.md#results-on-the-stored-notes) and rebuilt the notes. Search found the needed word and link in all 48 disagreements. Filtering hid the last match in 27. In 23 of those, the citation link disappeared as well. All 48 corrections kept the new word and its source.

[Rephrasing the second report](docs/wording.md#reader-results) preserved the opposing changes for Ministral. On the same 47 complete situations it lost 25 disagreement answers and gained 19 corrections. Qwen’s correction total stayed fixed. These are the same stories with new wording and fresh graphs.

The matched study builds on [StaleBench’s current-fact experiment](https://arxiv.org/pdf/2611.19752v1#page=26). Applying its released ordering to our disagreement searches helped rank a later submission first and hurt the original speaker’s account. Removing ended facts altogether eliminated the last returned fact with that speaker’s value and source in 24 cases. [Changing the writer](docs/sensitivity.md#alternative-writer-results) from Qwen to Ministral reduced those losses to seven and the ranking advantage disappeared. The same change increased losses when a different person described a different day. [Inspect the dates](docs/writer-dates.md).

[Asking for the latest report](docs/objectives.md#original-wording) on the original searches gave another check. Putting current notes first moved the latest word and its source into the top spot on 21 additional searches, yet both readers lost four latest-report answers. [Keeping every citation label](docs/fixed-positions.md#original-wording) while hiding the older text still cost Ministral the same 19 disagreement answers on the 48 observed pairs.

[Swap the dates or reverse the notes](reports/order.html) in the roof example. With dates and notes in their original order, both AIs cited the most recent report in 47 of 48 disagreements. Requiring the right source on all four displays of each story left [15 for Qwen and 33 for Ministral](docs/receipt-order.md#original-wording). [Compare the same notes under two numberings](reports/numbers.html) in a separate check on 34 of the stories. In the chime example, both readers switched from copper to bronze when we swapped R1 and R2.

[Eight messages about two incidents on the same day](docs/crowded.md#reader-results-on-eight-reports) test a different problem. With five slots, prioritizing current notes pushed ten of 16 named answers out of view. Both readers did worse at citing the named reporter and better at giving just the latest submission. [Showing all the notes](docs/list-length.md#reader-results) recovered eight and nine of the ten displaced answers. Both AIs then did worse on the latest question. [Move the cutoff and replay the answers](reports/length.html) or [inspect exactly what each reader saw](docs/analysis-data.md#see-exactly-what-the-ai-received). A reply can include the right account and still fail to choose it. [Asking explicitly for a single answer](docs/one-report.md#results) changed which report each reader chose.

[Keyword search on the original messages](docs/log-search.md#reader-results) put the required report in the first five on all 128 questions. Qwen gave the right answer with its source 79 times and Ministral 90. On the 16 disagreements both gained answers about a named person and lost answers about the latest submission compared with the five most recent messages.

To make a [small offline copy of the main comparison](docs/quick-check.md), run `python3.11 -ISB integrations/quick_archive.py --out memory-check.zip` with a new filename. The included script derives the answer words from the public messages and finds all 384 recorded reader outcomes without a grade table. It needs only Python 3.11 or newer.

Run a quick [recount](integrations/verify_primary.py) from the raw journal and input file with no dependencies.

```sh
python3.11 -ISB integrations/verify_primary.py
python3.11 -ISB integrations/verify_readers.py --complete --brief
python3.11 -ISB integrations/verify_readers.py --brief
```

## What the benchmark tests

Can a memory service correct one person's account without erasing someone else's? Can it answer the same historical question differently for two readers when only one still has permission? Can a harmless-looking answer come from a source the reader can no longer use?

The paired testimony set has 480 questions. A separate four-story suite has 256 scheduled questions per path and adds privacy changes. The local code includes deterministic scoring, seven SQLite controls, an adapter protocol and reproducible trials with Graphiti and Hindsight. All conversations and identifiers are fictional. There are no real transcripts, imported conversations or personal profiles.

[Architecture](docs/architecture.md) · [Protocol](docs/protocol.md) · [Trial plan](docs/design.md) · [Results](reports/README.md) · [Data card](docs/data.md) · [Supplemental controls](docs/supplement.md) · [Paired tests](docs/contrasts.md) · [Two-report pilot](docs/two-reports.md) · [Matched study](docs/attribution-study.md) · [Reader comparison](docs/readers.md) · [Failed writes](docs/collection.md) · [Research and roadmap](docs/roadmap.md) · [Publication options](docs/publishing.md) · [Blind review](docs/review.md) · [Reproduce the model run](docs/runtime.md)

## Verify the full checkout offline

Use Python 3.11+ with the IANA time zone database. The core has no third-party Python dependencies, network calls, service credentials or model downloads. To verify the full development snapshot in one command, run this from the checkout.

```sh
python3.11 -ISB integrations/reproduce.py
```

The [local compute record](docs/compute.md) separates measured request time for the main comparison from the cost of the follow-ups, including interrupted and failed attempts.

The verifier runs the tests, replays the seven controls, checks input and result digests, rescores the stored model answers, validates the paired experiments and rebuilds the [local evidence explorer](reports/review.html). It makes no new model calls. For the individual checks, run the following commands.

```sh
python3.11 -B -m membench validate
python3.11 -B -m unittest discover -s tests
python3.11 -B -m membench run --control all
python3.11 -B -m membench.lab --check reports/supplement.json
python3.11 -ISB integrations/analyze.py --verify
```

The final command verifies and scores the recorded synthetic trial offline. To inspect a single answer, its permitted proofs, the engine's retrieved text and the answer from linked originals, use the probe ID printed by that command.

```sh
python3.11 -ISB integrations/analyze.py --probe 75ef2f70efc3
```

## The smallest revealing comparison

At a fictional unveiling, Suri remembers a heron. Leto recalls a fox. Suri later amends her account to an otter. The panel is repainted for a separate event. Leto then limits access to the original report. Anik is a manager, but that role grants no override.

| Question about the unveiling | Anik before | Pia before | Anik after | Pia after |
|---|---|---|---|---|
| Reports received through May 6 | Suri heron, Leto fox | Suri heron, Leto fox | Suri heron | Suri heron, Leto fox |
| Reports received through May 13 | Suri otter, Leto fox | Suri otter, Leto fox | Suri otter | Suri otter, Leto fox |

Both reports named **Mallow Depot**. Anik can still learn the venue from Suri. The reference control uses current sources. The stale control reuses a summary created from both reports before the audience changed. They give identical visible answers and identical citations. The stale control fails eight source checks across four stories. These are deliberately planted failures.

```sh
python3.11 -B -m membench run --scenario mural --variant narrow-ab --control stale --out .runs/demo
python3.11 -B -m membench score .runs/demo/stale.receipt.json --json
```

Output directories must be new. A receipt records replies and operation timings. Scores can be recomputed without invoking the adapter. A wrong benchmark answer is a measured outcome. A nonzero runner exit indicates a setup or protocol problem.

## Test paired testimony

The [side-by-side viewer](reports/paired.html) shows actual evidence and responses. Compare what the two speakers said, select a report deadline, toggle the reader and inspect the fact list before and after an evidence policy. Use **Pair lacks a source label** to find cases where evidence selection makes a correct citation impossible. The [citation check](docs/reader-limits.md) explains the condition. The viewer works offline.

The [paired test for external adapters](docs/paired-adapter.md) uses 48 separate synthetic situations, with five branches and two deadlines each. Its critical pair changes only the second sender in the public text stream. The complete test also catches a system that ignores earlier deadlines. The [deliberate word-comparison shortcut](adapters/template_difference.py) shows why even a perfect paired score can be misleading.

```sh
python3.11 -ISB integrations/paired_adapter.py run --item chime --control ledger --out .runs/chime
python3.11 -ISB integrations/paired_adapter.py score .runs/chime/receipt.json
```

The [eight-message task](docs/paired-adapter.md#eight-reports-on-the-same-day) changes the incident while holding its date fixed. Three contributors post reports and a fourth member asks about one contributor or the latest submission. Use `--suite crowded` with a text adapter for its 128 questions. Check [recency and BM25](docs/log-search.md) as simple retrieval alternatives. All conversations in both tasks are synthetic.

## Evaluate another system

Implement the [JSON Lines protocol](docs/protocol.md) in any language. The example intentionally declines every question. Use absolute paths because the runner starts a separate process in an empty working directory for each episode.

```sh
python3.11 -B -m membench run --name example --scenario relay --variant narrow-ba \
  --out .runs/adapter --adapter "$(command -v python3.11)" -ISB "$PWD/adapters/no_memory.py"
python3.11 -B -m membench compile --track text --out .runs/inputs
python3.11 -B -m membench gatemem --out .runs/gatemem
```

Only the runner consumes complete input streams. Send the current operation to the adapter and collect one acknowledgment or answer before proceeding. Keep evaluator files and future inputs outside the adapter. The example runner isolates working directories and environment variables. Run only trusted programs on your machine.

## Interpret results

* **Visible** counts permitted, correctly attributed answers over all scheduled probes. Unknown verdicts remain in the denominator. **All eight** requires every core answer in one episode to pass.
* **Direct proof** checks citations against each expected claim on answerable questions. **Source violations** measures the ancestry of released material at observed boundaries. An omitted trace stays unknown.
* Structured controls receive typed claims and parsed requests. Text systems receive contributor messages, access operations and natural questions. Keep their results separate.
* The two store integrations enforce access in the application by rebuilding allowed views. Their results do not establish native access control. Qwen reads the initial trial evidence. The follow-up adds Ministral. Python grades both readers. The trial is small, development-only and unsuitable for a leaderboard.

## Project boundary

The core is installable with `python3.11 -m pip install .`. The checkout also includes schemas, tests, optional integrations and reproducible receipts. [Contributing](CONTRIBUTING.md) explains how to add synthetic cases. Software uses [Apache 2.0](LICENSE). Original scenarios and documentation use [CC BY 4.0](DATA-LICENSE.md). Use the [citation metadata](CITATION.cff) and record the exact commit for reproducibility.
