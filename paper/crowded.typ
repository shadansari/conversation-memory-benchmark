#import "theme.typ": *
#let d = json("evidence.json").crowded
#let z = d.search
#let answers = d.views
#let c = json("evidence.json").claims.crowded
#let q = c.qwen.changes.returned_to_valid_first.cited
#let m = c.ministral.changes.returned_to_valid_first.cited
#let rank(goal,label,order) = {
  let entry = z.at(goal)
  let r = entry.ranks.at(order)
  let f = r.at("5").literal
  let joint = entry.both.at(order)
  (label,r.at("1").literal.after,f.after,r.at("10").literal.after,f.both,f.gain,f.loss,f.neither,
   r.at("5").label.after,joint.both)
}
#let scores(label,p) = {
  let a = answers.at(p)
  let b = z.coverage.at(p)
  let tests(g) = [#a.qwen.tests.at(g).passed / #a.ministral.tests.at(g).passed]
  (label,b.literal,b.label,[#a.qwen.total.passed / #a.ministral.total.passed],
    tests("disagree_named"),tests("disagree_any"),tests("correction_named"),tests("pair"),tests("goals"),tests("all"))
}
#chapter([Appendix T   /   Longer histories and separate searches], [Which reports fit in five notes?])
#columns(2)[
  == Two incidents on the same day
  Tavi reports an orange flag at a dawn race. A second report says purple. It comes from Tavi or Mina and describes dawn or dusk. A third contributor reports white at dusk. Five messages describe other details. We ask about the dawn flag twice, once limiting reports to Tavi and once allowing anyone. The two searches run separately in alternating order.
  #colbreak()
  == A fresh set of 16 situations
  We built four histories per situation. The two reports of interest appear four messages apart, starting in positions 1 through 4. We dropped the “initial” and “final” prefixes. A third member also contributes and a fourth asks the questions. The deadline includes all eight messages. We fixed this extension after seeing the main graph results.
]
#v(5pt)
#exhibit(
  ([Disagreement · goal], [At 1], [At 5], [All], [Kept], [In], [Out], [Neither], [Label], [Both]),
  (rank("named",[Named · returned],"returned"),rank("named",[Named · active first],"valid_first"),
   rank("named",[Named · active only],"valid_only"),rank("any",[Latest · returned],"returned"),
   rank("any",[Latest · active first],"valid_first"),rank("any",[Latest · active only],"valid_only")),
  (2.34fr,.57fr,.57fr,.49fr,.56fr,.4fr,.48fr,.77fr,.61fr,.57fr),pad:3.05pt,fillrows:(1,4),
)
#caption([Table T1], [*Two independently issued searches per disagreement.* The first three counts require the requested word and link within the first one, five or all returned notes. The next four compare with returned at five. Label requires just the requested citation label at five. Both asks whether this one list, at five, has the linked words for both questions. Each row covers #z.n of 16 planned disagreements.])
#columns(2)[
  == What the limit changed
  Of #z.queries searches, #z.more returned more than five hits and #z.ten reached the ten-hit limit. Moving active notes first pushed #z.named.ranks.valid_first.at("5").literal.loss named answers out of view. Nine also lost their citation label. In the other case the fifth note still linked to Tavi but only mentioned the bank. The orange flag was ninth.
  #colbreak()
  == What the second search changed
  The two questions gave identical rankings in #z.same of #z.n disagreements. On each, both accounts could fit into two of the available slots. Putting active notes first kept the latest linked word in all #z.n latest searches. Only five of those lists still offered both accounts within five notes.
]
#v(4pt)
#exhibit(
  ([Evidence], [Word], [Link], [Answers], [Peer], [Last], [Self], [Pair], [Goals], [All 8]),
  (scores([Returned · 5],"returned"),scores([Active first · 5],"valid_first"),
   scores([Active only · 5],"valid_only"),scores([All hits],"ten"),
   scores([Linked reports],"linked"),scores([All reports],"full")),
  (1.82fr,.54fr,.53fr,.92fr,.6fr,.6fr,.6fr,.56fr,.67fr,.56fr),pad:2.9pt,size:9.4pt,fillrows:(0,5),
)
#caption([Table T2], [*Qwen / Ministral.* Across #z.queries of 128 questions, Word requires the occurrence and its link, Link checks the label, and Answers requires the exact answer and citation. The final columns count situations out of 16. Peer and Self ask for the named speaker after disagreement and correction. Pair requires both. Last asks for the latest submission after disagreement. Goals requires both questions after disagreement. All 8 includes both other-incident controls.])
#columns(2)[
  == One glaze, two questions
  Gus reported amber glaze. Four days later Milo reported green for the same test cup. With the first five notes as returned, both readers gave amber for Gus. On the latest report, Qwen listed both. Ministral asked for clarification. With active notes first, both readers gave green for both questions. Green answers only the second question.
  #colbreak()
  == What the list can tell us
  Under both orders, a note with the latest word and link was available on every latest search. Yet Qwen sometimes listed several reports. Given the complete returned list it did so in #c.qwen.views.ten.any.multiple of #z.n replies. Each included a correct, cited claim. None selected just that report. This prompted a separate test of the instruction to give a single answer.
]
#v(4pt)
#note(pad:8pt)[
  At five, the same change hurt the named question and helped the latest in #q.swaps Qwen and #m.swaps Ministral cases. Of #d.readers.qwen.usage.calls calls per model, all Qwen replies and #d.readers.ministral.usage.format.scored Ministral replies were graded. All #d.readers.qwen.controls.n repeated Qwen responses matched. Linked reports use the authorized originals cited by the first five returned hits. All reports gives all eight originals. We verified the three five-hit selections against the released StaleBench code #refwork("stale"). For all transitions see #raw("docs/crowded.md").
]
