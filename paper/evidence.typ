#import "theme.typ": *
#import "paired.typ": late-evidence
#let d = json("evidence.json")
#let g = d.study
#let p = g.cells.disagree.late
#let q = g.cross.strict
#let main = d.main
#columns(2)[
  = When the first source disappears
  In #p.lost of #g.paired disagreements, filtering removed every hit that carried both the first speaker’s value and its source link. This affected #p.lost of the #p.before.direct searches that initially returned such evidence. Each of the twelve topics contributed one to three losses out of four. All #p.lost affected searches still had other facts after filtering.

  The two initial absences concerned a lift drive and a fossil. The graph preserved the sketch or the report of a fossil, but the inspected first snapshot and returned facts lacked the required drive type or fossil shape.
  #colbreak()
  == Correct answers before the loss
  On the original lists Qwen gave a correct answer and a direct citation in #p.cited_lost of the #p.lost affected cases. In #main.lost_cited_and_no_label of those #p.cited_lost the filter then removed the only possible citation label. This rules out the same success under the new presentation, even if a reader could infer the answer.

  In four losses another fact retained the link. One remaining fact said Davi surveyed Bell Meadow on August 4. The fact mentioning poppies had ended. A source label by itself says little about what a reader can infer from the text.
]
#v(5pt)
#late-evidence(g)
#caption([Table 4], [*Late questions.* Found and kept count source-linked literals for the required answer before and after filtering. Ended and strict follow the *original* edge under the broad and named transition rules. Path requires the strict edge itself to be returned and the required first value to lose support. The correction targets the new report. Absent counts first snapshots missing the original linked value.])
#columns(2)[
  == Following the same edge
  Every disagreement loss involved an end at the second receipt. In #p.strict_path cases an initially named edge passed the strict transition screen, reached search and was then excluded. In #p.cited_strict_path of these, Qwen’s original reply and citation were correct. Two other edges stated a direction or a specimen case material without naming the speaker.

  Requiring both the speaker’s name and source link gives 22 losses among 44 initially named hits. Accepting either a name or a link gives 24 among 46. No initially matching active edge ID disappeared from the snapshots. An end can have consequences even when the text remains retrievable.

  == Paired transitions
  In the #g.paired pairs, strict closure occurred in both branches #q.both times, after correction alone #q.correction_only times and after disagreement alone #q.disagree_only times. Neither branch met the screen in #q.neither cases. Among the #g.complete complete situations, the four counts were 18, 19, 3 and 7. All #g.same_first had matching normalized first snapshots across their five graphs.
  #colbreak()
  == Why the event day matters
  An unrelated report from a *peer* lost support for the original account four times. An unrelated report from the *same speaker* did so 24 times. The latter losses overlap with 13 of the 24 losses after disagreement. The two totals therefore conceal 11 losses unique to each side. The equal counts prompted this comparison. Appendix G gives the four-way patterns and two cases where the reader could no longer distinguish the incidents.

  Only one correction lost its required new value. Arin changed an acorn to an anchor. The new fact's recorded validity began on the event day and ended at the first receipt. The acorn remained active. The reader had initially given the right corrected answer.

  == One missing agreement
  The weather agreement exhausted four attempts at the second write. Each completion reached 4,096 tokens with identical output digests. We preserved the prefix and continued with the next graph. Counting that missing case either way bounds agreement losses at six or seven of 48. All disagreement and correction searches completed.
]
#v(6pt)
#note(pad: 9pt)[
  *A limit on the paired score.* Ordinary Qwen answered and cited #main.ordinary.disagree disagreements and #main.ordinary.correction corrections, with #main.ordinary_pairs joint successes. Twenty disagreements lost the necessary source label. One additional pair lost the correction label. Only #main.both_labels_still_available of #g.paired pairs still permit both citations, regardless of the reader. Appendix D gives the scoring argument.
]
