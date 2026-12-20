# Matched evidence for two readers

These comparisons were scheduled after seeing the primary development trial. The new 48-situation [study design](attribution-study.md) was frozen before any model calls on those items. All numbers from the earlier examples are exploratory. The only language model used to write memories is Qwen. Switching the reader while reusing those stored hits does not test transfer to another extractor.

The two families read the same strings, question, schema and reporter labels. The host supplies temperature zero, seed 42, a limit of 384 generated tokens, a 32,768-token context and one local slot. Each model has its own tokenizer and template. The template receives the same request to disable thinking. The input digest covers the actual request bytes, including the model name. The repetition check compares parsed responses, citation verdicts and visible verdicts. Formatting differences in the original completion are outside this check.

## Reuse and pairing

For each phase, generate a new response once per distinct input within a reader. Use the canonical Qwen request bytes, the ordered correspondence between displayed labels and source IDs, the complete answer key and the authors of the possible proofs as a reuse key. Changing any of these makes a fresh request. The two families follow the same key order. The key is never sent to the model. Per-occurrence links restore each policy, question, cutoff and branch. Equal prompts within this phase have equal responses by construction. The earlier ordinary Qwen calls were fresh for each occurrence and provide an independent check on replay stability. Do not interpret differences between Ministral and the earlier Qwen as drift.

The pilot phase pools requests from the development trial, the follow-up prefix and validity comparisons, the distinct clock and restoration pairs, and the four-situation feasibility test. It excludes the separate task of parsing a calendar deadline from prose. For the attribution phase the main reader unit is a matched situation with *both* late questions correct and directly cited, one about an independent report and one about a self-correction. Require both successes each time. Unresolved responses count as non-passes and also have their own tallies. Every unit has both readers and all eight presentations.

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
