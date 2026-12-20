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

## Reproduction

```sh
python3.11 -ISB integrations/recheck.py --plan
python3.11 -ISB integrations/recheck.py
```

The first command prints the input design and digest. The second verifies a saved run offline. For a fresh run use the same [local runtime](runtime.md) as the main trial.

```sh
python3.11 -IB integrations/recheck.py --runtime .runtime --out .runs/recheck --bundle .runs/recheck-portable
python3.11 -ISB integrations/recheck.py --out .runs/recheck-portable
```
