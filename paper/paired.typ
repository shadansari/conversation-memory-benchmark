#import "theme.typ": *

#let arms = (
  ("returned", [Returned]), ("valid_first", [Valid first]), ("valid_only", [Valid only]),
  ("received", [Received]), ("guarded", [Guarded]), ("full", [All reports]),
  ("name", [Name]), ("name_day", [Name and day]),
)
#let conditions = (
  ("agree", [Agreement]), ("disagree", [Disagreement]), ("correction", [Correction]),
  ("other_event", [Peer, other day]), ("own_other", [Own, other day]),
)

#let late-evidence(graph) = {
  exhibit(
    ([Second message], [Searched], [Found], [Kept], [Lost], [Ended], [Strict], [Path], [Absent]),
    conditions.map(((key, label)) => {
      let c = graph.cells.at(key)
      let q = c.late
      (label, c.n, q.before.direct, q.after.direct, q.lost, c.broad, c.strict,
       if key == "correction" { [—] } else { q.strict_path }, c.missing_initial)
    }),
    (1.85fr, 1fr, 0.83fr, 0.77fr, 0.76fr, 0.83fr, 0.83fr, 0.76fr, 0.86fr),
    fillrows: (1,2), strong: (1,), pad: 3.9pt,
  )
}

#let reader-view(data,reader) = {
  let r = data.at(reader)
  exhibit(
    (if reader == "qwen" { [Qwen] } else { [Ministral] },
     [Peer], [Self], [Pair], [Limit], [Complete], [Late], [Early], [Ten], [Open]),
    arms.map(((key,label)) => {
      let a = r.policies.at(key)
      (label, a.peer, a.correction, a.pair, a.ceiling.pair, a.complete_pair,
       a.late, a.early, a.all, a.open_pair)
    }), (1.82fr,0.7fr,0.7fr,0.66fr,0.75fr,1.03fr,0.69fr,0.72fr,0.64fr,0.7fr),
    fillrows: (2,4), pad: 3pt, size: 9.6pt,
  )
}

#let paired-deltas(data) = {
  exhibit(
    ([Reader], [Late question], [Before], [After], [Both], [Gain], [Loss], [Miss], [Open], [Blocked]),
    (("qwen", [Qwen]), ("ministral", [Ministral])).map(((key, name)) => {
      let m = data.at(key)
      (("disagree", [Disagreement]), ("correction", [Correction])).map(((b,label)) => {
        let r = m.changes.at(b).observed
        (name, label, r.before, r.after, r.both, r.gain, r.loss, r.neither, r.open,
         m.filtering.at(b).blocked_regression)
      })
    }).join(),
    (1fr,1.58fr,0.83fr,0.7fr,0.7fr,0.7fr,0.7fr,0.7fr,0.7fr,0.92fr),
    alignments: (left,left) + (right,)*8, pad: 3pt, size: 9.5pt,
  )
}
