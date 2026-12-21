#import "theme.typ": *
#let e = json("evidence.json")
#let r = e.populations.complete.readers.ministral.exact
#let n = e.populations.complete.n
#let title = "Who said copper?"
#show: setup.with(title, [Conversational memory])
#set text(size: 12pt, number-type: "lining", hyphenate:false)
#set par(justify: false, leading: 0.43em, spacing: 0.6em)
#let headingline(body) = {
  v(14pt)
  block(above: 0pt, below: 0pt, text(size: 16pt, weight: "bold", fill: dark, body))
  v(7pt)
}
#let version(name, kind, required, reason, tint, accent) = block(width: 100%, inset: 12pt, fill: tint)[
  #smallcap([If #name sent it    /    #kind], color: accent, size: 8.4pt)
  #v(3pt)
  #text(size: 18pt, weight: "bold", fill: dark)[#required]
  #v(2pt)
  #text(size: 11.5pt)[#reason]
]
#let score(label, x, color) = {
  let change = x.after - x.before
  (label,x.n,x.before,x.after,text(fill: color, weight: "bold",
     if change > 0 { "+" + str(change) } else { str(change) }))
}
#smallcap([A one-page guide    /    Conversation Memory Benchmark], color:ocean)
#h(1fr)#folio([RESEARCH DRAFT])
#v(2pt)
#rule(color:ocean, weight:1pt)
#v(5pt)
#text(size:31pt, weight:"bold",fill:dark)[#title]
#v(3pt)
#text(size:14pt,fill:muted)[When should a new message replace an old one in an AI’s memory?]
#v(11pt)
Imagine a shared message log. On August 15, Ilia reports that a gate chime at a fair was *bronze*. Two days later, someone reports that the same chime was *copper*.
#v(3pt)
#block(width:100%,inset:10pt,fill:dark)[
  #text(fill:white,weight:"bold",size:13.4pt)[What did Ilia most recently say the chime was made of?]
]
#v(4pt)
#grid(columns:(1fr,1fr),gutter:7pt,
  version([Ravi],[Disagreement],[Bronze],[Ravi disagreed. Ilia’s own account still says bronze.],mint,ocean),
  version([Ilia],[Correction],[Copper],[Ilia revised the earlier report. The later message now answers the question.],sand,rust))
#v(7pt)
Only the sender changed. We can check the answer without ever knowing the chime’s actual material.

#headingline([Where the software goes wrong])
We used an AI called Qwen to make searchable notes. The memory system marked the bronze note out of date in both versions. Search still found it. We then tried hiding out-of-date notes before asking an AI to answer. When Ravi sent the second message, the only note left was Ravi’s. Qwen answered “copper” and cited Ravi. Another AI, Ministral, asked for clarification. When Ilia sent it, both got the answer right.

Think of a support ticket. “Show the latest update” and “show *Ilia’s* latest update” are different queries. Hiding older updates before checking the author can lose the answer.

#headingline([Why a single score missed the problem])
We wrote 48 fictional situations. Filtering hid the last search result linking the first person to their answer in *#e.main.lost of 48 disagreements*. We also checked whether Ministral could give the right answer and cite the right message.
#v(4pt)
#exhibit(
  ([Question type], [Questions], [Correct before], [Correct after], [Change]),
  (score([Disagreement],r.disagree,rust),score([Correction],r.correction,ocean),score([Total],r.pooled,dark)),
  (1.52fr,1fr,1.18fr,1.1fr,0.9fr),pad:4.4pt,size:11.4pt,fillrows:(2,),strong:(2,),
)
#v(2pt)
#text(size:10pt,fill:muted)[We tried five versions of each situation. One test of agreement failed to finish. This table uses all #n complete situations, each with one disagreement and one correction. We applied the filter to the same search results.]
#v(6pt)
#text(size:12.1pt)[*One more right overall. Eighteen fewer right when someone disagreed.* An overall score can hide that cost. Test both versions of the same story before changing a memory system.]
#v(6pt)
#rule()
#v(3pt)
#text(size:10pt,fill:muted)[
  *How far this goes.* When Ministral wrote the notes, the filter hid the last matching note in #e.writers.alternate.graph.cells.disagree.late.lost of 48 disagreements. These counts describe our tests. #link("https://arxiv.org/pdf/2611.19752v1#page=26")[StaleBench] studied how prioritizing current information helps with current facts. Our experiment asks whose account should still be available. See *When the same message is a correction*, Figure 1 and Tables 6–7. AI-assisted draft. Independent review is pending.
]
