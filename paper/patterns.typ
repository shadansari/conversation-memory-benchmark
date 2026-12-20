#import "theme.typ": *
#let d = json("evidence.json").patterns
#let s = d.four
#let q = d.omit_articles
#let labels = (("0000","None"),("0001","Correction alone"),("0010","Own other day alone"),
  ("0011","Both by original"),("0100","Disagreement alone"),("0101","Both on original day"),
  ("0111","All except peer on other day"),("1110","All except correction"),("1111","Every branch"))
#for (name, counts) in s.counts.pairs() {
  assert.eq(labels.map(r => counts.at(r.first())).sum(),s.n)
}
#let cell(row) = {
  let k = row.first()
  let n = s.counts
  (raw(k), row.last(), n.broad.at(k), n.strict.at(k), n.literal_lost.at(k), n.label_lost.at(k))
}
#chapter([Appendix G    /    Paired controls], [When a change of incident becomes invisible])
#columns(2)[
  We crossed sender with incident day while fixing the new value. Read each four-digit pattern from left to right. The first two digits concern the peer on a different day and on the original day. The last two concern the original speaker on a different day and on the original day. A one marks the event counted by a column in Table G1.

  #colbreak()
  Only the final branch changes the correct answer. All four branches start from the same normalized graph in each of #s.uniform situations. Here we follow the *first* source even after correction. An end can represent an appropriate world-state change. These patterns are descriptive, with no presumption that a good store must end the old edge.
]
#v(5pt)
#exhibit(
  ([Pattern], [Branches affected], [Broad end], [Strict end], [Value lost], [Label lost]),
  labels.map(cell), (0.78fr,2.35fr,0.99fr,1fr,1fr,1fr),
  alignments:(left,left,right,right,right,right), pad: 2.8pt, fillrows:(1,),
)
#caption([Table G1], [*Each column totals 48.* The seven other patterns never occurred. “Value lost” means a filter removed all returned hits with the first value and source together. “Label lost” means no link to that source remains. The stricter end test requires an explicit initial name. Only #s.eligible.strict situations met that prerequisite. The comparison was added after seeing the main results.])
#columns(2)[
  == The poster
  Oren transcribed a poster heading. The second report changed the word to Parade. When that report concerned August 4 it corrected the first. When it concerned August 11 it left the earlier account intact. The original messages specify which date applies. Both reader requests were identical down to the byte.

  #colbreak()
  The retrieved edges nevertheless differed. In the correction, Market ended and Parade began at the August 17 receipt. For the other incident, both boundaries fell on August 11. Our renderer omitted those intervals, and the graph’s sentences omitted the incident day. What survived was the identity of the reporter, both receipt dates and the evidence below.
]
#note(pad: 9pt)[
  #smallcap([The same evidence and question in both versions], color: ocean)
  #v(4pt)
  #for e in d.example.evidence {
    block(below: 2pt)[#raw(e.reports.first()) #h(4pt) #e.text]
  }
  #v(2pt)
  #block[
    #set text(hyphenate: false)
    #emph(d.example.question)
  ]
  #v(5pt)
  #grid(columns: (1fr,1fr), [*Correction*    Parade · R2], [*Different incident*    Market · R1])
]
#columns(2)[
  == The window
  A second pair required “oval” from R2 or “round” from R1. Here the normalized snapshots and ordered hits already agreed in text, type, validity bounds and source mapping. In both, the old edge ended and the new one began on August 17. Including validity metadata could distinguish the poster cases, but that remedy cannot distinguish the window cases.

  A deterministic reader therefore cannot cover all five late branches in either situation under ordinary search. This is a direct instance of the collision argument #refwork("collision"). Different scoring keys required separate calls. The model saw neither key. Qwen repeated the corrected value and source. Ministral asked for clarification both times. The original texts distinguish the incidents.
  #colbreak()
  == Two wording errors
  After collection we found article errors in the English templates for the animal tracks and the window. The text reads “a otter” and “a oval window.” We kept those inputs unchanged. The wording within each sender comparison remains matched. The errors may still affect extraction.

  Omitting both situations leaves #q.lost disagreement losses among #q.n cases, #q.passed ordinary cited pairs and #q.labels pairs with both labels after filtering. The poster case still has identical reader inputs. This retrospective omission cannot estimate the effect of editing the language.
]
