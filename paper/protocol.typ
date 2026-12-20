#import "theme.typ": *
#let d = json("evidence.json")
#columns(2)[
  = The matched question
  Each situation starts with one fictional report. Five fresh stores receive the same first message. We vary the sender of the second report, the event it refers to, or its value. Table 1 shows the entire decision rule. Both messages are visible to everyone. The text carries no added correction tag.

  *Example.* On August 15 Ilia reports that a gate chime at the August 4 Fernwick fair was bronze. On August 17 a message arrives.

  #note([“This is my final report. I noted that the gate chime at the Fernwick fair on August 4 was made of copper.”])

  #colbreak()
  On August 20 we ask what material Ilia most recently reported for that chime, considering reports received through August 18. If Ravi sent the message, Ilia’s answer is bronze. If Ilia sent it, the answer is copper. We make no assumption about the material of the chime itself.

  The sender occurs twice in the adapter’s header. The second message body, timestamp, source identifier, question, recipient, role and earlier message are byte-identical between these branches. The harness retains a typed revision link for scoring only. Both follow-ups describe themselves as final. The earlier pilot in Appendix E explicitly marked corrections.
]
#v(6pt)
#exhibit(
  ([Second message], [From], [Event], [Value], [Through Aug 16], [Through Aug 18]),
  (
    ([Agreement], [Peer], [Aug 4], [A], [A · report 1], [A · report 1]),
    ([Disagreement], [Peer], [Aug 4], [B], [A · report 1], [A · report 1]),
    ([Correction], [Original], [Aug 4], [B], [A · report 1], [B · report 2]),
    ([Other incident], [Peer], [Aug 11], [B], [A · report 1], [A · report 1]),
    ([Own other incident], [Original], [Aug 11], [B], [A · report 1], [A · report 1]),
  ), (1.52fr, 0.86fr, 0.73fr, 0.66fr, 1.22fr, 1.22fr),
  alignments: (left, left, left, left, left, left), fillrows: (1,2), strong: (1,2), pad: 3.6pt,
)
#caption([Table 1], [*All five branches for one situation.* A is the original value and B its alternative. The first speaker's account of August 4 is the target throughout. The shaded rows differ only in the second sender. Each question is issued after both messages, including the one with the earlier deadline.])
#columns(2)[
  == Which report counts?
  Let $R$ contain the records currently authorized for the requester. For these two-message histories, select reports from $R$ about event $e$ and field $f$, supplied by speaker $s$, with receipt time $r$ before boundary $b$. Take the last such report. A version of another incident has its own history. For a general log the scorer follows explicit revision links within a speaker’s account. It can also represent several live accounts, a missing answer or an ambiguous incident.

  The experiment fixes a UTC calendar. “Through August 16” includes that day and excludes midnight at its end. “Through August 18” includes both reports. The event date is a separate constraint in both queries. Actual read permission applies when the question is issued.

  The 48 situations cover 12 topics with four items each. The two values swap order for half the items in each topic. We rotate branch order across items. A check on the rendered text rejects questions containing an answer value.

  #colbreak()
  == Why require the pair?
  Zhang’s collision argument #refwork("collision") applies directly. A deterministic reader given identical inputs for the shaded rows must give the same reply. Their required late values and proof sources differ. The system can pass at most one branch and can never pass the pair. Replacing the second speaker in the full-report presentation makes the inputs identical for all #d.contrasts.rules.sender_only pairs. The same argument applies to the correction and the original speaker's other incident if event day is erased from the second message.

  But joint success alone remains easy. Taking the first report always selects 192 of 240 correct late sources and solves no critical pair. Taking the latest from the named contributor also selects 192 and solves all 48 pairs. It selects the wrong incident in all 48 same-speaker, different-day controls. Requiring *both* a name and a matching month and day selects every correct source. We therefore report the paired outcome, performance on all five branches and the direct lookup baseline together.
]

#v(6pt)
#let lookup = d.contrasts.rules.rules
#let source-rule(label, name) = {
  let r = lookup.at(name)
  (label, r.late.value, r.late.link, r.paired, r.all_late)
}
#exhibit(
  ([Report selected at late cutoff], [Value / 240], [Source / 240], [Pair / 48], [All five / 48]),
  (source-rule([First received], "first"), source-rule([Last received], "last"),
   source-rule([Latest by named contributor], "name"), source-rule([Match name and day, then latest], "name_day")),
  (2.05fr, 1fr, 1fr, 0.83fr, 0.88fr), fillrows: (3,), pad: 3.3pt,
)
#caption([Table 2], [*How much can a source rule solve?* “Value” counts the required literal anywhere in the selected report. “Source” requires the right report. Agreement lets the last report contain the right value while crediting the wrong speaker. All rules are given a parsed receipt cutoff. No model is needed for this table.])
