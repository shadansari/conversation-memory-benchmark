#import "theme.typ": *
#let s = json("evidence.json").transfer
#let q = s.readers.qwen
#let m = s.readers.ministral
#let pair(x) = [#x.before → #x.after]
#let compare(reader,p,label) = {
  let a = reader.across.at(p)
  let r = a.exact
  (label, pair(r.pair),r.pair.gain,r.pair.loss,pair(a.complete),pair(r.early),pair(r.late),pair(r.all))
}
#let early(label,key) = {
  let a = q.views.at(key)
  let b = m.views.at(key)
  (label,a.passed.early_correction,a.passed.early,b.passed.early_correction,
   b.early.later,b.early.clarify,b.early.other,b.passed.early)
}
#chapter([Appendix Q   /   Second store], [What had the speaker said by August 16?])
#block(width:100%,inset:9pt,fill:pale,above:1pt,below:9pt)[
  #grid(columns:(1fr,1fr,1fr,1fr),gutter:5pt,
    [#smallcap([August 15]) \ Ilia reports *bronze*],
    [#smallcap([August 16],color:ocean) \ *Reporting deadline*],
    [#smallcap([August 17]) \ Ilia corrects to *copper*],
    [#smallcap([August 20]) \ User asks about Aug. 16])
]
#columns(2)[
  The fair took place on August 4. Ilia wrote about it twice. Both messages are available today. The question asks for what was on record by an earlier date. Only the first message can answer it.

  We ran the same schedule in Hindsight 1.3.2 #refwork("hindsight") with Qwen writing, verbose extraction and automatic consolidation off. All #s.completed banks completed. This store gives a second setting for the questions. We did not apply a graph interval rule to it.
  #colbreak()
  == What counts as timely?
  We supplied the deadline to the application. It kept notes only if it could trace every link to a message received in time. The second label disappeared in all 240 early questions. A note with the required word, name and link remained in each one.

  On the early chime question, Ministral requested clarification on the returned notes, said *bronze* after the receipt check and *copper* with both original messages. The answer from the originals would be right one deadline later.
]
#v(6pt)
#exhibit(
  ([Shown to the reader],[Q · C],[Q · five],[M · C],[Later],[Clarify],[Other],[M · five]),
  (early([Returned notes],"returned"),early([Received in time],"received"),early([Both originals],"linked")),
  (1.65fr,0.68fr,0.8fr,0.7fr,0.65fr,0.75fr,0.65fr,0.84fr),fillrows:(1,),pad:3.6pt,
)
#caption([Table Q1], [*Earlier deadline, out of 48 situations.* Q and M are Qwen and Ministral. C counts answers with the correct source before a subsequent correction. Five requires every early answer. For Ministral we split the C misses into later message with its value, request for clarification and other. We chose this branch for display after seeing the results.])
#columns(2)[
  == Who benefited?
  On the early correction question, the receipt check fixed #m.within.received.early_correction.gain Ministral misses and lost no passes. The #m.views.received.early.other remaining Ministral answers included the right term and source in a longer phrase. Qwen gained two and lost one. Across all five early questions, Ministral gained #m.within.received.early.gain situations plus one previously unresolved. It lost none.
  #colbreak()
  == Late questions and a second event
  In Hindsight all 48 same-speaker histories about different days showed both date phrases. Each appeared with its respective word, name and source, without the competing date or word. Qwen still cited the later event with its value in #s.dates.transfer.own_other.wrong.qwen.both cases and Ministral in #s.dates.transfer.own_other.wrong.ministral.both. Clues alone cannot certify the note’s meaning.
]
#v(6pt)
#exhibit(
  ([Reader · notes],[Pair 48],[Gain],[Loss],[Pair 47],[Early 47],[Late 47],[Ten 47]),
  (compare(q,"returned",[Q · returned]),compare(q,"received",[Q · timely]),
   compare(m,"returned",[M · returned]),compare(m,"received",[M · timely])),
  (1.49fr,0.9fr,0.54fr,0.54fr,0.9fr,0.95fr,0.92fr,0.9fr),pad:3.5pt,fillrows:(0,2),
)
#caption([Table Q2], [*Graphiti → Hindsight on the same cases.* The first three counts use all late disagreement and correction pairs. The last four require all histories observed on both stores and give the pair, five early, five late and all ten answers. One agreement was missing on Graphiti. The eligible reports at the late deadline never change here.])
#columns(2)[
  == The same total can hide a switch
  With the returned notes, Ministral got all ten answers right in one story on each store. It was *#m.all_lost.first()* on Graphiti and *#m.all_gained.first()* on Hindsight. Each story failed on the other store. One other comparison was unresolved.
  #colbreak()
  == A different error can look the same
  With both original reports, Ministral failed all 48 early correction questions. In #m.views.linked.early.later cases it gave the answer appropriate to the later deadline. The remaining #m.views.linked.early.clarify replies asked for clarification. These call for different responses from a developer.
]
#v(6pt)
#note(pad:8pt)[
  *Checks.* Each model answered 1,017 distinct inputs for 1,440 presentations. Three Ministral requests repeated a label and were ungraded. Qwen repeated all 960 initial replies. For both readers all 478 common original-message requests produced identical responses across stores. Extraction, prompts and ranking vary on the other views. The comparison cannot isolate their effects.

  *Wording.* Of 48 exact late misses for Qwen on returned Hindsight notes, #s.ordinary.late.extra included the right word and citation across just #s.ordinary.late.stories stories. The other #s.ordinary.late.wrong cited the other message. Allowing the word gives #pair(q.across.returned.term.pair) Qwen pairs and #pair(m.across.returned.term.pair) Ministral pairs. See #raw("docs/transfer.md") for the individual tests and unresolved cases.
]
