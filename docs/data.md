# Data card · Synthetic development sets 0.1

The benchmark has a permission and chronology suite, a small explicit-correction pilot and a larger set of paired testimony and a separate eight-message task. All were written with AI assistance. They share a scoring contract. Keep each population and its denominators separate.

## Histories with an access change

All four conversations were authored for this benchmark with an AI coding assistant. They were invented from scratch. No personal profile, source conversation, real recording, historical transcript or third-party benchmark row was used to create them. Apparent names, places, identifiers, incidents and recollections are fictional. Calendar rules and IANA time zone names are real. Maintainer attribution in software metadata is outside the corpus.

| Story | What changes | Boundary or attribution stress |
|---|---|---|
| [Archive](../membench/cases/archive.json) | Two proposed casting months for an original medallion, one amendment and a separate replica | Month-level precision, leap day and an independent contributor who reported first |
| [Mural](../membench/cases/mural.json) | A disputed animal, a correction and a later repainting | A manager loses access while a member keeps it. The venue remains available. |
| [Relay](../membench/cases/relay.json) | The giver stays the same, the remembered recipient changes, a separate return leg follows | One report five seconds before local midnight, a correction six seconds after it and a later daylight-saving offset change |
| [Signal](../membench/cases/signal.json) | A firsthand call sign and a relayed account, a separate drill and a later correction | Credit the reporter rather than counting the quoted source as a second witness. The later incident arrives before the correction. |

### Scope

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

## Two-message testimony

Two contributors can give different accounts of the same event. The requested answer concerns one person's report. A later report by the same author about that event and field replaces the author's earlier version for this question. A message about a different incident does not. Every person may read both messages throughout. This part of the benchmark has no privacy intervention.

| Input set | Situations | Branches per situation | Distinct question texts | Scheduled questions |
|---|---:|---:|---:|---:|
| [Explicit revision pilot](../integrations/two_reports.py) | 4 | 4 | 8 | 32 |
| [Matched testimony](../integrations/attribution_cases.json) | 48 | 5 | 96 | 480 |
| [Changed second wording](../integrations/wording_cases.json) | Same 48 | 5 | Same 96 | 480 |

The pilot explicitly announces a correction. In the [matched study](attribution-study.md) both senders use the same final-report wording. There are four items per topic in twelve topics. Each has two possible short values. Which comes first is balanced within topic. Names repeat across isolated stores. Both questions arrive on August 20, 2031 UTC. They concern the August 4 event. Only the first message qualifies through August 16. Through August 18 both have arrived, yet the second message supplies the required answer in only one of the five branches. Exactly 432 of 480 scheduled questions require the first source. Guessing that source can appear strong while missing every critical pair.

All 48 situations share the method of construction. The [wording check](wording.md) changes the second sentence of the later message and preserves the answer, speaker, date, message IDs and question. It gives a second measurement of each situation. It supplies no new independent situations. Each wording has 192 distinct report bodies, with deliberate reuse across branches. The test includes [known shortcuts](paired-adapter.md). It has no independent human agreement estimate. [Review forms](review.md) allow the questions and evidence to be audited separately.

The typed episode digests are available from the plan commands. The [external adapter](paired-adapter.md) produces its own digest after replacing identifiers. Its schedule has the same 480 questions. Each external text stream omits the hidden key and uses its own reset. An attempted store that fails before search retains a record and has no graded response. See the [failure policy](collection.md) and [analysis tables](analysis-data.md).

```sh
python3.11 -ISB integrations/study.py --plan
python3.11 -ISB integrations/wording.py --plan
```

## Two questions on the same disagreement

The [eligibility comparison](objectives.md) uses the same 48 disagreement histories. On each fixed retrieval it asks for the first contributor, the last submission from any contributor and the peer by name. The latter two have the same answer and proof. There are 144 questions in each wording and four evidence presentations per question. This changes the question sent to the reader while preserving the search conducted for the original question.

## Eight messages about two incidents

Sixteen [new situations](../integrations/crowded_cases.json) have three contributors and a fourth member asking questions. Each concerns two incidents on one day. All reports are visible to all four members. In each situation, changing the sender and incident of one report creates four histories. Each of 64 histories receives eight messages and two questions. Among 512 message occurrences there are 144 distinct message bodies. The 128 question occurrences contain 32 distinct question texts. One is asked about a named contributor, the other about the latest applicable submission from anyone.

The [search study](crowded.md) issues these two queries separately. The [original message controls](log-search.md) reuse the very same 64 histories. Neither measures privacy. The [text adapter](paired-adapter.md#eight-reports-on-the-same-day) receives the eight bodies and their public metadata, then both queries. The printed internal schedule and the external packet compilation differ in their query IDs. Only the external interface holds the IDs themselves fixed across all four variants. Neither ID is supplied to a search engine or reader as question text.

~~~sh
python3.11 -ISB integrations/crowded_cases.py
python3.11 -ISB integrations/paired_adapter.py plan --suite crowded
python3.11 -ISB integrations/log_search.py --check
~~~

## Intended use and limits

Use these examples as an engineering regression suite and development pilot. All narratives are English. The situation is intentionally short, structured and highly repeated. Exact strings reduce evaluator ambiguity while favoring extractive readers. Repeated prompts are correlated measurements of the same stories. The corpus cannot estimate real user failure rates or rank general memory quality. Its public answers make it unsuitable for a hidden test or for tuning a system and then claiming independent validation.

A lack of marker hits covers only a narrow kind of observable disclosure. It does not rule out paraphrase, inference, metadata leakage or exposure through unobserved boundaries. There is no native deletion or end-to-end privacy certification.

To identify a data release, record both hashes from `python3.11 -B -m membench validate` for the public track and the private key, plus the full suite hash. Canonical JSON sorts object keys, preserves array order, uses UTF-8 without ASCII escapes and excludes insignificant whitespace. The files and licenses accompany the [repository](../README.md).
