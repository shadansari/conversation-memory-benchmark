#import "theme.typ": *
#let z = json("evidence.json").positions
#let a = z.study.readers
#let b = z.wording.readers
#let m = a.ministral
#let w = b.ministral
#let triplet(r,k) = {
  let h = r.shifts.hide.at(k)
  let d = r.shifts.remove.at(k)
  [#h.before / #h.after / #d.after]
}
#let stats(label,r) = (label,triplet(r,"disagree"),triplet(r,"correction"),triplet(r,"pooled"),triplet(r,"pair"),
   [#r.shifts.hide.swaps / #r.shifts.remove.swaps], [#r.shifts.hide.pooled.open / #r.shifts.remove.pooled.open])
#let opposite(label,r) = {
  let x = r.opposite.disagree
  let y = r.opposite.correction
  (label, x.n, [#x.before → #x.after],x.loss,x.open,y.n,[#y.before → #y.after],y.gain,y.open)
}
#chapter([Appendix R   /   Presentation control], [Is losing the citation label the whole problem?])
#columns(2)[
  Removing a note can make an answer impossible to cite. It also shortens the list and can change a reference number. Jiang et al. show the importance of controlling the presentation #refwork("jiang"). Shen uses restored evidence to distinguish two failure stages #refwork("restore"). We tested a more limited change on each list the search had returned.
  #colbreak()
  == Keep every label
  Leave each message header, source label, link and list position intact. Replace the text of each note that would have disappeared with “The reporter submitted an account.” Keep every other word. The same model now has a way to cite the first report, even if the text no longer tells it what that person said.
]
#v(6pt)
#exhibit(
  ([Reader · text],[Disagree],[Correction],[Total],[Both],[Swaps],[Open]),
  (stats([Q · original],a.qwen),stats([M · original],m),
   stats([Q · rephrased],b.qwen),stats([M · rephrased],w)),
  (1.32fr,1.08fr,1.05fr,1fr,1fr,0.7fr,0.62fr),pad:3.8pt,fillrows:(1,3),
)
#caption([Table R1], [*Returned / masked / removed.* Qwen and Ministral face all 48 late pairs. The first two columns count successes on disagreements and corrections. Total counts individual answers out of 96. Both requires both answers in a pair. The last two columns show masked / removed cases with a disagreement loss and correction gain in the same story, then ungraded individual answers.])
#columns(2)[
  == Which answers fell together?
  On the original reports, Ministral lost the same #m.overlap.disagree.losses disagreements with both interventions. It gained #m.shifts.hide.correction.gain corrections and lost #m.shifts.hide.correction.loss under masking. Every one of the #m.overlap.correction.gains gains under deletion also occurred under masking.

  On the new wording every one of the #w.overlap.disagree.losses masked disagreement losses and #w.overlap.correction.gains correction gains recurred on deletion. Deleting also cost the *tune* disagreement and rescued the *tracks* correction. The extra changes left the total the same and reduced the number of successful pairs by one.
  #colbreak()
  == Did keeping a label rescue an answer?
  In #m.lost.all.n original and #w.lost.all.n rephrased disagreements, removal eliminated a linked word and the required label. Masking kept the label. No evidence text in those cases still contained the word. Neither AI earned a cited pass in either set.

  On those masked questions, Ministral asked for clarification #m.lost.all.actions.clarify and #w.lost.all.actions.clarify times respectively. Qwen attempted answers, including #a.qwen.lost.all.open and #b.qwen.lost.all.open blank values. A blank stays ungraded. Equal pass counts can hide different responses.
]
#v(6pt)
#exhibit(
  ([Reader · text],[D n],[D passes],[Loss],[Open],[C n],[C passes],[Gain],[Open]),
  (opposite([Q · original],a.qwen),opposite([M · original],m),
   opposite([Q · rephrased],b.qwen),opposite([M · rephrased],w)),
  (1.42fr,.48fr,.96fr,.54fr,.59fr,.48fr,.94fr,.55fr,.57fr),pad:3.6pt,fillrows:(1,3),
)
#caption([Table R2], [*Two notes, one hidden.* Show the ended note’s text alone → show the retained note’s text alone. Both positions and headers stay. The two subsets contain different situations. D is disagreement and C is correction. Only the ended text carried the linked answer on D. Only the retained text carried it on C. Losses and gains include scored changes only.])
#columns(2)[
  == What changed for Ilia?
  In the original disagreement, deleting the bronze note made Qwen answer *copper* and cite Ravi. With all labels kept but the bronze text hidden, Qwen instead said *unknown* with no citation. Both fail. Only one passes along somebody else’s claim as Ilia’s answer.
  #colbreak()
  == Which answer wins with one note?
  With only the bronze text in view, both readers answered *bronze* in both versions. With just the copper text, both said *copper* after the correction. After disagreement Qwen said *unknown* and Ministral asked for clarification.
]
#v(5pt)
#note(pad:9pt)[
  *Repeated controls.* Each reader repeated 192 returned and removed presentations per wording. All replies and grades matched the earlier experiment. Each model used #z.study.calls distinct calls for #z.study.presentations original presentations and #z.wording.calls calls for #z.wording.presentations rephrased presentations. Matching requests share calls. In #z.study.unchanged and #z.wording.unchanged questions respectively, there was no text to mask.

  *Limits.* This comparison was planned after the original results. It rules out a change in citation labels as a necessary condition for these losses. A placeholder changes the information, wording and token count. The observations cannot isolate the effect of any particular word or establish what the reader relied on.
]
