#import "reading.typ": *
#let z = e.crowded.search
= What should a memory test ask?

A useful test needs one story where changing the answer would be a mistake, and another where sticking to the old answer would be a mistake. We can create both by changing only the sender of one message.

== A third version catches a shortcut
Suppose Ilia reports a copper chime at the fair *a week later*. The question still asks about the first fair. Taking Ilia’s latest message now gives the wrong answer.

#aside[
  *Try three versions.* Start with Ilia’s bronze report. Add a copper report from Ravi, from Ilia about the same fair, or from Ilia about the next fair. Ask what Ilia last said about the first fair. The answers should be *bronze, copper, bronze*. Each answer should point to its own source.
]

We tried a simple lookup. Match the person and the event date. Then take their latest message that matches both. This found the right source in all 240 versions of our 48 short stories.

In the longer test on page 4, several things happened on the same day. The same lookup found the right source in only #z.name_day of #z.graphs histories. Otis’s last message about the relay said the loudspeaker went silent. The question still asked which lane won.

== What earlier work taught us
SocialMemBench tests whether AI can track who said what in a group #citework("social"). GroupAssistBench includes disputes that the group eventually resolves #citework("groupassist"). TWIST distinguishes a correction from two statements that can both hold #citework("twist"). Our question can have a clear answer while a dispute is still open. The sender change tells us when an assistant must keep the first account available.

Earlier work showed that the way an AI sees its notes can change its answer #citework("jiang"). So we kept each note’s position, name, date and citation number. We replaced just the text the filter would hide with “The reporter submitted an account.” Ministral still lost the same disagreement answers on the original stories. Keeping a reference to a missing detail was little help.

== A practical check before a release
Keep a way back to the original messages a user is allowed to see. Check the sender, event and date the question asks about before discarding a note. Test corrections and disagreements separately. Track each answer that got better or worse #citework("ragflip"). Then ask how often the assistant handles both versions correctly.

The support agent looking up a ticket needs to be able to ask either “What’s the latest update?” or “What did the customer last say?” A memory system should preserve enough of the conversation to answer both.
