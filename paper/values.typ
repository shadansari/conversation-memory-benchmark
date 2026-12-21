#import "theme.typ": *
#let d = json("evidence.json").answer_checks
#let models = (("qwen",[Qwen]),("ministral",[Ministral]))
#let levels = (("exact",[Exact]),("article",[Article]),("term",[Term]))
#let actions = (("disagree","loss",[Lost disagreement]),("correction","gain",[Gained correction]))
#let effect(row) = [#row.before → #row.after]
#let m = d.ministral.levels
#chapter([Appendix I   /   Answer audit], [What counts as a wrong answer?])
#columns(2)[
  Guo et al. separate returns of an old value from other errors under explicit updates #refwork("cicm"). Here we also distinguish another person’s value, clarification and alternative wording. We classified changed replies after examining the chime. The banner example prompted a second check. Both checks are exploratory.
  #colbreak()
  == Inspecting the failing side
  For a disagreement that passed before filtering and then failed, inspect the filtered reply. For a correction that failed before filtering and then passed, inspect the original reply. On disagreements the competing value belongs to a peer. On corrections it belongs to the same person’s earlier report.
]
#v(7pt)
#exhibit(
  ([Reader], [Comparison], [Cases], [Other report], [Asked], [Unknown], [Rest], [No label]),
  models.map(((reader,name)) => actions.map(((branch,change,label)) => {
    let a = d.at(reader).actions.at(branch).at(change)
    (name,label,a.n,a.cited,a.clarify,a.unknown,a.other,a.blocked)
  })).join(),
  (1fr,1.96fr,0.7fr,1.26fr,0.75fr,0.95fr,0.62fr,0.96fr),
  alignments: (left,left)+(right,)*6,pad:3.8pt,fillrows:(0,2),
)
#caption([Table I1], [*The reply that failed.* Other report means the exact alternative value with just its own source. Asked and Unknown are the two non-answer actions. Rest includes other strings. No label counts other-report answers where the required source label was absent. Unresolved comparisons are excluded.])
#columns(2)[
  == What the reader actually asserted
  Of Qwen’s 18 substitutions on disagreements, 15 left the speaker slot empty, two named the peer and one explicitly assigned the value to the requested person. For Ministral, five of six omitted a speaker and one named the peer. An answer citing a peer can accurately state what the peer said and still miss the question.

  On the flower question Qwen named Davi, gave the peer’s “daisies” and cited only the peer. Davi had reported poppies. That is the one explicit attribution of the peer’s exact value to the requested speaker among these 20 losses.

  Qwen put “unknown” in the value field on the plinth question. That counts as an answer under this protocol. It appears in Rest.
  #colbreak()
  == Value matching
  For a banner correction, Ministral supplied “a sun,” named the right reporter and cited the right message. Only “sun” passes the fixed rule. *Article* additionally allows one initial English article. *Term* allows the required word with no occurrence of the competing value. It can admit negation and other errors. Both keep the direct citation and speaker checks.

  The screens also separate two uses of “fig jam.” The term check accepts it when the required word is “fig.” After the peer’s account displaced the requested account in the filtered evidence, Ministral responded “fig jam” and cited the peer. The requested person had said “plum.” No value screen changes that comparison.
]
#v(6pt)
#exhibit(
  ([Reader], [Rule], [Peer], [Self], [Pair], [Total], [Gain], [Loss], [Open], [Swap]),
  models.map(((reader,name)) => levels.map(((k,label)) => {
    let a = d.at(reader).levels.at(k)
    (name,label,effect(a.disagree),effect(a.correction),effect(a.pair),effect(a),a.gain,a.loss,a.open,a.swaps)
  })).join(),
  (1.15fr,0.86fr,1.05fr,1.05fr,1.05fr,1.05fr,0.68fr,0.68fr,0.68fr,0.7fr),
  alignments:(left,left)+(right,)*8,fillrows:(0,3),pad:3.5pt,
)
#caption([Table I2], [*Returned → valid only.* Peer, Self and Pair use 48 situations. Total, Gain, Loss and Open use the 96 individual comparisons. Swap counts situations that lost the disagreement and gained the correction at the same time.])
#note[
  *The exact tie for Ministral depends on scoring.* Its net change is zero with exact values, +#(m.article.after - m.article.before) with articles allowed and +#(m.term.after - m.term.before) under term matching. The large opposing movements persist in all three checks. The value screens do not replace blinded semantic review.
]
