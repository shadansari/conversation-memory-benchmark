# Run the benchmark

Use Python 3.11 or newer with the IANA time zone database. Run the commands from the project root. The offline checks use the standard library and the included records. To explore the examples without Python, download the HTML files in the [experiment guide](experiments.md) and open them in a browser.

Installation is optional. In a full checkout with `pyproject.toml`, run `python3.11 -m pip install .` to install the core package.

## Check the main finding

The [first script](../integrations/verify_primary.py) reads the messages and search records. Look for `searched` (48 disagreements), `before` (46 with the answer and source), `kept` (22 after filtering) and `lost` (24). The next two commands grade the stored answers for the 47 complete stories and for all 48 pairs. [Why the two totals differ](../reports/matched.md#which-situations-count).

```sh
python3.11 -ISB integrations/verify_primary.py
python3.11 -ISB integrations/verify_readers.py --complete --brief
python3.11 -ISB integrations/verify_readers.py --brief
```

To make a [small offline copy of the main comparison](quick-check.md), run `python3.11 -ISB integrations/quick_archive.py --out memory-check.zip` with a new filename. The included script derives the answer words from the public messages and finds all 384 recorded reader outcomes without a grade table. It needs only Python 3.11 or newer.

## Verify the full checkout offline

```sh
python3.11 -ISB integrations/reproduce.py
```

The verifier runs the tests, replays the seven controls, checks input and result digests, rescores the stored model answers, validates the paired experiments and rebuilds the [local evidence explorer](../reports/review.html). It makes no new model calls. For the individual checks, run the following commands.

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

The [local compute record](compute.md) separates the main comparison from follow-ups and includes failed attempts. To collect new model outputs, see the [runtime instructions](runtime.md).

## Change the sender

The [side-by-side viewer](../reports/paired.html) shows actual evidence and responses. Compare what the two speakers said, select a report deadline, toggle the reader and inspect the fact list before and after an evidence policy. Use **Pair lacks a source label** to find cases where evidence selection makes a correct citation impossible. The [citation check](reader-limits.md) explains the condition. The viewer works offline.

The [paired test for external adapters](paired-adapter.md) uses 48 separate synthetic situations, with five branches and two deadlines each. Its critical pair changes only the second sender in the public text stream. The complete test also catches a system that ignores earlier deadlines. The [deliberate word-comparison shortcut](../adapters/template_difference.py) shows why even a perfect paired score can be misleading.

```sh
python3.11 -ISB integrations/paired_adapter.py run --item chime --control ledger --out .runs/chime
python3.11 -ISB integrations/paired_adapter.py score .runs/chime/receipt.json
```

The [eight-message task](paired-adapter.md#eight-reports-on-the-same-day) changes the incident while holding its date fixed. Three contributors post reports and a fourth member asks about one contributor or the latest submission. Use `--suite crowded` with a text adapter for its 128 questions. Check [recency and BM25](log-search.md) as simple retrieval alternatives. All conversations in both tasks are synthetic.

## Change who can see a report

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

## Evaluate another system

Implement the [JSON Lines protocol](protocol.md) in any language. The example intentionally declines every question. Use absolute paths because the runner starts a separate process in an empty working directory for each episode.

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

See the [architecture](architecture.md) for how the scorer handles inputs and the [experiment guide](experiments.md) for results and limitations.
