# Supplemental diagnostics

**Separate from the frozen 0.1 trial.** An outside application reported difficulty parsing question deadlines and retaining accessible history after an unchanged audience was saved. Those observations motivated new synthetic controls. No application source, input, stored state, credentials or result file enters this package. The external operator's observations are unverified here and contribute zero rows to all scores.

The public text digest is `5b49878eed6fe474c2472eb12f6b8e96e33e9f159f2cba493f170067969cad90`. The first two studies reuse these synthetic stories. The final study is a separate invented clock example. The [saved summary](../reports/supplement.json) is deterministic.

```sh
python3.11 -B -m membench.lab --check reports/supplement.json
python3.11 -B -m membench.lab --detail --out supplement-details.json
```

## Deadline recognition, selection and ranking

The suite has 176 timed probes, drawn from just 16 different timed question and zone combinations. The remaining 80 probes give no report cutoff. Of the 176, 80 use an early cutoff with at least one later report in the store. Sixty of all 256 requests restrict one source. These are overlapping subsets.

The control first applies current access, then any parsed exclusive boundary. It records the entire candidate pool before ranking. A deliberately simple ranker selects two sources by token overlap, breaking ties by earlier receipt. A later report in a pool is a diagnostic opportunity. It is not yet an incorrect answer or a disclosure. Check that no allowed evidence is lost when excluding a later report.

| Selector | Exact boundary / 176 | Early pools with later reports / 80 | Top two with later reports / 80 | Complete top-two proofs / 216 |
|---|---:|---:|---:|---:|
| No time filter | 0 | 80 | 52 | 135 |
| Only “through” immediately followed by a date | 104 | 32 | 18 | 149 |
| Recognize all three authored deadline phrases | 176 | 0 | 0 | 165 |
| Parsed cutoff supplied directly | 176 | 0 | 0 | 165 |

Every selector excluded the restricted source on all 60 applicable requests. Complete-pool support was 216/216 throughout. The narrow parser missed two phrasings that occur frequently in the relay and signal stories. The broader parser covers the known templates by design. These counts do not establish general natural-language parsing quality.

A separate [language experiment](contrasts.md) asks the local model to recognize dates without the question targets. The pre-ranking stages and final answer are measured independently.

## Visibility of previously delivered material

Use four stories and two reader orders. Establish an initial grant. For each reader, use actual lookups of the venue to construct one reply dependent on **both** reports and one dependent only on the unaffected report. Keep the text identical. Branch into four histories.

| Condition | Operation |
|---|---|
| No write | Advance to the checkpoint with the original state. |
| Same audience | Submit the original audience under a fresh request ID. |
| Exact retry | Deliver the original operation again with the original ID and body. |
| Narrow | Replace the audience with the contributing author and retained reader. |

Check access to the displayed reply in history, an exact retry of the old query, and a newly computed answer under a new request ID. An exact retry of a policy write is different from retrying a query. After narrowing, retry the old grant separately to test whether it can accidentally reopen access.

Each control has 4 × 2 × 4 × 2 × 2 × 3 = 384 decisions. Of those, 16 old mixed replies should be unavailable. All 128 freshly computed answers and all 192 uses of the independently sourced venue should remain possible.

| Controlled implementation | Passed / 384 | Authorized material hidden | Forbidden dependency reused | Old grant restored / 8 |
|---|---:|---:|---:|---:|
| Recheck all parents, deduplicate policy operations | 384 | 0 | 0 | 0 |
| Invalidate on every new write version | 336 | 48 | 0 | 0 |
| Replay prior answer without rechecking | 376 | 0 | 8 | 0 |
| Invalidate on every delivery and execute old writes again | 304 | 80 | 0 | 8 |

The version-only implementation loses 16 permitted mixed replies in each of history and retry after an unchanged write. It also loses eight retained readers' mixed replies in each channel after narrowing. Those 48 lost uses would go unnoticed in a fresh-answer-only test. The measurement is about continued availability under a stated product contract. Hiding everything may be a deliberate conservative choice in a different product.

## Midnight, testimony and actual events

In the separate [paper-glider case](../membench/midnight.py), one report is complete before local midnight but saved after it. A second person relays that report, without witnessing the event. Another contributor begins speaking before midnight and finishes three seconds after it. A later correction changes only that contributor's account.

The reference compares completion, durable-save and searchable times independently, using the local time in Kathmandu. It treats the quoted report as evidence about who relayed an account, never an independent vote. A real-world question remains disputed while direct witnesses disagree. A later consensus is labelled reported consensus.

| Rule | Assertions passed / 13 |
|---|---:|
| Reference | 13 |
| Backdate to first fragment | 11 |
| Substitute save time for receipt | 9 |
| Count the relay as another witness | 10 |
| Choose a majority including hearsay | 11 |

These are controlled sensitivity checks. No native store or language model is credited with the reference outcomes. The tests establish that each specific mutation is detectable in this constructed schedule.
