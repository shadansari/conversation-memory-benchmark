#import "reading.typ": *
#let g = e.main
#let remaining = g.before - g.lost
#let revised = e.study.cells.correction.late
= Where did the first answer go?

Our program kept a log of the messages. A memory system called *Graphiti* #citework("zep") used an AI called *Qwen* to make searchable notes. Qwen and a second AI, *Ministral*, answered questions using those notes.

== Follow the bronze note
In both versions of the story, the system marked the bronze note out of date as soon as the copper report arrived. A search for Ilia’s account still found both notes.

To avoid stale information, our program tried hiding notes marked out of date at the time we asked about. Here is what happened when *Ravi* sent the second message.

#v(4pt)
#exhibit(
  ([Step], [What the program had available]),
  (([Messages received],[Ilia reported bronze. Ravi reported copper.]),
   ([Search results],[A note linking Ilia to bronze and one linking Ravi to copper.]),
   ([After filtering],[Only the note about copper from Ravi.]),
   ([Qwen’s answer],[Copper, citing Ravi’s message.]),
   ([Ministral’s answer],[A request for clarification.])),
  (1.07fr,2.35fr),alignments:(left,left),pad:5pt,size:11.45pt,fillrows:(2,),strong:(2,),
)
#shortcap([Figure 2.],[What each AI saw and did. With the original messages in view, both answered bronze and cited Ilia. When Ilia sent the second message, both gave the correct answer of copper after filtering.])

== How often did this happen?
For each disagreement we checked the same search results before and after filtering. Did any note contain *both* the answer word and a link to the right person’s message?

#aside[
  *#g.before of #g.searched searches* found the word and source together. Two missed them at the outset. The filter then removed every such result in *#g.lost of those #g.before*. That left #remaining searches with a matching note.
]

In #g.lost_no_label of the #g.lost losses, the AI could no longer cite the required message at all. The software allowed citations only to messages linked from notes it showed. In the other four, a link survived on a note about something else. One said a person had surveyed a meadow. It gave no clue which flowers they had seen.

In all #g.lost losses, the end time on the note matched the arrival time of the other report. Before filtering, Qwen had answered correctly and cited the right person in #g.lost_ordinary_cited of those cases.

== Could the filter hide a correction too?
Yes, once. Arin first reported seeing an acorn on a stamp, then corrected it to an anchor. The filter kept the acorn and hid the anchor. The other #revised.after.direct corrections kept both the new word and its link.
