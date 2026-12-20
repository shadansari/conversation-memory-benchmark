#import "theme.typ": *
#import "figures.typ": bar, pairmatrix
#let c = json("evidence.json").contrasts
#let early = c.pairs.at("validity/early")
#let late = c.pairs.at("validity/late")
#let panel(name, label, data) = block(width: 100%)[
  #let r = data.scheduled
  #set par(justify: false)
  #smallcap(name, color: dark)
  #v(4pt)
  #grid(columns: (49pt, 1fr, 30pt), align: (left + horizon, left + horizon, right + horizon), row-gutter: 4pt,
        [Returned], bar(r.passed,r.n,color: muted,height: 7pt), [#r.passed / #r.n],
        [Valid only], bar(r.filtered,r.n,color: label,height: 7pt), [#r.filtered / #r.n])
  #v(6pt)
  #pairmatrix(r.both_pass,r.gain,r.loss,r.both_fail)
]
#chapter([Appendix F    /    Development histories], [Why the deadline matters])
#columns(2)[
  The initial four histories that motivated this study ask a broader question. Each asks for *each contributor's* account of one incident. A second incident, a self-correction, a second reader and a possible change of audience complicate the answer. The same requester can ask about the original incident before or after the correction was received.

  We replayed each story with both reader orders and both unchanged and narrowed audiences. Each of the 16 resulting episodes crossed two requesters, two access phases and two report cutoffs. All questions were asked after all reports arrived.
  #colbreak()
  == A pooled gain hid early regressions
  Holding the question fixed, we ran Qwen twice per core probe, once with the original graph presentation and once with the validity filter. All repeated controls matched the primary verdict. Filtering raised the pooled visible score from 60 to 68 of 128. The 30 gains were accompanied by 22 losses.

  Every regression was an early question that lost a required direct literal. The other 38 cases that lost a required literal failed in both arms. On the late questions there were 26 gains and no regressions. This contrasts two presentations of the recorded search, with no refill.
]
#v(8pt)
#grid(columns: (1fr,1fr), gutter: 18pt,
      panel([Earlier report cutoff], rust, early), panel([Later report cutoff], ocean, late))
#caption([Figure F1], [*The same filter across two deadlines.* All bars start at zero and use a maximum of 64. The matrices give matched outcomes for the same question before and after filtering. Each of four authored histories contributes 16 questions to each panel, including repeated prompts.])
#columns(2)[
  == Checking the denominator
  Collapsing identical ordered prompt pairs with the same sources and reference key leaves 20 per deadline. Early passes fall from #early.distinct.passed to #early.distinct.filtered. Late passes rise from #late.distinct.passed to #late.distinct.filtered. Omitting one story at a time preserves both directions, with one to five fewer early passes and four to eight more late passes on distinct pairs. The ranges indicate sensitivity to individual stories.

  A different comparison replaces validity with receipt filtering. The two rules each passed 22 of 40 distinct pairs. They passed together 14 times. Each won alone eight times and both missed ten. There is no uniformly better choice in these examples.

  == What was removed?
  Shen tests restoration after eviction #refwork("restore"). We examine text still present in search. In 12 presentations from two histories a required report had a named, ended relationship. We used the answer key to locate that text. Holding item positions and reporter headers fixed, we compared
  #colbreak()
  its stored wording with a neutral sentence stating only that the contributor had submitted an account. The masked presentation passed 0 of 12. Restoring the text passed 8, all early. In the four late misses the answer recovered the witness but included a date for a different incident. This tests sensitivity to the specific text. The placeholder also changes length.

  == Time alone cannot select an incident
  With all original reports, supplying a perfect receipt cutoff raised early visible success from 18 to 64 of 64. Yet none of 16 questions about a different incident with no timely evidence got the required “unknown” in either arm. Excluding later sources can leave tempting irrelevant ones.

  A question-only date parser using Qwen recognized 9 of 16 distinct timed wordings. Under a two-source lexical budget, 26 of 80 early presentations still included a later report. The reader passed 46. This setting changes date recognition and ranking together.
]
