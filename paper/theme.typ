// A local, font-independent manuscript layout. No remote imports.
#let ink = rgb("182b38")
#let muted = rgb("455e6b")
#let light = rgb("d0dcdf")
#let ocean = rgb("006f6b")
#let rust = rgb("a54324")
#let dark = rgb("132d3e")
#let mint = rgb("e7f4f0")
#let pale = rgb("eff3f4")
#let sand = rgb("fcf1e7")
#let font = "Libertinus Serif"
#let mono = "DejaVu Sans Mono"
#let works = json("references.json")
#let ids = ("clocks", "zep", "long", "locomo", "group", "track", "stale", "state", "rahbar",
            "ops", "shift", "trace", "conflict", "tangle", "speaker", "eg", "persist",
            "hindsight", "gate", "revoke", "contrast", "checklist", "attribution", "timeline",
            "discern", "recon", "alce", "provenance", "collision", "restore", "flips", "ragflip", "fang",
            "groupassist", "social", "atma", "lace", "subtopic", "typed", "jiang", "twist", "mix", "goyal", "comma", "bm", "receipt", "needles", "trust", "served", "obsolete", "cicm", "labels", "surveys")
#let refwork(..keys) = {
  let parts = keys.pos().map(k => {
    let n = ids.position(id => id == k)
    assert(n != none, message: "Unknown source")
    link(works.at(k).url, str(n + 1))
  })
  text(fill: ocean, box([#sym.bracket.l#parts.join([, ])#sym.bracket.r]))
}
#let smallcap(body, color: muted, size: 7.8pt) = text(font: mono, size: size, weight: "bold",
  fill: color, tracking: 0.48pt, upper(body))
#let folio(body) = text(font: mono, size: 7.25pt, tracking: 0.38pt, fill: muted, body)
#let rule(color: light, weight: 0.65pt) = line(length: 100%, stroke: (paint: color, thickness: weight))
#let setup(title, short, body) = {
  set document(title: title, date: datetime(year: 2026, month: 12, day: 21))
  set page(
    paper: "us-letter",
    margin: (left: 51pt, right: 51pt, top: 55pt, bottom: 52pt),
    header-ascent: 15pt, footer-descent: 12pt,
    header: context {
      if counter(page).get().first() > 1 {
        grid(columns: (1fr,auto), align: (left,right),
             folio(upper(short)), folio([RESEARCH DRAFT   /   DEC 2026]))
        v(4pt)
        rule()
      }
    },
    footer: context {
      rule()
      v(1pt)
      grid(columns: (1fr,auto), align: (left,right),
        folio([CONVERSATIONAL MEMORY   /   SYNTHETIC EVALUATION]),
        folio([#counter(page).display("1")  /  #counter(page).final().first()]))
    }
  )
  set text(font: font, size: 10.35pt, fill: ink, lang: "en", ligatures: true, hyphenate: true)
  set par(justify: true, leading: 0.51em, spacing: 0.72em)
  set columns(gutter: 18pt)
  set heading(numbering: "1.1")
  show heading.where(level: 1): elem => {
    set par(justify: false, leading: 3.8pt)
    block(above: 12pt, below: 6.8pt, sticky: true)[
      #text(size: 15pt, weight: "bold", fill: dark)[#if elem.numbering != none {
        text(fill: ocean, counter(heading).display("1"))
        h(6.5pt)
      }#elem.body]
    ]
  }
  show heading.where(level: 2): elem => block(above: 8.2pt, below: 4.6pt, sticky: true,
    text(size: 11.8pt, weight: "bold", fill: ocean, elem.body))
  show link: it => text(fill: ocean, it)
  show raw: set text(font: mono, size: 8pt, fill: dark)
  set list(indent: 0.3em, body-indent: 0.5em, marker: text(fill: ocean)[•])
  body
}
#let chapter(label, title) = {
  show heading.where(level: 1): elem => block(above: 0pt, below: 9pt)[
    #set par(justify: false, leading: 7pt)
    #smallcap(elem.body, color: ocean) \
    #text(size: 22.5pt, weight: "bold", fill: dark, title)
  ]
  heading(level: 1, numbering: none, label)
}
#let note(body, color: mint, pad: 8pt) = block(width: 100%, fill: color, inset: pad,
  breakable: false, above: 7pt, below: 7pt)[
  #set text(size: 9.8pt)
  #set par(leading: 0.48em, justify: false)
  #body
]
#let caption(label, body) = block(above: 5pt, below: 9pt, breakable: false)[
  #set text(size: 9.25pt, fill: muted)
  #set par(justify: false, leading: 0.46em)
  #text(weight: "bold", fill: dark)[#label.] #body
]
#let exhibit(headers, rows, widths, alignments: auto, strong: (), fillrows: (), size: 9.7pt, pad: 3.25pt) = {
  set par(justify: false, leading: 0.4em)
  set text(size: size, number-type: "lining", number-width: "tabular")
  let column-align = if alignments == auto {
    (left,) + (right,) * (headers.len() - 1)
  } else { alignments }
  table(
    columns: widths, align: column-align,
    stroke: none, inset: (x: 4pt, y: pad),
    fill: (x, y) => if y == 0 { dark } else if (y - 1) in fillrows { mint } else if calc.even(y) { pale },
    table.header(..headers.map(h => text(fill: white, weight: "bold", h))),
    ..rows.enumerate().map(((n, row)) => {
      assert.eq(row.len(), headers.len())
      row.map(c => {
        let cell = if type(c) in (int, float) { str(c) } else { c }
        if n in strong { text(weight: "bold", cell) } else { cell }
      })
    }).flatten(),
    table.hline(stroke: 0.6pt + light)
  )
}
#let stop-after(title) = if (".","!","?").any(suffix => title.ends-with(suffix)) { "" } else { "." }
#let bibliography(names: ids) = {
  set par(justify: false, leading: 0.4em, spacing: 0.42em)
  set text(size: 10.3pt)
  for k in names {
    let i = ids.position(id => k == id)
    let w = works.at(k)
    let people = if w.authors.len() > 6 {
      w.authors.slice(0,3).join(", ") + " et al."
    } else { w.authors.join(", ",last:" and ") }
    let authors = people + if "editors" in w { " (eds.)" } else { "" }
    let venue = if "source" in w { w.source } else { "arXiv:" + w.arxiv + w.version }
    block(breakable: false, below: 4pt)[
      #grid(columns: (17pt, 1fr),
        text(fill: ocean, weight: "bold")[#(i + 1).],
        [#authors#stop-after(authors) #w.year.
          #emph(w.title)#stop-after(w.title) #link(w.url,venue)#stop-after(venue)])
    ]
  }
}
