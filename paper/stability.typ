#import "theme.typ": *
#let p = json("evidence.json").stability
#let row(reader,label,arm) = {
  let x = reader.groups.at(arm).stable
  (label,x.retained,x.gain,x.loss,x.miss,x.open,x.inconsistent)
}
#let block-rows(r,name) = (
  row(r,[#name · disagreement],"disagree"),
  row(r,[#name · correction],"correction"),
  row(r,[#name · joint],"pair"))
#chapter([Appendix N   /   Unchanged requests], [What changes if the evidence stays the same?])
#columns(2)[
  Fang et al. #refwork("fang") compare changes after a memory update with those observed without the update. Our intervention acts after retrieval. We repeated the same questions on the same evidence to check how often the readers’ answers changed on their own. We chose the check after seeing the matched reader results.

  For each model we reissued the late disagreement and correction questions in all 48 situations, once with the returned list and once after filtering. Two fresh sessions per model gave 768 new calls. We issued requests individually, including duplicates. Each session used the original weights, template, temperature zero and seed 42 on the same computer.
  #colbreak()
  == From 164 inputs to 192 calls
  The two policies produced identical requests in 28 of the 96 comparisons. In the original run these shared answers. In both repeat sessions we issued separate calls even in these cases. The order came from a hash of the repeat identifier and request information. We checked each request against the original input bytes and label map.

  Every repeated response matched the original model choice digest. We checked the parsed answer, value, citation and joint grade separately. None changed. This includes a blank Qwen value after filtering on the roof disagreement. The stored reply remains ungraded.
]
#v(6pt)
#exhibit(
  ([Reader and test], [Both], [Gain], [Loss], [Miss], [Open], [Inconsistent]),
  (..block-rows(p.qwen,[Qwen]),..block-rows(p.ministral,[Ministral])),
  (2.5fr,0.68fr,0.68fr,0.68fr,0.66fr,0.68fr,1.2fr),pad:3.7pt,fillrows:(2,5),
)
#caption([Table N1], [*The same 48 pairs across three evaluations.* Both means the model passed with either presentation every time. A gain requires a failure on every returned presentation and a pass on every filtered one. A loss requires the reverse. A known miss on either question rules out joint success. Open includes any unresolved comparison.])
#columns(2)[
  == When a gain and loss coincide
  In #p.ministral.exchanges situations, Ministral consistently lost a cited disagreement answer while gaining the corresponding correction. Qwen did so in one. The 20 individual gains and 20 losses for Ministral on these 96 questions recur in both sessions. None of the repeats adds an independent situation.
  #colbreak()
  == What this rules out
  We saw no variation in the 768 fresh calls that could explain the observed changes between presentations. Repeating a flawed judgment would give the same result. These runs cannot measure how other seeds, stochastic decoding, different model builds or unseen questions might change the conclusion.
]
#v(6pt)
#let usage(reader,name,code) = {
  let x=reader.usage.at(code)
  (name,x.calls,x.prompt_tokens,x.completion_tokens,calc.round(x.seconds))
}
#exhibit(
  ([Session], [Calls], [Input tokens], [Output tokens], [Seconds]),
  (usage(p.qwen,[Qwen · A],"stability-a"),usage(p.qwen,[Qwen · B],"stability-b"),
   usage(p.ministral,[Ministral · A],"stability-a"),usage(p.ministral,[Ministral · B],"stability-b")),
  (1.46fr,0.75fr,1.18fr,1.22fr,0.92fr),pad:3.3pt,
)
#caption([Table N2], [*Inference in fresh sessions.* Seconds sum individual calls. Each model used the same tokenizer and chat format across its own three runs.])
#note[
  *Reproduction.* The two journals are under #raw("reports/readers-stability-a") and #raw("reports/readers-stability-b"). Run #raw("python3.11 -ISB integrations/stability.py --check") to verify their relationship to the initial run. Each original and repeated call number is recoverable in #raw("reports/readers-study/stability.json").
]
