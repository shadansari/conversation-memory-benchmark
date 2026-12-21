#import "theme.typ": *
#let z = json("evidence.json").goals
#let a = z.study.readers
#let b = z.wording.readers
#let pair(x) = [#x.before → #x.after]
#let goal(label,r) = {
  let v = r.views
  let scores(k) = {
    let x = v.at(k).passed
    [#x.first / #x.any / #x.peer]
  }
  let d = r.changes.valid_only
  (label,scores("returned"),scores("valid_first"),scores("valid_only"),scores("full"),
   pair(d.pair),d.first.blocked,d.swaps.newer_only)
}
#let rank(label,r) = {
  let g = r.ranking
  let p = g.groups.any.promoted
  let d = r.changes.valid_first.any
  (label, g.changed,p.n,pair(p),p.gain,p.loss,pair(d),g.other_report.len(),g.peer_both.len())
}
#chapter([Appendix S   /   Changing the question], [Does first place help the latest report?])
#columns(2)[
  StaleBench found that promoting current facts helped its reader answer current-state questions #refwork("stale"). Here the second contributor’s message is always the newest on the log. Suppose we ask *what that message said*.

  We took all 48 late disagreements. On each list we used the first five results of each released selector, plus a separate control with both original messages. We held the evidence fixed while asking three questions. The original search was for the first person in all three.
  #colbreak()
  == Only one phrase changes
  “Among reports from #emph[any contributor], select the one received last about the incident in the question.” Replace the italic words with the first or second person’s name to get the other two questions. All three then ask about the specified property of the same incident.

  First requires the initial source. Any and Peer require exactly the same second value and citation. For Peer, the question names the second reporter. For Any, the reader has to identify the latest one.
]
#v(6pt)
#exhibit(
  ([Reader · text],[Returned],[Valid first],[Valid only],[Originals],[Pair],[Block],[Swap]),
  (goal([Q · original],a.qwen),goal([M · original],a.ministral),
   goal([Q · rephrased],b.qwen),goal([M · rephrased],b.ministral)),
  (1.22fr,1.1fr,1.1fr,1.08fr,1.1fr,0.84fr,.51fr,.53fr),pad:3.4pt,fillrows:(1,3),
)
#caption([Table S1], [*First / Any / Peer out of 48.* Rephrasing changes the second message. Q and M denote the two readers. The last columns compare returned → valid only. Pair requires both First and Any. Block counts lost first-author answers with the label removed. Swap counts stories where First regressed and Any improved.])
#columns(2)[
  == Removing notes
  Using the original wording, deletion cost Qwen #a.qwen.changes.valid_only.first.loss answers to First. Any gained one and lost one. For Ministral, First lost #a.ministral.changes.valid_only.first.loss answers and a pass became ungraded. Any gained one and lost two. Only one situation per model exchanged First for Any.
  #colbreak()
  == Keeping all the notes
  Reordering altered #a.qwen.ranking.changed of the original and #b.qwen.ranking.changed of the rephrased presentations. It never changed the set of displayed notes, including duplicates, or the headers. In both wordings the latest word and link appeared at rank one more often. Both models gave fewer correct answers on Any.
]
#v(6pt)
#exhibit(
  ([Reader · text],[Moved],[Up],[Among Up],[Gain],[Loss],[Any · 48],[Earlier],[Peer]),
  (rank([Q · original],a.qwen),rank([M · original],a.ministral),
   rank([Q · rephrased],b.qwen),rank([M · rephrased],b.ministral)),
  (1.26fr,0.64fr,0.44fr,1fr,0.49fr,0.49fr,0.9fr,0.66fr,0.51fr),pad:3.5pt,fillrows:(1,3),
)
#caption([Table S2], [*Returned → valid first for Any.* Moved counts lists changing order. Up counts latest submissions newly at rank one by the linked word test. The next three columns give answers and transitions within Up. The final three give overall answers, overall losses that cited only the earlier message, and losses still answered correctly on Peer in both orders.])
#columns(2)[
  == A case shared by both readers
  Arin said slate, then Ada said tile. Originally, the notes about slate and tile preceded two notes about visits. Valid first moved the slate note to the end. Both readers switched from tile to slate on Any. Both answered correctly by name in either order. We selected *roof* after examining the losses.
  #colbreak()
  == What recurred?
  On rephrasing, the two readers lost different cases on Any. Qwen’s losses repeated on *roof* and *plinth*. Ministral’s repeated on *ribbon*. In two of its seven losses on rephrased reports the source was right. “Roman” became “Roman numerals” and “linen” became “linen fiber”.
]
#v(6pt)
#note(pad:8pt)[
  *Does the exact word matter?* After reading both results we kept only the requirement to give a single answer citing just the right source. On Any the changes were #pair(a.qwen.sensitivity.all.citation_only) for Qwen and #pair(a.ministral.sensitivity.all.citation_only) for Ministral with the original reports. On rephrasing they were #pair(b.qwen.sensitivity.all.citation_only) and #pair(b.ministral.sensitivity.all.citation_only). Repeating the tests from Appendix I for articles and longer phrases gave the same direction for all four changes. Selecting the right source alone cannot establish a correct answer.

  *Limits.* Each reader saw 576 presentations per wording through #z.study.calls then #z.wording.calls distinct calls. Ministral left a value blank on one original call and three rephrased calls, affecting only First. We designed the question comparison after the original rankings and crossed rank changes with answers after reading the first set of replies. A fresh search could retrieve a different list. We cannot infer attention from a changed answer. See #raw("docs/objectives.md").
]
