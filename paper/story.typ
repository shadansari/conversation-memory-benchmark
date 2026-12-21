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
*Abstract.* An assistant that remembers conversations has to decide when a new message replaces an earlier one. We tested that decision by changing just the sender of a message. In #e.main.before of #cases fictional disagreements, a memory system found a note linking the right person to the answer. A rule that hid notes marked out of date then removed the last such note in #e.main.lost cases. On the #e.populations.complete.n complete stories, one AI’s score rose from #scores.pooled.before to #scores.pooled.after out of #scores.pooled.n. That small gain hid #(scores.disagree.before - scores.disagree.after) fewer correct answers about disagreements.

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
#shortcap([Figure 1.],[The first situation in the study, shortened here. The second message has exactly the same words in both versions. We change who sent it.])

We can check both answers without knowing the actual material. We need to know who said what, about which event, and when.

== Why this is a memory problem
Think of a support ticket. The last update might come from a technician. A customer service agent who asks for *the customer’s* latest update needs a different message. If the software hides earlier updates before checking the author, even a perfect search can leave the agent looking at the wrong one.

Earlier work showed that putting current information first can help an assistant answer questions about the present #citework("stale"). We ask what happens when the user wants one person’s account. We follow that account from the moment the software saves a note to the moment the assistant answers.
