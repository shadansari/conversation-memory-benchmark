#import "reading.typ": *
#let r = e.ranking
#let f = r.coverage.valid_first
#let after = r.budget.literal.depths.valid_only.at("5").both
#let source = "https://github.com/thenexuslab/stalebench-release/blob/" + r.revision + "/stalebench/diag_graphiti.py#L43-L53"
= What if we just change the order?

An earlier study, *StaleBench*, found that a memory search could return an old value even after the system marked it out of date. Putting current notes first helped an AI answer questions about current facts #citework("stale"). It raises a practical question for our experiment. Could we keep the earlier note available and still put the newest information first?

We used the #link(source)[selection code released with StaleBench] on our own search results. The code moves notes marked as outdated to the end. In the chime example that can put Ravi’s copper note ahead of Ilia’s bronze note. Both remain available.

== Who gets the first spot?
We took the results from each of the #r.n searches about the first speaker. We counted how often the first note contained the answer and linked to the message for each of two possible questions.

#v(3pt)
#exhibit(
  ([Which report do we want?], [Original order], [Current notes first]),
  (([The first speaker’s latest account], f.named1.before, f.named1.after),
   ([The last report from anyone], f.latest1.before, f.latest1.after)),
  (2fr,1.03fr,1.31fr),size:12pt,pad:6pt,
)
#shortcap([Table 1.],[First results out of #r.n disagreements. We checked the same list twice. These counts tell us which report reached the top, before any AI answered.])

In #r.swaps stories, the very change that brought the newest report to the top pushed the first person’s account out of that spot. The latest submission tells us who wrote last. It cannot settle which account is true.

== When five results fit
Suppose the assistant can read five notes. In #f.named5.before of the #r.n stories, both people’s answers and their sources appeared in the first five. Putting current notes first preserved both in every one of those stories. Hiding the outdated notes left both answers available in only #after.

#aside[
  *There was room for both accounts.* Keeping the notes made both answers available. The AI still had to choose the one the question asked for.
]
In fact, when we put the current notes first, Ministral answered both versions correctly in just 7 of the 47 complete stories, down from 13 in the original order. Moving notes down can affect what the AI answers even when the same words are still on the page.

We chose this comparison after seeing our first results. The earlier study used different data, software and questions. We tested its way of ordering notes on new examples.
