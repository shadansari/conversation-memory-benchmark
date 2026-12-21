#import "reading.typ": *
#let r = e.ranking
#let f = r.coverage.valid_first
#let goals = e.goals.study.readers
#let q = goals.qwen.changes.valid_first.any
#let m = goals.ministral.changes.valid_first.any
#let z = e.crowded.search
#let fresh = e.claims.crowded
#let cq = fresh.qwen.changes.returned_to_valid_first.cited
#let cm = fresh.ministral.changes.returned_to_valid_first.cited
#let named = z.named.ranks.valid_first.at("5")
#let other = z.any.ranks.valid_first.at("5")
#let source = "https://github.com/thenexuslab/stalebench-release/blob/" + r.revision + "/stalebench/diag_graphiti.py#L43-L53"
= What if we just change the order?

In *StaleBench*, Murshed found that putting current notes first helped an AI answer questions about current facts #citework("stale"). We used the #link(source)[published code] to move notes marked out of date to the back of our search results.

== Who gets the first spot?
We searched for the first person’s account in each disagreement. Did the top note give the answer and link to the right message?

#exhibit(
  ([Which report do we want?], [Original order], [Current notes first]),
  (([The first speaker’s latest account], f.named1.before, f.named1.after),
   ([The last report from anyone], f.latest1.before, f.latest1.after)),
  (2fr,1.03fr,1.31fr),size:12pt,pad:6pt,
)
#shortcap([Table 1.],[First results out of #r.n searches. In #r.swaps stories the last submission took the first spot from the other person’s account. A later report can still be mistaken.])

== Did a better rank help the AI?
We asked for the last report from anyone. We gave the AIs up to five notes from those same searches. In either order, #f.named5.before of #r.n stories showed both answer words and their sources.

*Both AIs gave fewer correct, cited answers.* Qwen went from #q.before to #q.after and Ministral from #m.before to #m.after out of #q.n. Both did worse even when we checked only which message they cited.

Arin reported slate for a roof. Ada later reported tile. Both AIs said *tile* until Ada’s note moved to the top. Then both said *slate*. Asked for Ada’s report by name, both got it right either way.

== What if more than five notes turn up?
We wrote #z.n new situations with eight messages each. We ran a separate search for each question. Every list had at least five notes marked current. Putting those first filled every slot.

#aside[
  *Otis says lane two won the relay. Jori later says lane four.* Reordering moved Otis’s note from first to seventh. With five slots, neither AI could cite Otis. With all the notes, both AIs cited him correctly. They also cited him when we asked for the latest report. That one came from Jori.
]

The named person’s word and link stayed in the first five in *#named.literal.after of #z.n* searches, down from *#named.literal.before*. In #named.label.loss of the #named.literal.loss losses the citation disappeared too. All #other.literal.after latest reports stayed in view.

#exhibit(
  ([Correct answers with a citation],[Qwen],[Ministral]),
  (([What did this person report?], moving(cq.named), moving(cm.named)),
   ([What was the last report from anyone?], moving(cq.any), moving(cm.any))),
  (2.4fr,.8fr,.86fr),size:11.65pt,pad:4.3pt,
)
#shortcap([Table 2.],[First five notes before → after reordering, out of #z.n. Credit requires one answer. In #cq.from_lists of Qwen’s #cq.any.gain gains, the right answer was already in its earlier reply, alongside another answer. We chose these follow-ups after seeing the first results.])
