#import "theme.typ": *
#let d = json("evidence.json").receipt
#let q = d.study.readers.qwen
#let m = d.study.readers.ministral
#let q2 = d.wording.readers.qwen
#let m2 = d.wording.readers.ministral
#let counts(label,v) = {
  let a = v.citation
  let e = v.exact
  let counts(t) = {
    let x = a.any.dates.at(t).orders
    [#x.returned.passed / #x.reverse.passed]
  }
  (label,counts("recorded"),counts("swapped"),a.any.four,a.names.four,a.all.four,e.any.four,e.all.four)
}
#let groups(label,v) = {
  let p = v.patterns
  let b = v.pairs
  (label,p.later,p.earlier,p.always_R1,p.always_R2,p.order_only,p.other,p.incomplete,
    b.first_displayed,b.last_displayed)
}
#chapter([Appendix W   /   Receipt time and display order], [Which report arrived last?])
#columns(2)[
  == A change that matters only for one question
  Arin describes a slate roof and Ada describes tile. Exchange their receipt dates. The answer about who reported last should switch. The answer about either person by name should stay the same. Now reverse the order of the notes without changing a date. All three answers should stay the same.
  #colbreak()
  == A test drawn from earlier work
  Oh et al. exchange collection dates with the right revision held fixed #refwork("receipt"). Position effects can vary with the model #refwork("needles"). Hu and Ramachandran vary date, position, authority and label #refwork("trust"). Park et al. change a conflicting record’s date under a fixed priority rule #refwork("served"). Here only one question requires a change.
]
#v(5pt)
#exhibit(
  ([Reader · text],[Recorded],[Swapped],[Any],[Names],[All],[Exact Any],[Exact all]),
  (counts([Q · original],q),counts([M · original],m),counts([Q · rephrased],q2),counts([M · rephrased],m2)),
  (1.5fr,.94fr,.94fr,.54fr,.65fr,.41fr,.96fr,.91fr),pad:3.9pt,fillrows:(1,3),
)
#caption([Table W1], [*Out of 48 disagreements.* Q is Qwen and M is Ministral. R2 arrives later under Recorded, R1 under Swapped. Those columns give correct single citations for Any, in returned / reverse order. The remaining columns require success under *all four* displays. Any asks for the latest report from anyone. Names requires both people’s reports when asked by name. All requires all three questions. The exact tests also require the short answer.])
#columns(2)[
  == How often did the source follow the dates?
  In the recorded order with original dates, each reader cited the latest report 47 times. Qwen did so across all four displays in just 15 stories. The same 15 met the stronger requirement of citing both named authors correctly as well. Ministral followed the date in 33 stories. Two of those failed a named question.
  #colbreak()
  == A control on the names
  After rephrasing, Qwen could cite either person by name throughout all 48 stories, yet it followed the date throughout only 13. That total includes four new successes and excludes six earlier ones. Ministral lost twelve and gained three on the date test. The graph can change with the wording.
]
#v(4pt)
#exhibit(
  ([Reader · text],[Later],[Earlier],[R1],[R2],[Order],[Other],[Open],[First],[Last]),
  (groups([Q · original],q),groups([M · original],m),groups([Q · rephrased],q2),groups([M · rephrased],m2)),
  (1.53fr,.58fr,.67fr,.4fr,.4fr,.61fr,.58fr,.6fr,.53fr,.47fr),pad:3.7pt,fillrows:(1,3),
)
#caption([Table W2], [*Patterns of citations for Any.* The first seven counts partition all 48. A reader could consistently cite the later or earlier receipt, stick with R1 or R2, change only with the order, or follow another pattern. Open means at least one reply lacked a single mapped citation. First and Last count consistent choices of the first or last displayed note when exactly two notes each bore a different link and the corresponding word (#d.study.two original, #d.wording.two rephrased).])
#columns(2)[
  == Current notes first
  With recorded dates, moving active notes first cost each reader four exact cited answers in the original run. With exchanged dates, Qwen gained eleven and Ministral two. We also rephrased the reports. Then current notes first cost seven for Qwen and five for Ministral with the recorded dates. After the swap, it gained thirteen and two. The original list of active notes stayed fixed during each date swap.
  #colbreak()
  == What we changed
  We exchanged only the receipt timestamps and separately changed the note order. We kept names, numbers and the source list fixed. The new dates reached the reader alone. A fresh graph might have produced different notes. In this comparison we cannot distinguish a preference for a label from one for its fixed position in the source list.
]
#v(4pt)
#note(pad:8pt)[
  After Appendix S we planned #d.study.presentations presentations per reader and wording. These took #d.study.calls and #d.wording.calls calls. All 288 controls per reader and wording matched. Blank values from Ministral affected four original and eight rephrased displays. See #raw("docs/receipt-order.md").
]
