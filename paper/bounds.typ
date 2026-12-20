#import "theme.typ": *
#let limits = json("evidence.json").pilot_limits
#let line(tag, policy) = {
  let v = limits.at(policy)
  (tag, v.pair.ceiling, v.pair.qwen, v.pair.ministral, v.all.ceiling, v.all.qwen, v.all.ministral)
}
#chapter([Appendix D    /    Feasibility of direct citations], [When could any reader pass?])
#columns(2)[
  A reader might recognize a synonym after a literal match disappears. It might even guess correctly in the absence of evidence. But if the only correct source has no local label, the reader cannot cite it. This test asks a narrower question than whether the evidence supports an inference.

  ALCE compares answers to retrieval coverage #refwork("alce"). Zhu et al. resolve local labels to source records #refwork("provenance"). Zhang shows how two histories can lose the distinction needed for a later answer #refwork("collision"). We apply the same argument to actual reader requests, adding the requirement that the needed label is available and consistent.
  #colbreak()
  *Example.* The local label R1 means the first *displayed* report. Initially the recital reader sees Nela’s cello report as R1 and the harp report as R2. After filtering, R1 becomes the harp report in both branches.

  If Imre sent the second message, no label maps to Nela’s original report. Even a reply of “cello” with the original raw ID would fail the proof check. If Nela sent it, R1 now supplies the correct citation for “harp.” The displayed label stays the same while the proof obligation changes.
]
#v(5pt)
#exhibit(
  ([Second sender], [Selection], [R1 maps to], [R2 maps to], [Required], [Proof possible]),
  (
    ([Imre], [Returned], [Nela · cello], [Imre · harp], [Cello], [Yes, R1]),
    ([Imre], [Valid only], [Imre · harp], [—], [Cello], [No]),
    ([Nela], [Returned], [Nela · cello], [Nela · harp], [Harp], [Yes, R2]),
    ([Nela], [Valid only], [Nela · harp], [—], [Harp], [Yes, R1]),
  ), (1.2fr, 1.08fr, 1.08fr, 1.08fr, 0.92fr, 1.2fr),
  alignments: (left,left,left,left,left,left), fillrows: (1,3), pad: 3.5pt,
)
#caption([Table D1], [*Recital, after both reports.* The same local label can refer to different reports. A raw identifier or a label retained from another presentation has no authority here.])
#note(pad: 10pt)[
  #smallcap([Criterion for a set of single-value questions], color: ocean)
  #v(4pt)
  Let $x_i$ be the request visible to a stateless reader, $v_i$ the required normalized value and $ell_i$ the local label of the only acceptable report. Write $ell_i = bot$ when that label is unavailable. A deterministic response function can pass the entire set $G$ with direct citations exactly when
  $ (forall i in G : ell_i != bot) quad "and" quad (forall i,j in G : x_i = x_j ==> (v_i,ell_i) = (v_j,ell_j)). $
  *Reason.* Unmapped labels fail. One request cannot produce two different replies. Conversely, under the specified scorer, store one reply per distinct request with an empty speaker, the common value and just the common label. Each reply receives credit. The test evaluates this construction offline using the answer key. It never supplies these replies to the model or counts them as observations.
]
#v(4pt)
#columns(2)[
  == Counting possible pairs
  Compare the serialized request bodies with the model setting held fixed. A private answer key or an internal document ID cannot distinguish two inputs. No identical request spans situations within a policy here. We can therefore sum the maxima across observed situations. A missing graph never produces a request. We record it separately.

  #colbreak()
  == What the ceiling leaves open
  A stochastic reader might answer identical requests differently. It still cannot cite a missing label. A reader with permission to search again has a larger action space. Even for a possible pair, the texts may omit or misstate a value. The criterion measures the formal score a lookup could obtain, with no guarantee of entailment or generalization.
]
#v(7pt)
#exhibit(
  ([Pilot policy], [Pair limit], [Qwen], [Ministral], [All eight limit], [Qwen], [Ministral]),
  (line([Returned], "returned"), line([Valid first], "valid_first"), line([Valid only], "valid_only"),
   line([Received], "received"), line([Guarded], "guarded"), line([All reports], "full"),
   line([Name], "name"), line([Name and day], "name_day")),
  (1.5fr, 1fr, 0.8fr, 0.9fr, 1.1fr, 0.8fr, 0.9fr), pad: 3pt, fillrows: (2,4),
)
#caption([Table D2], [*Explicit-correction pilot, four situations.* The first group requires both late answers and citations. The second requires all four branches at both deadlines. Both readers reached the low ceiling under validity filtering. Neither passed a pair on ordinary search even though all four pairs still permitted both citations.])
