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
