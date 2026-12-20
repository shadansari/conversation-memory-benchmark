#import "theme.typ": *
#import "figures.typ": chime
#let e = json("evidence.json")
#let d = e.main
#let m = e.matched.ministral.policies
#let a = e.answer_checks.ministral.levels.article
#let x = e.exchanges.ministral
#let change = json("evidence.json").ranking.coverage.valid_first
#smallcap([Research draft    /    Conversational memory], color: ocean) #h(1fr) #folio([20 DECEMBER 2026])
#v(3pt)
#rule(color: ocean, weight: 1pt)
#v(4pt)
#block[
  #set par(justify: false, leading: 4pt)
  #text(size: 26.5pt, weight: "bold", fill: dark, hyphenate: false)[When the same message is a correction]
  #v(3pt)
  #text(size: 15pt, fill: muted)[Speaker identity, report time and the evidence a reader can still cite]
]
#v(3pt)
#block(inset: (left: 10pt, right: 7pt, top: 1pt, bottom: 2pt), stroke: (left: ocean + 1.6pt))[
  #set text(size: 10.9pt)
  #set par(leading: 0.52em)
  *Abstract.* Prior work shows that prioritizing valid graph facts can help answer questions about current values. What if the question asks what one person reported? We pair 48 synthetic disagreements with corrections by changing only the sender of the second message. On fixed Graphiti disagreement lists, StaleBench’s released ordering raises first-place coverage of the latest submission from #change.latest1.before to #change.latest1.after while lowering coverage of the named account from #change.named1.before to #change.named1.after. Removing ended facts eliminates the first speaker’s linked value in #d.lost disagreements. Ministral’s correct, cited answers fall from #m.returned.peer to #m.valid_only.peer on disagreements and rise from #m.returned.correction to #m.valid_only.correction on corrections. The exact score stays at #x.before of 96 despite #x.changed changes in pass status. Allowing an initial article gives #a.before and #a.after successes and preserves the tradeoff. Qwen’s successes on both questions in a pair fall from #d.ordinary_pairs to #e.matched.qwen.policies.valid_only.pair. Reporting both directions reveals costs that aggregate accuracy can hide.
]
#v(4pt)
#columns(2)[
  = Two plausible uses of time
  A new message says the chime was copper. Should the earlier report of bronze still be available? For an inventory clerk updating a material field, keeping one current value may make sense. An interviewer reconstructing what a witness said needs to know who sent the new report.
  #colbreak()
  The distinction matters even if storage keeps both statements and ordinary search retrieves them. A later policy can remove the only source that a reader needs to cite. Figure 1 traces this decision in the first situation on our schedule.
]
#v(5pt)
#chime()
#caption([Figure 1], [*One message, two senders.* Shortened text from the first scheduled situation. Both graphs ended the bronze relationship at the second receipt. Both readers first got only the disagreement right. After filtering both got only the correction right. With both originals, each answered and cited both correctly.])
#columns(2)[
  == Starting point
  StaleBench found that ordinary search retrieved invalidated edges. Moving active edges first improved answers to current-fact questions #refwork("stale"). Table 20 of that study also reports retrieval after dropping ended facts. We apply the same three selection operations to our own searches and ask which testimony survives.

  A system that updates the wrong record can hide a current value #refwork("state"). For testimony, a value might remain the right answer even if the system reasonably ends a relationship about the world.
  #colbreak()
  == A joint test
  We follow one source from the first write through the next graph snapshot, search and evidence selection to the reader’s reply. A test must reward keeping the first value when a peer disagrees *and* replacing it after a correction. We also change the incident day. A speaker can report something new about a different event without revising the first account.

  We change the relevance key on a fixed search list to study ranking. We separately test the reader’s answers and their citations. That distinction matters whenever a correct string can be produced without its source.
]
