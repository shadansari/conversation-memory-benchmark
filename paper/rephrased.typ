#import "theme.typ": *
#let d = json("evidence.json")
#let w = d.wording
#let m = w.cross.ministral.groups.paired
#let ma = w.checks.ministral.actions.disagree.loss
#let qa = w.checks.qwen.actions.disagree.loss
#let revised = m.versions.wording
#let pair(x) = [#x.before → #x.after]
#let policies = (
  ("returned", [Returned]), ("valid_first", [Valid first]), ("valid_only", [Valid only]),
  ("received", [Received]), ("guarded", [Guarded]), ("full", [All originals]),
  ("name", [Name]), ("name_day", [Name and day]),
)
#let row(label,k) = {
  let q = w.matched.qwen.policies.at(k)
  let r = w.matched.ministral.policies.at(k)
  let a = w.comparison.readers.qwen.at(k)
  let b = w.comparison.readers.ministral.at(k)
  (label, q.ceiling.pair, q.pair, q.late, q.all, r.pair, r.late, r.all,
   pair(a.pair_complete),pair(b.pair_complete))
}
#let detail(label,y) = {
  let x = y.pooled
  (label, pair(y.disagree),pair(y.correction),pair(x),x.gain,x.loss,x.open,y.swaps,y.blocked)
}
#chapter([Appendix P   /   Rephrased answers], [How wording affects the two readers])
#columns(2)[
  The original 48 observed pairs gave Ministral an equal total under the two views. After seeing that result, we specified three checks before the second wording ran. Do the branch changes recur, which situations change in both directions, and how much depends on citation grading?
  #colbreak()
  Each reader received 3,840 presentations through 1,488 fresh calls. On these 48 rephrased pairs, filtering cost Ministral #revised.disagree.loss disagreement passes and gained #revised.correction.gain corrections. It lost the disagreement and gained the correction in #revised.swaps of the same situations.
]
#v(6pt)
#exhibit(
  ([Reader and text], [Disagree], [Self], [Total], [Gain], [Loss], [Open], [Swap], [Blocked]),
  (detail([Ministral, orig.],m.versions.study),detail([Ministral, new],revised),
   detail([Qwen, orig.],w.cross.qwen.groups.paired.versions.study),
   detail([Qwen, new],w.cross.qwen.groups.paired.versions.wording)),
  (1.38fr,0.96fr,0.95fr,0.88fr,0.53fr,0.52fr,0.53fr,0.54fr,0.75fr),pad:4pt,fillrows:(1,3),
)
#caption([Table P1], [*Returned → valid only.* Disagree and Self count late disagreements and self-corrections with the right value and its direct citation. Total, Gain, Loss and Open cover 96 questions. Swap counts the same situation losing a disagreement and gaining a correction. Blocked counts swaps in which the disagreement lost its required citation label.])
#columns(2)[
  == Do the same items change?
  For Ministral, #m.both swaps recurred. In #m.blocked_both the required label disappeared in both runs. Another #m.original_only swaps occurred only in the first run and #m.revised_only only after rephrasing. Excluding *soundcheck* leaves these counts unchanged. In *tune*, one of the other two repeated swaps, Ministral asked for clarification on the rephrased disagreement even though the right label and word survived.

  Qwen’s two swaps involve different situations. The original *roof* response and rephrased *bloom* response were ungraded after filtering. They remain outside the definitive overlap counts.
  #colbreak()
  == Which conclusions survive?
  On the 47 complete cases common to both runs, Ministral goes from 52 to 46 successes out of 94 on the new text. The filter breaks even at a disagreement weight of #w.mix.common_complete.ministral.exact.tie, compared with #d.mix.complete.ministral.exact.tie originally. At equal weights the sign of its change differed between runs.

  In both runs, every passing visible answer on these two late branches also passed the direct citation and linked word checks across all eight views. The ambiguity in *tune* shows why agreement with a mechanical test cannot establish fidelity.
]
#v(6pt)
#exhibit(
  ([View],[Limit],[Q pair],[Five],[Ten],[M pair],[Five],[Ten],[Q · 47],[M · 47]),
  policies.map(((key,label)) => row(label,key)),
  (1.27fr,0.52fr,0.64fr,0.5fr,0.45fr,0.69fr,0.48fr,0.48fr,1.08fr,1.08fr),pad:3.6pt,fillrows:(0,2),
)
#caption([Table P2], [*Rephrased cases out of 48, then the intersection of 47.* Limit is the ceiling for the two late answers with citations. For Qwen and Ministral, Pair, Five and Ten require both questions, all late questions and all questions. The two right columns compare the number passing a pair under original → rephrased text, keeping only the common 47.])
#note(pad:8pt)[
  *What replaced a correct answer?* In #ma.clarify of its #ma.n scored disagreement losses, Ministral asked for clarification. In #qa.cited of its #qa.n losses, Qwen supplied the second report’s value with its citation. These outcomes receive the same grade but give a user very different information.

  *Formats.* Qwen produced two ungraded replies among the 1,488 calls. Ministral produced nine. Only one affected the rephrased late pair under the main two policies. The complete rephrased set includes the weather agreement that failed on the original schedule.
]
