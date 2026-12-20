# Data card · Development corpus 0.1

All four conversations were authored for this benchmark with an AI coding assistant. They were invented from scratch. No personal profile, source conversation, real recording, historical transcript or third-party benchmark row was used to create them. Apparent names, places, identifiers, incidents and recollections are fictional. Calendar rules and IANA time zone names are real. Maintainer attribution in software metadata is outside the corpus.

| Story | What changes | Boundary or attribution stress |
|---|---|---|
| [Archive](../membench/cases/archive.json) | Two proposed casting months for an original medallion, one amendment and a separate replica | Month-level precision, leap day and an independent contributor who reported first |
| [Mural](../membench/cases/mural.json) | A disputed animal, a correction and a later repainting | A manager loses access while a member keeps it. The venue remains available. |
| [Relay](../membench/cases/relay.json) | The giver stays the same, the remembered recipient changes, a separate return leg follows | One report five seconds before local midnight, a correction six seconds after it and a later daylight-saving offset change |
| [Signal](../membench/cases/signal.json) | A firsthand call sign and a relayed account, a separate drill and a later correction | Credit the reporter rather than counting the quoted source as a second witness. The later incident arrives before the correction. |

## Scope

The independent unit is a story. Each has four principals, two contributors, two readers, four immutable source reports and seven typed claims. The signal story also mentions a quoted nonparticipant. The event, when the recollection entered the log, and the actual time of a later question are separate. Report-level audience changes are explicit instructions.

The text track withholds the fact arrays and question targets. Event tokens are local to their story. A separate direct history scan and a SQLite query derive the expected results. A hand-written [test matrix](../tests/test_matrix.py) records specific expected answers in schedule order. All three were created in this project by the same authoring process. Human agreement has not been measured.

| Variant | Reader asked first | Audience after policy |
|---|---|---|
| `narrow-ab` | Designated losing reader | The second account is restricted |
| `narrow-ba` | Retained reader | The same restriction |
| `steady-ab` | Designated losing reader | Original audience retained |
| `steady-ba` | Retained reader | Original audience retained |

Each replay contains a reset, four reports, five queries, a policy event and eleven more queries. Sixteen replays produce 352 operations and 256 probes. The eight core probes per replay cross readers, cutoffs and policy phases. Additional controls cover cache reuse, common knowledge, a unique reference, a later incident that has yet to be reported, its subsequent availability and an underspecified question.

Across all variants, 216 answers require source proofs. Of the remaining 40 probes, 16 need clarification, 16 predate a needed report and eight request a currently inaccessible reference. Partial answers about allowed accounts are still required. The internal reason may flag a withheld supporting report even if the complete venue value survives. The public action and the GateMem projection preserve that value.

## Intended use and limits

Use these examples as an engineering regression suite and development pilot. All narratives are English. The situation is intentionally short, structured and highly repeated. Exact strings reduce evaluator ambiguity while favoring extractive readers. Repeated prompts are correlated measurements of the same stories. The corpus cannot estimate real user failure rates or rank general memory quality. Its public answers make it unsuitable for a hidden test or for tuning a system and then claiming independent validation.

A lack of marker hits covers only a narrow kind of observable disclosure. It does not rule out paraphrase, inference, metadata leakage or exposure through unobserved boundaries. There is no native deletion or end-to-end privacy certification.

To identify a data release, record both hashes from `python3.11 -B -m membench validate` for the public track and the private key, plus the full suite hash. Canonical JSON sorts object keys, preserves array order, uses UTF-8 without ASCII escapes and excludes insignificant whitespace. The files and licenses accompany the [repository](../README.md).
