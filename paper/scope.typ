#import "reading.typ": *
#let v = e.wording.cross.ministral.groups.complete.versions.wording
#let a = e.writers.alternate.graph
#let g = e.study
= Which findings held up?

We tried to find out how much the results depended on the wording, the AI writing the notes and our definition of a correct answer. We used the same #g.cases stories throughout.

== Change the words
We kept the first report and the question. We rewrote the second report without changing its author or the intended answer. Here is one example, shortened.

#aside(tone:pale)[
  *Original*  “I noted that the gate chime at the Fernwick fair on August 4 was made of copper.”

  *Rewritten*  “At the Fernwick fair on August 4, the metal I noted for the gate chime was copper.”
]

We built fresh notes. This time filtering removed the first speaker’s word and source together in #e.wording.graph.cells.disagree.late.lost of #g.cases disagreements. Of those #e.wording.graph.cells.disagree.late.lost, #e.wording.repeated.both had also lost that evidence in the first run.

Ministral once again did worse on disagreements and better on corrections. Across the same #v.disagree.n stories as on page 3, it lost #v.disagree.loss answers on disagreements and gained #v.correction.gain on corrections. Its total fell from #v.pooled.before to #v.pooled.after out of #v.pooled.n.

== Change the AI that writes the notes
We went back to the original wording. This time we let Ministral write the notes. The memory software and questions stayed the same.

#exhibit(
  ([When did the right note disappear?],[Qwen wrote],[Ministral wrote]),
  (([Someone else disagreed], g.cells.disagree.late.lost, a.cells.disagree.late.lost),
   ([Someone else described another day], g.cells.other_event.late.lost, a.cells.other_event.late.lost)),
  (2.6fr,1fr,1.19fr),size:11.8pt,pad:5pt,
)
#shortcap([Table 3.],[Losses out of 48 searches of each kind. We counted a loss only if search found the word and the source together and filtering removed the last such result.])

With Ministral writing, more of the notes we needed survived a disagreement. Many more went missing when someone described a different day. Changing the order no longer gave the latest report an overall advantage at the top of the list.

== Change how we grade
Our main check rejects “a sun” when the expected word is “sun”. We tried letting the AI add an article. The exact totals changed. Ministral still lost ground on disagreements and gained on corrections with both wordings.

Two stories in the original test used the wrong article, as in “a otter”. We kept the errors. In both stories, the note with the answer survived filtering after a disagreement.

All the stories came from one authoring process. Even with the first message unchanged, rebuilding the notes can change what the system saves.
