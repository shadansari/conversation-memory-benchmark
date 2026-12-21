#import "reading.typ": *
#let a = e.populations.complete
#let m = a.readers.ministral.exact
#let q = a.readers.qwen.exact
#let row(title,x) = (title,x.n,x.before,x.after,points(x))
= Did the filter make the answers better?

For each situation we asked the same question twice, once after a disagreement and once after a correction. We gave the AI credit only when it supplied the right answer *and* pointed to the right message. We compared two ways of answering. One used all the notes the search found. The other used only those that passed the filter.

We also tried three more versions of each story. The speakers agreed in one version. In the other two, they described different events. One agreement failed to save. All 48 disagreements were available for the count on page 2. For the answer comparison we followed our plan and used the #a.n situations where all five versions ran.

== What happened to Ministral
#exhibit(
  ([Question], [Asked], [Right before], [Right after], [Change]),
  (row([Disagreement], m.disagree),row([Correction],m.correction),row([Total],m.pooled)),
  (1.4fr,0.68fr,1.12fr,1.02fr,0.83fr),size:12pt,pad:6pt,fillrows:(2,),strong:(2,),
)
#shortcap([Figure 3.],[The same #m.pooled.n questions before and after filtering. The top two rows differ only in who sent the second message. Each number under “Right” counts correct answers with the required citation.])

The total shows a gain of one. The rows tell us which questions got harder. Ministral got *#m.disagree.loss fewer disagreements right*. On corrections, #m.correction.gain answers improved and one got worse, a net gain of #(m.correction.gain - m.correction.loss).

#aside[
  *The score moved by one. The outcome changed on #(m.pooled.gain+m.pooled.loss) questions.* In #m.swaps stories the same switch helped with the correction and hurt with the disagreement. The chime was one of them.
]

== What would someone using the assistant see?
Before filtering, Ministral answered “bronze” in both versions of the chime story. After filtering, it asked for clarification when Ravi disagreed. When Ilia corrected the earlier report, it answered “copper.”

== Did the other AI do the same thing?
Qwen also struggled with disagreements. Its correct answers fell from #q.disagree.before to #q.disagree.after. It gained just one correction overall, from #q.correction.before to #q.correction.after. One reply after filtering was too incomplete to grade. We kept it in the total and gave it no credit.

Another way to judge the system is to insist that it handle both versions of a story correctly. Qwen went from #q.pair.before such stories to #q.pair.after out of #a.n. Ministral went from #m.pair.before to #m.pair.after. It started getting both answers right in #m.pair.gain stories and stopped doing so in #m.pair.loss others.
