# Does one topic account for the change?

This analysis follows [Goyal, `4.2–4.3 and Figure 3](https://aclanthology.org/2026.nora-1.10.pdf#page=4). In that work, introducing erroneous links between speakers can yield gains on some questions and losses on others. A single question accounts for much of one history-weighted loss. We read it **after seeing the original and rephrased results**, including the original topic breakdown in Table K1. Our aggregate score change, opposing branch effects and topic differences are already known. We added the following exploratory check before computing these specific omissions. It uses no new inference.

## Which result would be fragile?

Suppose one topic, such as a fair, accounts for most of the cases where filtering helps or hurts. Removing it might reverse the result. Equally, an overall difference near zero could change sign after dropping a topic even when the changes for corrections and disagreements keep their directions. Check these statements separately. The proportion of changed pass decisions in this test differs from Goyal’s broader count of changes between answers, which also counts changes between wrong options.

## Analysis

* For each wording, use all 48 late disagreements to count losses of the source-linked value and of the required citation label after filtering. Give the number of topics with losses, the largest number in any one topic and all results after omitting one of the 12 topics at a time.
* For answers use the 47 situations complete in both wordings. Compare each reader and wording separately. Include all 48 observed pairs as a sensitivity check. Recalculate the net changes in exact cited answers for disagreement and correction, the pooled count and joint pass count, the two directions of change, unresolved comparisons and the number of situations where a disagreement loss accompanies a correction gain. Record all 12 omissions. Give the smallest and largest net change and how often it is positive, negative or zero. An ungraded reply is never a pass. Preserve it separately in the transition counts.
* Remove a topic from **both** sides of every comparison. The remaining observations still share the authoring process, calendar and templates. These are deterministic checks on the influence of the existing examples. The overlapping subsets do not supply independent estimates, trials or intervals. No topic is dropped from any reported full result.
