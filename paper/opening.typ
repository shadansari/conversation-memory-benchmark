#import "theme.typ": *
#import "figures.typ": recital
#let d = json("evidence.json")
#smallcap([Research draft    /    Conversational memory], color: ocean) #h(1fr) #folio([20 DECEMBER 2026])
#v(3pt)
#rule(color: ocean, weight: 1pt)
#v(4pt)
#block[
  #set par(justify: false, leading: 4pt)
  #text(size: 26.5pt, weight: "bold", fill: dark, hyphenate: false)[When the same message is a correction]
  #v(3pt)
  #text(size: 15pt, fill: muted)[A paired study of speaker identity and time in conversational memory]
]
#v(3pt)
#block(inset: (left: 10pt, right: 7pt, top: 1pt, bottom: 2pt), stroke: (left: ocean + 1.6pt))[
  #set text(size: 10.9pt)
  #set par(leading: 0.52em)
  *Abstract.* When two people describe one event differently, the second account need not replace the first. A memory system can return both accounts even after assigning the first a validity end. We study what happens when an application uses that end to filter evidence for a question about a named speaker. In four synthetic pilot situations, filtering corrected all four wrong answers after explicit revisions, yet broke three of four correct answers after independent disagreement. In separate histories, filtering improved the pooled score from 60 to 68 of 128, hiding 30 gains and 22 losses. We specify a sender-only comparison, count direct evidence separately from answers and require paired success on preservation and revision. These are pilot results. The larger 48-situation experiment is in progress.
]
#v(4pt)
#columns(2)[
  = Two plausible uses of time
  A log says the solo was on a cello. A second report says harp. A fact checker might try to establish what was played. An interviewer reconstructing what Nela said has a different task. Who sent the second report determines whether the required answer changes.
  #colbreak()
  Filtering an ended relationship is tempting when the goal is current state. But a relationship's end can describe the object or an interpretation of the latest evidence. The log can still contain a valid record of Nela’s testimony. Figure 1 shows the problem on two observed runs.
]
#v(5pt)
#recital()
#caption([Figure 1], [*One incident, two separate follow-ups.* Reports and answers are shortened from the synthetic recital pilot. The graph ended the cello relationship at the second receipt in both runs. Selecting valid facts therefore left the same instrument on both sides. The pilot explicitly signaled correction on the right. Section 2 removes this wording difference.])
#columns(2)[
  The distinction matters even when the ordinary answer and its source are correct. A downstream change to filtering can leave the reader without the evidence needed to produce that answer.

  StaleBench found that Graphiti could retrieve invalidated edges and that prioritizing valid edges helped answer questions about current facts in its configuration #refwork("stale"). A keying error can also hide a value that remains current #refwork("state"). Both results make the application’s objective central. Which versions should a history of *who said what* retain?
  #colbreak()
  We audit three decisions separately. Did a stored relationship change? Did the presented evidence still contain the required report? Was the reader's answer correct and directly cited? Each question admits a different remedy.

  The proposed contribution is a paired diagnostic. We change the sender of the second message while preserving its words, then track a relationship from the first write through search, evidence selection and citation. The test also contains cases where a simple source lookup should suffice. Those controls put a useful limit on what the task measures.
]
