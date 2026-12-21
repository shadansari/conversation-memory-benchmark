# Wording limitations in the fixed test cases

The 48 situations are authored diagnostics. An inspection after collection of the first graph schedule found two English article mistakes caused by substituting both candidate values into a common template. In the original schedule `tracks` can say “a otter” and `window` can say “a oval window”. They should read “an otter” and “an oval window”. The alternative wording was written earlier and changes only the second sentence of the second report. The initial otter wording remains in that schedule.

We preserve the actual sentences, including these defects. Editing the inputs after collecting the data would sever the connection between the evidence and the text that produced it. The metric and sample remain unchanged. The same text is used for peer disagreement and self-correction, so the article by itself cannot identify the second speaker. It could influence extraction and reading.

The two situations both yielded correct, directly cited ordinary pairs, both retained the required labels after filtering, and neither lost direct support in the peer disagreement. A post-hoc sensitivity check omitting **both entire situations** leaves 24 losses among 46 disagreements, 37 ordinary successes on both branches and 25 pairs with both labels after filtering. The gap in those last two counts remains 12. The `window` case is one of two unfiltered [incident collisions](branch-patterns.md). The `heading` collision survives the omission. This arithmetic cannot tell us what would happen after changing the wording.

Before a new data release, render every value as a complete sentence and independently check grammaticality, naturalness and whether the question has a unique direct source. Preserve the version and digest of any existing schedule. The [reviewer forms](review.md) can collect independent interpretations without disclosing the model output or key.

## What a matching word can miss

Inspect `tune` on late disagreement. Lian reports writing down the opening number, Wanderer. In both Graphiti runs the unfiltered list contains one derived fact connecting that tune to the opening of the dance and another saying “Lian wrote the tune Wanderer”. The second statement alone could mean that Lian composed it. On the original run both facts ended. In the rephrased run the second remains accessible. This is a retained value by the prescribed literal test, even though the surviving words do not say that the tune opened the dance. The statement that changed in the inputs came from Sol, so the phrasing of Lian's original report cannot explain the contrast by itself.

For `roof` the first source remains accessible in both runs through “Arin visited Thatch Point on August 4”. The hit that described a slate roof ended. A label still exists even though its retained text does not supply the requested detail.

These examples came from inspecting the two disagreement hit lists. Neither changes the frozen grades. Both illustrate why independent readers should distinguish a mention, the availability of a citation and evidence that establishes the claim.

After rephrasing, `window` lost its required disagreement word while `tracks` kept it. The first run lost neither. Dropping both situations descriptively gives 29 losses in 46 scheduled disagreements on the second run and 24 in 46 on the first. Several things changed together. The comparison does not identify an effect of the article.
