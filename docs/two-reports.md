# Does the second report change the first account?

This is a follow-up to the [development trial](design.md). The archive and radio stories motivated this study. The four [new synthetic situations](../integrations/two_reports.py) were created after seeing those results and before running the new episodes. They are separate development examples, all from the same design process. There is no independent test set.

## Design

Four speakers remember an instrument at a recital, a winning boat, the pattern of a quilt, or the first stop on a walk. In every variant, the first contribution is unchanged. Two days later a second contribution arrives. Both are available to every reader. There are no access changes or rebuilds. Start an empty graph each time. Rotate the order of the four conditions across the four stories.

| Second contribution | Speaker | Incident | Value | First speaker's original account required at late cutoff |
|---|---|---|---|---|
| Agreement | Other | Same | Same | Yes |
| Disagreement | Other | Same | Different | Yes |
| Other event | Other | Later | Different | Yes |
| Explicit correction | Original | Same | Different | No |

The same question about the first speaker's account of the original incident is asked at two report cutoffs. Both queries happen after the second write. At the early cutoff the original account must still be recoverable in every condition. At the late cutoff a self-correction must take effect. Because a self-correction changes both authorship and wording, it is a positive control for a legitimate revision. The disagreement versus agreement comparison changes only the second reported value. The disagreement versus different-event comparison changes only the incident day in the second message.

Use the unchanged Graphiti adapter, inference settings, extraction instructions and reader. Supply two reports, then query the graph and ask the reader separately about returned facts and linked originals. This gives 16 fresh stores, 32 ordinary searches and 64 reader calls. Keep the first and second snapshots. Count missing, unattributed and unlinked initial representations as outcomes. Never silently exclude a failed extraction.

## Measurements before seeing the new results

1. In the first snapshot, look for a relationship active at the second report time that contains the exact first value, is linked to the first report and explicitly names the speaker. Keep the broader source-linked test separate.
2. In the second snapshot, look for the same local edge identifier becoming inactive with an end equal to the second report's arrival. Check for a remaining active equivalent with the old value and either the first speaker or the first source. Report overtly attributed and broader source-linked transitions separately. Check that the first snapshots are textually and temporally comparable across conditions before interpreting a difference.
3. On the late question, count cases where the unfiltered search returns that ended relationship. Flag correct answers in the three preservation conditions where an ended, explicitly attributed relationship remains in the search results, and the validity filter removes all direct literal support. Presence cannot establish that the model used it.
4. At each cutoff compare literal support before and after applying the stored validity range to the returned results. Score the two ordinary reader paths separately. There are no filtered reader calls in this exercise. The visible and citation checks use the same deterministic reference as the main trial.
5. Show each story and every contrary example. If only the initial four stories show the effect, narrow the claim accordingly. Even a consistent four-story directional pattern is descriptive. This is a probe of one configuration and interpretation of testimony, with no independent human rating or evidence about population frequency.

## Separate read-policy experiment

After the new stories and main comparisons were frozen in `b86bb6c`, a closer reading of [StaleBench, Table 20](https://arxiv.org/pdf/2611.19752) motivated a further test. This section was specified before running any of the new two-report examples. In those authors' study a valid-first ordering improves current fact retrieval. The benchmark here asks about a particular speaker as of a date. The backend, version, question and scoring differ. This is a related diagnostic.

After closing the graph worker, reuse the recorded hits for the 32 searches. Issue **four fresh requests per search** on the same local reader. Rotate presentation order across stories within each condition and cutoff. There is no answer cache. Preserve original search order within a partition. Keep the question and decoding settings fixed.

* **Returned** supplies all retrieved facts in their original order. Match each control input digest to the earlier unfiltered one.
* **Valid first** stably puts hits valid at the requested day's end ahead of other hits. It retains the entire top ten.
* **Valid only** drops hits outside that interval with no refill.
* **Received** keeps only hits with a nonempty, fully mapped source list, all currently permitted and received by the question's deadline. The deadline is supplied from the key. This filter does not identify corrections.

Check whether the first fact and the full fact list literally support the required claim. Compare visible answers, direct proof, gains, losses, control drift and identical-input mismatches separately. Focus on the contrast between disagreement and correction at the late cutoff. The early cutoff controls for a second report which should have no effect on the required answer. Distinguish losing evidence from losing a correct answer. A useful result can include divergence between the two. With four stories per condition the individual cases matter more than percentages. Keep these 128 calls separate from the 64 ordinary reader calls.

## Reproduction

```sh
python3.11 -ISB integrations/recheck.py --plan
python3.11 -ISB integrations/recheck.py --policies
```

The first command prints the input design and digest. The second verifies a saved run offline. For a fresh run use the same [local runtime](runtime.md) as the main trial.

```sh
python3.11 -IB integrations/recheck.py --runtime .runtime --policies --out .runs/recheck --bundle .runs/recheck-portable
python3.11 -ISB integrations/recheck.py --out .runs/recheck-portable --policies
```
