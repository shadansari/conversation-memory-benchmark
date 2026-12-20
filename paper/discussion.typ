#import "theme.typ": *
#columns(2)[
  = What changes for an evaluator?
  == Validity depends on the question
  Temporal databases distinguish when a proposition holds from when the database records it #refwork("clocks"). Zep’s graph architecture represents time on facts #refwork("zep"). A log’s receipt time is an application attribute. An event on August 4 can be reported on the 15th and queried on the 20th. Neither database insertion time nor the event date by itself answers which reports were available through the 16th.

  The design asks for testimony. Two people can disagree about the same object without either retracting a statement. A system can reasonably update a single world-state relationship after that disagreement. It can then serve an unsuitable view to an application reconstructing one person’s report. The observation alone does not establish an error in the storage library.

  == Closest empirical comparisons
  StaleBench tested current values on changing fact streams. Its Table 20 compares Graphiti search with reranking valid edges first and dropping invalidated edges. Reader outcomes there compare the returned and valid-first arms. Graphiti 0.29.2, FalkorDB, the model and the retrieval budget differ from our setup #refwork("stale"). Our comparison asks when an ended report remains necessary. It measures both reordering and exclusion at the reader. Niksarli and Baheti report lower temporal recall after filtering a candidate pool in a different system #refwork("timeline"). Both mechanisms have precedent. Our question is which speaker can change the required answer.

  Deng and Sinchaisri show how incorrect revision keys can lose current values before generation #refwork("state"). Rahbar inspects stores and answers under matched changes in speaker-relative references #refwork("rahbar"). Here the speakers refer to the same object. Merging object identities can be appropriate while merging their testimony loses a necessary distinction.

  == Existing benchmarks
  LongMemEval and LoCoMo probe long histories, updates or temporal reasoning #refwork("long","locomo"). GroupMemBench studies speaker-grounded beliefs, while TrackMem accounts for per-speaker histories #refwork("group","track"). MemConflict and TANGLE examine contextual conflicts and cases lacking a single resolution #refwork("conflict","tangle"). Our named-reporter query has one answer under a stated log contract even when the underlying event is unresolved.
  #colbreak()
  MemOps evaluates memory operations, MemShift distinguishes detection from repair, and MemTrace follows related questions about the same knowledge #refwork("ops","shift","trace"). Our unit joins a graph transition, a fixed retrieved list and contrasting answers under a one-sender change. RECON studies cascading invalidations in longer cases #refwork("recon"). DISCERN preserves competing versions for later resolution #refwork("discern"). SpeakerMem-R1 and evidence-grounded multi-actor memory track multiple speakers #refwork("speaker","eg"). PERSIST studies voice identity #refwork("persist"). Here the sender is given.

  == Implications for maintainers
  Start with the question that the application promises to answer. For an account attributed to one person, retain a path back to authorized messages, the sender, time of receipt and incident. Compare a policy change on *both* corrections and independent accounts. Check for an alternate source before concluding that an ended relationship made an answer impossible.

  Where the user requests a single current state, a different contract may be appropriate. A benchmark that reports only a pooled average can hide the difference. Show matched gains, regressions and repeated inputs. Appendix C illustrates how a word comparison passes every critical pair.

  == Limits of the evidence
  These English situations share a template, calendar, source convention and authoring process. They are deliberately small, with explicit report dates and unusually accessible speaker names. The source lookup exploits those features. Neither the item count nor the number of model requests supports extrapolation to production traffic. We report observed counts without population confidence intervals or significance claims.

  A first value in a hit can be quoted, paraphrased, misattributed or tied to an object rather than a person. A surviving node summary or lower-ranked hit can provide context that this edge audit misses. Co-occurrence with an answer cannot establish what the model used. We make no claim that the guard infers causes or that every loss is a deletion.

  Independent writers should next test concealed scenarios with indirect corrections, same-day incidents, ambiguous references and distractors. Two reviewers should separately judge whether the disputed edges actually assert what a person reported.
]

#v(9pt)
#note(pad: 10pt)[
  #smallcap([Status of the follow-up], color: ocean)
  #v(3pt)
  The larger study was designed after the first histories and the close reading of StaleBench. Its inputs and endpoint were recorded in version control before the new graphs were built. There is no external preregistration. During collection the second write in one agreement case exhausted four generation attempts. The collection amendment retains the evidence for this failure. No result from a partially collected graph is included in the empirical tables. Table 2 uses only selection rules on the fixed input text.
]
