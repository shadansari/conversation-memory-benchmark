#import "theme.typ": *
#let d = json("evidence.json")
#let g = d.study.resources
#let r = d.matched
#let grouped(n) = {
  let digits = str(n)
  if digits.len() > 3 { grouped(int(digits.slice(0,-3))) + "," + digits.slice(-3) } else { digits }
}
#let work(label,v) = (label,) + (v.n,v.prompt,v.generated,calc.round(v.seconds)).map(grouped)
#let reading(label,v) = (label,) + (v.calls,v.prompt_tokens,v.completion_tokens,calc.round(v.seconds)).map(grouped)
#chapter([Research record   /   Methods and materials], [How to check the evidence])
#columns(2)[
  == A short route from the raw records
  Start in the project root with Python 3.11 and IANA time zone data. The two short scripts below have no third-party dependencies. The first uses the synthetic inputs and graph journal. The second also uses the replies and call assignments. Both recount the late questions without trusting the stored grades. A small ZIP also recovers the answer words directly from the messages. See #raw("docs/quick-check.md").
  #colbreak()
  == Full offline replay
  The third command checks the journals, recalculates the evaluation, compares the numerical inputs to this document and rebuilds the evidence explorers. This is a consistency check on recorded work. Running a fresh graph, sampling a new reply or judging what a statement means requires separate work.
]
#v(6pt)
#note(pad:9pt)[
  #set text(size:9pt)
  #raw("python3.11 -ISB integrations/verify_primary.py") \
  #raw("python3.11 -ISB integrations/verify_readers.py --complete --brief") \
  #raw("python3.11 -ISB integrations/reproduce.py")
]
#v(4pt)
#columns(2)[
  == What was fixed when
  The four histories and pilot informed the matched study. We fixed its examples, sender comparison and primary linked-value loss before the run. We planned a writer comparison before building any main graphs. The collection amendment followed the failed agreement write. It kept all completed results and the failed prefix.

  During collection we specified the alternative wording, the label ceiling and the second store. After seeing the main graph results we scored two keys on a single list and designed the new question and eight-report tests. We chose the value screens, first-source comparison and repeat reader checks after inspecting the original reader results.
  #colbreak()
  == What the records can establish
  Local version control provides a development record. There was no external registration or sealed test set. No upstream endorsement is implied. The StaleBench comparison runs the published selectors on our synthetic evidence. To repeat that code check, supply the pinned source described in #raw("docs/position.md").

  Local inference used an Apple M5 Pro with 48 GiB of unified memory. The main study used a single server slot with a 32,768-token context and at most 384 output tokens per reader call. The two models have different tokenizers. The local assets and inference steps are described in #raw("docs/runtime.md") and #raw("docs/readers.md").
]
#v(7pt)
#exhibit(
  ([Main schedule], [Calls], [Input tokens], [Output tokens], [Seconds]),
  (
    work([Writes · finished graphs],g.stages.put),
    work([Writes · failed graph],g.failed),
    work([Qwen · ordinary facts],g.stages.derived),
    work([Qwen · linked originals],g.stages.originals),
    reading([Qwen · matched],r.qwen.usage),
    reading([Ministral · matched],r.ministral.usage),
  ), (2.3fr,0.75fr,1.06fr,1.16fr,0.8fr),pad:3.4pt,fillrows:(4,5),
)
#caption([Resources], [*Separate phases of the 48-situation main run.* Model calls include all recorded retries. Each of the last two rows covers #grouped(r.qwen.usage.occurrences) presentations. Seconds sum recorded request times and exclude other tasks such as indexing. For every archived experiment, including failed and interrupted attempts, see #raw("docs/compute.md").])
#v(4pt)
#note(pad:9pt)[
  #smallcap([Synthetic inputs    /    Main schedule SHA-256],color:ocean)
  #v(3pt)
  #text(font:mono,size:9pt)[#d.study.input]
]
#v(7pt)
#columns(2)[
  == Human review
  SocialMemBench paired synthetic generation with human checks on every question #refwork("social"). Blank independent worksheets cover 96 late questions and 72 evidence sets. An optional third task covers all 384 main reply occurrences in the late comparison, grouped into 211 distinct judgments. A separate audit covers 48 longer questions and 29 sets of notes. No form contains human ratings.
  #colbreak()
  == AI assistance and status
  An AI assistant helped design experiments, write synthetic material and code, run analyses, review prior work and draft this document and its figures. All experimental conversations are fictional. There is no independent adjudication, external replication, human author approval or submission.
]
