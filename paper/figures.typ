#import "theme.typ": *

// Sketch a concrete write and its two alternatives in reading order.
#let report-box(tag, body, accent, labelw: 9pt) = block(width: 100%, height: 51pt, fill: pale,
  inset: (x: 8pt, y: 6pt), stroke: (left: accent + 2pt))[
  #smallcap(tag, color: accent, size: 7.1pt)
  #v(1.6pt)
  #text(size: 10.6pt, fill: dark, body)
]

#let recital() = block(width: 100%, breakable: false, inset: 0pt)[
  #set par(justify: false, leading: 3.3pt)
  #set text(size: 9.8pt)
  #grid(columns: (143pt, 17pt, 1fr, 17pt, 1fr), align: (left + horizon),
    report-box([15 AUG   /   NELA], [The opening solo on August 4 was on *cello*.], dark),
    align(center, text(size: 12pt)[→]),
    report-box([17 AUG   /   IMRE], [The same solo was on *harp*. \ A different speaker.], ocean),
    align(center, text(size: 9pt, style: "italic")[or]),
    report-box([17 AUG   /   NELA], [I need to correct my report. \ The solo was on *harp*.], rust),
  )
  #v(5pt)
  #block(fill: pale, width: 100%, inset: (x: 7pt, y: 5pt))[
    #text(weight: "bold", fill: dark)[Question] #h(4pt)
    Through August 18, what instrument did Nela report for the opening solo?
  ]
  #v(4pt)
  #exhibit(
    ([Qwen reader], [After Imre’s report], [After Nela’s correction]),
    (
      ([Required answer], [Cello · first source], [Harp · second source]),
      ([Both graph facts], [Cello #h(4pt) #text(fill: ocean)[*pass*]], [Cello and harp #h(4pt) #text(fill: rust)[*miss*]]),
      ([Valid facts only], [Harp #h(4pt) #text(fill: rust)[*miss*]], [Harp #h(4pt) #text(fill: ocean)[*pass*]]),
    ),
    (143pt, 1fr, 1fr), alignments: (left, left, left), fillrows: (0,), strong: (0,), size: 9.8pt,
  )
]

// Fixed denominator and a visible zero. Print the count alongside every bar.
#let bar(n, total, color: ocean, height: 6.4pt) = {
  assert(n >= 0 and n <= total and total > 0)
  box(width: 100%, height: height, fill: pale)[
    #if n > 0 {
      place(top + left, rect(width: n / total * 100%, height: height, fill: color, stroke: none))
    }
  ]
}

#let pairmatrix(both, gain, loss, neither) = {
  let cell(n, description, bg) = block(width: 100%, height: 37pt, fill: bg, inset: (x: 7pt, y: 4pt))[
    #text(size: 15pt, weight: "bold", fill: dark, str(n))
    #h(1.8pt)
    #text(size: 9.1pt, description)
  ]
  set par(justify: false)
  set text(size: 9.6pt)
  grid(columns: (auto, 1fr, 1fr), column-gutter: 3pt, row-gutter: 3pt,
    align: horizon + left, [], [*After pass*], [*After miss*],
    [Before pass#h(3pt)], cell(both, [retained], pale), cell(loss, [lost], sand),
    [Before miss#h(3pt)], cell(gain, [gained], mint), cell(neither, [missed], pale))
}
