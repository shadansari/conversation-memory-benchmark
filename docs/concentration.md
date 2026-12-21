# Does one topic account for the change?

This analysis follows [Goyal, `4.2–4.3 and Figure 3](https://aclanthology.org/2026.nora-1.10.pdf#page=4). In that work, introducing erroneous links between speakers can yield gains on some questions and losses on others. A single question accounts for much of one history-weighted loss. We read it **after seeing the original and rephrased results**, including the original topic breakdown in Table K1. Our aggregate score change, opposing branch effects and topic differences are already known. We added the following exploratory check before computing these specific omissions. It uses no new inference.

## Which result would be fragile?

Suppose one topic, such as a fair, accounts for most of the cases where filtering helps or hurts. Removing it might reverse the result. Equally, an overall difference near zero could change sign after dropping a topic even when the changes for corrections and disagreements keep their directions. Check these statements separately. The proportion of changed pass decisions in this test differs from Goyal’s broader count of changes between answers, which also counts changes between wrong options.

## Analysis

* For each wording, use all 48 late disagreements to count losses of the source-linked value and of the required citation label after filtering. Give the number of topics with losses, the largest number in any one topic and all results after omitting one of the 12 topics at a time.
* For answers use the 47 situations complete in both wordings. Compare each reader and wording separately. Include all 48 observed pairs as a sensitivity check. Recalculate the net changes in exact cited answers for disagreement and correction, the pooled count and joint pass count, the two directions of change, unresolved comparisons and the number of situations where a disagreement loss accompanies a correction gain. Record all 12 omissions. Give the smallest and largest net change and how often it is positive, negative or zero. An ungraded reply is never a pass. Preserve it separately in the transition counts.
* Remove a topic from **both** sides of every comparison. The remaining observations still share the authoring process, calendar and templates. These are deterministic checks on the influence of the existing examples. The overlapping subsets do not supply independent estimates, trials or intervals. No topic is dropped from any reported full result.

## Results

On the 48 original disagreements, **all twelve topics lost at least one speaker’s source-linked word and at least one required citation label**. Each topic had four situations. No topic contributed more than three of the 24 word losses, or three of the 20 label losses. After changing the wording, all twelve topics still had both kinds of loss. The largest contributions per topic were four of the 30 word losses and three of the 28 label losses.

Start with the 47 situations complete in both runs. Remove all questions from one topic at a time. This leaves 44 situations if we remove *outdoors*, which contained the incomplete situation, and 43 otherwise. Each cell gives the smallest and largest change in the **number** of correct, cited answers across the 12 remaining sets. The total column covers twice as many questions as either individual column. The pair column requires getting both right. The last column counts cases where the disagreement answer lost credit and the correction answer gained it.

| Wording and reader | Disagreement | Correction | Total | Pair | Opposing changes in one situation |
|---|---:|---:|---:|---:|---:|
| Original, Ministral | −17 to −16 | +17 to +19 | 0 to +2 | 0 to +2 | 9 to 11 |
| Rephrased, Ministral | −25 to −21 | +15 to +19 | −7 to −4 | −7 to −4 | 11 to 14 |
| Original, Qwen | −19 to −17 | 0 to +2 | −19 to −15 | −18 to −15 | 0 to 1 |
| Rephrased, Qwen | −24 to −20 | −1 to +1 | −24 to −20 | −23 to −19 | 0 to 1 |

For Ministral, deleting a topic left fewer disagreement passes and more correction passes on **every** omission, with either wording. Its original total tied four times and increased eight times. With the rephrased reports the total fell on all twelve omissions. Qwen’s correction margin is small. With the new wording it could rise, fall or tie after a single deletion.

With all 48 observed pairs, each omission leaves 44. On the original wording the overall tie for Ministral became a gain three times and a loss four times. It remained a tie five times. Both branch directions for Ministral held in every omission. A reversal of the combined result therefore need not imply a reversal on either question.

[The full record](../reports/topic-check.json) includes the original populations, every topic by itself, every omission, all transition counts and ungraded comparisons. The [script](../integrations/topic_check.py) starts from the matched evidence displays and replies in both wordings. The tests independently compare the topic losses to the graph evidence records. This analysis was specified in local revision `5a6c7f6` after earlier results were known.

~~~sh
python3.11 -ISB integrations/topic_check.py --check
~~~
