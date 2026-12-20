#import "theme.typ": *
#columns(2)[
  = What the audit measures
  Each fresh graph receives two contributions in sequence. The store sees the source ID, receipt time, a header naming the reporter, the report itself and instructions to retain individual accounts. It never sees the evaluation key. We save edge snapshots after each write. We then send both questions as natural text and retain up to ten search results per question. The two questions cause no memory writes.

  *Primary outcome.* Consider the late disagreement query for situation $i$. Let $v_i$ be the first value and $r_i$ its source. For a set of hits $H$, define
  #block(inset: (y: 2pt))[
    $ S_i(H) = bold(1) [exists h in H : r_i in L(h) and v_i in T(h)] . $
  ]
  Here $L$ is the set of linked report IDs and $T$ contains contiguous strings in the fact, after Unicode normalization, case folding and whitespace normalization, with word boundaries. The text and link must occur in the same hit. A mention can be quoted or negated, so this is a screen for accessible evidence.
  #colbreak()
  Let $V_b$ retain hits valid just before the exclusive receipt boundary $b$. For a recorded start $s$ and end $t$, this requires $s < b$ and $b <= t$, with absent bounds open. We count
  $ sum_(i=1)^48 S_i(H_i) (1 - S_i(V_b(H_i))) . $
  Report the count over all 48 situations and among those with initial support. Failure to extract the value is reported separately. Supplying $b$ tests the selection rule in isolation from language parsing.

  *Graph transition.* Follow an initially active edge with the first source and value. Look for the same ID, source and value after the second write, with a new end equal to that receipt. Exclude cases with an active equivalent at that instant, using the value and either the source or the first speaker's name. The strict screen also requires the earlier text to name that speaker. An end set to an event date may cause a support loss without meeting this narrower transition rule. The database transaction timestamp is never the validity end.
]
#v(6pt)
#exhibit(
  ([Evidence], [Operation after retrieval or on the supplied messages]),
  (
    ([Returned], [Provide the retrieved fact texts in their original order, with linked source headers.]),
    ([Valid first], [Move hits satisfying the interval test to the front. Preserve order within each part.]),
    ([Valid only], [Drop hits failing the interval test. The list receives no replacements.]),
    ([Received], [Require at least one link and complete mapping to permitted, timely reports.]),
    ([Guarded], [Keep valid facts and selectively restore ended facts using contributor metadata.]),
    ([All reports], [Bypass the graph and show both authorized source messages in receipt order.]),
    ([Name], [Select the last timely original by the contributor named in the question.]),
    ([Name and day], [Prefer that person’s reports sharing a month and day with the question, then select the latest.]),
  ), (87pt, 1fr), alignments: (left,left), pad: 3.5pt, fillrows: (2,),
)
#caption([Table 3], [*Eight presentations.* Filtering or reordering uses the same returned set. Source headers are rebuilt and renumbered after selection. The last two baselines can consult all permitted originals. The ordering test preserves all returned content.])
#columns(2)[
  == What the guard can see
  The exploratory guard restores a singly linked, fully mapped hit only if it has started, ended before the cutoff and its one source predates the end. That end must equal exactly one other contributor's receipt. The source author must have sent nothing later by the deadline. We preserve the original hit order. The rule uses no target value, revision link or internal event key. An unrelated message can fool it. Timestamp coincidence alone cannot identify why the validity changed.

  #colbreak()
  == Answer and proof
  A local reader receives evidence, source labels with names and receipt times, the current time, requester, zone and natural question. It returns a structured action, short values and citations. A deterministic scorer checks the action, complete answer and attribution. A named single-fact query permits an omitted speaker or the correct name. A direct proof must cite the required source without extras. We require both on both late branches. Unresolved outputs stay in the denominator.
]

#v(6pt)
#columns(2)[
  == Implementation
  Graphiti 1.0.1 runs in memory with Relate 1.0.1 and a multilingual E5 small encoder. We use its edge search with reciprocal rank fusion. Qwen3.5-9B writes the main graphs. It also reads them, as does Ministral 3 8B Instruct 2512 in the matched comparison. Each runs locally at Q4_K_M, temperature zero and seed 42, with its own chat template.
  #colbreak()
  == Presentation
  Jiang et al. #refwork("jiang") show how the format alone can affect answers about prior values. Our graph views share a renderer. Deletion also changes the number of hits and can renumber labels. Each distinct request, source map and scoring key gets one call per model in the main comparison. We retain every occurrence. Two fresh sessions per reader reproduced all 768 repeated responses for the two key views (Appendix N).
]
