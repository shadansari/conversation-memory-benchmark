#import "theme.typ": *
#let d = json("evidence.json").note_positions
#let proposed(text,phase,m,k) = {
  let r = phase.readers.at(m)
  let x = r.citation.at(k)
  let y = r.exact.at(k)
  let pair(c) = [#c.before → #c.after]
  (text,phase.n,k,pair(x.latest),pair(x.named),pair(y.latest),pair(y.named))
}
#let sides(text,phase,m) = {
  let r = phase.readers.at(m)
  let pair(k) = [#k.before → #k.after]
  let shift(k) = [#k.loss / #k.gain / #k.open]
  (text,pair(r.citation.four),shift(r.citation.four),pair(r.citation.two),shift(r.citation.two),
    pair(r.exact.two),shift(r.exact.two))
}
#chapter([Appendix X   /   Following a note across two positions],[Both questions point to the same report])
#columns(2)[
  == Return to the gate chime
  Give Ilia’s bronze report the later date. Ask what the last person to write said. With the bronze note above the copper note, Qwen replied “copper” and cited Ravi. Reverse the notes. Qwen replied “bronze” and cited Ilia. Asked what Ilia said, it gave bronze with Ilia’s citation in both orders.
  #colbreak()
  == Find the note before checking the answer
  Each of two notes must have a different single link and contain the matching word. Find the one tied to the later report. We can place that note first or last without changing either header. Ask about the latest submission or ask for that same person by name. The required answer and source are identical.
]
#v(4pt)
#note(pad:9pt)[
  *What the dates say in this example.* R1 names Ilia, August 17. R2 names Ravi, August 15. The question allows reports received through August 18. Moving the note about bronze changes none of these dates. Only the order of the two notes below that list changes. The same question still requires R1.
]
#v(6pt)
#exhibit(
  ([Reader · wording],[N],[Later],[Latest],[Named],[Cited latest],[Cited named]),
  (proposed([Qwen · original],d.study,"qwen","R1"),proposed([Qwen · original],d.study,"qwen","R2"),
   proposed([Ministral · original],d.study,"ministral","R1"),proposed([Ministral · original],d.study,"ministral","R2"),
   proposed([Qwen · revised],d.wording,"qwen","R1"),proposed([Qwen · revised],d.wording,"qwen","R2"),
   proposed([Ministral · revised],d.wording,"ministral","R1"),proposed([Ministral · revised],d.wording,"ministral","R2")),
  (1.85fr,.4fr,.64fr,.87fr,.89fr,1.15fr,1.22fr),pad:3.4pt,fillrows:(2,3,6,7),
)
#caption([Table X1],[*Required note first → last.* Later gives the label of the more recent source. Latest and Named count correct citations alone. The final two columns also require the right answer. The number of available pairs (N) comes from a screen on the notes, before collecting the replies. The #d.common revised cases also passed this screen originally.])
#columns(2)[
  == What changed with the question?
  With the later note last, both readers cited the right source on every two-note case, in both wordings and for either sender. With that note first, both made mistakes on Latest. Naming the sender restored every missing citation on those displays. A correct source alone could still accompany the wrong value.
  #colbreak()
  == Would “take the last note” explain it?
  That rule matches all four Qwen citations in just three of 34 original pairs. Across all 48, Qwen’s most common pattern was R2 in both date assignments with the original order, then the correct source each time after reversal. This happened in 21 original and 20 rephrased cases.
]
#v(4pt)
#exhibit(
  ([Reader · wording],[All 48],[L / G / ?],[Pairs],[L / G / ?],[Cited pairs],[L / G / ?]),
  (sides([Qwen · original],d.study,"qwen"),sides([Ministral · original],d.study,"ministral"),
   sides([Qwen · revised],d.wording,"qwen"),sides([Ministral · revised],d.wording,"ministral")),
  (1.77fr,.89fr,.93fr,.8fr,.92fr,1.08fr,.94fr),pad:3.5pt,fillrows:(1,3),
)
#caption([Table X2],[*Both names → latest.* The first score requires eight correct responses, one for each sender in all four displays. The second requires four correct responses on Latest. L counts cases passing only the names test. G counts those passing only Latest. A question mark denotes an unresolved pair. Pairs uses only the two-note cases above. Cited pairs also requires exact answers.])
#v(4pt)
#note(pad:8pt)[
  We chose to look at these positions after seeing the original totals in Appendix W, before counting the position breakdown or examining the new rephrased replies. The four answers share a situation. The two wordings share the incident. Rewriting a message can change several properties of the extracted notes. See #raw("docs/receipt-order.md") for all comparisons and the order of analysis.
]
