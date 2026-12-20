#import "theme.typ": *
#let r = json("evidence.json").readers
#let q = r.qwen
#let m = r.ministral
#let item(k, label, who, reader) = {
  let a = who.pairs.at(k)
  let t = a.matrix
  (label, reader, a.n, a.before, a.after, t.pass.pass, t.miss.pass, t.pass.miss, t.miss.miss, a.n - a.scoreable)
}
#let compare(k, label) = (item(k,label,q,[Qwen]),item(k,label,m,[Ministral]))
#chapter([Appendix B    /    Matched pilot evidence], [Which findings survive a change of reader?])
#columns(2)[
  We replayed the development, intervention and four-situation examples on both local readers. Each family received #q.calls distinct requests covering 2,056 presentations. Their tokenizers and chat templates differ. The graphs and evidence strings stayed fixed.
  #colbreak()
  Qwen reproduced the parsed response and both verdicts for all 1,280 ordinary development presentations and 32 unfiltered pilot controls. These are repeated observations of the same evidence. The comparison with Ministral tests dependence on the reader.
]
#v(8pt)
#exhibit(
  ([Comparison], [Reader], [Pairs], [Before], [After], [Both], [Gain], [Loss], [Miss], [Open]),
  (
    ..compare("early", [Validity, early]),
    ..compare("late", [Validity, late]),
    ..compare("clock", [Receipt rule]),
    ..compare("restore", [Restore text]),
  ), (1.55fr, 1.13fr, 0.68fr, 0.8fr, 0.7fr, 0.69fr, 0.62fr, 0.63fr, 0.64fr, 0.71fr),
  alignments: (left,left) + (right,) * 8, pad: 3.3pt, fillrows: (0,1), size: 9.4pt,
)
#caption([Table B1], [*Visible passes before and after each change.* The first two comparisons filter the returned list. The receipt rule replaces validity with a receipt check. The last comparison restores a masked sentence. Both, gain, loss and miss count pairs with two scored replies. “Open” means at least one response could not be scored. Those replies earn no pass in the before and after columns. Rows overlap across comparisons.])
#columns(2)[
  == Opposing early changes
  Both readers gained late passes from filtering. At the early cutoff the final counts were identical but they came from very different starting points. Qwen lost 18 passes on balance. Ministral gained 16. Six of its earlier passes became unscorable. Eight distinct prompts produced its 28 unresolved filtered responses across both deadlines.

  In the receipt comparison, the total number of passes stayed fixed within each model. For Ministral two wrong answers became right, six right answers became wrong and four ungraded answers became right. Equality of totals obscures which questions each presentation supports.

  == Controls with no timely evidence
  Supplying the cutoff when showing all originals helped both models on the 64 answerable early questions. Qwen improved from 18 to 64 and Ministral from 14 to 64. Neither model correctly declined any of the separate 16 probes about an incident with no timely report, with or without the filter.
  #colbreak()
  == When a blank has no grade
  All 471 requests per family stopped normally. Valid JSON can still violate the contract. One Qwen reply contained no claims despite choosing to answer. Of 30 ungraded Ministral calls, #m.formats.blank_value contained a blank value, #m.formats.clarify_with_claims attached claims to a clarification and #m.formats.duplicate_source repeated a source within a claim.

  Every masked Ministral response contained a blank value. Restoring the text yielded ten passes and two misses. We observed no comparable wrong-to-right transition because all twelve baseline grades were unresolved. If independent interpretation could assign either verdict to each blank, the change could be anywhere from −2 to +10 passes. These are arithmetic bounds.

  == A narrower pattern repeated
  Both readers correctly cited all four disagreements and no corrections. Filtering reversed that pattern, leaving one disagreement and four corrections correct. Only the walk passed both.
]

#v(6pt)
#let joint(label, a) = (label, a.returned, a.valid_first, a.valid_only, a.received, a.guarded, a.full, a.name, a.name_day)
#exhibit(
  ([Reader], [Returned], [Valid first], [Valid only], [Received], [Guarded], [All reports], [Name], [Name, day]),
  (joint([Qwen], q.joint), joint([Ministral], m.joint)),
  (1.1fr, 1fr, 1.07fr, 1.09fr, 0.98fr, 0.96fr, 1.08fr, 0.72fr, 1.12fr),
  pad: 3.25pt, size: 9.1pt,
)
#caption([Table B2], [*Both late answers correct and directly cited out of four situations.* The exploratory guard and name selectors were developed with prior knowledge of these examples. In this pilot, the named speaker never sends another report about a different incident. The five-branch study tests that shortcut.])

#note(color: pale, pad: 8pt)[
  #smallcap([An ungraded reply   /   Glass Orchard medallion], color: ocean)
  #v(4pt)
  Asked for each contributor’s casting date, Ministral gave March 2008 for Orla and left Pavel’s value blank with no sources. Restoring the sentence kept Orla’s date and added May 2008 for Pavel with his report as evidence. The masked reply contained a partial answer.
  #v(4pt)
  #folio([MINISTRAL   /   MASKED CALL #m.example.masked    /    RESTORED CALL #m.example.restored])
]
