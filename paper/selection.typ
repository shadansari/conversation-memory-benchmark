#import "reading.typ": *
#let g = e.main
#let remaining = g.before - g.lost
= Where did the first answer go?

An assistant can keep the original messages in a log and make shorter notes for search. We used a memory system called *Graphiti* #citework("zep"). It used an AI called *Qwen* to make the notes. We then asked Qwen and a second AI, *Ministral*, to answer questions using them.

== Follow the bronze note
In both versions of the chime story, the system marked the bronze note as out of date when the copper report arrived. Both notes were still in the database. Searching for Ilia’s account still found the bronze note.

To avoid giving stale information, our program tried a filter. It hid notes that the memory system marked as no longer valid on the date we asked about. Here is what happened when *Ravi* sent the second message.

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
We wrote #g.searched fictional situations, including the chime. In each disagreement we looked for at least one search result containing *both* the answer word and a link to the right person’s message. We then checked the same results after filtering.

#aside[
  *#g.before of #g.searched searches* found the word and source together. Two missed them at the outset. The filter then removed every such result in *#g.lost of those #g.before*. That left #remaining searches with a matching note.
]

In #g.lost_no_label of the #g.lost losses, the AI could no longer cite the required message at all. The software allowed citations only to messages linked from notes it showed. In the other four, a link survived on a note about something else. One said a person had surveyed a meadow. It gave no clue which flowers they had seen.

How much of the missing information had been useful? Before filtering, Qwen had already answered correctly and cited the right person in #g.lost_ordinary_cited of the #g.lost cases.
