#import "theme.typ": *
#import "figures.typ": chime
#let d = json("evidence.json").main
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
  *Abstract.* Prior work shows that prioritizing valid graph facts helps recover current values. What happens when the task is to cite a particular person’s account? We use 48 synthetic situations in which changing only the second sender turns disagreement into correction. On the same disagreement lists, StaleBench’s released ordering raises first-place coverage of the latest submission from #change.latest1.before to #change.latest1.after but lowers coverage of the named account from #change.named1.before to #change.named1.after. Removing ended facts eliminates the first speaker’s linked value in #d.lost disagreements. Qwen had already answered #d.lost_ordinary_cited of these correctly with a citation. With ordinary Graphiti search, Qwen answers and cites both branches correctly in #d.ordinary_pairs situations. After filtering, only #d.both_labels_still_available pairs still offer both required citation labels. A reader restricted to those labels cannot recover the original paired score.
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
#caption([Figure 1], [*The two follow-ups use identical words.* Reports and question are shortened. Both graphs ended the bronze relationship at the second receipt. The ordinary reader saw both facts. The last two rows describe the evidence available after filtering. Only one branch still permits a correct citation.])
#columns(2)[
  == Starting point
  StaleBench found that ordinary search retrieved invalidated edges. Moving active edges first improved answers to current-fact questions #refwork("stale"). Table 20 of that study also reports retrieval after dropping ended facts. We apply the same three selection operations to our own searches and ask which testimony survives.

  A system that updates the wrong record can hide a current value #refwork("state"). For testimony, a value might remain the right answer even if the system reasonably ends a relationship about the world.
  #colbreak()
  == A joint test
  We follow one source from the first write through the next graph snapshot, search and evidence selection to the reader’s reply. A test must reward keeping the first value when a peer disagrees *and* replacing it after a correction. We also change the incident day. A speaker can report something new about a different event without revising the first account.

  We change the relevance key on a fixed search list to study ranking. We separately test the reader’s answers and their citations. That distinction matters whenever a correct string can be produced without its source.
]
