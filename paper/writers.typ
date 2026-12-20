#import "theme.typ": *
#import "paired.typ": late-evidence, conditions
#let d = json("evidence.json")
#let w = d.writers.alternate
#let g = w.graph
#let q = d.writers.repeat.graph
#let x = g.cells.disagree.late
#let rep = q.cells.disagree.late
#let r = w.ranking.coverage.valid_first
#chapter([Appendix L    /    Changing the writer], [Who writes the memory notes matters])
#columns(2)[
  In the main experiment, both readers answered from graphs written with Qwen. Here we rebuild the graphs with Ministral. We hold the messages, graph implementation, instructions, search and evidence rules fixed. This changes the writing model, tokenizer and chat template. No reader answers these questions. We planned this test before the main run.
  #colbreak()
  One of the #g.planned graphs failed. The failed history concerned the original speaker and another day at a specimen display. Four attempts at the second write produced identical output digests at the 8,192-token limit. The response could not be parsed. The run logged #g.resources.failed.n calls on this graph and #g.resources.complete.n on the #g.observed complete ones. Both critical branches completed for all #g.paired situations.
]
#v(6pt)
#late-evidence(g)
#caption([Table L1], [*Ministral writes the graph.* As in Table 4, Found, Kept and Lost track the required report. Strict follows the first report even after a correction. The last row permits 30 to 31 losses of 48. All initial absences involved the soup.])
#columns(2)[
  == Fewer losses on disagreements
  The interval rule lost #x.lost of #x.before.direct initially linked values on disagreements. Each end coincided with the second receipt. In #x.loss_kind.lost_both the source label also disappeared. In #x.loss_kind.lost_value another fact retained it. Requiring the speaker name gives #g.cells.disagree.losses.named losses of #x.before.named. Allowing the name or the link gives #g.cells.disagree.losses.either of #x.before.either.
  #colbreak()
  Both critical searches provided their required linked values in #g.cross.before.both situations before filtering and #g.cross.after.both after, compared with #d.study.cross.before.both and #d.study.cross.after.both for Qwen. Only the drive type was lost on disagreement with Ministral alone. It never appeared with the required link in Qwen’s unfiltered list. Among the #w.overlap.disagree.supported disagreements with support in both searches, Qwen lost 24 and Ministral six.
]
#v(6pt)
#exhibit(
  ([Second message], [Common], [Both lose], [Qwen only], [Ministral only], [Neither], [Found by both]),
  conditions.map(((k,label))=>{
    let z = w.comparison.at(k)
    let p = z.loss
    (label,z.n,p.both,p.first_only,p.second_only,p.neither,w.overlap.at(k).supported)
  }), (1.7fr,0.94fr,0.93fr,1.03fr,1.22fr,0.76fr,1.34fr),fillrows:(1,3),pad:3.5pt,
)
#caption([Table L2], [*Did the same cases lose support?* Common counts observations with both writers. Initially missing evidence cannot become a loss. Found by both counts lists where a loss was possible on either side. Neither includes cases where one or both writers never provided support.])
#columns(2)[
  == Rank one did not generalize
  With the second writer, moving active facts first preserved both totals. The named target stayed at #r.named1.before of 48 with #r.named1.gains gains and #r.named1.losses losses. The latest submission stayed at #r.latest1.before with #r.latest1.gains gains and #r.latest1.losses losses. There were only #w.ranking.swaps direct exchanges favoring the latest report. At five, both orderings covered both targets on 47 lists. Filtering left 38. The published selections agreed with our late interval rule on all 239 lists. Applying the five-hit cap changed three of the 96 critical unfiltered presentations.

  In four situations the unfiltered reader input for a correction was identical to that for a new incident reported by the same speaker, despite different required answers. All four differ from the two collisions in Appendix G.
  #colbreak()
  == Control with the original writer
  All 238 common graphs changed normalized first and second snapshots and both candidate sets across writers. Normalization ignores generated IDs, transaction timestamps and snapshot order. It preserves text, type, source links, unmapped counts and validity bounds.

  Repeating Qwen on the first situation per topic in both critical branches reproduced all #q.resources.total.n writing request and response digests. All #q.observed graphs matched at both snapshots and in both ordered searches. The #rep.lost disagreement losses repeated. No correction lost evidence. The control covers one machine, one seed and twelve situations.
]
