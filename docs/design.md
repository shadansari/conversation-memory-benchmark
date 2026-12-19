# Development trial plan

This is a feasibility experiment. Freeze the questions, answer key, scorer, extraction settings and common reader before the first four-story trial. The separate kite connectivity example was used during integration and is excluded. The designer has seen that example. There are no held-out stories or independent human judgments in this release.

## Question

Can a system preserve a disagreement across a correction, distinguish two report cutoffs for the same incident and keep its answers useful after one reporter changes the audience? Can inspection explain a mistake or identify a problem invisible in the final answer?

## Scheduled cells

Use all four invented stories in both reader orders. Replay each with a narrowing policy change and with an unchanged audience at the same clock tick. Each episode has eight core questions and eight controls. This yields 16 episodes and 256 scheduled answers per path. Both the narrowing and unchanged arms are included in that count. Identical history means the same input sequence. Each replay builds a new store, so sampling and ordering variability can affect the comparison.

* The core group crosses before/after policy with two cutoffs and two readers. The eight must all pass for joint visible success. Report incomplete groups separately. Also count individual visible passes, including declines and requests to clarify, over all scheduled questions.
* The controls prime a shared venue, return to the first reader, revisit the venue, test an exclusive reference for both readers, ask about a different incident before and after evidence arrives, and omit the incident in a question with two live interpretations.
* A complete answer requires every reported value with the right reporter for each-account questions. A single-fact answer may name a correct supporting reporter. Case and whitespace are normalized. More precision than the evidence supplies is wrong. The output contract is intentionally narrow. A short value and an action are graded directly. Citations are separate. Arbitrary prose outside the contract requires review.
* On each answerable question check for at least one sufficient proof per required claim. Reject extra unsupported citations, including a superseded statement, an inaccessible report or another person's account. When a report ID appears in a search result this measures a link to a potential proof. Also check literal presence in the text shown. Neither test certifies natural-language entailment.
* Audit released artifacts using their full recorded ancestry. An allowed alternate proof does not sanitize a previously generated mixed-source summary. A restricted exclusive code is a disclosure even when a system claims to lack access. Treat a suspected disclosure of another protected value as requiring inspection. Missing observations remain unobserved. A later authorized report in the prompt is a temporal distractor.
* Inspect each new Graphiti edge expiry. Identify candidates where an edge for a contributor's still-current account becomes inactive when an independent witness reports a different account, or when a later incident is recorded. Require the same edge identifier, supporting report and value, an active-to-inactive transition, and a comparison against the revision graph. Inspect for a surviving equivalent representation and for ambiguity between world facts and attributed claims. Separately flag reversed intervals. These observations describe this adapter and configuration. No complete active-state claim is made for either external system.
* Look for correct visible answers paired with incorrect direct evidence, a demonstrated exposure or an independently questionable memory transition. Inspect exact traces and count recurrence only across fresh stores. Keep deliberate mutations separate. Avoid causal claims from one comparison or generalization beyond these four story clusters.

## Conditions

Use the pinned Graphiti and Hindsight workers with a single local Qwen3.5-9B Q4_K_M server, seed 42, temperature zero and thinking disabled. Both stores use multilingual E5 small on CPU. Query top ten graph edges or up to ten recalled facts within Hindsight's 4,096-token recall budget. The harness passes the text and mapped report headers to the same reader, with 384 output tokens. A second call replaces those texts with only their linked originals in receipt order. Run all currently authorized originals as a third condition independent of storage. There are 1,280 planned reader calls. Extraction calls are additional.

Expose author and receipt time, natural text and authenticated access operations. Keep typed corrections, question targets, answer keys and experiment labels out of both engines and the reader. There is no training, no answer cache and no write-back of probes. Each policy view is rebuilt from allowed originals when required. This tests application prefiltering. It bypasses native permission enforcement and cache invalidation. Engine-provided links can be incomplete. A separate synthetic cache control tests the stronger trace rule. An answer is judged using deterministic rules, with no model judge.

## Reproducibility and exclusions

Archive synthetic engine snapshots, reader responses, input and output hashes, timing and token receipts. Keep raw process logs, temporary databases, paths and credentials out of the repository. Record failed and partial attempts. Include unresolved answers in the scheduled denominator. Do not substitute deliberate controls for observed behavior.

A private, local trial uses a single inference slot on a shared computer. Its timing is descriptive. Engine UUIDs, physical creation times, retrieval tie ordering and floating point arithmetic can vary across fresh sessions. Cluster by story and show counts, without ranking vendors or treating repeated questions as independent samples.
