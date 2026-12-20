#import "theme.typ": *
#import "paired.typ": arms
#let d = json("evidence.json")
#let r = d.matched
#let s = d.sensitivity
#let models = (("qwen",[Qwen]), ("ministral",[Ministral]))
#let tests = (("disagree",[Disagreement]), ("correction",[Correction]), ("pair",[Both required]))
#let early(model,key) = r.at(model).policies.at(key).variation
#chapter([Appendix H   /   Matched readers], [How much depends on scoring?])
#columns(2)[
  *Answer* checks the visible action, attribution and value. *Includes* adds the correct citation while allowing extras. *Exact* requires the precise direct proof. *Displayed* further requires the literal value linked to the source in a displayed hit.
  #colbreak()
  All four criteria apply to both late branches. In each comparison we count a pair as failed if either question definitely fails. With an ungraded response and no definite failure, that pair stays open. These sensitivity analyses are exploratory.
]
#v(6pt)
#exhibit(
  ([Reader], [Test], [Retained], [Gain], [Loss], [Miss], [Open], [Blocked], [Shared]),
  models.map(((model,name)) => tests.map(((key,label)) => {
    let v = s.at(model).at(key).strict
    (name,label,v.both,v.gain,v.loss,v.neither,v.open,v.blocked,s.overlap.at(key).strict.both)
  })).join(),
  (1fr,1.56fr,0.99fr,0.72fr,0.72fr,0.73fr,0.74fr,0.95fr,0.87fr),
  alignments: (left,left) + (right,)*7, fillrows:(2,5), pad: 3.3pt,
)
#caption([Table H1], [*All four criteria give the same transitions.* Each row compares returned to valid only on 48 situations. The first five counts partition the cases. Blocked counts losses with no label for the answer. Shared counts losses in the same situation for both models, excluding unresolved comparisons. The literal check can miss paraphrases or reward negation.])
#columns(2)[
  == A change in visible answers
  On these two late questions every visible pass also met the other three criteria, across all eight presentations. Every scored loss had a failing visible answer. A blank value left the filtered Qwen disagreement about the roof unresolved. The three distinct blank Ministral replies occurred on other incidents.

  == Repeating the name
  Requiring both replies to name the contributor even on a single-person question gives #r.qwen.policies.returned.named_pair returned pairs for Qwen and #r.ministral.policies.returned.named_pair for Ministral. After filtering the counts are #r.qwen.policies.valid_only.named_pair and #r.ministral.policies.valid_only.named_pair. This extra requirement probes reply formatting.
  #colbreak()
  == Early answers
  Each first report and its early answer key were fixed across branches. With all reports shown, Ministral changed its rendered reply across branches in all 47 complete cases. With the receipt test, one still changed. The graph had already processed both contributions. Removing links to the later one need not recreate the original view.

  == Independent calls
  Each reader made #r.qwen.usage.calls calls on #r.qwen.usage.distinct_inputs distinct request texts. Comparing #r.qwen.drift.n returned presentations against fresh Qwen calls from the graph run, #r.qwen.drift.replies_changed parsed replies, #r.qwen.drift.verdicts_changed answer grades and #r.qwen.drift.proofs_changed citation grades changed.
]
#v(5pt)
#exhibit(
  ([Presentation], [Future], [Empty], [Vary], [Q reply], [M reply], [Q mixed], [M mixed]),
  arms.map(((key,label)) => {
    let a = d.study.early.at(key)
    let x = early("qwen",key)
    let y = early("ministral",key)
    (label,a.later_link,a.empty,a.changes,x.reply_changed,y.reply_changed,x.cited_and_failed,y.cited_and_failed)
  }),
  (1.63fr,0.79fr,0.75fr,0.72fr,0.9fr,0.9fr,0.97fr,0.97fr),
  pad: 3pt, fillrows:(2,3),
)
#caption([Table H2], [*Before the second receipt.* Future counts early presentations linked to a later report and Empty counts those with no evidence, out of 239. Vary counts changed presentations across the five histories of 47 complete situations. Reply counts different rendered answers and Mixed counts cases with both a cited success and a scored failure. Q and M identify the readers.])
#columns(2)[
  == Precedents for the comparison
  Yan et al. measure regressions on examples the earlier model got right #refwork("flips"). RAGFlip separates losses from fixes in retrieval support and examines downstream answers #refwork("ragflip"). Under its conditional definition, 24 of 46 previously supported disagreement queries lose support here.
  #colbreak()
  == What stays fixed
  Fang et al. measure changes even without a memory system edit #refwork("fang"). Our policy comparisons keep retrieval fixed and reuse equal requests. New runs are needed to measure variability. We consulted these three works after observing the two-reader counts.
]
#note[
  All reports are authorized. The earlier deadline restricts which statements count as answers. A later link alone establishes neither a privacy breach nor reliance on that report. The original messages through the deadline agree within every situation. A repeated request with the same label map and key reuses a single reply within a phase.
]
