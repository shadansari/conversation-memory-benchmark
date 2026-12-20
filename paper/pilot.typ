#import "theme.typ": *
#let p = json("evidence.json").pilot
#let late(k, label) = {
  let s = p.totals.at(k)
  (label, s.strict, s.after, s.returned, s.valid_first, s.valid_only, s.received, s.originals)
}
#chapter([Appendix E    /    Earlier study], [The explicit correction pilot])
#columns(2)[
  We first tested four fictional memories using the same graph pipeline. The speakers recalled an instrument, the winning boat, a quilt pattern and the first stop on a walk. Each received a message agreeing, disagreeing, describing another event, or correcting the first report. The correction opened with “I need to correct my previous report.” Both the second speaker and wording changed. This is why the larger test holds the message body fixed.

  We created 16 fresh graphs. The four first snapshots for each situation matched in text, type, validity and sources after removing incidental order and generated identifiers.
  #colbreak()
  == Evidence survived ordinary search
  Each first representation named the source contributor and contained the first value with a link to their report. That relationship acquired an end at the second receipt in three disagreements and all four corrections. No such end appeared for agreements or other incidents. All seven ended relationships were still in the returned lists.

  In the three disagreement cases the unfiltered reader was correct and cited the requested source. After validity filtering, each lost its only linked occurrence of the required value. These were the recital, race and quilt.
]
#v(6pt)
#exhibit(
  ([Second message], [Ended], [Kept], [Returned], [Valid first], [Valid only], [Received], [Originals]),
  (
    late("agree", [Peer agrees]), late("disagree", [Peer disagrees]),
    late("correction", [Self-correction]), late("other_event", [Other incident]),
    ([Joint success], [—], [—], p.joint.returned, p.joint.valid_first, p.joint.valid_only, p.joint.received, p.joint.originals)
  ),
  (1.62fr, 0.72fr, 0.59fr, 0.99fr, 1fr, 1fr, 0.98fr, 0.97fr), pad: 3.5pt, fillrows: (4,), strong: (4,),
)
#caption([Table E1], [*Four situations per row, late cutoff.* “Ended” counts strict first-edge transitions and “Kept” counts queries with a source-linked literal for the required answer after filtering. The last five columns count correct, directly cited Qwen answers. Joint success requires both the disagreement and correction for a situation. Originals use the ordinary linked-report run. All late searches linked both reports.])
#columns(2)[
  == Reordering and exclusion diverge
  With both reports from the same speaker, ordinary reader answers listed the superseded and corrected values together in all four situations. The correction's value appeared with its direct source in the first returned fact in just one case. Stable valid-first ordering raised that to four, yet it left answer accuracy at zero. Removing the ended facts produced four correct answers with direct proof.

  This exclusion had the opposite effect after disagreement. The required answer fell out of three lists. Using report receipt time alone retained both messages through the late cutoff and reproduced the unfiltered pattern. The one exception to the trade-off was the walk.

  #note([*A negative case.* Thea described a stop at a bakery. Luz described a windmill. Both graph relationships remained active. The reader gave Thea's bakery after disagreement and switched to the windmill after her own correction under validity filtering.])

  #colbreak()
  == Why originals matter
  Showing linked originals yielded correct, directly cited answers for all 16 late questions. At the early cutoff the graph and originals each scored 15 of 16. In each late correction the original reports contain an explicit correction instruction. The quoted sentence never appears verbatim in the facts shown to the reader.

  Replacing facts with originals changes sentence form, order, number of evidence items and sometimes the prominence of names. The contrast does not identify one responsible phrase. The pilot diagnoses an application choice and motivates testing a simpler source path.

  == Scope of these comparisons
  Each policy was called afresh, even for identical prompts, giving 128 extra requests. The 32 unfiltered controls matched the ordinary verdicts. We rotated the presentation order and retained every case. Four related scenarios do not warrant a population effect estimate. These outcomes stay separate from the 48 matched situations.
]

#v(8pt)
#note(color: pale, pad: 10pt)[
  #smallcap([A recorded relationship   /   recital, independent report], color: muted)
  #v(4pt)
  #text(size: 11pt, style: "italic")[“#p.example.text”]
  #v(4pt)
  In the first snapshot this relationship had no end. In the second it ended on 17 August 2031 at 14:00 UTC, when Imre reported a harp. It was the first fact returned on the late question. The reader saw the text and source headers. It received the original time of receipt but no graph validity fields.
  #v(4pt)
  #folio([SOURCE  #p.example.source      /      LATE QUERY  #p.recital.disagree.id])
]
