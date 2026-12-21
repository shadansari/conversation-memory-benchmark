#import "theme.typ": *
#let e = json("evidence.json")
#let papers = ("stale", "zep", "goyal", "receipt", "labels", "obsolete", "social", "groupassist", "twist", "jiang", "ragflip", "contrast")
#let citework(key) = {
  let n = papers.position(k => k == key)
  assert(n != none, message: "Missing short-paper reference")
  link(works.at(key).url,text(fill:ocean,size:10.4pt,box([#sym.bracket.l#(n + 1)#sym.bracket.r])))
}
#let article(title,body) = {
  set document(title:title,date:datetime(year:2026,month:12,day:21))
  set page(
    paper: "us-letter",
    margin: (left: 61pt, right: 61pt, top: 60pt, bottom: 56pt),
    header-ascent: 13pt, footer-descent: 14pt,
    header: context {
      grid(columns:(1fr,auto),align:(left,right),smallcap([Conversation Memory Benchmark],color:ocean,size:7.7pt),
        folio([RESEARCH DRAFT   /   21 DEC 2026]))
      v(3pt)
      rule(color:if counter(page).get().first()==1 { ocean } else { light })
    },
    footer: context {
      rule()
      v(2pt)
      grid(columns:(1fr,auto),align:(left,right),folio([WHEN IS A NEW MESSAGE A CORRECTION?]),
        folio([#counter(page).display("1")   /   #counter(page).final().first()]))
    },
  )
  set text(font:font, size:12.8pt, fill:ink, lang:"en", number-type:"lining",
           number-width:"tabular", hyphenate:false)
  set par(justify:false, leading:0.57em, spacing:0.94em)
  show heading.where(level:1): h => block(above:0pt,below:12pt,sticky:true)[
    #set par(leading:3pt)
    #text(fill:dark,size:23pt,weight:"bold",h.body)
  ]
  show heading.where(level:2): h => block(above:18pt,below:8pt,sticky:true)[
    #text(fill:ocean,size:15pt,weight:"bold",h.body)
  ]
  show link: it => text(fill:ocean,it)
  body
}
#let shortcap(tag,body) = block(width:100%, above:6pt,below:10pt,breakable:false)[
  #set text(size:11pt,fill:muted)
  #set par(leading:4pt)
  #text(fill:dark,weight:"bold",tag) #h(2pt) #body
]
#let aside(body, tone: mint) = block(width:100%,fill:tone,above:10pt,below:10pt,inset:12pt,breakable:false)[
  #set text(size:12.3pt,fill:dark)
  #set par(leading:5.2pt)
  #body
]
#let storycard(who,what,answer,reason,color,bg) = block(fill:bg,width:100%,inset:13pt,breakable:false)[
  #smallcap([#who   /   #what],color:color,size:8.4pt)
  #v(4pt)
  #text(size:21pt,weight:"bold",fill:dark,answer)
  #v(4pt)
  #text(size:12pt,reason)
]
#let moving(x) = [#x.before → #x.after]
#let points(x) = {
  let delta = x.after - x.before
  text(fill:if delta < 0 {rust} else {ocean}, weight:"bold",
    if delta > 0 { "+" + str(delta) } else { str(delta) })
}
