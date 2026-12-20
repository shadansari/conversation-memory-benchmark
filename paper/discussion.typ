#import "theme.typ": *
#columns(2)[
  = What changes for an evaluator?
  == Validity depends on the question
  Temporal databases distinguish when a proposition holds from when the database records it #refwork("clocks"). Zep’s graph architecture represents time on facts #refwork("zep"). A log’s receipt time is an application attribute. An event on August 4 can be reported on the 15th and queried on the 20th. Neither database insertion time nor the event date by itself answers which reports were available through the 16th.

  The design asks for testimony. Two people can disagree about the same object without either retracting a statement. A system can reasonably update a single world-state relationship after that disagreement. It can then serve an unsuitable view to an application reconstructing one person’s report. The observation alone does not establish an error in the storage library.

  == Closest empirical comparisons
  StaleBench’s ordering addresses the retrieval of current values #refwork("stale"). Niksarli and Baheti already report lower temporal recall after filtering a candidate pool in a different system #refwork("timeline"). The contribution here is a matched test of which speaker can change the required answer, together with a way to locate the loss of its last citable source. A single ranking change can favor opposite answers under different scoring keys. The advantage for the newest submission disappears when Ministral writes the graph (Appendix L).

  Deng and Sinchaisri show how incorrect revision keys can lose current values before generation #refwork("state"). Rahbar inspects stores and answers under matched changes in speaker-relative references #refwork("rahbar"). Here the speakers refer to the same object. Merging object identities can be appropriate while merging their testimony loses a necessary distinction.

  == Group knowledge and testimony
  GroupMemBench and TrackMem examine speaker beliefs and revisions #refwork("group","track"). SocialMemBench tests attribution and dissent using human-verified synthetic groups #refwork("social"). GroupAssistBench requires evidence of resolution for a dispute between members to enter its M3 category (Appendix A.4) #refwork("groupassist"). MemConflict and TANGLE address contextual and unresolved claims #refwork("conflict","tangle"). Attribution itself is well studied. Our two branches ask when the second message can replace the first as a source.
  #colbreak()
  == What a source audit adds
  A-TMA separates storage, retrieval and response failures #refwork("atma"). MemoryLACE distinguishes supersession from unresolved contradiction #refwork("lace"). We check the last citable source on each side of a sender change. This test can also apply when an engine has no explicit contradiction relation.

  LongMemEval and LoCoMo emphasize longer histories #refwork("long","locomo"). Operation traces, repair and grouped questions appear in MemOps, MemShift and MemTrace #refwork("ops","shift","trace"). RECON and DISCERN examine invalidations and alternative versions #refwork("recon","discern"). SpeakerMem-R1, multi-actor memory and PERSIST address speaker tracking #refwork("speaker","eg","persist"). Here identity is supplied.

  == Implications for maintainers
  Start with the question that the application promises to answer. For an account attributed to one person, retain a path back to authorized messages, the sender, time of receipt and incident. Compare a policy change on *both* corrections and independent accounts. Check for an alternate source before concluding that an ended relationship made an answer impossible.

  Where the user requests a single current state, a different contract may be appropriate. Even a joint pass count can conceal the difference. Ministral gained eight pairs and lost seven after filtering. Report the two branches and the joint transitions. Appendix C shows how a word comparison passes every critical pair.

  == Limits of the evidence
  These English situations share a template, calendar, source convention and authoring process. They are deliberately small, with explicit report dates and unusually accessible speaker names. The source lookup exploits those features. Neither the item count nor the number of model requests supports extrapolation to production traffic. We report observed counts without population confidence intervals or significance claims.

  A value in a hit can be quoted, paraphrased, misattributed or tied to an object. A surviving node summary or lower-ranked hit can provide context that this edge audit misses. Co-occurrence with an answer cannot establish what the model used. We make no claim that the guard infers causes or that every loss is a deletion.

  Independent authors should next test concealed scenarios with indirect corrections, same-day incidents, ambiguous references and distractors. Two reviewers should separately judge whether the disputed edges actually assert what a person reported.
]

#v(9pt)
#note(pad: 10pt)[
  #smallcap([Order of analysis], color: ocean)
  #v(3pt)
  We designed the matched study after the four histories, the explicit correction pilot and a close reading of StaleBench. We recorded the inputs and primary source-loss endpoint in version control before collection. There was no external preregistration. The collection amendment documents one failed graph. The two-key ranking and overlap analyses followed inspection of the main result. We compared exact dates after seeing both writers (Appendix M). We keep all development runs separate.
]
