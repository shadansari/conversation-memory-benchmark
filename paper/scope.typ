#import "reading.typ": *
#let v = e.wording.cross.ministral.groups.complete.versions.wording
#let a = e.writers.alternate.graph
#let g = e.study
#let o = e.openings
#let plain = o.versions.plain.disagree
#let q = e.opening_readers.readers.qwen.scheduled.plain
#let m = e.opening_readers.readers.ministral.scheduled.plain
= Which findings held up?

== What if nobody said “final”?
Both messages began with a short sentence. We removed “This is my initial report” from the first and “This is my final report” from the second, then rebuilt the notes.

Search now found the first speaker’s word and source in *all #plain.before disagreements*. Filtering still hid the last match in *#plain.lost*. In #plain.lost_label of those, the link disappeared too. We also tried dropping one opening at a time. In #o.common.disagree.lost stories, including the chime, the same loss occurred under all four wordings.

With neither opening, filtering cut correct, cited answers on disagreements from #q.disagree.before to #q.disagree.after for Qwen and from #m.disagree.before to #m.disagree.after for Ministral. On the #plain.observed corrections it raised Qwen’s count from #q.correction.before to #q.correction.after and Ministral’s from #m.correction.before to #m.correction.after.

== Rephrase the second message
In a separate test we kept both openings and rewrote the rest of the second message.

#aside(tone:pale)[
  *Original*  “I noted that the gate chime at the Fernwick fair on August 4 was made of copper.”

  *Rewritten*  “At the Fernwick fair on August 4, the metal I noted for the gate chime was copper.”
]

Filtering removed the last match in #e.wording.graph.cells.disagree.late.lost of #g.cases disagreements, including #e.wording.repeated.both losses from the first run. Across the #v.disagree.n stories on page 3, Ministral lost #v.disagree.loss disagreement answers and gained #v.correction.gain corrections. Its total fell from #v.pooled.before to #v.pooled.after out of #v.pooled.n.

== Change the AI that writes the notes
With the original messages, we asked Ministral to write the notes in place of Qwen.

#exhibit(
  ([When did the right note disappear?],[Qwen wrote],[Ministral wrote]),
  (([Someone else disagreed], g.cells.disagree.late.lost, a.cells.disagree.late.lost),
   ([Someone else described another day], g.cells.other_event.late.lost, a.cells.other_event.late.lost)),
  (2.6fr,1fr,1.19fr),size:11.8pt,pad:5pt,
)
#shortcap([Table 3.],[Losses out of 48 searches of each kind. We counted a loss only if search found the word and the source together and filtering removed the last such result.])

With Ministral writing, the filter hid fewer notes we needed after disagreements and more when someone described a different day. Moving current notes to the front no longer improved the first result overall for the latest report.

== Change how we grade
Our main check rejects “a sun” when the expected word is “sun”. Allowing an extra article changed the totals. With the original, rewritten and shortened reports, Ministral still lost ground on disagreements and gained on corrections.

We kept two original wording errors, including “a otter”. Both stories kept the right note after a disagreement.
