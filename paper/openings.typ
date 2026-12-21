#import "theme.typ": *
#let e = json("evidence.json")
#let x = e.openings
#let r = e.opening_readers
#let both = x.versions.both
#let plain = x.versions.plain
#let diff = x.comparisons.both_to_plain.disagree
#let repeat-d = x.comparisons.control.disagree
#let repeat-c = x.comparisons.control.correction
#let shared = x.common.disagree
#let repeat = repeat-d.n + repeat-c.n
#let qm = r.readers.qwen.scheduled.plain
#let entries = e.opening_checks.ministral
#let loose = e.opening_checks.qwen.term.disagree
#assert(entries.article.delta < 0 and entries.term.delta > 0 and loose.before == r.common)
#assert(entries.values().all(s => s.disagree.before > s.disagree.after and s.correction.before < s.correction.after))
#let mm = r.readers.ministral.scheduled.plain
#let gains = mm.disagree.gain + mm.correction.gain
#let losses-total = mm.disagree.loss + mm.correction.loss
#let first = mm.disagree.before + mm.correction.before
#let last = mm.disagree.after + mm.correction.after
#assert(repeat-d.changed.first + repeat-c.changed.first + repeat-d.changed.order + repeat-c.changed.order == 0)
#for v in r.readers.values() {
  assert(v.controls.changed_input + v.controls.changed_mapping + v.controls.changed_reply_same_input + v.controls.changed_grade == 0)
}
#let losses(title,v,k) = {
  let it = x.versions.at(v)
  let d = it.at(k)
  (title,if k=="disagree" {[Disagreement]} else {[Correction]},d.observed,d.before,d.after,d.lost,
   d.lost_label,d.end_at_second,[#d.label_before → #d.label_after])
}
#let tally(title,model,n) = {
  let h = r.readers.at(model).scheduled.at(n)
  let totals(v) = [#v.before → #v.after]
  let shifts(v) = [#v.gain / #v.loss / #v.open]
  (title,if n=="both" {[Both]} else {[Neither]},totals(h.disagree),shifts(h.disagree),
   totals(h.correction),shifts(h.correction),totals(h.paired),shifts(h.paired))
}
#columns(2)[
  = Do the first few words matter?
  In the original two-message test, the second message began “This is my final report.” That could suggest replacing an older account even if a different person sent it. Rephrasing the rest of the message in Appendix O left this sentence intact.
  #colbreak()
  == Start fresh
  We built #x.planned separate graphs with the same 48 situations and Qwen as writer. We kept or dropped each opening separately. The first message started with “This is my initial report.” For each version we tried both senders. We balanced the order of the eight histories across situations.
]
#v(5pt)
#exhibit(
 ([Openings],[History],[Run],[Found],[Kept],[Lost],[No label],[End],[Labels]),
 (losses([Both],"both","disagree"),losses([First only],"initial","disagree"),
  losses([Second only],"final","disagree"),losses([Neither],"plain","disagree"),
  losses([Both],"both","correction"),losses([First only],"initial","correction"),
  losses([Second only],"final","correction"),losses([Neither],"plain","correction")),
 (1.28fr,1.48fr,.53fr,.73fr,.61fr,.55fr,.98fr,.59fr,.95fr),pad:3pt,fillrows:(3,7),
)
#caption([Table 8],[*Each row starts with 48 histories.* Run counts completed graphs. Found and Kept track the required word and its link before and after filtering. No label counts losses that also leave no way to cite that message. End counts losses where a matching note ended at the second receipt. The last column counts searches with any link to the required message before and after filtering.])
#columns(2)[
  == Which disagreements lost evidence?
  With neither opening, #plain.disagree.lost of #plain.disagree.before initially covered disagreements lost the linked word. With both openings, #both.disagree.lost of #both.disagree.before did. We saw #diff.both losses in common, #diff.first_only only with both sentences and #diff.second_only only without them. Removing the sentences changed the returned notes in #diff.changed.raw situations and the filtered set in #diff.changed.filtered.
  #colbreak()
  == Back to the gate chime
  With all four wordings the system marked bronze as ended when copper arrived. Filtering hid the bronze note even when Ravi sent the second message. Across wordings, #shared.n disagreements had initial evidence in all four searches. In #shared.lost of these the filter always removed the last match. In #shared.labels it always removed the label too.
]
#v(5pt)
#exhibit(
  ([Reader],[Openings],[Peer],[G / L / ?],[Self],[G / L / ?],[Both right],[G / L / ?]),
  (tally([Qwen],"qwen","both"),tally([Qwen],"qwen","plain"),tally([Ministral],"ministral","both"),
   tally([Ministral],"ministral","plain")),
  (1.23fr,1.03fr,.96fr,.95fr,.96fr,.95fr,1.08fr,.92fr),pad:3.4pt,fillrows:(1,3),
)
#caption([Table 9],[*Exact answers with citations.* Each row covers #r.common situations. Arrows compare the same searches before and after filtering. Peer asks about the first speaker after a disagreement. Self asks after that speaker changed the report. Both right requires success on both. Counts of gains, losses and unresolved comparisons follow each pair of scores.])
#columns(2)[
  == What did the readers make of it?
  Without either opening, Ministral recorded #gains gains and #losses-total losses. Its total fell from #first to #last out of #(2*r.common). Allowing a leading article gave #(entries.article.disagree.before + entries.article.correction.before) before filtering and #(entries.article.disagree.after + entries.article.correction.after) after. With a looser word check the total rose by #entries.term.delta. All three rules gave fewer successes on disagreements and more on corrections. Qwen’s exact joint successes fell from #qm.paired.before to #qm.paired.after.
  #colbreak()
  == Repeating the original histories
  With the original openings, all #repeat normalized graphs and ordered searches matched the initial run. Each reader repeated all #r.readers.qwen.controls.n original presentations with unchanged inputs, source mappings, replies and grades. The blank Qwen value for the roof remained ungraded. Each model used #r.calls calls for #r.presentations presentations this time.
]
#v(5pt)
#block[
  #columns(2)[
    == Why try a different answer rule?
    In the shortened *stamp* correction, Ministral gave “an anchor” before filtering and “anchor” after. It cited the right report twice. The exact rule records a gain. The note about the anchor survived only when the second message omitted “This is my final report.”
    #colbreak()
    == When the evidence and answers agree
    When we allowed extra words like “plum jam” for “plum”, Qwen passed all #loose.before shortened disagreements before filtering. Its #loose.after successes afterward were exactly the cases retaining the word and link. A word match can accept an unsupported claim (Appendix I).
  ]
]
#v(5pt)
#note(pad:8pt)[
  We planned this follow-up after seeing the original results. We added the four-way overlap and alternative grading checks after inspection. Removing a sentence changes length as well as meaning. We ask what a person last reported. Whether they meant to retract the first report is a different question. See #raw("docs/version-cues.md") for all changes and coverage.
]
