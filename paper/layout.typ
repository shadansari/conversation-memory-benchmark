#import "theme.typ": *
#let x = json("evidence.json").layout
#let q = x.readers.qwen
#let m = x.readers.ministral
#let anchor = "R2-1"
#let other = "R1-1"
#let bottom = q.date_pairs.any.at(anchor)
#let fixed = m.date_pairs.any.at(anchor)
#assert(bottom.four == 0 and fixed.four == 0 and q.date_pairs.any.at(other).four == m.date_pairs.any.at(other).four)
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
    == Did citations follow the dates?
    After seeing the results we paired requests that differed only in receipt dates. When the bottom note was R2 and its header came first, Qwen cited that note both times in #bottom.last of #(2*x.n) pairs, Ministral in #fixed.last. Each story supplies two pairs, one with each author’s note last.
    #colbreak()
    == Same test, different numbers
    Neither reader cited the later report on all four displays of any story in that layout. With only the numbers switched, each did so in #q.date_pairs.any.at(other).four of #x.n stories. With the original numbers and the later sender named, the totals were #q.date_pairs.named.at(anchor).four and #m.date_pairs.named.at(anchor).four.
  ]
]
#v(6pt)
#note(pad:8pt)[
  *How to interpret the switches.* Zheng et al. shuffled multiple-choice labels #refwork("labels"). Dominguez-Olmedo et al. varied survey labels and positions separately #refwork("surveys"). Earlier memory tests varied dates with a fixed preferred source #refwork("trust","served"). Here either report can be required. The citation number appears in both the note and the source list. We cannot tell which occurrence mattered. We observed the same grades and replies on all #x.controls repeated requests per reader from Appendix X. These are #x.n stories, each used many times. See #raw("docs/source-layout.md") for all four layouts and both questions.
]
