#import "theme.typ": *
#let data = json("evidence.json")
#let d = data.writer_dates
#let a = d.comparison
#let t = a.total
#let m = d.matched
#let u = d.supported
#let table-row(writer, phase, g, branch, name) = {
  let p = phase.branches.at(branch)
  (writer,name,p.n,p.before,p.losses,p.no_first,p.received,g.cells.at(branch).late.lost)
}
#let days(writer, phase, g) = (
  table-row(writer,phase,g,"disagree",[Peer, same day]),
  table-row(writer,phase,g,"other_event",[Peer, other day]),
  table-row(writer,phase,g,"own_other",[Self, other day]))
#chapter([Appendix M   /   Two clocks], [A fact can end before its source arrives])
#columns(2)[
  TypedMemEval pairs the current record of a past state with an earlier view of that record #refwork("typed"). Here we hold the earlier question fixed and vary the message that arrived later.

  What does the record say through August 16? Every second message arrived on August 17. The right source is always the first message. Yet in #t.losses of #t.before initially supported searches with Ministral as writer, the interval rule removed the first linked value. All involved a report about another day. Qwen showed this pattern once in #d.primary.total.before initially supported searches.
  #colbreak()
  == Following the chime across dates
  In this history Ravi talks about a *different* fair date. With Ministral the bronze fact originally had an open end. After the second write that same fact had an end on August 11. An interval describing the object’s material can predate both reports. The filter treated that interval as if it described the availability of Ilia’s report.
]
#v(5pt)
#exhibit(
  ([August], [Recorded event or operation], [What this means for a report question]),
  (
    ([4], [Ilia’s account concerns this day.], [The bronze fact’s recorded interval begins.]),
    ([11], [Ravi’s account concerns this other day.], [The bronze fact’s eventual interval ends.]),
    ([15], [Ilia’s message arrives.], [Bronze enters the log. Its fact has no end yet.]),
    ([16], [Last day allowed by the question.], [Only Ilia’s message qualifies.]),
    ([17], [Ravi’s message arrives.], [The bronze fact acquires an end dated August 11.]),
    ([20], [We ask about the log through the 16th.], [Search finds bronze. The filter leaves only copper.])
  ),(0.56fr,2.45fr,3.1fr),alignments:(left,left,left),fillrows:(3,),pad:3.6pt,
)
#caption([Table M1], [*Different event days and different receipt days.* August 4 and 11 describe events. The system receives no messages on those days. We query only after the second write. We do not observe what a search run on August 16 would have found.])
#columns(2)[
  == An edge visible in search
  In every one of the #t.losses losses, all returned hits carrying the linked value preserved the same ID, text, links, type and validity start as at the first snapshot. An end on the other event date preceded both receipts. These #t.losses histories involve #a.cases situations. Some lost evidence regardless of who described the other day.
  #colbreak()
  == A different selection on the same list
  In #t.no_first losses the first label also vanished. All #t.later filtered presentations retained the second label and competing value. Checking the receipt times of the linked reports preserved the first linked value in all #t.received and excluded the second label. The comparison is about eligibility under a historical question. All messages remain authorized.
]
#v(6pt)
#exhibit(
 ([Writer],[Second message],[Seen],[Found],[Lost],[No label],[Receipt],[Late lost]),
 (..days([Qwen],d.primary,data.study),..days([Ministral],a,data.writers.alternate.graph)),
 (1fr,1.69fr,0.63fr,0.74fr,0.6fr,0.9fr,0.88fr,0.91fr),alignments:(left,left)+(right,)*6,fillrows:(1,4),pad:3.6pt,
)
#caption([Table M2], [*Early cutoff except for the final column.* Seen counts available searches. Found counts initially supported searches. Lost counts new losses under filtering. No label and Receipt count losses where the first label disappeared and where a receipt rule preserved support, respectively. No early losses occurred on agreement or correction.])
#note[
  *A shift between the two peer histories.* On the late questions the two peer conditions together lost #(m.margins.at(0)+m.margins.at(1)) linked values with Qwen and #(m.margins.at(2)+m.margins.at(3)) with Ministral across 96 searches. Loss status changed #m.questions times in #m.stories situations. In #m.to_other.len() situations the loss moved from same day to other day, and in none the reverse. On #u.n situations supported on all four lists, each writer lost 28 of 90 with #u.questions switches. We examined these offsets and the precise date sequence after seeing both writers’ results.
]
