#import "reading.typ": *
#let cases = e.main.searched
#let scores = e.populations.complete.readers.ministral.exact
#let title = "When is a new message a correction?"
#{
  show heading.where(level:1): h => block(below:9pt)[
    #set par(leading:4pt)
    #text(fill:dark,weight:"bold",size:27pt,h.body)
  ]
  heading(level:1,title)
}
#text(size:15.5pt,fill:muted)[A test of how AI remembers who said what]

#v(5pt)
*Abstract.* The same words can correct a report or disagree with it. We tested Graphiti, an AI memory system, by changing only who sent the second message. In #e.main.before of #cases fictional disagreements, search found the answer word linked to the right person’s message. Our filter hid notes marked out of date. In #e.main.lost cases it removed the last such match. In #e.main.lost_no_label of those, the AI could no longer cite that message. Across #e.populations.complete.n complete stories, the AI model Ministral gave #(scores.disagree.before - scores.disagree.after) fewer correct, cited answers after disagreements and #(scores.correction.after - scores.correction.before) more after corrections. Its total rose from #scores.pooled.before to #scores.pooled.after out of #scores.pooled.n. Dropping the sentences calling the reports “initial” and “final” still left #e.openings.versions.plain.disagree.lost losses in #cases disagreements. Changing the AI that wrote the notes on the original messages reduced the losses from #e.main.lost to #e.writers.alternate.graph.cells.disagree.late.lost.

#v(6pt)
#rule()
#v(5pt)
== Two messages and a question
Ilia writes in a shared log that the gate chime at a fair was *bronze*. Two days later, a second message says the same chime was *copper*.

#block(width:100%,inset:12pt,fill:dark,above:9pt,below:6pt)[
  #text(size:13.6pt,weight:"bold",fill:white)[What did Ilia most recently say the chime was made of?]
]
#grid(columns:(1fr,1fr),gutter:8pt,
  storycard([Ravi sent it],[Disagreement],[Bronze],
    [Ravi disagreed with Ilia. Ilia’s own account still says bronze.],ocean,mint),
  storycard([Ilia sent it],[Correction],[Copper],
    [Ilia revised the earlier report. The second message now answers the question.],rust,sand))
#shortcap([Figure 1.],[The first story, shortened. Both versions of the second message start with “This is my final report.” Every word stays the same. We change who sent it.])

We call Ilia’s update a correction because it changes Ilia’s account of the same event. We never have to decide which person got the material right.

== Why this is a memory problem
Think of a support ticket. The last update might come from a technician. A customer service agent who asks for *the customer’s* latest update needs a different message. If the software hides earlier updates before checking the author, even a perfect search can leave the agent looking at the wrong one.

Earlier work showed that putting current information first can help an assistant answer questions about the present #citework("stale"). We ask what happens when the user wants one person’s account. We follow that account from the moment the software saves a note to the moment the assistant answers.
