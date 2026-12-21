#import "theme.typ": *
#import "figures.typ": chime
#let e = json("evidence.json")
#let d = e.main
#let matched = e.populations.complete.readers
#let m = matched.ministral.policies
#let q = matched.qwen.policies
#let x = matched.ministral.exact.pooled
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
  *Abstract.* Prior work shows that prioritizing valid graph facts can help answer questions about current values. What if the question asks what one person reported? We pair 48 synthetic disagreements with self-corrections by changing only the sender of the second message. With Qwen writing Graphiti memories, removing ended facts eliminates the first speaker’s source-linked value in #d.lost disagreements. In an exploratory analysis, StaleBench’s released ordering raises first-place coverage of the latest submission from #change.latest1.before to #change.latest1.after while lowering coverage of the named account from #change.named1.before to #change.named1.after. With Ministral writing, the filter loses #e.writers.alternate.graph.cells.disagree.late.lost linked values and neither rank-one total changes. We test two readers on Qwen’s graphs. On #e.populations.complete.n complete situations, Ministral’s cited successes fall from #m.returned.peer to #m.valid_only.peer on disagreements under filtering and rise from #m.returned.correction to #m.valid_only.correction on corrections. Its total moves from #x.before to #x.after of #x.n despite #(x.loss + x.gain) changes in pass status. Qwen’s successes on both questions in a pair fall from #q.returned.pair to #q.valid_only.pair. Ministral again loses disagreements and gains corrections on rephrased reports. Reporting each branch exposes costs that the aggregate can hide.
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

  GroupAssistBench includes disagreements in its M3 conflict category when the group later settles them #refwork("groupassist"). Our question remains answerable while the dispute is still open.
  #colbreak()
  == A joint test
  We follow one source from the first write through the next graph snapshot, search and evidence selection to the reader’s reply. A test must reward keeping the first value when a peer disagrees *and* replacing it after a correction. We also change the incident day. A speaker can report something new about a different event without revising the first account.

  We change the relevance key on a fixed search list to study ranking. We separately test the reader’s answers and their citations. That distinction matters whenever a correct string can be produced without its source.
]
