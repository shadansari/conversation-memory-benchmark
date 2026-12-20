#import "theme.typ": *
#chapter([Reading record   /   20 December 2026], [References])
#columns(2)[
  #bibliography(names: ids.slice(0, 15))
  #colbreak()
  #bibliography(names: ids.slice(15))
]
#v(3pt)
#rule()
#v(3pt)
#columns(2)[
  == Reproducibility
  Run #raw("integrations/reproduce.py") to verify the synthetic journals, search and graph records, reader comparisons and numerical tables offline. Model and software details appear in #raw("docs/runtime.md") and #raw("docs/readers.md").

  #colbreak()
  == AI assistance and status
  An AI assistant helped design experiments, generate fictional examples, code, analyze runs, review prior work and draft this text and its figures. There is no independent adjudication, external replication, author sign-off or submission.
]
