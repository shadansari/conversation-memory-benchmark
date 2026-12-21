#import "theme.typ": *
#let e = json("evidence.json")
#let c = e.claims.crowded
#let x = e.instruction
#let pass(label,data,mode) = {
  let f = data.at(mode)
  let a = f.any
  (label,f.named.cited,a.cited,a.citation_only,a.visible,a.multiple,a.in_list,f.both)
}
#let graded(label,view) = {
  let q = x.readers.qwen.views.at(view).counts
  let m = x.readers.ministral.views.at(view).counts
  let score(a,goal,k) = [#a.original.at(goal).at(k) → #a.single.at(goal).at(k)]
  let both(a) = [#a.original.both → #a.single.both]
  (label,score(q,"any","cited"),score(m,"any","cited"),
   score(q,"named","cited"),score(m,"named","cited"),
   both(q),both(m),score(q,"any","multiple"),score(m,"any","multiple"))
}
#chapter([Appendix Y   /   Giving one answer], [What changes if we ask for one answer?])
#columns(2)[
  == Listing two answers
  On the complete list of notes from Appendix T, Qwen included the correct cited answer in #c.qwen.views.ten.any.in_list of 16 replies about the latest report. All #c.qwen.views.ten.any.multiple replies listed multiple claims. The system instruction already asked for one claim on a single fact. None earned credit. We chose the following checks after seeing these replies.
  #colbreak()
  == Which part of the grading matters?
  One check ignores the answer and looks for the exact source as the only citation of a single claim. Another grades the answer without citations. A third accepts one fully correct claim in a list. It still requires the right value, attribution and citation together in that claim.
]
#v(4pt)
#exhibit(
  ([Reader and display],[Named],[Latest],[Source],[Answer],[Lists],[In list],[Both]),
  (pass([Qwen · returned 5],x.base.qwen,"returned"),pass([Qwen · active first 5],x.base.qwen,"valid_first"),
   pass([Qwen · all notes],x.base.qwen,"ten"),pass([Ministral · returned 5],x.base.ministral,"returned"),
   pass([Ministral · active first 5],x.base.ministral,"valid_first"),pass([Ministral · all notes],x.base.ministral,"ten")),
  (2.09fr,.74fr,.7fr,.74fr,.77fr,.56fr,.71fr,.57fr),pad:3.4pt,fillrows:(2,5),
)
#caption([Table Y1],[*Original questions from Appendix T.* Each row covers 16 disagreements. Named, Latest and Both require exact cited answers. Source, Answer, multiple claims (Lists) and credit for containing the right claim (In list) refer only to Latest. The last test includes single answers.])
#columns(2)[
  == A change to the question alone
  The question now ends with “Give a single answer and cite a single report.” In the first draft we used the word “one”. That happened to be an answer for a beacon. We caught this before inference and checked the new sentence against all 48 candidate words. The reader could still give several answers.
  #colbreak()
  == Fresh controls
  We repeated both questions with and without that sentence on each display. For a given question and view we held the evidence, order, system instruction, expected answer and label map fixed. All original messages appear in receipt order. For notes, we reused the two recorded searches.
]
#v(4pt)
#exhibit(
  ([Display],[Latest Q],[Latest M],[Named Q],[Named M],[Both Q],[Both M],[Lists Q],[Lists M]),
  (graded([Returned · 5],"returned"),graded([Active first · 5],"valid_first"),
   graded([All notes],"ten"),graded([All messages],"full")),
  (1.48fr,.91fr,.91fr,.98fr,.98fr,.74fr,.74fr,.75fr,.75fr),pad:3pt,size:9.3pt,fillrows:(2,),
)
#caption([Table Y2],[*Before → after adding one sentence.* Counts out of 16, per reader. Q is Qwen, M is Ministral. Lists counts replies with multiple claims on Latest. Both requires the two questions in the same situation.])
#columns(2)[
  == What did each reader pick?
  We checked the misses after reading the replies. On all notes, Qwen went from #x.base.qwen.ten.any.multiple lists to #x.readers.qwen.views.ten.counts.single.any.cited correct answers and #x.readers.qwen.views.ten.counts.single.any.earlier that matched the earlier speaker’s account and citation. All #x.readers.ministral.views.ten.losses_to_earlier of the answers Ministral lost also switched to that earlier account.
  #colbreak()
  == Does changing the order still matter?
  Even with the new instruction, putting active notes first helped both readers on Latest and hurt both on Named. Neither reader improved on Both. With the original eight messages, adding the sentence helped both readers on Latest.
]
#v(6pt)
#note(pad:9pt)[
  *Which animal was in the mural?* Niko reported a fox on October 24. Lea reported a swan on October 28. We asked for the most recent account. Lea’s note came first in the complete search results. Qwen gave three answers including swan. Ministral chose swan. After we added the sentence both gave one answer, fox, and cited Niko.
]
#v(7pt)
#columns(2)[
  == Did the original replies repeat?
  Each reader made #x.calls calls for #x.presentations presentations. All #x.readers.qwen.repeats.n original replies and grades repeated per reader. Every reply was gradable. Identical inputs shared a call within this experiment.
  #colbreak()
  == What can we conclude?
  The same instruction can help one reader and hurt another. A change in the answer cannot tell us what led the reader to it. #raw("docs/one-report.md") gives all transitions.
]
