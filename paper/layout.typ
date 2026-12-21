#import "theme.typ": *
#let x = json("evidence.json").layout
#let q = x.readers.qwen
#let m = x.readers.ministral
#let score(text,v,goal,f) = {
  let c = v.citation.at(goal).at(f)
  let e = v.exact.at(goal).at(f)
  let d = c.directions
  (text,[#c.before → #c.after],[#c.gains / #c.losses / #c.ungraded],c.changed,
   [#d.gain / #d.loss / #d.tie / #d.open],[#e.before → #e.after])
}
#let position(text,t,h,l) = {
  let key = t + "-note1-header" + str(h) + "-" + l
  let pair(v,g) = {
    let r = v.citation.at(g).note.pairs.at(key)
    [#r.before → #r.after]
  }
  (text,h,l,pair(q,"any"),pair(m,"any"),pair(q,"named"),pair(m,"named"))
}
#chapter([Appendix Z   /   Separating numbers and positions],[Could a citation number change the answer?])
#columns(2)[
  == Three things we can change
  Each note bears a label like R1. Above the notes is a list matching labels to names and receipt times. We can move Ilia’s note to the end, move Ilia’s header down in that list or give Ilia’s report the number R2. Each change preserves the connection between Ilia and the note.
  #colbreak()
  == Balance both authors
  For all #x.n original two-note cases we gave each sender the later date in turn. We crossed both positions of the note with both places in the source list and both label numbers. We asked for the latest report and for the same person by name. We kept the names, times, text and links together.
]
#v(5pt)
#exhibit(
  ([Later sender],[Header],[Label],[Latest Q],[Latest M],[Named Q],[Named M]),
  (position([First],"swapped",1,"R1"),position([First],"swapped",1,"R2"),
   position([First],"swapped",2,"R1"),position([First],"swapped",2,"R2"),
   position([Second],"recorded",1,"R1"),position([Second],"recorded",1,"R2"),
   position([Second],"recorded",2,"R1"),position([Second],"recorded",2,"R2")),
  (1.14fr,.78fr,.69fr,.95fr,.95fr,1.04fr,1.06fr),pad:3pt,fillrows:(2,3,6,7),
)
#caption([Table Z1],[*Correct single citations out of #x.n when the later note moves from first to last.* First means we gave the first author the later date. Second keeps the original dates. Header and Label describe the later report as shown. Q is Qwen, M is Ministral.])
#columns(2)[
  == Changing one thing at a time
  On Latest, Qwen improved when we moved the later note down in #q.citation.any.note.directions.gain of #x.n stories. Ministral improved in #m.citation.any.note.directions.gain. Neither ever lost a correct citation on that move. Moving the later header down hurt both. Giving that report R2 instead of R1 helped both.
  #colbreak()
  == Does it matter which question we ask?
  Requiring the right source on all 16 displays of Latest left #q.citation.all.any.passed stories for either reader. When we named that same person in the question, Qwen succeeded in #q.citation.all.named.passed stories and Ministral in #m.citation.all.named.passed. A correct source alone need not mean that the answer is correct.
]
#v(4pt)
#exhibit(
  ([Latest · change],[Source],[Gain / loss / ?],[Changed],[Stories + / − / = / ?],[Cited]),
  (score([Q · note],q,"any","note"),score([Q · header],q,"any","header"),
   score([Q · label],q,"any","label"),score([M · note],m,"any","note"),score([M · header],m,"any","header"),score([M · label],m,"any","label")),
  (1.12fr,1.05fr,.96fr,.85fr,1.64fr,1.09fr),pad:3pt,fillrows:(3,4,5),
)
#caption([Table Z2],[*First → last or R1 → R2.* Source and Cited count single citations and exact cited answers over 272 matched pairs. Between them are gains, losses and unresolved pairs on Source. Changed counts stories with any gain or loss. Stories groups each story by its net change over eight pairs, setting aside any with ungraded replies.])
#v(4pt)
#note(pad:8pt)[
  *Just change the numbers.* Give Ilia’s report the later date. Put the bronze note first, the header with Ilia’s name and date second and label both R1. Asked for the latest account, both readers gave copper from Ravi. Swap R1 and R2 everywhere. Both now gave bronze from Ilia. Asked for Ilia by name, both gave bronze either way.
]
#v(6pt)
#block[
  #columns(2)[
    == The number and the note interact
    Across the 34 stories with the same layout and the first author’s report arriving later, switching R1 to R2 raised the Latest source count from 0 to 26 for Qwen and from 3 to 24 for Ministral. With that note last, the same change gave 33 to 34 and 32 to 34. We chose this comparison after seeing Table Z1.
    #colbreak()
    == Checks and limits
    All #x.calls requests per reader were gradable. All #x.controls controls repeated the previous reply and grade for each reader. This follow-up to Appendix X uses the same stories. The counts cannot tell us why a reader chose a report. All paired changes appear in #box(raw("docs/source-layout.md")).
  ]
]
