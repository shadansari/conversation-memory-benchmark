#import "theme.typ": *
#let d = json("evidence.json").populations
#let w = json("evidence.json").mix.complete.ministral.exact
#let o = json("evidence.json").omissions
#let f = o.common.ministral
#let p = d.complete
#let q = p.readers.qwen
#let m = p.readers.ministral
#let moving(r) = [#r.before → #r.after]
#let screen(v) = [#v.lost / #v.before]
#let grades = (("exact",[Exact]),("article",[Article]),("term",[Term]))
#chapter([Appendix K   /   Denominators and case mix], [What depends on the inclusion rule?])
#columns(2)[
  The local plan distinguishes a primary graph diagnostic on all 48 disagreements and a matched analysis on complete five-branch situations. One agreement failed. The subsequent collection amendment retained observed pairs and called for both denominators. Earlier drafts emphasized the 48 pairs. Here we give the planned reader analysis first.
  #colbreak()
  The weather situation belongs in the graph count. Both critical searches ran. It lost the first speaker’s linked word after disagreement. The same loss occurs in #p.lost of 47 complete situations. For Ministral, weather adds one pass on the original disagreement and none on the other three question and policy combinations.
]
#v(5pt)
#exhibit(
  ([Topic], [N], [Linked], [Named], [Either], [Strict], [Complete], [Qwen pair], [Ministral pair]),
  d.topics.pairs().map(((k,t)) => {
    (k,t.n,screen(t.direct),screen(t.named),screen(t.either),t.strict,t.complete,moving(t.qwen),moving(t.ministral))
  }), (1.49fr,0.4fr,0.82fr,0.8fr,0.75fr,0.71fr,1.01fr,1.02fr,1.29fr),
  pad:3.1pt,size:9.5pt,fillrows:(6,),
)
#caption([Table K1], [*Each topic has four scheduled situations.* For a disagreement the first three fractions give losses / initially retrieved. Linked requires a literal and its report link, Named also requires the name, and Either requires the literal and at least one of link or name. Strict counts the earlier edge ending at the second receipt under the strict screen. Pair gives joint cited passes before → after filtering among complete situations only.])
#columns(2)[
  == Sensitivity to topic
  After reading Goyal’s concentration analysis #refwork("goyal") we dropped each topic in turn. Across these 12 omissions Ministral lost #calc.abs(f.disagree.high)–#calc.abs(f.disagree.low) disagreement passes and gained #f.correction.low–#f.correction.high corrections on net. The total changed by #f.pooled.low–#f.pooled.high. At least #f.swaps.low paired reversals remained. These subsets overlap.
  #colbreak()
  == Sensitivity to the grader
  Appendix I describes the two additional value rules. Table K2 keeps the citation and attribution checks. Removing the incomplete situation shifts the exact tie for Ministral to a one-answer gain. For either set of cases and across all three rules, filtering helps its corrections and harms its disagreements.
]
#v(6pt)
#exhibit(
  ([Reader], [Rule], [Peer], [Self], [Pair], [Total], [Gain], [Loss], [Open], [Swap]),
  ((q,[Qwen]),(m,[Ministral])).map(((reader, name)) => grades.map(((k,label)) => {
    let a = reader.at(k)
    let v = a.pooled
    (name,label,moving(a.disagree),moving(a.correction),moving(a.pair),moving(v),v.gain,v.loss,v.open,a.swaps)
  })).join(),
  (1.15fr,0.86fr,1.05fr,1.05fr,1.05fr,1.05fr,0.68fr,0.68fr,0.7fr,0.7fr),
  alignments:(left,left)+(right,)*8,fillrows:(0,3),pad:3.5pt,
)
#caption([Table K2], [*Only the 47 complete situations.* Total, Gain, Loss and Open use 94 questions. The remaining columns use 47 situations. Swap counts a lost disagreement and a gained correction in the same situation.])
#note[
  *Weight the two questions differently.* Following Jung et al. #refwork("mix"), our offline figure varies the weight on disagreement. Write $p$ for its share. With the same 47 situations, the change in Ministral’s cited pass rate is $(19(1-p) - 18p)/47$. The two policies tie at $p = 19/37$. Giving disagreement one quarter of the weight yields a gain of #w.changes.at("25").change percentage points. Giving it three quarters costs #calc.abs(w.changes.at("75").change) points. These are hypothetical weights chosen after seeing the results. No grade changes.
]
