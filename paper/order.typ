#import "reading.typ": *
#let r = e.ranking
#let f = r.coverage.valid_first
#let goals = e.goals.study.readers
#let q = goals.qwen.changes.valid_first.any
#let m = goals.ministral.changes.valid_first.any
#let z = e.crowded.search
#let named = z.named.ranks.valid_first.at("5")
#let other = z.any.ranks.valid_first.at("5")
#let source = "https://github.com/thenexuslab/stalebench-release/blob/" + r.revision + "/stalebench/diag_graphiti.py#L43-L53"
= What if we just change the order?

In *StaleBench*, Murshed found that putting current notes first helped an AI answer questions about current facts #citework("stale"). We used the #link(source)[published code] to move notes marked out of date to the end of our own search results. Could that keep both people’s accounts available?

== Who gets the first spot?
For each of the #r.n disagreements, we searched for the first person’s account. We checked the same list against two questions. Which answer appeared in the first note, together with a link to its source?

#exhibit(
  ([Which report do we want?], [Original order], [Current notes first]),
  (([The first speaker’s latest account], f.named1.before, f.named1.after),
   ([The last report from anyone], f.latest1.before, f.latest1.after)),
  (2fr,1.03fr,1.31fr),size:12pt,pad:6pt,
)
#shortcap([Table 1.],[First results out of #r.n searches. In #r.swaps stories the last submission took the first spot from the other person’s account. A later report can still be mistaken.])

== Did a better rank help the AI?
We asked for the last report from anyone. We gave the AIs up to five notes from those same searches. In either order, #f.named5.before of #r.n stories showed both answer words and their sources.

The last report reached the top more often. *Both AIs gave fewer correct, cited answers.* Qwen went from #q.before to #q.after and Ministral from #m.before to #m.after out of #q.n. Both did worse even when we checked only which message they cited.

Arin reported slate for a roof. Ada later reported tile. Both AIs said *tile* until Ada’s note moved to the top. Then both said *slate*. Asked for Ada’s report by name, both got it right either way.

== What if more than five notes turn up?
We wrote #z.n new situations with eight messages each. This time we ran a separate search for each question. Every list had at least five notes marked current. Putting those first filled every slot the AI could read.

#aside[
  *Otis says lane two won the relay. Jori says lane four.* When we asked about Otis, his answer came first. Reordering moved it to seventh. An AI allowed to see five notes could no longer cite his message.
]

For the named person, the answer word and link appeared in the first five in *#named.literal.before of #z.n* searches before reordering and *#named.literal.after of #z.n* after. In #named.label.loss of the #named.literal.loss losses, the AI could no longer cite the message. For the last report from anyone, all #other.literal.after answers stayed in view.

These are follow-up tests. We chose them after seeing the first results.
