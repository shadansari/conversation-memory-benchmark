#import "theme.typ": *
#let e = json("evidence.json")
#let w = e.wording
#let first = w.first
#let r = w.repeated
#let a = w.graph.cells.disagree.late
#let count(label,key) = {
  let x = e.study.cells.at(key)
  let y = w.graph.cells.at(key)
  (label, x.n, x.late.lost, y.late.before.direct, y.late.after.direct, y.late.lost, y.strict, y.late.strict_path)
}
#let line(label, data) = {
  let v = data.coverage.valid_first
  let g = data.budget.literal.depths
  let n = v.named1
  let l = v.latest1
  (label,[#n.before → #n.after],[#l.before → #l.after],data.swaps,
   g.returned.at("5").both,g.valid_first.at("5").both,g.valid_only.at("5").both)
}
#chapter([Appendix O   /   Second report wording], [Does the same evidence disappear twice?])
#columns(2)[
  We kept the first message, the authors, dates, values, questions and scoring keys. We rewrote the sentence after “This is my final report” for each situation. The change disrupts the word comparison in Appendix C. Names and explicit dates still permit shortcuts.

  #colbreak()
  The chime report originally continued “I noted that the gate chime at the Fernwick fair on August 4 was made of copper.” It now continues “At the Fernwick fair on August 4, the metal I noted for the gate chime was copper.” The sender still determines the answer.
]
#v(6pt)
#exhibit(
  ([History], [Orig. N], [Orig. lost], [Found], [Kept], [Lost], [Strict], [Path]),
  (count([Agreement],"agree"), count([Disagreement],"disagree"),count([Correction],"correction"),
   count([Peer, other day],"other_event"),count([Self, other day],"own_other")),
  (1.58fr,0.74fr,0.87fr,0.67fr,0.6fr,0.6fr,0.61fr,0.6fr),pad:4pt,fillrows:(1,),
)
#caption([Table O1], [*Same situations, fresh graphs.* The first two counts give original observations and losses. The rest use #w.graph.cases rephrased histories per row. Found and Kept require a source and value in the same hit before and after filtering. Strict follows the first edge even if the target changes. Path requires both a strict end and loss of that retrieved edge as evidence for the answer.])
#columns(2)[
  == Which situations changed?
  We found the first linked word in the same #a.before.direct disagreements on both runs. The filter removed it in #r.both situations both times, #r.first only in the original and #r.second only after rephrasing. Another #r.neither retained it both times. The remaining #r.absent never supplied it.

  All #a.lost losses in the rephrased run involved ends at the second receipt. Of the #a.cited_lost correct, cited ordinary replies among them, #r.no_label lost the label required to pass again. No early question lost its linked word.
  #colbreak()
  == Variation before the edit
  Across #first.n common graphs, all #first.calls_compared first-write model requests matched by digest. One of #first.distinct_requests distinct requests gave a different output across runs, affecting all five initial snapshots of *soundcheck*. One version of the flute note included the day and the other omitted it.

  The strict end after correction differed. Neither disagreement lost the required value. A comparison across fresh builds cannot isolate the effect of the edit.
]
#v(4pt)
#note(color: sand, pad: 10pt)[
  #smallcap([Two counterexamples to a literal reading of the counts],color:rust)
  #v(4pt)
  *A word can survive in a misleading claim.* Lian’s report called Wanderer the opening tune “I wrote down.” In the rephrased disagreement, the filter removes the link between the opening tune and the dance. “Lian wrote the tune Wanderer” survives with the right source. It passes our text check but could suggest that Lian composed the tune.

  *The label can survive without the word.* Arin reported a slate roof. In both wordings, filtering removes the fact about slate but leaves “Arin visited Thatch Point on August 4.” The reader can still cite Arin’s report. That surviving sentence alone cannot establish what the roof was made of.
]
#v(6pt)
#exhibit(
  ([Writer and text],[Named at 1],[Latest at 1],[Switch],[Raw 5],[First 5],[Only 5]),
  (line([Qwen, original],e.ranking),line([Qwen, new],w.ranking),
   line([Ministral, original],e.writers.alternate.ranking)),
  (1.6fr,1.05fr,1.08fr,0.75fr,0.68fr,0.68fr,0.68fr),pad:4.5pt,fillrows:(1,),
)
#caption([Table O2], [*The two ranking targets on each of 48 disagreement searches.* The arrows compare returned order with valid first. Switch counts direct shifts from the named to the latest account at rank one. The final three columns count lists covering both linked values at five in returned order, with valid facts first and with valid facts only.])
#note(pad:9pt)[
  *Scope.* With Qwen writing, the direction of the first-place trade-off repeated across wordings, even though the losses changed by item. With Ministral writing, neither rank-one total changed. The alternate writer was tested on the original wording only. This table contains three evaluations of the same 48 situations.
]
