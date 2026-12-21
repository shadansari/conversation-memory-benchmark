#import "theme.typ": *
#let z = json("evidence.json").logs
#let rank(label,p) = {
  let r = z.ranking.at(p)
  let pair(g) = {
    let x = r.at(g)
    [#x.first / #x.five]
  }
  (label,pair("total"),pair("disagree_named"),pair("disagree_any"),pair("disagreement_both"),r.total.same,pair("all_eight"))
}
#let results(label,p) = {
  let q = z.views.at(p)
  let row(g) = [#q.qwen.tests.at(g).passed / #q.ministral.tests.at(g).passed]
  (label,q.all_labels,[#q.qwen.total.passed / #q.ministral.total.passed],row("disagree_named"),
    row("disagree_any"),row("goals"),row("pair"),row("all_named"),row("all"))
}
#chapter([Appendix U   /   Retrieval from the original messages], [Could a simple search do the job?])
#columns(2)[
  == Two ways to choose five of eight
  We can search the original messages directly. Take the latest five or rank them by the words they share with the question using BM25 #refwork("bm"). Each document contains its author and message. We count a question term once, estimate frequencies over the eight messages and break ties in favor of the later receipt.
  #colbreak()
  == Which original reports reached the reader?
  The question names a single contributor or allows anyone. We also checked both rankings with an explicit author restriction. In a named search, this leaves only three or four eligible reports. A five-message list can always include them all. Our reader experiment uses the two *unrestricted* rankings.
]
#v(6pt)
#exhibit(
  ([Selection],[Total],[Named],[Latest],[Both],[Same],[All eight]),
  (rank([Most recent],"recent"),rank([Recent + author],"recent_author"),
   rank([BM25],"bm25"),rank([BM25 + author],"bm25_author")),
  (1.68fr,.84fr,.72fr,.72fr,.64fr,.58fr,.8fr),pad:4pt,fillrows:(2,),
)
#caption([Table U1],[*Required source first / within five.* Total counts 128 questions. Named, Latest and Both count 16 disagreements. Same counts choosing the same first message for the two questions, which require different sources. All eight requires covering every question in a situation, including those about the neighboring incident.])
#columns(2)[
  == The answer within reach
  Without restricting authors, BM25 chose the same first message on #z.ranking.bm25.total.same of 16 disagreement pairs. It never placed both targets first on their respective queries. At five, all #z.ranking.bm25.total.five questions had the required report. This favorable result prompted the reader comparison.
  #colbreak()
  == How the readers saw the evidence
  We selected by date or BM25, then showed the chosen five in receipt order. These conditions hold the message count and order rule fixed. The actual reports, competing evidence, labels and lengths can vary. We repeated the full eight-report condition from Appendix T as a control.
]
#v(6pt)
#exhibit(
  ([Reports],[Link],[Answers],[Named],[Latest],[Both],[Pair],[By name],[All eight]),
  (results([Recent · 5],"recent"),results([BM25 · 5],"bm25"),results([All eight],"full")),
  (1.22fr,.57fr,.87fr,.74fr,.74fr,.64fr,.66fr,.85fr,.82fr),pad:4pt,fillrows:(1,),
)
#caption([Table U2],[*Qwen / Ministral.* Link counts displayed target sources out of 128, Answers counts correct cited answers. The rest count situations out of 16. Both requires both questions following a disagreement. Pair requires the named question after disagreement and correction. By name requires all four named questions.])
#columns(2)[
  == Gains on both questions together
  With BM25 each AI gained 31 correct cited answers overall. On the two disagreement questions together Qwen went from one success to four. Ministral went from two to six. Neither lost a joint success. Giving all eight messages reduced those totals. The first five graph notes gave two and five successes respectively (Appendix T).
  #colbreak()
  == When both accounts appear
  On the latest question, the earlier account appeared four times with the recent five messages and every time with BM25. All #z.readers.qwen.overlap.lost Qwen and #z.readers.ministral.overlap.lost Ministral losses came from the #z.readers.qwen.overlap.added situations where the earlier account came back. Other messages and positions changed too. We chose this check after seeing the scores.
]
#v(4pt)
#note(color:sand, pad:8pt)[
  *The starter’s flag.* Tavi said orange. Mina later said purple. Both readers picked purple for the latest question with the five recent messages. BM25 brought Tavi’s account back. Both readers then answered a question about Tavi correctly. Asked for the latest report, Ministral also gave orange. Qwen listed three answers including both colors and a white flag from a different race. Neither reader selected Mina’s purple alone. We chose this example after examining the changes.
]
#v(2pt)
#note(pad:8pt)[
  *Reproducibility.* Each reader made #z.readers.qwen.usage.calls calls for #z.readers.qwen.usage.occurrences presentations. Four recent replies from Ministral had blank values. We counted them without credit. One repeated Qwen reply added the speaker’s name. All 128 full-log grades per reader repeated. See #raw("docs/log-search.md") for the formula and the matched transitions. A separate program recovers the same targets, rankings and successful answers from the public messages, candidate words and saved replies.
]
