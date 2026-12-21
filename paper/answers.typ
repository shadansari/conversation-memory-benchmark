#import "reading.typ": *
#let a = e.populations.complete
#let m = a.readers.ministral.exact
#let q = a.readers.qwen.exact
#let drop = e.omissions.common.ministral
#let row(title,x) = (title,x.n,x.before,x.after,points(x))
= Did the filter make the answers better?

We asked the same question after a disagreement and after a correction. Each AI saw either all the notes the search found or just those that passed the filter. To get credit it had to answer correctly *and* cite the right message.

We also tried three more versions of each story. The speakers agreed in one version. In the other two, they described different events. One agreement failed to save. All 48 disagreements were available for the count on page 2. For the answer comparison we followed our plan and used the #a.n situations where all five versions ran.

== What happened to Ministral
#exhibit(
  ([Question], [Asked], [Right before], [Right after], [Change]),
  (row([Disagreement], m.disagree),row([Correction],m.correction),row([Total],m.pooled)),
  (1.4fr,0.68fr,1.12fr,1.02fr,0.83fr),size:12pt,pad:6pt,fillrows:(2,),strong:(2,),
)
#shortcap([Figure 3.],[The same #m.pooled.n questions before and after filtering. The top two rows differ only in who sent the second message. Each number under “Right” counts correct answers with the required citation.])

Goyal showed how gains can hide losses when a memory system mixes up speakers #citework("goyal"). Here we supplied the speakers’ identities. Ministral lost #m.disagree.loss disagreement answers. On corrections, #m.correction.gain answers improved and one got worse.

#aside[
  *The score moved by one. The outcome changed on #(m.pooled.gain+m.pooled.loss) questions.* In #m.swaps stories the same switch helped with the correction and hurt with the disagreement. The chime was one of them.
]

Could one topic explain this? We removed each of the 12 topics in turn. Every time, Ministral got #calc.abs(drop.disagree.high) to #calc.abs(drop.disagree.low) fewer disagreements right and #drop.correction.low to #drop.correction.high more corrections right.

== What would someone using the assistant see?
Before filtering, Ministral answered “bronze” in both versions of the chime story. After filtering, it asked for clarification when Ravi disagreed. When Ilia corrected the earlier report, it answered “copper.”

== Did the other AI do the same thing?
Qwen also struggled with disagreements. Its correct answers fell from #q.disagree.before to #q.disagree.after. It gained just one correction overall, from #q.correction.before to #q.correction.after. One reply after filtering was too incomplete to grade. We kept it in the total and gave it no credit.

How often did each AI get *both* versions right? Qwen went from #q.pair.before stories to #q.pair.after out of #a.n. Ministral went from #m.pair.before to #m.pair.after, gaining #m.pair.gain stories and losing #m.pair.loss.
