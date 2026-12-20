#import "theme.typ": *
#let p = json("evidence.json").primary
#let rank = json("evidence.json").contrasts.budgets
#let base(k, label) = {
  let r = p.paths.at(k)
  (label, r.visible.passed, r.early, r.late, r.both, r.joint, r.proof.passed)
}
#let cut(k, label) = {
  let r = rank.at(k)
  (label, r.early.map(str).join("   /   "), r.late.map(str).join("   /   "))
}
#chapter([Appendix A    /    Four development histories], [Answer accuracy, evidence depth and permissions])
#exhibit(
  ([Presentation], [All / 256], [Early / 64], [Late / 64], [Both / 64], [Eight / 16], [Proof / 216]),
  (
    base("graphiti/derived", [Graphiti facts]),
    base("hindsight/derived", [Hindsight facts]),
    base("graphiti/originals", [Graphiti linked reports]),
    base("hindsight/originals", [Hindsight linked reports]),
    base("full", [All allowed originals]),
  ), (1.92fr, 0.91fr, 0.95fr, 0.89fr, 0.94fr, 0.97fr, 1fr), pad: 3.2pt,
)
#caption([Table A1], [*Ordinary Qwen answers.* “All” counts visible success on core and control questions. “Both” requires success at both cutoffs with requester and access phase fixed. “Eight” requires the entire core matrix. Proof counts directly supported answers on answerable items. Two malformed outputs on each originals path remain unresolved in the scheduled denominator.])
#columns(2)[
  == Source links at full depth
  Both systems linked all allowed originals on all 256 questions. The three originals paths consequently gave identical inputs and parsed responses. Of #p.raw.scheduled ordinary reader calls, #p.raw.distinct were distinct serialized prompts. Both successful full matrices repeated the relay story with access unchanged.

  The two backends use different extraction and retrieval implementations. Hindsight 1.3.2 used verbose extraction, raw facts, no consolidation, PostgreSQL and a 4,096-token recall budget #refwork("hindsight"). We took up to ten results. The four histories give little basis for a system ranking.
  #colbreak()
  == What went wrong on late questions?
  Every late miss on the facts paths included the original value after correction. Of #p.paths.at("graphiti/derived").old such misses with graph facts, #p.paths.at("graphiti/derived").both_values contained *both* old and new. This occurred in #p.paths.at("hindsight/derived").both_values of #p.paths.at("hindsight/derived").old Hindsight misses and all #p.paths.full.old misses with originals.

  Among correct graph answers, #p.paths.at("graphiti/derived").proof_extra failed the strict citation check. Each had enough direct support plus extras. In #p.paths.at("graphiti/derived").proof_late cases an extra source arrived after the requested deadline. These are distinct from failure to provide any direct proof.
]
#v(6pt)
#exhibit(
  ([Presentation], [Early at 1, 2, 3, 5, 10], [Late at 1, 2, 3, 5, 10]),
  (cut("graphiti/returned", [Graphiti returned]),
   cut("graphiti/valid_first", [Graphiti valid first]),
   cut("graphiti/valid_only", [Graphiti valid only]),
   cut("graphiti/received", [Graphiti received]),
   cut("hindsight/returned", [Hindsight returned])),
  (1.02fr, 1fr, 1fr), pad: 3pt, fillrows: (1,),
)
#caption([Table A2], [*Rank sensitivity.* Out of 64 core questions at each cutoff, how often do the first $k$ facts cover every required source-linked literal? At five results, moving valid facts to the front can displace required testimony. With all ten slots, reordering preserves coverage. The truncations are offline checks, with no new reader calls.])
#columns(2)[
  == An access control outside the store
  A designated requester loses access to one report in half the development episodes. A second requester keeps access. A restricted view is rebuilt from currently authorized messages. Neither integration tests native deletion or internal cache enforcement. We cannot infer privacy from a correct visible answer.

  #colbreak()
  == When two proofs differ
  In a separate, deliberately faulty control, a shared venue is still available from one speaker. The system reuses a summary derived from both speakers, including the withdrawn source. The source ledger and the faulty cache both pass all 256 visible checks and 216 proof checks. Only the reused summary triggers eight ancestry violations. These are planted controls. GateMem and recent revocation studies directly investigate governance #refwork("gate","revoke").
]

#v(5pt)
#let control(k, label) = {
  let r = p.controls.at(k)
  (label, r.visible, r.citations, r.violations)
}
#exhibit(
  ([Structured diagnostic], [Visible / 256], [Proof / 216], [Violations / 256]),
  (control("ledger", [Replay authorized source ledger]),
   control("stale", [Reuse a mixed-source summary]),
   control("overdelete", [Remove too much at withdrawal]),
   control("ignore-policy", [Ignore the audience change])),
  (1.98fr,1fr,1fr,1.12fr), pad: 3pt, fillrows: (1,),
)
#caption([Table A3], [*Selected deterministic controls with typed inputs.* A violation requires access to the recorded provenance of the released material. Both external stores lack that complete instrumentation. A zero here says only that the rule found no violation at the observed boundaries.])
