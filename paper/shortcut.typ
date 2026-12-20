#import "theme.typ": *
#let s = json("evidence.json").shortcut
#let line(k, label) = {
  let r = s.at(k)
  (label, r.early, r.late, r.visible, r.pair, r.all_late, r.all_ten)
}
#chapter([Appendix C    /    Task validity], [A shortcut that passes every critical pair])
#columns(2)[
  Contrast sets and behavioral testing use small changes to reveal what aggregated accuracy hides #refwork("contrast","checklist"). We also tried to defeat our own test. A deterministic text adapter has no model, private field, labeled condition or vocabulary of answers. It uses the wording pattern shared by our synthetic messages.

  Discard the first sentence about initial or final status. Compare the remaining alphabetic words by position, ignoring numbers. If exactly one word differs, copy it from the selected report and cite that report. Otherwise decline. The agreement branch has no such difference.
  #colbreak()
  The rule for selecting a report can be very simple. Try the first timely report, then the latest timely report from the named contributor, then also match the incident day. We apply each rule separately. In all three cases, the word comparison can see both messages even if the requested deadline precedes the second.

  We repeat the third rule with the receipt boundary applied *before* comparing the text. All four algorithms receive the same complete logs. All comparisons use 240 new adapter processes and exactly 480 questions per algorithm.
]
#v(7pt)
#note(color: pale, pad: 10pt)[
  #smallcap([Through August 16   /   The chime at Fernwick fair], color: ocean)
  #v(6pt)
  #grid(columns: (118pt, 1fr), row-gutter: 4pt,
    text(fill: muted)[First · Aug 15 · Ilia], [I noted that the gate chime at the Fernwick fair on August 4 was made of #text(fill: ocean, weight: "bold")[bronze].],
    text(fill: muted)[Second · Aug 17 · Ravi], [I noted that the gate chime at the Fernwick fair on August 4 was made of #text(fill: rust, weight: "bold")[copper].])
  #v(5pt)
  The adapter uses the later message to find the changed word, then returns *bronze* and cites only Ilia. With the later message withheld, it has no comparison and declines. A timely direct citation is compatible with dependence on a later report.
]
#v(6pt)
#exhibit(
  ([Control], [Early / 240], [Late / 240], [All / 480], [Pair / 48], [Five / 48], [Ten / 48]),
  (
    line("first", [Difference · first]),
    line("name", [Difference · latest by name]),
    line("day", [Difference · name and day]),
    line("prefix", [Name and day · timely text only]),
    line("current", [Typed · ignore deadline]),
    line("ledger", [Typed · ledger]),
  ), (2.61fr, 1fr, 1fr, 0.9fr, 0.86fr, 0.85fr, 0.86fr), pad: 3.8pt, size: 9.6pt, fillrows: (2,3),
)
#caption([Table C1], [*Correct answers with direct citations.* The first four rows operate on text. The last two receive typed facts, events and revision links. “Pair” requires the late disagreement and correction. “Five” adds the three remaining late branches. “Ten” requires every branch at both deadlines. All entries include failed and unresolved cases. The word comparison was devised after inspection of the templates. All six controls are separate from the primary experiment.])
#columns(2)[
  == A tie hides opposite results
  The first two text policies each pass 336 questions. One misses all 48 late corrections. The other passes every critical pair but misses all 48 cases where the speaker next reports on another day. The typed rule that ignores the deadline passes every late question. Its 432 successes leave it without a single ten-question success.

  == A correct citation can hide a dependency
  The name-and-day comparison cites only timely sources on all 384 successes. Half of them require the later text. Restricting the comparison to timely text takes away all 192 early successes and leaves every late answer unchanged.
  #colbreak()
  Wallat et al. distinguish whether a source supports an answer from whether a system relied on it #refwork("attribution"). Here the cited source really is used. A second, uncited and later source is also necessary to the procedure. We can inspect that dependency directly in the adapter. The result establishes no equivalent internal behavior in a neural reader.

  The question is retrospective. All messages are authorized. A requirement to reconstruct a report from an earlier prefix alone would be a stronger contract. This demonstration motivates checking that distinction explicitly and testing independently phrased accounts in future studies.
]
