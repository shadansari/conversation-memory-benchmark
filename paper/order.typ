#import "reading.typ": *
#let r = e.ranking
#let f = r.coverage.valid_first
#let goals = e.goals.study.readers
#let q = goals.qwen.changes.valid_first.any
#let m = goals.ministral.changes.valid_first.any
#let dates = e.receipt.study.readers
#let dated = dates.qwen.citation
#let second = dates.ministral.citation
#let layout = e.layout
#let z = e.crowded.search
#let fresh = e.claims.crowded
#let cq = fresh.qwen.changes.returned_to_valid_first.cited
#let cm = fresh.ministral.changes.returned_to_valid_first.cited
#let named = z.named.ranks.valid_first.at("5")
#let other = z.any.ranks.valid_first.at("5")
#let source = "https://github.com/thenexuslab/stalebench-release/blob/" + r.revision + "/stalebench/diag_graphiti.py#L43-L53"
= What if we just change the order?

We ran Murshed’s #link(source)[StaleBench code] #citework("stale") to put notes still marked current first.

== Who gets the first spot?
We searched for the first speaker’s account. Whose word and source came first?

#exhibit(
  ([Which report do we want?], [Original order], [Current notes first]),
  (([The first speaker’s latest account], f.named1.before, f.named1.after),
   ([The last report from anyone], f.latest1.before, f.latest1.after)),
  (2fr,1.03fr,1.31fr),size:12pt,pad:6pt,
)
#shortcap([Table 1.],[First results out of #r.n searches. In #r.swaps stories the last submission took the first spot from the other person’s account. A later report can still be mistaken.])

== Did a better rank help the AI?
We asked for the latest report from anyone. In #f.named5.before of #r.n stories, both words and sources appeared in the first five notes either way.

*Both AIs gave fewer correct, cited answers.* Qwen went from #q.before to #q.after and Ministral from #m.before to #m.after out of #q.n. Arin reported slate for a roof. Ada later reported tile. Both AIs said *tile* until Ada’s note moved to the top. Then both said *slate*.

We adapted a test by Oh and colleagues #citework("receipt"). We swapped the arrival dates, reversed the notes and tried both changes together. Only the dates should matter. Qwen cited the latest report in all four displays in #dated.any.four of #r.n stories, Ministral in #second.any.four. Asked for each person by name, the AIs found the right sources in all four displays in #dated.names.four and #second.names.four stories.

Zheng and colleagues shuffled multiple-choice labels #citework("labels"). We renumbered citations. Ilia had the later date. In one display both AIs picked Ravi. We swapped R1 and R2. Both picked Ilia. Across eight swaps, renumbering changed citation accuracy at least once in #layout.readers.qwen.citation.any.label.changed of #layout.n stories for Qwen and #layout.readers.ministral.citation.any.label.changed for Ministral (Appendix Z).

== What if more than five notes turn up?
We searched separately for each question in #z.n new stories with eight messages each.

#aside[
  *Otis says lane two won the relay. Jori later says lane four.* Reordering moved Otis’s note from first to seventh. With five slots, neither AI could cite Otis. When we showed the whole reordered list, both AIs cited him correctly. Both still chose Otis when asked for the latest report. That one came from Jori.
]

The first five notes kept the named speaker’s word and link in *#named.literal.after of #z.n* searches, down from *#named.literal.before*. In #named.label.loss losses even the link disappeared. All #other.literal.after latest reports stayed in view.

#exhibit(
  ([Correct answers with a citation],[Qwen],[Ministral]),
  (([What did this person report?], moving(cq.named), moving(cm.named)),
   ([What was the last report from anyone?], moving(cq.any), moving(cm.any))),
  (2.4fr,.8fr,.86fr),size:11.65pt,pad:4.3pt,
)
#shortcap([Table 2.],[First five notes before → after reordering, out of #z.n. In #cq.from_lists of Qwen’s #cq.any.gain gains, it had already listed the right answer alongside another. Both trends held when we asked for a single answer (Appendix Y).])
