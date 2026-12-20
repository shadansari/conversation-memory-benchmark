#import "theme.typ": *
#let d = json("evidence.json").first_source
#let labels = (("label_lost", [Word and label lost]), ("only_literal_lost", [Word lost, label kept]),
  ("retained", [Word kept]), ("absent_at_start", [No word at start]))
#let branches = (("disagree", [Disagreement]),("correction", [Correction]))
#let result(r) = [#r.before → #r.after]
#let movement(r) = [+#r.gain / −#r.loss]
#let table-row(branch, name, v) = (branch, name, v.n, v.changed_inputs, v.lost_required,
                                  result(v.qwen), movement(v.qwen), result(v.ministral), movement(v.ministral))
#chapter([Appendix J   /   Where the answers change], [Following one report through both branches])
#columns(2)[
  Suppose a filter removes all references to the first report. The implications depend on who sent the second. For a disagreement this can eliminate the required citation. For a correction the same change can remove a distracting answer. We examined this distinction after seeing the reader results.
  #colbreak()
  == Keeping the reference fixed
  Table J1 follows the *first* report, including on corrections. A word is available when a single hit contains the first value and links to that report. A label remains if any displayed hit links to the report, even if it describes something else.
]
#v(6pt)
#exhibit(
  ([Branch], [First report], [N], [New], [Lost], [Qwen], [+/−], [Ministral], [+/−]),
  branches.map(((b, label)) => labels.map(((k, name)) => table-row(label,name,d.at(b).at(k)))).join(),
  (1.5fr,2.02fr,0.41fr,0.6fr,0.55fr,0.87fr,0.8fr,0.92fr,0.8fr),
  alignments:(left,left)+(right,)*7,pad:3.4pt,size:9.5pt,fillrows:(0,4),
)
#caption([Table J1], [*Returned → valid only, exact cited answers.* New counts changed requests. Lost counts lost labels for the #emph[required] report, which is the second one on corrections. Each reader’s next column shows gains and losses among graded comparisons. One of Qwen’s four successes in row two became ungraded.])
#columns(2)[
  == What the controls resolve
  The filter changed precisely the 24 disagreement requests that lost a linked word. In the remaining 24, the two views gave identical requests and shared a single call within this run. Equal grades there cannot establish robustness to removing unrelated facts while retaining the word.

  #colbreak()
  On corrections, the 37 cases in which the first word and label disappeared account for 18 of Ministral’s 20 gains, and also one loss. Every one of those 37 still permitted the required citation. One other case lost the second label while keeping the first linked word. That was Qwen’s one lost correction.
]
#v(4pt)
#note(pad:10pt)[
  #smallcap([Which comparisons underwent the same change?],color:ocean)
  #v(4pt)
  We identified #d.matched.n situations in which both branches started with matching normalized first snapshots. Both lists initially showed each report’s value linked to its source. Both lost the first label and kept the second linked value after filtering. The restriction uses no reader outcomes. The choice to examine this subset followed inspection of those outcomes.
]
#v(7pt)
#exhibit(
  ([Subset], [Branch], [N], [New], [Lost], [Qwen], [+/−], [Ministral], [+/−]),
  (("matched",[Same change]),("remainder",[Remaining])).map(((key, name)) =>
      branches.map(((b, label)) => table-row(name,label,d.at(key).at(b)))).join(),
  (1.5fr,1.8fr,0.45fr,0.6fr,0.55fr,0.88fr,0.86fr,0.94fr,0.86fr),
  alignments:(left,left)+(right,)*7,pad:3.7pt,fillrows:(0,1),
)
#caption([Table J2], [*The same source change in both branches.* Columns follow Table J1. The two subsets partition all 48 situations. Losing the first report closes off a successful disagreement response under the proof rule. It does not guarantee a successful correction.])
#columns(2)[
  == Within a single situation
  In the first subset, Ministral lost the disagreement and gained the correction in #d.matched.swaps.ministral situations. Qwen did so in #d.matched.swaps.qwen. In the remaining #d.remainder.n situations the counts were #d.remainder.swaps.ministral and #d.remainder.swaps.qwen. A loss or gain requires two graded responses.
  #colbreak()
  == What changed together
  The filter can delete a sentence, remove a name, shorten a list and reassign a surviving label at once. The subset also depends on what the graph retrieved. These comparisons cannot isolate a causal effect of label availability on what the reader said.
]
