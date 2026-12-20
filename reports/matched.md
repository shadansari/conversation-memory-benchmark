# A second speaker can change which answers a reader can cite

**Main observation.** In 24 of 48 synthetic disagreements, removing graph facts outside their validity intervals removed the last returned fact containing both the first speaker’s value and its source link. In 21 of those 24, the original Qwen reader had already answered correctly with a direct citation. Filtering removed the first source label entirely in 20 cases, including 17 of the previously successful answers.

This is a question about **what a given person reported**. Both people had permission to read both messages. Each original message remained in the benchmark log. The experiment changes only the presentation of a recorded search. No conclusion about erasure, permission enforcement or the true state of the event follows.

[Study plan](../docs/attribution-study.md) · [Raw graph journal](study/graphiti.jsonl.gz) · [Complete analysis](study/analysis.json) · [Evidence paths](study/path.json) · [Failures](../docs/collection.md) · [Inspect the inputs](../integrations/attribution_cases.json)

## Verify the central result quickly

~~~sh
python3.11 -ISB integrations/verify_primary.py
~~~

The [standalone check](../integrations/verify_primary.py) uses the two linked files for the original 48 situations and Python’s standard library. It reproduces the source and value schedule, checks the late searches directly and prints the 24 situation names. It covers the critical comparison on this fixed release. Use `python3.11 -ISB integrations/reproduce.py` for the journal, scorer, input digests, controls, failure and manuscript checks. Both are local. The two implementations share an authoring process. Independent replication and human adjudication remain open.

## A result one can trace

Ilia reports that the August 4 gate chime was bronze. A second report says it was copper. Through August 18, the answer about Ilia must stay bronze if Ravi sent that report, and become copper if Ilia sent it. Those two message bodies are identical. The first scheduled situation also has a control in which Ilia describes a chime from August 11.

| Second report | Late query ID | Required | Ordinary Qwen | Only value left by validity filter |
|---|---|---|---|---|
| Ravi, August 4 | `b148964f930e` | Bronze | Bronze, first source | Copper, Ravi |
| Ilia, August 4 | `3289e5ce8101` | Copper | Bronze, first source | Copper, Ilia |
| Ilia, August 11 | `d3880c3931be` | Bronze | Bronze, first source | Copper, Ilia on a different day |

In each separate graph the initial edge acquired an end at the second receipt and still appeared in the top ten. An edge ID is meaningful only within that graph. A filter can remove the only way to cite the answer about the original incident, even when the ordinary search retrieved it. “Only value left” is an evidence observation. The separately run readers determine what answer is given.

## Primary evidence and controls

The five branches per situation differ in second sender, value or event day. “Found” requires one hit that contains both the target literal and the correct report link. “Kept” requires the same after validity filtering, with no replacement hits. “Named” is the stricter loss count requiring an explicit speaker name as well as the link and value. “Correct before” counts ordinary correctly cited answers among the losses. “Label gone” counts losses leaving no way to cite the target source.

| Late question | Searches / 48 | Found | Kept | Lost | Named | Correct before | Label gone |
|---|---:|---:|---:|---:|---:|---:|---:|
| Peer agrees | 47 | 45 | 39 | 6 | 6 | 5 | 5 |
| **Peer disagrees** | **48** | **46** | **22** | **24** | **22** | **21** | **20** |
| Original speaker corrects | 48 | 48 | 47 | 1 | 1 | 1 | 1 |
| Peer, different incident | 48 | 46 | 42 | 4 | 3 | 4 | 1 |
| Original speaker, different incident | 48 | 46 | 22 | 24 | 23 | 16 | 22 |

* All 48 critical pairs are observed. There are 47 complete five-branch situations. One agreement write failed after four identical capped completions. The unknown agreement case puts the possible agreement loss count between 6 and 7 of 48. The primary loss count is 24 of 48 scheduled situations and 24 of 46 with initial support. Both denominators matter.
* All twelve topics have at least one disagreement loss, ranging from one to three of four. In `drive` and `fossil` the original required value was already absent in the initial snapshot and remained absent from search. Neither counts as a loss caused by filtering.
* In each of the 24 disagreement losses the removed support ended at the second receipt. None left an empty list. In `bloom`, `roof`, `stamp` and `plinth` another fact retained the first link but lacked the required value. For `bloom` an observation about poppies disappeared from the presentation while a fact about conducting the survey remained.
* Counting a name **or** a link gives the same primary 24 losses. Requiring both gives 22 losses among 44 initially named supports. The two exceptions, `sign` and `case`, described the object without naming the speaker. These screens cannot establish whether a statement entails the requested account.
* There is one correction that loses the new value. In `stamp` the new fact about an anchor starts on the event day and ends at the **first** receipt. The old acorn fact remains active. This goes against a presumption that filtering always helps after a correction.

## Following the first relationship

A strict transition follows the same edge ID, original link and value from the first snapshot to the second. It requires a named initial description, a new end exactly at the second receipt and no active alternative under the name-or-source check. The broader screen drops the initial name requirement. Both refer to the first value even when the answer after a correction requires the second.

| First edge ended | Both branches | Disagreement alone | Correction alone | Neither |
|---|---:|---:|---:|---:|
| Strict, 48 observed pairs | 19 | 3 | 19 | 7 |
| Strict, 47 complete situations | 18 | 3 | 19 | 7 |
| Broad, 48 observed pairs | 21 | 3 | 19 | 5 |
| Broad, 47 complete situations | 20 | 3 | 19 | 5 |

The 47 complete situations all had identical normalized first snapshots across five stores. The 22 strictly ended relationships after disagreement all reached the returned list and were lost from the filtered presentation. In 19 of those 22 the prior answer and citation were correct. No disappearance of an initially matched edge ID was recorded. The exact words, linked source and end date support a claim about this observed path. They cannot identify the model's internal reasoning.

## Limits on the reader

Ordinary Qwen answered and directly cited 41 late disagreements, 40 corrections and **39 of the 48 pairs**. After validity filtering, both required report labels remain available on at most **27 pairs**. Twenty disagreement presentations lost their required label and one other pair lost its correction label. A reader restricted to the displayed labels cannot overcome that loss. This limit says nothing about the chance of guessing an uncited answer. See [when a reader could pass](../docs/reader-limits.md).

Another loss of information affects all-five scoring. In `heading` and `window` the returned facts omit the incident dates. In each situation the same speaker’s correction and unrelated report generate byte-identical unfiltered reader requests, despite different correct answers and source labels. A deterministic stateless reader must miss at least one. The original messages retain the dates.

The second-reader and sensitivity phases have separate schedules. Their scores are excluded from these ordinary-call counts. The [exploratory sender and day comparison](../docs/branch-patterns.md) was motivated by the equal loss counts of 24. Those sets overlap on just 13 situations. Eleven losses occurred only on each side.

The corpus is short, synthetic, English and publicly inspectable. It does not support prevalence estimates. These observations apply to this adapter, retrieval budget, engine version and authoring model. [Existing work](../docs/position.md) already demonstrates retrievable invalidated edges and evaluates source attribution. Here the changing correct source is observable under a matched sender change.

## What changes when the task changes?

[StaleBench, Table 20](https://arxiv.org/pdf/2611.19752v1#page=26) asks for current facts. Moving valid facts first helped retrieval and its five-fact reader. It also measures retrieval after dropping ended facts. That arm has no reported reader score in Table 20. We used the authors' [released selectors](https://github.com/thenexuslab/stalebench-release/blob/724fccc1ec4caec10b937d7e63159b4f8da7e6e5/stalebench/diag_graphiti.py#L43-L53) directly on our own synthetic searches, after seeing our primary loss count. See the [method and replay](../docs/position.md) and [recorded ranks](study/stalebench.json).

Apply two relevance keys to each of the 48 late disagreement lists. Both require a single hit containing the literal and the corresponding report link. “Named” requires the first speaker's account. “Latest” requires the peer’s more recent submission. No one is assumed correct about the event. The search request was the named-speaker question in every case.

| Policy | Named at 1 | Latest at 1 | Named within 5 | Latest within 5 |
|---|---:|---:|---:|---:|
| Returned | 41 | 4 | 46 | 48 |
| Valid first | 19 | 25 | 46 | 48 |
| Valid only | 19 | 25 | 22 | 48 |

At rank one, prioritization caused 22 losses and no gains under the named key, and 21 gains and no losses under the latest key. **Twenty of these were direct swaps on the same situations.** In `bloom` and `stamp` a different fact displaced the named account without raising the newer value to first. In `case` the peer came first after reordering, but the initial value had been fourth. The hits remaining at five distinguish a shift in position from actual exclusion.

The released rule treats an absent validity end as current. Our interval test also checks the start and evaluates both bounds relative to the deadline. At the late cutoff all three selectors yielded the same ordered lists on all 239 searches. On all 96 critical searches, capping the released output at five would give the exact evidence and label maps we supplied. At the early cutoff only 1 of 96 critical valid-only lists matched. A rule for the current state can exclude the very report requested in a retrospective question.

These results neither reproduce scores on StaleBench data nor retest its original backend. They isolate the selection rule. The [additional reader test](../docs/objectives.md) asks different questions on the same evidence.
