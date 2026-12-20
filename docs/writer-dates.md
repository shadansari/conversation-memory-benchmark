# Which date does the filter follow?

This follow-up is exploratory. We chose it after seeing the first two writer results, examining all recorded losses at the earlier cutoff and counting the shifts between the two peer branches. We had already seen the first reader results. The first repeat of the reader requests was running. The rephrased messages had yet to be collected. This analysis reuses fixed journals. It changes no graph, request or score.

## Two statements by different people

Compare the two branches in which a different speaker supplies a competing value. In one the day is the same, in the other only the event day changes. The target remains the first report in both. Compare the indicator for losing the required linked literal from the returned list under the filter on the **late** question. Keep the separate branch counts, the number of individual comparisons that switch status and the items where losses move between branches. Report the full matched set and restrict the same comparison to situations in which all four initial searches find the required evidence. An absence before filtering cannot be a new filter loss. Compare the original and alternative writer first. Use the same analysis on the rephrased reports with the original writer. A count of transitions aggregates observed comparisons on these templates only.

## A question with an earlier cutoff

One event took place August 4 and a second August 11. The first report arrived August 15. The second arrived August 17. A question asked on August 20 can refer to what the speaker had reported **through August 16**. On that deadline, the only eligible report had already arrived. The other had yet to arrive, regardless of which event it concerned.

For every **early** search across all five branches, trace each hit with the first linked value that the interval rule removed when no matching hit survived. Count these losses separately from cases where the first value was absent from the search. Within each loss check the following against individual edge IDs and source labels.

1. Was each matching returned edge present and valid at the requested cutoff in the first snapshot? Is the hit still in the second snapshot with identical text, links and validity start, and a new end?
2. Does the interval now run from the first event day to the other event day, with the recorded end before even the first receipt? Is the second message a report about a different day? Keep any other timing pattern.
3. Does the filtered presentation still include the later message’s label, its distinctive value or both? Does it still allow a citation to the first message? What can a receipt-based selection on the same search preserve?

No search was made after the first write. Comparing snapshots cannot tell us what that unissued search would have returned. The procedure can verify that a later write changed a stored interval, that the resulting edge reached the recorded search and that the interval check then removed it. A stored fact might describe the object’s state. Its interval can be appropriate for another question. The label for a later message can appear without the answer word. Showing that message to a currently authorized person creates no new permission grant.

[Earlier analysis specification](secondary.md) · [Timing and clocks](protocol.md) · [Writer design](sensitivity.md) · [Source coverage](evidence-budget.md)

## Observed result across writers

Of the 96 searches in the peer branches, Qwen lost a required source-linked literal on 28 and Ministral on 29. There were 41 changes across 28 situations. In 12 situations Qwen lost only the same-day account while Ministral lost only the other-day account. The reverse move never occurred. Restricting to the 45 situations with initial support on all four searches leaves 28 losses for each writer in 90 comparisons with 40 changes. These are evidence outcomes, independent of reader scores.

| Writer and second message | Searches | Early searches initially supported | Lost at early cutoff | Lost at late cutoff |
|---|---:|---:|---:|---:|
| Qwen, peer disagrees | 48 | 46 | 0 | 24 |
| Qwen, peer on a different day | 48 | 46 | 0 | 4 |
| Ministral, peer disagrees | 48 | 47 | 0 | 7 |
| Ministral, peer on a different day | 48 | 47 | 17 | 22 |
| Qwen, same speaker on a different day | 48 | 46 | 1 | 24 |
| Ministral, same speaker on a different day | 47 | 46 | 16 | 30 |

The last two rows include all observed cases for each writer. The earlier question lost no linked values in either the agreement or correction branch. For the Qwen writer the single early loss occurred among 229 initially supported searches out of 239. For the Ministral writer the 33 losses involved 23 situations, among 234 initially supported searches out of 239.

Every one of the 33 losses follows the same recorded sequence. The first write produced a linked value valid at the requested cutoff. The second write preserved its ID, text, type, links and start. Its new end was August 11, the other event day. That is before either report arrived. The edge reached search. Filtering it out left the later submission’s link and competing value in all 33 presentations. In 28, the first link vanished altogether. Filtering the same searches by source receipt time kept the required linked value in all 33 and excluded the later link. These checks concern evidence available under the two rules. No reader answered the alternate-writer questions.

For example, the second message in the **other-day** chime history is from Ravi about August 11. With Ministral the bronze fact starts on August 4 and acquires an end of August 11. With Qwen the bronze fact starts August 15 and remains open. Both searches recover bronze. Only the second timeline keeps it visible through August 16 under the interval rule.

The [journal comparison](../reports/writers/alternate/dates.json) preserves the source and date checks for each query. The [replay code](../integrations/writer_dates.py) compares the full and supported populations and uses the previously recorded branch-level findings as a cross-check. For a fresh check run `python3.11 -ISB integrations/writer_dates.py --experiment alternate --check`.
