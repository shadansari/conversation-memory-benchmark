#import "theme.typ": *
#import "paired.typ": reader-view, paired-deltas
#import "figures.typ": turnover
#let d = json("evidence.json")
#let r = d.populations.complete.readers
#let q = r.qwen.policies
#let m = r.ministral.policies
#let u = r.ministral.exact
#let x = u.pooled
#let swap = d.exchanges.ministral
#columns(2)[
  = What the readers could still cite
  The plan calls for matching on all five branches. One agreement write failed, leaving 47 complete situations. A pair passes if the reader gives the correct value and cites precisely its message on both late questions. Appendix K reports both analysis sets and every topic.
  #colbreak()
  == Different answers behind a small change
  With the returned facts, Qwen passed #q.returned.pair pairs and Ministral #m.returned.pair. The validity filter left #q.valid_only.pair and #m.valid_only.pair passes respectively. Ministral’s total number of correct, cited replies rose by one, yet #(x.gain + x.loss) individual questions changed pass status and #(u.pair.gain + u.pair.loss) situations changed joint status.
]
#v(5pt)
#grid(columns:(1fr,1fr),gutter:18pt,
      turnover([Qwen],q.returned,q.valid_only,x.n),turnover([Ministral],m.returned,m.valid_only,x.n))
#caption([Figure 3], [*Two questions per complete situation.* Each bar spans #x.n questions. It stacks cited successes after #text(fill:ocean)[*disagreement*] and #text(fill:dark)[*correction*]. Grey covers all other questions. One filtered Qwen reply is ungraded.])
#reader-view(r,"qwen")
#v(4pt)
#reader-view(r,"ministral")
#caption([Table 6], [*Answers with direct citations out of 47 complete situations.* Peer, Self and Pair require success on late disagreement, late correction and both. Limit is the deterministic pair ceiling from labels and input equality. Pair / 48 includes the extra observed pair. Late and Early require five successes each and Ten requires all ten. Open counts unresolved pairs with no definite miss.])
#paired-deltas(r)
#caption([Table 7], [*Returned to valid only, out of 47.* Both and Miss mean two passes or two failures. Gain and Loss require two graded outcomes. Open counts comparisons containing an unknown. Blocked counts losses where the required citation label disappeared.])
#columns(2)[
  == What changes with one more pair?
  Ministral lost the disagreement and gained the correction on #u.swaps of the same 47 situations. Including the extra weather pair, its total is #swap.before of 96 under both policies with #swap.changed scored changes. This observed tie depends on value matching and the inclusion rule. On the rephrased 48, Ministral lost 25 disagreements and gained 20 corrections (Appendix P).
  #colbreak()
  == Where the guard fails
  Guarding helps both readers on the critical pair relative to filtering. Yet Qwen passes only #q.guarded.late sets of five late questions, versus #q.returned.late on returned facts. When the same speaker reports on another day, the guard cannot restore that speaker’s earlier fact. It requires a different sender.
]
