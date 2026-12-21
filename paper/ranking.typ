#import "theme.typ": *
#import "figures.typ": bar
#let d = json("evidence.json").ranking
#let c = d.coverage
#let b = d.budget.literal.depths
#let joint(arm, k) = b.at(arm).at(str(k)).both
#let release = "https://github.com/thenexuslab/stalebench-release/blob/" + d.revision + "/stalebench/diag_graphiti.py#L43-L53"
#let panel(title, key, color) = block(width: 100%)[
  #set par(justify: false)
  #let r = c.valid_first.at(key)
  #smallcap(title, color: dark)
  #v(6pt)
  #grid(columns: (53pt, 1fr, 34pt), align: (left + horizon, left + horizon, right + horizon), row-gutter: 5pt,
        [Returned], bar(r.before,d.n,color: muted,height: 8pt), [#r.before / #d.n],
        [Valid first], bar(r.after,d.n,color: color,height: 8pt), [#r.after / #d.n])
]
#let counts(label,key) = {
  let x = c.valid_first.at(key)
  let y = c.valid_only.at(key)
  (label, x.before, x.after, x.gains, x.losses, y.after, y.gains, y.losses)
}
#columns(2)[
  = What should come first?
  StaleBench #refwork("stale") asks for current values. In the anchored setting of its Table 20, moving invalidated hits to the back raised coverage of the current value at rank one from 0.347 to 0.833. Its reader, given the first five hits, improved from 0.593 to 0.893. The table includes retrieval for the stricter policy of dropping those hits. That condition has no reported reader score.

  Our extension asks how the same three operations behave when a reader needs to distinguish two witnesses. For each disagreement we freeze the hits returned by a query for the first person’s report. We then change which source and value count as relevant.
  #colbreak()
  == Two keys for the same ranking
  The *named account* requires the first speaker’s value and link together. The *latest submission* requires the second speaker’s value and link. Both reports describe the same event. Recency in this log says nothing about whose statement is true. The latter key measures the salience of the newest report on a search made for the first person.

  With only the first hit available, reordering helps the newer submission in #c.valid_first.latest1.gains cases. It hurts the named account in #c.valid_first.named1.losses. Of those changes, #d.swaps are direct exchanges in the same situation. The remaining changes affect one key each.
]
#v(8pt)
#grid(columns: (1fr,1fr), gutter: 20pt,
      panel([Named account     /     rank one], "named1", rust),
      panel([Latest submission     /     rank one], "latest1", ocean))
#v(4pt)
#caption([Figure 2], [*One ranking change, two relevance criteria.* Each bar counts first hits that contain the literal value with a link to the indicated report. Both panels use the same 48 lists before and after the same stable ordering. The scale runs from zero to 48.])
#v(2pt)
#exhibit(
  ([Required evidence], [Returned], [Valid first], [Gain], [Loss], [Valid only], [Gain], [Loss]),
  (counts([Named, rank one], "named1"), counts([Latest, rank one], "latest1"),
   counts([Named, first five], "named5"), counts([Latest, first five], "latest5")),
  (1.85fr,1.04fr,1.06fr,0.66fr,0.66fr,1.12fr,0.66fr,0.66fr),
  fillrows: (2,), pad: 3.7pt,
)
#caption([Table 5], [*Change relative to the returned list.* Each gain or loss changes one situation’s coverage. Reordering preserves coverage at five hits for both keys. Dropping ended facts removes the named account in half the situations.])
#columns(2)[
  == Checking the released rule
  We ran the list functions in the #link(release)[released diagnostic] (#raw(d.revision.slice(0,12))) and verified the resulting lists against a local implementation. The upstream rule keeps edges without a recorded validity end. Our main experiment checks the entire recorded interval at a supplied boundary. The two definitions can differ even for a graph with only two messages.

  At the late cutoff all three lists matched across definitions on all 239 available graphs. In the 96 disagreement and correction searches, even the evidence text, order and local labels presented to our reader were identical when limiting the released selections to five hits. This check uses our own renderer for both.
  #colbreak()
  == Where the equivalence ends
  At the earlier cutoff, only #d.agreement.early.critical.valid_first.equal of 96 valid-first lists and #d.agreement.early.critical.valid_only.equal of 96 valid-only lists matched. The report deadline can precede a recorded end. A rule for the latest state need not recover the view at an earlier deadline.

  We chose this two-key analysis after seeing the primary loss count. The prior study used 150-fact streams, Graphiti 0.29.2, FalkorDB, MiniLM and Qwen2.5 14B. We reuse the list operations on new synthetic searches. The published scores give context for that choice. They cannot serve as a numerical baseline for speaker-specific questions.
]
#v(5pt)
#note(pad: 8pt)[
  *Could both reports fit?* Zhai et al. #refwork("subtopic") compare coverage with the best attainable order. Suppose one list must serve both questions. In all #d.budget.literal.needed exchanges at rank one, no single hit anywhere on the list carried both linked values. A choice was unavoidable at that depth. With two hits, #joint("returned",2) returned lists and #joint("valid_first",2) reordered lists covered both targets out of #b.returned.at("1").budget possible. With five hits, both orders attained that limit. Dropping ended hits left #joint("valid_only",5) lists covering both. With eight messages, a five-hit limit can also bind after reordering (Appendix T).
]
