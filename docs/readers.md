# Matched evidence for two readers

These comparisons were scheduled after seeing the primary development trial. The new 48-situation [study design](attribution-study.md) was frozen before any model calls on those items. All numbers from the earlier examples are exploratory. Qwen alone wrote the memories shown in these comparisons. The [writer control](sensitivity.md) uses separate stores. Switching the reader while reusing those stored hits does not test transfer to another extractor.

The two families read the same strings, question, schema and reporter labels. The host supplies temperature zero, seed 42, a limit of 384 generated tokens, a 32,768-token context and one local slot. Each model has its own tokenizer and template. The template receives the same request to disable thinking. The input digest covers the actual request bytes, including the model name. The repetition check compares parsed responses, citation verdicts and visible verdicts. Formatting differences in the original completion are outside this check.

## Reuse and pairing

For each phase, generate a new response once per distinct input within a reader. Use the canonical Qwen request bytes, the ordered correspondence between displayed labels and source IDs, the complete answer key and the authors of the possible proofs as a reuse key. Changing any of these makes a fresh request. The two families follow the same key order. The key is never sent to the model. Per-occurrence links restore each policy, question, cutoff and branch. Equal prompts with the same label map, key and proof authors within this phase have equal responses by construction. A visible prompt shared across different keys is run separately for each key. The earlier ordinary Qwen calls were fresh for each occurrence and provide an independent check on replay stability. Do not interpret differences between Ministral and the earlier Qwen as drift.

The pilot phase pools requests from the development trial, the follow-up prefix and validity comparisons, the distinct clock and restoration pairs, and the four-situation feasibility test. It excludes the separate task of parsing a calendar deadline from prose. For the attribution phase the main reader unit is a matched situation with *both* late questions correct and directly cited, one about an independent report and one about a self-correction. Require both successes each time. Unresolved responses count as non-passes and also have their own tallies. Each observed search has both readers and all eight presentations. Missing searches withhold all eight, including the graph-independent presentations. The [collection amendment](collection.md) specifies their treatment.

## Verification

```sh
python3.11 -ISB integrations/crossread.py --experiment pilot
python3.11 -ISB integrations/crossread.py --experiment study
```

Add `--plan` to count scheduled presentations and distinct requests using only the underlying graph receipts. Omit `--runtime` to verify archived answers without network or models. The [initial trial](runtime.md), [paired comparisons](contrasts.md) and [feasibility probe](two-reports.md) give the preceding steps. An independent run from scratch will have different hits, timing and possibly different decisions.

## Optional local inference

Use the [prepared runtime](runtime.md). Obtain the public [Ministral 3 8B Instruct 2512 Q4_K_M quantization](https://huggingface.co/unsloth/Ministral-3-8B-Instruct-2512-GGUF/tree/3731507ec3e867db16d620f73e14d689125758f4) separately and place `Ministral-3-8B-Instruct-2512-Q4_K_M.gguf` in `.runtime/assets/`. The [base release](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512) describes the model. The launcher requires SHA-256 `5dbc3647eb563b9f8d3c70ec3d906cce84b86bb35c5e0b8a36e7df3937ab7174` and verifies the other model and the executable against the earlier trial. No model weights are distributed.

```sh
python3.11 -IB integrations/study.py --runtime .runtime --out .runs/study --bundle .runs/reports/study
python3.11 -IB integrations/crossread.py --experiment study --reports .runs/reports \
  --runtime .runtime --alt-dir .runtime/assets --out .runs/read --bundle .runs/reports/readers-study
python3.11 -ISB integrations/crossread.py --reports .runs/reports --experiment study
```

The study reuses the runtime settings from the shipped trial. For the pilot phase use `--experiment pilot`, place verified trial and feasibility bundles in the same reports root as `trial/` and `recheck/`, and select fresh output directories. To process just one family specify `--models qwen` or `--models ministral`. Each model opens a private, ephemeral local server, then closes it. The study and reader launchers can take `--stop-at` with an ISO timestamp and UTC offset to interrupt work at a deadline. Interrupted output is incomplete and must be retained separately.

## What repeated in the pilot

The [Qwen](../reports/readers-pilot/qwen/analysis.json) and [Ministral](../reports/readers-pilot/ministral/analysis.json) journals each use 471 fresh calls for 2,056 presentations. The main four-history trial contributes 1,280 presentations. Reusing a call for identical inputs and keys reduces computation. It does not create new independent observations. Qwen's parsed replies, visible grades and proof grades agree with the original calls on all 1,280 presentations and all 32 unfiltered feasibility controls.

The following comparisons are exploratory. A gain or loss requires two interpretable replies. A paired comparison with at least one ungraded response has its own column. The first two outcome columns always count passes on the full schedule.

| Intervention | Reader | Pairs | Before | After | Both pass | Gain | Loss | Both miss | Ungraded pair |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Validity, early | Qwen | 64 | 54 | 36 | 32 | 4 | 22 | 6 | 0 |
| Validity, early | Ministral | 64 | 20 | 36 | 14 | 22 | 0 | 14 | 14 |
| Validity, late | Qwen | 64 | 6 | 32 | 6 | 26 | 0 | 32 | 0 |
| Validity, late | Ministral | 64 | 0 | 18 | 0 | 18 | 0 | 32 | 14 |
| Receipt instead of validity | Qwen | 40 | 22 | 22 | 14 | 8 | 8 | 10 | 0 |
| Receipt instead of validity | Ministral | 40 | 18 | 18 | 12 | 2 | 6 | 12 | 8 |
| Text restored | Qwen | 12 | 0 | 8 | 0 | 8 | 0 | 4 | 0 |
| Text restored | Ministral | 12 | 0 | 10 | 0 | 0 | 0 | 0 | 12 |

Both readers improve at the later deadline. For the early deadline Qwen loses 18 passes and Ministral gains 16. Six passing Ministral responses became malformed after filtering. At both deadlines there are 28 ungraded filtered occurrences in total, originating from eight distinct requests. Every one contained a blank value. The 40 comparisons of clocks and the 12 text interventions already use distinct input pairs. Some calls are shared across comparisons.

The pass rate on all permitted originals in the 64 early questions rose from 18 to 64 for Qwen and 14 to 64 for Ministral when the harness supplied the receipt boundary. Neither model gave the correct unknown on any of the separate 16 unanswerable controls, before or after the intervention.

In the [four two-report cases](two-reports.md), both readers answered and cited all four peer disagreements and no self-correction as returned. Filtering to valid facts left one peer success and all four self-corrections. The walk was the sole joint success. Reordering retained zero joint successes. The exploratory guard and both name-based rules each solved four pairs for both readers. All originals yielded four for Qwen and two for Ministral. These tiny examples motivated a design that also tests whether a rule chooses the wrong incident.

## Format audit

```sh
python3.11 -ISB integrations/reader_audit.py --experiment pilot --check
```

The [audit](../reports/readers-pilot/audit.json) rebuilds the reader inputs and original grades, then records a three-by-three table for each diagnostic. Rows are grades before an intervention, columns are grades afterward. It records format problems per distinct request and per scheduled occurrence. Use `--out` with a new path to write an independent summary. The study audit takes `--experiment study`. For a joint test, any known failure precludes a pass. An unresolved grade leaves the joint result open if every other component passed. Missing searches have separate availability counts. An answer whose action is `unknown` can be graded normally. It differs from an ungraded response.

All 471 distinct calls per model stopped normally. A response can be syntactically valid JSON and violate the answer contract. One Qwen call had an empty answer. Twenty Ministral calls contained a blank value, eight attached claims to a clarification and two repeated a source in one claim. No responses were repaired or resampled. In particular, each of the 12 masked-text responses from Ministral included a claim with a blank value. Restoring the text produced ten passes and two misses. There is no pair with two scored responses. For a hypothetical semantic assessment giving each unresolved response either verdict, the net difference could range from −2 to +10. This is a worst-case arithmetic bound, with no sampling model or score imputation. The measured change in the number of contract passes is +10.

## Matched outcomes on the primary experiment

See the [complete results](../reports/matched.md#what-changed-for-two-readers) for all eight policies and both readers, the [side-by-side evidence](../reports/paired.html) for individual results, and the [nested proof criteria](secondary.md) for scoring sensitivity. Of 3,840 planned presentations per model, 3,824 were observed. One failed branch accounts for the 16 withheld presentations in each reader. All 96 critical questions were observed. The two-reader audit uses 1,461 requests per reader and tracks reused answers by call ID.

The most striking equality concerned the two late branches only. Ministral gave 50 correct cited answers out of 96 on both returned and filtered lists, with 40 switches between scored outcomes. Across all 478 observed questions, including historical deadlines, it gave 271 and 285 such answers. The corresponding counts for Qwen were 386 and 353. Keep a distinction between the answers with direct proof and the visible-answer counts printed by the collection command.
