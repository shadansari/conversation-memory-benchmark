# A second speaker can change which answers a reader can cite

**Main observation.** In 24 of 48 synthetic disagreements, removing graph facts outside their validity intervals removed the last returned fact containing both the first speaker’s value and its source link. In 21 of those 24, the original Qwen reader had already answered correctly with a direct citation. Filtering removed the first source label entirely in 20 cases, including 17 of the previously successful answers.

This is a question about **what a given person reported**. Both people had permission to read both messages. Each original message remained in the benchmark log. The experiment changes only the presentation of a recorded search. No conclusion about erasure, permission enforcement or the true state of the event follows.

[Try the two messages](chime.html) · [Explore Figure 3](transitions.html) · [Two-reader outcomes and controls](#what-changed-for-two-readers) · [Study plan](../docs/attribution-study.md) · [Raw graph journal](study/graphiti.jsonl.gz) · [Complete analysis](study/analysis.json) · [Evidence paths](study/path.json) · [Failures](../docs/collection.md) · [Inspect the inputs](../integrations/attribution_cases.json)

## Does it repeat?

* In [two fresh sessions per reader](../docs/stability.md#outcomes), the same 768 requests gave exactly the same responses as before. With the same machine and settings the changes on disagreement and correction repeated, including one ungraded Qwen reply.
* In a [fresh collection without the opening sentences](../docs/version-cues.md#results-on-the-stored-notes), the filter removed the last matching note in 27 of 48 disagreements, including 22 of the 24 original losses. Nineteen stories, including *chime*, lost the note with both openings, either one or neither.
* [Changing the writer](../docs/sensitivity.md#alternative-writer-results) from Qwen to Ministral reduced the disagreement loss count from 24 to seven and removed the net rank-one advantage for newer submissions. It increased the losses from four to 22 when a different speaker described a different day. The [date comparison](../docs/writer-dates.md) traces one way a filter can use the wrong clock.
* The [two-report coverage calculation](../docs/evidence-budget.md#original-questions) checks whether both accounts fit in a shared list. In all 20 original exchanges at first place a single hit could never cover both accounts. By five, the 46 lists containing both targets covered both in either order. Removing ended hits left 22 with both.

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

## Which situations count?

The [study plan](../docs/attribution-study.md#estimands) gives the main evidence endpoint all 48 scheduled disagreements. Its [freeze record](../docs/attribution-study.md#freeze-record) designates a complete five-branch situation as the primary unit for matched comparisons. The [amendment](../docs/collection.md) after the failed agreement asks for both that set and every observed pair. The store attempts alone determine inclusion. Earlier summaries emphasized the 48 pairs.

* **All 48 scheduled disagreements** have observed searches. Of 46 with a linked value at the start, 24 lost it. Within the 47 complete situations the corresponding figures are 45 and 23.
* **All five branches completed in 47 situations.** On that set, Ministral’s cited total changed by one, with 20 gains and 19 losses. Qwen had 2 gains, 20 losses and one ungraded comparison. The paired scores and the two directions of change are more informative than either aggregate.
* **All 48 critical pairs were observed.** The extra outdoor weather situation lacked the agreement graph. Ministral passed its unfiltered disagreement alone. This adds one unfiltered pass and no filtered passes. Qwen passed both unfiltered questions and only the filtered correction.

| Reader and subset | Disagreement | Correction | Both | Individual passes | Gains | Losses | Open |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen, complete 47 | 40 → 20 | 39 → 40 | 38 → 20 | 79 → 60 | 2 | 20 | 1 |
| Qwen, observed 48 | 41 → 20 | 40 → 41 | 39 → 20 | 81 → 61 | 2 | 21 | 1 |
| Ministral, complete 47 | 35 → 17 | 14 → 33 | 13 → 14 | 49 → 50 | 20 | 19 | 0 |
| Ministral, observed 48 | 36 → 17 | 14 → 33 | 13 → 14 | 50 → 50 | 20 | 20 | 0 |

Read left to right from returned to validity-filtered facts. Gains, losses and open comparisons count individual questions, 94 or 96 per row. On complete situations, Qwen gained one pair and lost 18, with one unresolved comparison. Ministral gained eight pairs and lost seven. All other tables below show **every observed pair** unless specified. The [topic and population breakdown](readers-study/populations.json) includes each branch comparison and sensitivity screen. [Figure 3](transitions.html) starts with the 47 complete situations.

~~~sh
python3.11 -ISB integrations/verify_readers.py --complete --brief
python3.11 -ISB integrations/verify_readers.py --brief
python3.11 -ISB integrations/populations.py --experiment study --check
~~~

## What changed for two readers?

**An unchanged exact score concealed 40 changes in pass status.** The [alternative value checks](#how-strict-is-the-answer-rule) preserve the opposing directions while changing the totals. On the 48 disagreements and 48 corrections, Ministral gave 50 correct answers with direct citations on both the returned and validity-filtered lists. Its 19 fewer disagreement successes exactly offset 19 more correction successes. Qwen lost 21 disagreement successes and gained one correction success in the same comparison. The totals describe these two questions only. The other 382 observed questions include earlier deadlines, agreements and reports about different incidents.

For each reader, `Peer` and `Self` count cited answers after a peer disagrees or the original speaker corrects the account. `Pair` requires both in the same situation. `Late` requires all five late branches. `Early` requires all five early branches. `Ten` requires both deadlines and all branches. There are 48 scheduled situations, 48 observed pairs and 47 complete sets. The weather agreement failed at the second write. The missing search cannot earn a success. We withheld even the original-message views for that failed graph.

| Evidence | Qwen Peer | Self | Pair | Late | Early | Ten | Ministral Peer | Self | Pair | Late | Early | Ten |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Returned | 41 | 40 | 39 | 29 | 29 | 23 | 36 | 14 | 13 | 8 | 5 | 1 |
| Valid first | 40 | 39 | 37 | 27 | 29 | 22 | 37 | 8 | 7 | 3 | 0 | 0 |
| Valid only | 20 | 41 | 20 | 8 | 39 | 8 | 17 | 33 | 14 | 4 | 32 | 4 |
| Received | 41 | 40 | 39 | 29 | 40 | 29 | 36 | 14 | 13 | 8 | 33 | 7 |
| Guarded | 41 | 41 | 40 | 16 | 39 | 16 | 36 | 33 | 31 | 9 | 32 | 9 |
| All reports | 42 | 42 | 42 | 35 | 25 | 23 | 38 | 34 | 33 | 17 | 0 | 0 |
| Name | 42 | 41 | 41 | 0 | 40 | 0 | 38 | 39 | 37 | 0 | 37 | 0 |
| Name and day | 42 | 41 | 41 | 40 | 40 | 40 | 38 | 39 | 37 | 36 | 37 | 36 |

Each matched phase used 3,824 observed presentations per reader. In each family these reduced to 1,461 calls on 1,454 distinct requests because equal requests with different scoring keys or label maps require separate calls. The 478 matched Qwen returned answers reproduced all 478 original parsed replies and grades. Reuse within a phase cannot test stability.

### From returned to valid only

| Reader | Requirement | Retained | Gained | Lost | Failed twice | Ungraded | Losses missing a label |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen | Disagreement | 20 | 0 | 20 | 7 | 1 | 17 |
| Qwen | Correction | 39 | 2 | 1 | 6 | 0 | 1 |
| Qwen | Both | 19 | 1 | 19 | 8 | 1 | 17 |
| Ministral | Disagreement | 17 | 0 | 19 | 12 | 0 | 16 |
| Ministral | Correction | 13 | 20 | 1 | 14 | 0 | 0 |
| Ministral | Both | 6 | 8 | 7 | 27 | 0 | 4 |

Counting rows after observing the totals, **11 of the 48 situations** switched from getting only the peer question right to getting only the correction right for Ministral. In 10 of those 11, the disagreement label was gone. The analogous switch occurred once for Qwen. Both readers made this switch on the gate chime, the first scheduled example. Across the full experiment 17 of the 47 disagreements with scored comparisons on both readers regressed for both. The loss of a citation label makes a success impossible within this interface. A more confusing display, missing detail or change in the relative prominence of values may also influence a reader.

The 40 changes for Ministral comprise 19 disagreement losses, 20 correction gains and one correction loss. The unchanged total and the overlap count were observations after looking at the data. The [wording check](../docs/wording.md) records how we will evaluate these comparisons again. The near tie in paired totals for Ministral (13 to 14) also masks eight gained pairs and seven lost pairs. The reader that lost the most pairs was Qwen, for which the initial 39 passes already exceeded the filtered label limit of 27.

The same late successes survived all four [citation criteria](../docs/secondary.md) on both critical branches across all eight policies. Counting correct values without requiring proof gave the same result. The sole ungraded Qwen response in this analysis had a blank value on the filtered roof disagreement. Ministral gave three distinct blank replies on other-incident controls, one of which served two presentations. The [full matrices](readers-study/matrix.json) keep such events separate from failures.

### Controls that change the interpretation

* Moving active relationships first kept the two values available at depth five. The readers still lost two and six pairs, respectively. The ordering alone can matter to the answer without removing the source.
* Restoring eligible facts ended at another contributor's receipt raised pair counts relative to validity filtering. The guarded rule misses an important alternative. If the same speaker reports a different incident, it cannot use another speaker's receipt to restore the first fact. Qwen fell from 34 successes on returned facts to 19 under the guard in this branch. Requiring all five late answers produces 29 passes for returned facts and 16 for the guard.
* Selecting by name alone failed every complete late set. Adding the incident day gave 40 complete late sets for Qwen and 36 for Ministral. This result benefits from a parsed deadline, explicit names and distinct incident days.
* For early questions, all messages were authorized but only the first counted toward the answer. The reader saw a later report link on 239 returned lists, 10 validity-filtered lists and zero receipt-filtered lists. Even after receipt filtering, five complete situations had different early presentations across the branches. Both writes had already affected the graph. Access to future evidence cannot be inferred from the answer alone.
* On both identical-input examples (`heading` and `window`), each reader repeated its response across two separate calls with different keys. Qwen chose the correction. Ministral asked for clarification. Both original messages remain available.

[Interactive comparison](paired.html) · [Answer audit](readers-study/audit.json) · [Label and input limits](readers-study/limits.json) · [Citation tests](readers-study/proofs.json) · [Two-reader procedure](../docs/readers.md)

~~~sh
python3.11 -ISB integrations/verify_readers.py
python3.11 -ISB integrations/reader_matrix.py --experiment study --check
python3.11 -ISB integrations/proof_sensitivity.py --experiment study --check
~~~

The [short recount](../integrations/verify_readers.py) checks the two critical branches and four presentations using reply records and the call mapping. The full replay also checks raw digests, evidence order, exact requests, missed obligations and grades.

## Does the question mix matter?

The original design gives one disagreement and one correction to each situation. Weight disagreement at 25% instead and filtering adds 20.7 percentage points to Ministral’s cited pass rate over the 47 complete situations. Give disagreement 75% and filtering costs 18.6 points. The underlying replies and joint score are the same. [Try the weights in Figure 3](transitions.html) and see the [exploratory calculation](../docs/mix.md) for both models. These weights have no claim to describe how often either question occurs in practice.

## Does the result repeat if the wording changes?

We changed only the wording of the second message, kept its author and answer key, and rebuilt every graph. Of the 24 original disagreements that lost the linked value under filtering, 19 did so again. Eleven new losses bring the rephrased count to 30. The number of lost disagreements and improved corrections for Ministral again exceeded the net difference by a wide margin. Over the common 47 situations, it went from 52 to 46 correct, cited answers, losing 25 disagreements and gaining 19 corrections. Qwen’s correction total stayed fixed. All 48 histories of each kind completed in the second run.

[Read the comparison and limitations](../docs/wording.md#reader-results) · [Switch wording in Figure 3](transitions.html#phase=wording) · [Inspect an ambiguous surviving fact](paired.html#study=wording&item=tune&time=late&policy=valid_only&model=ministral&a=disagree&b=correction)

## How strict is the answer rule?

**The equality depends on how answers are graded.** In the banner correction, Ministral answered “a sun” with the correct speaker and the correct source. The key says “sun”. The exact scoring rule rejected the article. We saw this example, [recorded two alternative checks](../docs/secondary.md) and applied both to all eight policies on the same late questions. Neither check changes the original grades. Here each arrow compares returned facts with filtering, on 48 situations and 96 questions.

| Reader | Value criterion | Peer | Self | Both | Individual passes | Scored changes | Lost peer, gained correction |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen | Exact | 41 → 20 | 40 → 41 | 39 → 20 | 81 → 61 | 23 | 1 |
| Qwen | Allow an article | 41 → 20 | 40 → 41 | 39 → 20 | 81 → 61 | 23 | 1 |
| Qwen | Required word only | 46 → 22 | 45 → 47 | 43 → 22 | 91 → 69 | 27 | 1 |
| Ministral | Exact | 36 → 17 | 14 → 33 | 13 → 14 | 50 → 50 | 40 | 11 |
| Ministral | Allow an article | 38 → 18 | 15 → 36 | 14 → 17 | 53 → 54 | 43 | 11 |
| Ministral | Required word only | 43 → 20 | 16 → 43 | 14 → 18 | 59 → 63 | 52 | 16 |

The second rule permits dropping one initial English article. The third requires the target as a word without its competing value. It accepts “chain drive” for “chain” and could also accept a negation. These are supplementary value screens requiring the original speaker and citation checks. One comparison remains open for Qwen. The [full record](readers-study/values.json) includes each additional accepted string, question and call. Both readers still lose disagreement successes and gain correction successes under each rule. More permissive matching changes the size of the tradeoff.

## Different ways to fail

Looking only at scored **losses** under the original rule, Qwen gave the peer's exact value and cited just the peer in 18 of 20 disagreement regressions. It left the speaker slot empty 15 times, named the peer twice and explicitly named the requested reporter once. The latter case was the flower report. Davi reported poppies. Qwen returned daisies, named Davi and cited the other contributor. On the other two items Qwen gave the place name “Letter Nook” or used “unknown” as the answer string.

Of 19 scored disagreement losses with Ministral, 12 requested clarification, six gave the peer's exact value and source, and one gave the extended string “fig jam” when the correct answer was “plum”. Of the six, five omitted the speaker and one named the peer. On **corrections gained** by filtering, 14 of Ministral's 20 previous misses were clarification requests. The other six gave and cited the earlier version. For both of Qwen’s correction gains, its original answer had also given and cited the earlier version. These categories describe outputs. A refusal to guess has different consequences from supplying another person's account.

[All changed actions and claim fields](readers-study/actions.json) · [Rules and limitations](../docs/secondary.md)

~~~sh
python3.11 -ISB integrations/action_changes.py --experiment study --check
python3.11 -ISB integrations/value_sensitivity.py --experiment study --check
~~~

## The same first source can play opposite roles

On a disagreement, the question requires the first report. On a correction, the first report is the one to set aside. We tracked it in both branches after seeing the main two-reader results. “Word” below means an exact value with its link on a single returned hit. The label can survive elsewhere. Counts measure the original direct proof and answer grades.

| Branch | What happened to the first report | Cases | Changed inputs | Required labels lost | Qwen before → after | Ministral before → after |
|---|---|---:|---:|---:|---:|---:|
| Disagreement | Lost word and label | 20 | 20 | 20 | 17 → 0 | 16 → 0 |
| Disagreement | Lost word, kept label | 4 | 4 | 0 | 4 → 0* | 3 → 0 |
| Disagreement | Kept word | 22 | 0 | 0 | 20 → 20 | 17 → 17 |
| Disagreement | No word at start | 2 | 0 | 0 | 0 → 0 | 0 → 0 |
| Correction | Lost word and label | 37 | 37 | 0 | 30 → 32 | 8 → 25 |
| Correction | Lost word, kept label | 3 | 3 | 0 | 3 → 3 | 1 → 3 |
| Correction | Kept word | 6 | 4 | 1 | 6 → 5 | 4 → 4 |
| Correction | No word at start | 2 | 0 | 0 | 1 → 1 | 1 → 1 |

*One Qwen disagreement was ungraded after filtering. The other three were scored failures.* For disagreements, every changed request also lost the first linked word. In the other 24 cases the returned and filtered views generated identical requests and reused a reply within the original phase. This makes it impossible to compare with filtering an unrelated fact while retaining that word in this branch. On corrections, removing the first label never made the required second citation impossible. One correction lost the **second** label while keeping the first linked word.

In **18 situations**, both branches began with matching normalized snapshots, initially showed both linked values and lost the first label while keeping the second linked value. Qwen went from 15 successes to zero on disagreement and 14 to 15 on correction. Ministral went from 14 to zero and 3 to 13 respectively. Nine of its eleven same-situation reversals were in this group. These 18 cases were selected by the graph outcome. Other evidence can also change, so the figures do not isolate the effect of label removal.

[Definition and limits](../docs/reader-limits.md#which-report-did-the-filter-remove) · [All four groups, remaining cases, gains, losses and open outcomes](readers-study/first_source.json)

~~~sh
python3.11 -ISB integrations/first_source.py --experiment study --check
~~~
