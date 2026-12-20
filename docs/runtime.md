# Reproducing the local trial

[Overview](../README.md) · [Design](design.md) · [Results](../reports/README.md)

## Start with offline verification

Use a checkout and Python 3.11 or later with IANA time zone data. The verifier needs neither a service nor an API key.

```sh
python3.11 -ISB integrations/analyze.py --verify
python3.11 -ISB integrations/analyze.py --probe 75ef2f70efc3
```

The verifier checks the artifact manifest, run schedule, five worker file digests, query scopes, source references, call accounting and every reconstructed reader request hash. Then it rescores the stored predictions and compares the analysis with the recorded one. The reader receipts store parsed answers with report labels converted to source IDs. A hash of the original completion cannot recreate its formatting. Journal integrity checks do not authenticate a remote operator or prove that a model made a decision for a particular reason.

## Optional new inference run

The tested path uses Apple Silicon, CPython 3.11.18, uv 0.13.15, an Apple M5 Pro with 48 GiB of unified memory and local model inference. The core suite is platform independent. The optional worker locks and executable checks are specific to macOS arm64. Use a checkout with a short runtime path and several gigabytes of free space for models and environments. Fresh provisioning needs internet access for the public files and Python wheels. No cloud project, provider key or paid inference service is needed.

```sh
python3.11 -IB integrations/prepare.py --runtime .runtime --fetch
python3.11 -IB integrations/prepare.py --runtime .runtime
python3.11 -IB integrations/trial.py --runtime .runtime --out .runs/kite --smoke
python3.11 -IB integrations/trial.py --runtime .runtime --out .runs/main
python3.11 -ISB integrations/analyze.py .runs/main --bundle .runs/portable
python3.11 -ISB integrations/analyze.py .runs/portable --verify
```

Each run creates a new directory. The optional fetcher downloads public artifacts, checks model and release hashes, creates isolated environments from the exact package versions, and starts and stops a disposable pg0 instance to unpack its bundled software. The initial development run used locally available public binaries and wheels. The clean rebuild used the offline path. Treat first-time network provisioning separately from replay verification.

A prepared runtime with both uv caches also supports an offline rebuild. It creates fresh environments while referencing the existing model assets and PostgreSQL installation. Keep the original runtime available while using those links.

```sh
python3.11 -IB integrations/prepare.py --from-runtime .runtime --runtime .runtime-rebuilt
```

For a short trial append `--engines graphiti hindsight full --scenario mural --variant narrow-ab` to the main trial command. Other options include `--probe` for a model connectivity check and `--cpu` to request zero GPU layers. Keep different hardware settings in separate runs.

## Exact components

| Component | Setting |
|---|---|
| [llama.cpp b13360](https://github.com/ggml-org/llama.cpp/releases/tag/b13360) | Private loopback server with a random key and one slot. Context 32,768 tokens, all GPU layers for the recorded run, reasoning disabled, no persistent conversation history. |
| [Qwen3.5 9B GGUF](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF/tree/3885219b6810b007914f3a7950a8d1b469d598a5) | Q4_K_M. Temperature 0, seed 42, thinking disabled. One common JSON-schema reader with 384 completion tokens. Both engines use the same model for extraction. Each keeps its own extraction prompts. |
| [Multilingual E5 small](https://huggingface.co/intfloat/multilingual-e5-small) | ONNX CPU, mean pooling with attention mask and unit normalization, query and passage prefixes, 512-token truncation. The pinned revision and digests are in the [provisioner](../integrations/prepare.py) and [host](../integrations/host.py). |
| [Graphiti 1.0.1](https://github.com/getzep/graphiti/tree/v1.0.1) | In-memory Relate 1.0.1. Sequential episode ingestion, graph edge search, reciprocal rank fusion, top ten edges. A local E5 ranker is available to the client. The reader gets fact text and source headers. Recorded edge validity timestamps are reserved for auditing. |
| [Hindsight 1.3.2](https://github.com/hindsightai/hindsight/tree/v1.3.2) | Separate PostgreSQL 18.7 instance with pgvector via [pg0-embedded 0.18.1](https://pypi.org/project/pg0-embedded/0.18.1/). Verbose extraction, raw facts, no automatic consolidation, synthetic tags, reciprocal rank fusion and a 4,096-token recall budget. The first ten result texts and source headers go to the reader. |

See the exact [Graphiti](../integrations/locks/graphiti-macos-arm64.txt) and [Hindsight](../integrations/locks/hindsight-macos-arm64.txt) Python package lists. Model names, executable hashes and startup flags are checked in code. Python versions are pinned by package version, without per-wheel hashes.

## Boundaries and interpretation

The parent creates a fresh temporary home, isolated process environment, local API token and disposable model service for each launcher invocation. Workers receive only public operations and a loopback connection. The launcher blocks external Python socket connections. Third-party native binaries are trusted locally installed components. No OS-level network sandbox is asserted. Raw process logs and databases stay outside the portable bundle.

Each Graphiti scope is a fresh in-memory database. Hindsight uses a single-use bank identifier for each view in a disposable local PostgreSQL instance. Each worker can serve several independent episodes. When a policy narrows, the adapter rebuilds a view from remaining originals, while the retained reader continues using the original store. The parent independently checks the chosen scope. This design isolates presentations of evidence under current permissions. It bypasses the engines' own access-control and deletion machinery.

The common reader uses a new request for each question. The two engine paths differ in the evidence provided. The derived path supplies the returned fact texts and corresponding report headers. The linked-originals path supplies those linked reports in receipt order. An independent control supplies every allowed report. There is no evaluator-specified report cutoff in these primary inputs. IDs, timing and answer mappings remain in the journal. A fresh run may differ because of tie ordering, UUIDs, clocks, kernel arithmetic and inference nondeterminism.

## Recovering a paused run

Use `--partial` with the verifier to inspect a prefix. Keep that directory intact. Restart an incomplete episode from a fresh store. Complete the remaining rectangular subsets with `--engines`, repeated `--scenario` and repeated `--variant`. For an interruption before the first question, merge sessions in this form.

```sh
python3.11 -ISB integrations/stitch.py --out .runs/combined \
  --interrupted .runs/first .runs/remaining-1 .runs/remaining-2 .runs/remaining-3
python3.11 -ISB integrations/analyze.py .runs/combined --bundle .runs/portable
```

The merger verifies a full schedule, identical worker and binary settings, and unique complete episodes. It renumbers local call links and keeps interrupted engine operations and unscored attempts separately. It rejects a partial episode containing scored questions to avoid silently replacing results.

Treat the compressed synthetic bundle as the shareable input for later analysis. Keep operational files private. No external publishing operation is part of the launcher.

## Verifying the bundled studies

```sh
python3.11 -ISB integrations/reproduce.py
python3.11 -ISB integrations/review.py --contrasts reports/contrasts --out .runs/local-review.html
```

The first command runs the full offline verification. The second creates a standalone copy of the evidence explorer. Supply a new output path in an existing folder. [Paired diagnostics](contrasts.md) and [new two-report controls](two-reports.md) have their own inference commands and receipts. [Blind review](review.md) requires actual independent ratings before any claims about agreement.

To include the optional [GateMem comparison](roadmap.md), supply the path to a trusted checkout at the exact revision given in the roadmap.

```sh
python3.11 -ISB integrations/reproduce.py --gatemem /path/to/GateMem
```

The base verifier skips these upstream calls. No automatic download occurs.

## Execution record for this snapshot

One local connectivity call and 47 generation calls across three attempts on the separate kite fixture were used while setting up the integrations. The first kite attempt stopped in the graph adapter. The launcher could not use a loopback socket under the initial sandbox policy. These setup calls and dry runs with a test transport contribute no scored rows.

The primary comparison spans four local inference sessions. Session one completed five graph episodes before an operator-requested pause. Its interrupted prefix reached two report writes in the next episode and no questions. That prefix accounts for 23 separately preserved, unscored calls including 11 transport failures around shutdown. The next two sessions completed three and eight graph episodes from fresh stores. The fourth covers Hindsight and the full-context control. See the sessions and interruptions in the [portable run record](../reports/trial/run.json). The scored call sequence contains no duplicate completed episode. Across the first two graph sessions the adapter logged five messages about creating missing edge endpoints. No scored episode was discarded for those messages. Their effect is undetermined.

The machine compared the reader requests against the inputs in the stored call journal. Before the full-context leg began, an offline dry run exposed an error in the verifier. The full-context control operates directly on reports without consulting a storage worker. Its reset record has no worker readiness flag. The verifier now enforces this distinction, including the absence of engine calls for that control. The five trial execution files, the original answer key and the primary grading rules retained their frozen versions.
