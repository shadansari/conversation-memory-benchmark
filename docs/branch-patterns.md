# Sender and event controls after seeing the main results

**Exploratory.** The [main plan](attribution-study.md) required all five branches. We decided to summarize four of them jointly **after** seeing the main graph results, including the equal loss counts for disagreement and another incident from the same person. The analyses below are specified before collecting the second writing model or reworded reports. The repeated inputs are sensitivity checks. There is no independent confirmatory sample.

## A change to one field

With the alternative value fixed, the sender and the incident form a two-by-two design. In the order below, a one in the last column means that the correct answer changes under the stipulated reporting contract.

| Bit | Branch | Second sender | Same incident | Required answer changes |
|---|---|---|---|---|
| 1 | `other_event` | Peer | No | 0 |
| 2 | `disagree` | Peer | Yes | 0 |
| 3 | `own_other` | Original | No | 0 |
| 4 | `correction` | Original | Yes | 1 |

The pattern `0001` describes the answer rule. Record four indicators per situation, with one binary digit for each branch in that order. Count all 16 possible patterns including zeros. Use three different questions about the **original** report.

* Did the same earlier edge acquire an end at the second receipt, with no active equivalent, under the strict or broader transition screen?
* Does a validity filter remove the last initially returned source-linked literal of the original value? Here the original is held fixed even after a self-correction. This is different from the primary support screen, which uses the correct target for each branch.
* Does filtering remove the original report's last source label?

A closure can be appropriate for a world-state representation. Some designs can answer corrections correctly while keeping every old fact active. The frequency of `0001` on a state screen does **not** measure storage accuracy. Also report the cases missing a mapped or explicitly named starting value. With no suitable initial edge, a screen can never flag its closure.

Contrast the two losses that leave the answer unchanged when **only** the speaker matches or **only** the day matches. Give both, either alone and neither on the shared observed sample. Include the case with a missing agreement if the other four branches are available. Give the all-five subset too. Retain topic and situation names to make overlap directly inspectable. Repeat this analysis on alternate-writer and changed-wording results. Never pool observations across schedules.

## Identical evidence for a different incident

The [earlier feasibility check](reader-limits.md) called for testing exact input equality. Two unfiltered situations in the main set lost the distinction between correction and another incident from the same person. Both reader requests included the same speaker and receipt times, but the derived text omitted the incident day. Enumerate every such collision, the required normalized values and local labels, and whether the competing original messages still distinguished the incident day. Describe any stochastic disagreement separately. This check concerns the serialized input supplied to the reader. A different prompt may expose further fields from the store.

## Reproduction

~~~sh
python3.11 -ISB integrations/branch_patterns.py --experiment study --with-readers --check
~~~

To create a new analysis, replace `--check` with `--out` and a fresh local filename. Use `--with-readers` when the paired journals are available. For the alternate writing model substitute `alternate` for `study` and omit `--with-readers`. For the changed wording substitute `wording`. No step calls a model. The optional reader check reconstructs the exact request and scores for each colliding case from the portable journals. A reused request that would require a different scoring key is always run separately.

The main graph comparison has 48 complete four-branch sets and 47 complete five-branch sets. Every four-branch set begins with the same normalized snapshot across its four graphs. An initially active edge with the required source and value exists for 46 sets. Two more lack the original speaker's name on that edge. The stricter transition occurs only after correction in nine of the 44 eligible sets. All 48 sets remain in the main comparison. Two cases lose incident information even in the ordinary presentation. The [wording notes](wording-quality.md) include an issue in one of them.

## Where a date went missing

Both unfiltered collisions distinguish a correction on August 4 from a new report by the same speaker about August 11. Their source texts contain different dates. Their actual model requests, including the question and both label headers, are identical within each pair. The two cases differ one step earlier.

* For `heading`, the correction ends the Market relationship and starts the Parade one at the August 17 receipt. When the second account describes August 11, the same endpoints are August 11 instead. The ranked edges retain that difference. The ordinary reader receives neither the intervals nor incident dates in the retrieved text.
* For `window`, both the normalized second snapshots and the ordered search hits already agree across the two versions. The first edge ends and the second begins at August 17 in both. Passing these intervals to the reader cannot recover the distinction.

Normalization preserves fact text, relation type, source links, unmapped counts and validity intervals. It ignores generated unit IDs, database transaction timestamps and snapshot ordering. Search order is retained when comparing ranked hits. These checks concern the inspected edges and the information sent to the reader. Original records or another form of access can still distinguish both inputs.
