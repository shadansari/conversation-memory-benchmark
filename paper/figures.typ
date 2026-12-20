#import "theme.typ": *

// Sketch a concrete write and its two alternatives in reading order.
#let report-box(tag, body, accent) = block(width: 100%, height: 51pt, fill: pale,
  inset: (x: 8pt, y: 6pt), stroke: (left: accent + 2pt))[
  #smallcap(tag, color: accent, size: 7.1pt)
  #v(1.6pt)
  #text(size: 10.6pt, fill: dark, body)
]

#let chime() = block(width: 100%, breakable: false, inset: 0pt)[
  #set par(justify: false, leading: 3.3pt)
  #set text(size: 9.8pt)
  #grid(columns: (139pt, 17pt, 1fr, 17pt, 1fr), align: (left + horizon),
    report-box([15 AUG   /   ILIA], [First report. The August 4 gate chime was *bronze*.], dark),
    align(center, text(size: 12pt)[→]),
    report-box([17 AUG   /   RAVI], [Final report. The August 4 gate chime was *copper*.], ocean),
    align(center, text(size: 9pt, style: "italic")[or]),
    report-box([17 AUG   /   ILIA], [Final report. The August 4 gate chime was *copper*.], rust),
  )
  #v(5pt)
  #block(fill: pale, width: 100%, inset: (x: 7pt, y: 5pt))[
    #text(weight: "bold", fill: dark)[Question] #h(4pt)
    Through August 18, what material did Ilia most recently report for the August 4 chime?
  ]
  #v(4pt)
  #exhibit(
    ([Late query], [After Ravi’s disagreement], [After Ilia’s correction]),
    (
      ([Required answer], [Bronze · report 1], [Copper · report 2]),
      ([Ordinary Qwen answer], [Bronze · report 1 #h(3pt) #text(fill: ocean)[*pass*]], [Bronze · report 1 #h(3pt) #text(fill: rust)[*miss*]]),
      ([Only fact kept by filter], [Ravi reported copper], [Ilia reported copper]),
      ([Can the reader cite the target?], [#text(fill: rust)[*No.*] Report 1 has no label.], [#text(fill: ocean)[*Yes.*] Report 2 still has a label.]),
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
