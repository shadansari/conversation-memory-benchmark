#import "theme.typ": *
#let d = json("evidence.json")
#let x = d.depth
#let full = d.curve.crowded.all.counts
#let small = d.curve.study.all.counts
#let pair = d.curve.crowded.disagree
#let tab(label,f) = (label,)+range(1,11).map(i=>f(str(i)))
#let sizes(g) = pair.at(g).counts
#let result(label,v) = {
  let r = x.views.at(v)
  let group(g) = [#r.qwen.tests.at(g).passed / #r.ministral.tests.at(g).passed]
  (label, r.all_labels, [#r.qwen.total.passed / #r.ministral.total.passed],
   group("disagree_named"),group("displaced"),group("missing_label"),
   group("disagree_any"),group("pair"),group("goals"),group("all"))
}
#chapter([Appendix V   /   How far the reader can see], [Can a longer list recover the answer?])
#columns(2)[
  == A cutoff can act like a filter
  Imagine a search returns seven active notes and two ended notes. Putting the active notes first fills a display of five. Removing the two ended notes makes no difference to what the reader sees. At eight, the first policy shows an additional note that the second has removed.
  #colbreak()
  == Checking that rule
  With stable ordering, both selections coincide exactly if the active notes fill the display or there are no ended notes. We verified the lists, text and citation maps at each limit. The eight-message searches had five to nine active notes. The earlier two-message searches often had fewer.
]
#v(4pt)
#exhibit(
  tab([Display limit], i=>i),
  (tab([Same · 48 short], i=>small.at(i).equal),
   tab([Same · 128 longer], i=>full.at(i).equal),
   tab([Named word · 16], i=>sizes("named").at(i).valid_first.word),
   tab([Named label · 16], i=>sizes("named").at(i).valid_first.label),
   tab([Latest word · 16], i=>sizes("any").at(i).valid_first.word)),
  (1.9fr,)+(0.46fr,)*10, pad:3.4pt, fillrows:(1,2),
)
#caption([Table V1],[*Source availability at each depth.* Same counts searches with identical active-first and active-only inputs. The short study uses all late disagreements. The last three rows are the longer disagreements with active notes first. Word requires a link to the requested message. Label requires just that link. A limit of ten shows the complete search.])
#columns(2)[
  == What returned when the limit rose
  In three disagreements, increasing the display limit from five to seven brought back the named person’s linked word. Five more first appeared at eight and the last two at nine. The latest submission from anyone was available at five on all 16 corresponding searches.

  We chose to compare five with the complete list after seeing those ranks. No additional search was run. Increasing depth changed the meaning of at least one citation number in #x.plan.relabeled of #x.plan.queries searches.
  #colbreak()
  == What the answer requires
  Poikarayil et al. held four statements in view and replaced a distractor with an obsolete version. This hurt answers about current facts #refwork("obsolete"). In the relay, the earlier report itself answers the question about Otis.

  We also compared two orders of the complete list. That holds all notes, headers and citation numbers fixed. A different order can still change the response.
]
#v(4pt)
#exhibit(
  ([Display],[Link],[Right],[Named],[Out],[No ID],[Latest],[Pair],[Both],[All 8]),
  (result([Active first · 5],"five"),result([Active first · all],"all_first"),
   result([Active only · all],"all_only"),result([Returned · all],"returned")),
  (1.71fr,.52fr,.88fr,.76fr,.56fr,.69fr,.75fr,.6fr,.61fr,.61fr),pad:3.2pt,size:9.5pt,fillrows:(1,),
)
#caption([Table V2],[*Qwen / Ministral.* Link counts available sources and Right counts correct cited answers across 128 questions. Named and Latest are the two disagreement questions. Out counts named successes among the ten displaced cases, No ID among the nine that also lost their label at five. Pair requires both named disagreement and correction, Both requires both disagreement questions. Each other count is out of 16.])
#columns(2)[
  == Recovering the named answer
  Among the ten displaced named reports, Qwen gained eight answers and Ministral nine. Qwen also lost a different case. Asked for the latest submission, both lost seven successes and Ministral gained one. At full depth Qwen got both goals right in one case and Ministral in six.
  #colbreak()
  == Reordering all the notes
  Putting active notes first left Ministral with five fewer joint successes even with every source available. Qwen still listed several claims in 14 of its 16 latest replies. Giving credit whenever the right claim appeared changed its latest score from one to 14.
]
#v(3pt)
#note(color:sand,pad:8pt)[
  *What happened to Otis?* Both readers could finally cite Otis’s lane two after seeing the whole list. Asked for the latest submission from anyone, both also cited him. At five, both had cited Jori’s later report. Qwen gave “four” and Ministral said “fourth”. Our exact rule accepted only “four”.
]
#v(2pt)
#note(pad:8pt)[
  We made #x.plan.calls calls for #x.plan.occurrences presentations per model. All 256 repeated displays per reader reproduced both replies and grades. Five ungradable Ministral replies covered six presentations. We gave them no credit. The controls repeat the prioritized five and all returned notes from Appendix T. See #raw("docs/list-length.md") for every paired change and the local display control.
]
