#import "theme.typ": *
#import "paired.typ": reader-view, paired-deltas
#import "figures.typ": turnover
#let d = json("evidence.json")
#let r = d.matched
#let q = r.qwen.policies
#let m = r.ministral.policies
#let loss = d.sensitivity.overlap.pair.strict
#let swap = d.exchanges.ministral
#columns(2)[
  = What the readers could still cite
  For each situation, a pair passes when the reader gives the required value and cites precisely its message on both late questions. Changing the sender must change both the value and its proof. Each reader sees #r.qwen.usage.occurrences presentations from #d.study.observed completed graphs.
  #colbreak()
  == The same 48 situations
  With the returned facts, Qwen passed #q.returned.pair pairs and Ministral #m.returned.pair. The validity filter left #q.valid_only.pair and #m.valid_only.pair passes respectively. Both lost a previously correct pair in #loss.both of the same situations. Appendices H–J check grading and trace each source.
]
#v(5pt)
#grid(columns:(1fr,1fr),gutter:18pt,
      turnover([Qwen],q.returned,q.valid_only),turnover([Ministral],m.returned,m.valid_only))
#caption([Figure 3], [*Exact scores can hide a different set of successes.* Each bar spans 96 questions. Correct and directly cited responses after #text(fill:ocean)[*disagreement*] and #text(fill:dark)[*correction*] are stacked. Grey shows all remaining questions. One filtered Qwen output is ungraded.])
#reader-view(r,"qwen")
#v(4pt)
#reader-view(r,"ministral")
#caption([Table 6], [*Answers with direct citations.* Peer, Self and Pair count successes on late disagreement, late correction and both, out of 48. Limit gives a deterministic reader’s upper bound from citation labels and prompt identity. Complete restricts Pair to the 47 situations with five observed graphs. Late and Early require five successes each and Ten requires all ten. One incomplete situation cannot pass these. Open counts unresolved pairs with no definite failure.])
#paired-deltas(r)
#caption([Table 7], [*From returned facts to valid only, out of 48.* Both and Miss mean two passes or two failures. Gain and Loss are changes between graded outcomes. Open counts comparisons containing an unknown. Blocked counts losses where the required citation label disappeared. Source labels are specific to each presentation.])
#columns(2)[
  == Where the gains went
  Ministral changed pass status on #swap.changed questions. In #swap.exchanges situations it lost the disagreement and gained the correction on the same item. Of these, #swap.blocked lost the label needed for the disagreement. Even its joint score changed by only one, concealing #swap.pair_gain gained pairs and #swap.pair_loss lost pairs. The exact tie depends on value matching (Appendix I). We checked overlap after seeing the totals.
  #colbreak()
  == Where the guard fails
  Guarding helps both readers on the critical pair relative to filtering. Yet Qwen passes only #q.guarded.late sets of five late questions, versus #q.returned.late on returned facts. When the same person reported on another day, Qwen fell from #q.returned.answers.own_other.cited to #q.guarded.answers.own_other.cited successes. The guard requires a different sender to restore the first fact.
]
