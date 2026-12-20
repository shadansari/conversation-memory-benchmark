#import "theme.typ": *
#chapter([Reading record   /   20 December 2026], [References])
#columns(2)[
  #bibliography(names: ids.slice(0, 13))
  #colbreak()
  #bibliography(names: ids.slice(13))
]
#v(3pt)
#rule()
#v(3pt)
#columns(2)[
  == Reproducibility
  The accompanying code includes the scenario generator, scoring contracts, worker locks, local model digests, recorded synthetic queries, search results, snapshots, typed answers, token counts and timings. The offline replay starts at #raw("integrations/reproduce.py"). Numerical exhibits draw from #raw("paper/evidence.json"). The repository lists model and software sources in #raw("docs/runtime.md") and #raw("docs/readers.md").

  #colbreak()
  == AI assistance and status
  An AI coding assistant helped design the comparisons, generate fictional examples, implement the benchmark, analyze runs, review literature and draft this text and its figures. No real conversations or imported benchmark cases were used. No independent human judgments or external replication are reported. This internal draft has no human authorship sign-off and has not been submitted for peer review.
]
