#import "theme.typ": *
#columns(2)[
  = What changes for an evaluator?
  == Validity depends on the question
  Temporal databases distinguish the time a proposition holds from the time a database records it #refwork("clocks"). Zep represents time on facts #refwork("zep"). An application can have a third clock. A person can report an August 4 event on August 15 and enter the database still later. Which reports had arrived by the 16th?

  Two people can disagree without either retracting a statement. Updating a single description of the object may be reasonable. A service reconstructing one person’s testimony needs a different view. Our evidence alone cannot establish an error in the storage library.

  == Closest empirical comparisons
  StaleBench’s ordering addresses the retrieval of current values #refwork("stale"). Niksarli and Baheti already report lower temporal recall after filtering a candidate pool in a different system #refwork("timeline"). We test when a speaker change alters the required answer and locate the loss of its last citable source. The ranking shift recurs with rephrasing, but disappears with a second writer (Appendices L and O).

  Jiang et al. show that retaining ended facts helps retrieve the value in force before an update #refwork("jiang"). Here an ended fact can still supply the *latest* report by the requested speaker. Its loss from the reader’s input can occur even after successful storage and retrieval.

  Deng and Sinchaisri show how incorrect revision keys can lose current values before generation #refwork("state"). Rahbar inspects stores and answers under matched changes in speaker-relative references #refwork("rahbar"). Here the speakers refer to the same object. Merging object identities can be appropriate while merging their testimony loses a necessary distinction.

  == Group knowledge and testimony
  GroupMemBench and TrackMem examine speaker beliefs and revisions #refwork("group","track"). SocialMemBench tests attribution and dissent using human-verified synthetic groups #refwork("social"). GroupAssistBench requires evidence of resolution for a dispute between members to enter its M3 category (Appendix A.4) #refwork("groupassist"). MemConflict and TANGLE address contextual and unresolved claims #refwork("conflict","tangle"). Attribution itself is well studied. Our two branches ask when the second message can replace the first as a source.
  #colbreak()
  == What a source audit adds
  A-TMA separates maintenance, retrieval and response failures #refwork("atma"). MemoryLACE distinguishes supersession from unresolved contradiction #refwork("lace"). TWIST proposes testing current and past beliefs against apparent updates where both facts can hold #refwork("twist"). We trace which source a reader can still cite on each side of a sender change.

  LongMemEval and LoCoMo emphasize longer histories #refwork("long","locomo"). Operation traces, repair and grouped questions appear in MemOps, MemShift and MemTrace #refwork("ops","shift","trace"). RECON and DISCERN examine invalidations and alternative versions #refwork("recon","discern"). SpeakerMem-R1, multi-actor memory and PERSIST address speaker tracking #refwork("speaker","eg","persist"). Here identity is supplied.

  == Implications for maintainers
  Start with the question that the application promises to answer. For an account attributed to one person, retain a path back to authorized messages, the sender, time of receipt and incident. Compare a policy change on *both* corrections and independent accounts. Check for an alternate source before concluding that an ended relationship made an answer impossible.

  Where the user requests a single current state, a different contract may be appropriate. Even a joint pass count can conceal the difference. Ministral gained eight pairs and lost seven after filtering. Report the two branches and the joint transitions. Appendix C shows how a word comparison passes every critical pair.

  == Limits of the evidence
  These English situations share a template, calendar, source convention and authoring process. They are deliberately small, with explicit report dates and unusually accessible speaker names. The source lookup exploits those features. Neither the item count nor the number of model requests supports extrapolation to production traffic. We report observed counts without population confidence intervals or significance claims.

  A value in a hit can be quoted, paraphrased, misattributed or tied to an object. A surviving node summary or lower-ranked hit can provide context that this edge audit misses. Co-occurrence with an answer cannot establish what the model used. We make no claim that the guard infers causes or that every loss is a deletion.

  Independent authors should test unseen cases with indirect corrections and ambiguous references. Two reviewers should separately judge whether the disputed edges actually assert what a person reported.
]

#v(9pt)
#note(pad: 10pt)[
  #smallcap([Order of analysis], color: ocean)
  #v(3pt)
  The pilots and StaleBench informed the design. We committed the inputs and primary endpoint before collection, without external preregistration. The failure amendment followed one failed graph. The two-key ranking and overlap analyses followed the main results. We compared dates after seeing both writers (Appendix M).
]
