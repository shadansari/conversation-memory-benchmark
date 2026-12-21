# Eight reports and a five-hit budget

**Exploratory extension.** We chose this design after inspecting the 48-situation graph results and the prior selector code, during the matched reader run. We had seen the development results and ordinary Qwen answers. We had not examined the aggregate for the matched reader run or started any data collection for this extension. The authoring process is shared. This is a test on fresh examples under changed conditions, with no claim of independent replication, external preregistration or natural conversation.

## What would change the interpretation?

All 96 late critical searches in the main study produced the same reader presentation under the ordinary budget and the corresponding released StaleBench rule capped at five hits. Moving facts earlier could affect the reader, but did not displace the required evidence at five. The main templates also share a fixed calendar, two explicit message prefixes and only two candidate sources. The [fixed-evidence questions](objectives.md) reused a search for the original contributor. Address these limitations together.

* **Primary diagnostic here.** On the new late peer disagreements, count how often the named speaker's required source-linked value is within the first five returned hits and absent from the first five after prioritizing active facts. Give gains, losses, retained and absent in both. Compare **dropping** ended hits and the same operations with the full returned list. An unchanged count at depth five is a useful result. Report how often the limit binds and separate displacement to a lower rank from outright exclusion.
* **Separate search goals.** Ask the store both the named and latest-submission questions on each graph. Also score both relevance criteria against each fixed list on disagreement. Use exactly the original graph search results and the [released selectors](position.md). Compare to the first experiment without pooling the data. Distinguish a change of ranking on one list from a different search. The latest submission concerns the log, with no external judgment of the event.
* **Reader consequences.** Use the same readers, prompt, citation requirement, label assignment and model settings. Report named late disagreement, correction, both together, both other-incident controls and all four. Also count success on both search goals for one disagreement and across all eight questions in an item. Give the paired reader transitions, including reversals, unresolved cases, absent searches, missing labels, coverage of direct values and the all-original baseline. Check exact control repeats. Show every reported branch even when the result goes against the proposed account.

## Schedule

Use 16 newly authored, fictional situations, four per topic group. Each crosses the sender of one message with its incident. The foil is a different session, object or location on the **same day**. There is no “initial report” or “final report” prefix. All eight messages are readable with three identified contributors and a fourth member who asks the two questions. Use a fresh graph for each branch. A single local Qwen writer receives all eight public messages in receipt order. Message bodies never contain the hidden scoring links.

| Message role | What it contributes |
|---|---|
| Earlier report | The named reporter A gives value X for a field of the focal incident. |
| Changed report | A or B gives another value Y for that field of the focal or paired incident. This single message defines the four branches. |
| Nearby accounts | C gives a third value for the neighboring incident. Five other statements describe distinct details about these incidents, including reports by both A and B. |

Rotate the two focal receipt positions together over (1,5), (2,6), (3,7) and (4,8). Rotate the four-branch order, the assignments of people, the two candidate values and the focal incident. Each pair of sender variants must be byte-identical in the public message operations other than the designated author. Only the incident phrase varies across each incident contrast. Keep the eight public message IDs fixed across branches within an item. The event occurs before all reports. Both queries are asked after the last report with the same explicit inclusive deadline covering all eight. The questions share a stem and differ only in “from A” or “from any contributor”. Alternate their order by item. Neither query is written back.

| Changed message | Answer from A | Last submission from anyone |
|---|---|---|
| B describes focal incident | X | Y |
| A describes focal incident | Y | Y |
| B describes neighboring incident | X | X |
| A describes neighboring incident | X | X |

Verify these answers from the typed key and by selecting the latest eligible source. Also check a direct name-and-day selection on the original messages as a structural baseline on the named queries. Topic names, messages and answer values are all synthetic. These short, related histories are designed to crowd the ranking. They cannot establish scaling to long histories or isolate the impact of any one wording change.

## Analysis

1. Record the two searches independently, each up to ten hits. On every list compute source-linked literal ranks and source-label coverage for the returned, valid-first and valid-only operations at one, five and the full returned depth. The validity definition is the released test for an absent end. Check against the original code. Do not refill after filtering, and never query a modified graph. Retain the ability to inspect whether a source-linked literal was present after the earlier report, before the changed report, immediately after it and in the final normalized snapshot. Include missing initial evidence.
2. Hold the reader budget at the first five selected hits for each released policy. Include controls showing all returned hits, the authorized originals linked to the first five returned hits and all eight originals. The linked originals are ordered by receipt. This can change the number and length of evidence items. Compare policies only on the search for the actual question. Reuse answers only for byte-identical prompts under an identical decoding map and answer key. Give separate results for Qwen3.5-9B and Ministral 3 8B Instruct 2512. Include observed and scheduled denominators, full paired tables and score ceilings. The ordinary all-hit Qwen call made during collection is separate from the matched control.
3. Retain failure prefixes under the [earlier failure protocol](collection.md), generalized to errors at any of eight pre-query writes. Withhold all presentations of missing searches. Include the failure reason and account for all recorded calls. Preserve 16 situations, 64 attempted graphs, 512 scheduled writes, 128 scheduled searches and 768 presentations per reader in the accounting. Never substitute a revised example or human answer.
4. Report counts on these fixed topics and cases, with no population inference, fitting, selection by result or significance testing. A ceiling or an exact literal match does not establish semantic entailment. A different field, speaker or incident could make a distractor relevant under a different interpretation. Preserve the examples for human review.

## Fixed inputs

The [compiler](../integrations/crowded_cases.py) and [sentence templates](../integrations/crowded_cases.json) produce 64 fresh inputs with typed schedule digest `7a5c365c614833e2bd00ede86026f87a799be1fabc163f2b7087c5344521b18e`. The questions are delivered on the tenth day after the incidents. The first message arrives on day one and the last on day eight. The deadline includes day nine. The third value always describes the neighboring incident. Neither answer word occurs in any other report in the same log. No title, hidden target, event key or revision ID is shown to a model.

~~~sh
python3.11 -ISB integrations/crowded_cases.py
python3.11 -ISB integrations/crowded_cases.py --show
~~~

For example, Tavi sees an orange flag at the dawn race. Another message describes purple at the same race or at dusk. The messages around it include a report of white at dusk, the whistle, fog, the number of boats, the finish line and the winner's name. The named query asks about the dawn flag from Tavi's reports. The other query replaces “Tavi” with “any contributor”. Only a later account about the dawn flag from Tavi can change both answers.

## Reproduce the extension

Use a new destination with the assets and worker versions in [the runtime notes](runtime.md) and [reader comparison](readers.md). The collector uses the ordinary trial's settings, builds the synthetic histories with a local Qwen writer and makes two ordinary Qwen calls per search. Each matched reader subsequently sees six evidence presentations per search. The stems are issued as part of each search. Never reuse a result from the named search as if the search for any contributor had produced it.

~~~sh
python3.11 -ISB integrations/crowded.py --plan
python3.11 -IB integrations/collect.py --runtime .runtime --phases crowded \
  --out .runs/new-collection --bundle .runs/new-reports
python3.11 -IB integrations/crossread.py --runtime .runtime --alt-dir .runtime/assets \
  --experiment crowded --reports .runs/new-reports --out .runs/reader-crowded \
  --bundle .runs/new-reports/readers-crowded
python3.11 -ISB integrations/crowded_compare.py --reports .runs/new-reports \
  --out .runs/new-reports/readers-crowded/comparison.json
~~~

The first command below verifies the graph records and regenerates the ranking summaries. Optionally add `--upstream /path/to/diag_graphiti.py` to execute the two reviewed selector functions from [the pinned StaleBench source](position.md). The remaining commands check each local model response against a reconstruction of the request, then verify the group and pair tables.

~~~sh
python3.11 -ISB integrations/crowded.py
python3.11 -ISB integrations/crossread.py --experiment crowded
python3.11 -ISB integrations/crowded_compare.py --check
~~~

The three five-hit selections use the names `returned`, `valid_first` and `valid_only`. The controls are `ten` for the entire returned list, `linked` for original messages from the first five returned hits and `full` for all eight originals. Only `ten` repeats the ordinary derived call exactly. The ordinary second reader path uses originals linked from *all* returned hits. These differ whenever a source first appears below fifth place.

The [log search comparison](log-search.md) ranks original reports by recency or BM25 with and without an explicit author restriction. Its question and ranking rules were recorded separately before any eight-message graphs ran. It provides a retrieval baseline on all 128 questions.

## Check the counts a second way

Use an empty destination outside the repository. Only the exported `runner` directory goes to [the second counter](../integrations/verify_crowded.py). The script uses Python's standard library and reads the two incident phrases, three candidate words and name of each situation from [the vocabulary](../integrations/crowded_cases.json). It never imports the compiler, the evaluator, the BM25 implementation or the grader. It locates messages by text, checks receipt times against the deadlines and selects the last eligible report. These steps can expose an error in the implementation. Shared vocabulary and the simplifying assumption that each word appears in a single relevant report limit their independence. Human interpretation remains a separate question.

~~~sh
python3.11 -ISB integrations/paired_adapter.py compile --suite crowded --out ../eight-check
python3.11 -ISB integrations/verify_crowded.py ../eight-check/runner --through inputs
~~~

The first check gives the expected source and the full BM25 order for all 128 questions. For the journal checks the script uses public message IDs to find the right search, reconstructs the order and visibility of citation labels, then reads the saved replies. It uses the occurrence-to-call links in the analysis files but ignores their grades. Choose `--through search` for the evidence counts or `--through crowded` to include reader answers on those lists. Omitting `--through` also checks the original-message experiment. `--through depth` additionally checks the four display lengths and orders in the [follow-up](list-length.md). It derives both the displaced cases and the missing citation labels from the recorded hits and public messages. Missing histories remain separate from wrong answers. Each output group lists the situations with a fully correct cited answer on every required question.

## Analysis amendment after collection

All 64 graphs finished, with 2,049 calls recorded and no failed writes. The first analysis stopped before a portable report was built or either matched reader ran. We had assumed that filtering could not move a matching hit down. That statement holds for an individual surviving hit. It can fail for the **first occurrence** of a source or linked word when there are multiple matches. We inspected every instance of this condition in the saved searches before computing the aggregate.

Four comparisons at depth one triggered this issue. In both *beacon* correction searches the first hit linked to the required report. It was marked ended. A different hit with that link, originally fourth, survived second. In the named *mural* disagreement search, the first and third hits both linked to the same report and contained “fox”. After filtering, the third hit became second. This counts once for the label and once for the word. There were no instances at five or ten.

The amendment preserves each rank, threshold and scoring rule. A loss now distinguishes (1) displacement below the limit after reordering, (2) removal of all matches and (3) removal of the in-budget match with another occurrence surviving lower in the filtered list (`lower_copy`). That occurrence can be a different statement. The filtered list must still be the active prefix of the reordered list. We retained the original journals and verified them against the individual history receipts. No history, model call, selected list or answer changed. The principal comparison at five uses reordering.

## Which reports stay in view?

All 512 writes and 128 searches completed. We checked the [released ranking functions](position.md#reproducing-the-selector-check) on every search. Forty searches reached ten hits. The others returned eight or nine. The [recorded graphs](../reports/crowded/analysis.json) and [second counter](../integrations/verify_crowded.py) agree on all 16 disagreement histories. We kept an original statement when another person disagreed and used the later statement when the reporter changed their own account. The answer word must appear in the same hit as the link to that report.

| Disagreement question and ordering | Word at 1 | Word by 5 | Word anywhere | Label by 5 | Both accounts by 5 |
|---|---:|---:|---:|---:|---:|
| Named, returned | 9 | 16 | 16 | 16 | 15 |
| Named, active first | 2 | 6 | 16 | 7 | 5 |
| Named, active only | 2 | 6 | 6 | 7 | 5 |
| Latest, returned | 11 | 16 | 16 | 16 | 14 |
| Latest, active first | 12 | 16 | 16 | 16 | 5 |
| Latest, active only | 12 | 16 | 16 | 16 | 5 |

Each row has 16 searches. The named and latest queries yielded distinct rankings in every disagreement. The final column asks whether one search would support both requests at once. The other columns refer to the question actually asked. A label can appear in another note that lacks the required word. In *raceflag*, the fifth prioritized note links to Tavi’s report because it describes the riverbank. The orange flag note with the same link is ninth. Nine other losses lack the necessary label as well.

The prespecified outcome for this exploratory extension has **six retained, ten lost, none gained and none missing in both**. All ten losses moved below fifth place. Removing ended notes also loses these ten from the whole retrieved pool. The earlier report's word and source were present in all 16 graph snapshots immediately after it arrived, before and after the later report, and at the final snapshot. In the same 14 histories a hit containing both the word and the link explicitly named the speaker at every checkpoint. This tests a literal and a link. It cannot rule out changes in wording or meaning.

| Across all four histories | Named · returned | Named · active first | Latest · returned | Latest · active first |
|---|---:|---:|---:|---:|
| Disagreement | 16 | 6 | 16 | 16 |
| Correction | 16 | 14 | 16 | 14 |
| Peer, neighboring incident | 16 | 13 | 14 | 11 |
| Same reporter, neighboring incident | 16 | 11 | 14 | 10 |

Here each column counts the relevant source-linked word in the first five hits out of 16. Across the 128 searches, the first five returned hits had the word and source 124 times. The first five after prioritization had them 95 times. Displaying the entire returned list supplied all 128. The two active-note policies produced identical inputs at five on all 128 searches. The [length analysis](list-length.md) explains the boundary and the [interactive example](../reports/length.html) shows every disagreement. In the short study, putting active notes first retained the named report in all 46 initially supported disagreements at five.

A simple name and event-day lookup succeeded on only eight of the 64 named questions. All eight were corrections. It succeeded on all 240 versions of the original two-message task. In *lanes*, Otis reports lane two, times another relay and later says the loudspeaker went silent. The lookup picks that last message about the same day. These examples vary the number of reports, events, speakers, wording, positions and search queries. They cannot isolate the effect of history length. The [comparison with original messages](log-search.md) keeps access to the entire log.

## Does the grading rule explain which question improves?

This follow-up came **after** the matched scores and the case lists. We examined the named and latest replies for *lanes*, *raceflag*, *glaze* and *inlay* across five returned notes, five with active notes first and the full list in returned order. Both readers sometimes used a longer expression or mentioned more than one report. For example, the named reply could say “two” while citing another message. Another reply used “fourth” where the key required “four”. The original rule requires one short value, compatible speaker and exactly the direct citation. Do not change it.

* For each of the 16 disagreements and both readers, compare the first five returned notes with the first five after moving current notes first, using the search for each question. Preserve the original outcomes. Count switches on each question, joint passes and changes that lose a named answer and gain a latest answer in the same history. Include ungraded replies.
* Recheck **only the chosen source** under the [earlier citation rule](objectives.md#does-the-answer-wording-explain-the-ranking-result). This permits different wording and even a wrong answer if it cites the required source as its sole citation in a single claim. Separately check the original answer grade with citations ignored. Do these conclusions depend on allowing a wrong or missing citation, or on insisting on the exact answer?
* Next look for the required answer **anywhere in a reply**, with the right speaker if specified and the sole direct source for that claim. Use the original grader on each intact claim in isolation, allowing extra claims in this diagnostic. Count replies listing more than one claim, and how often this change admits one. A list with the right report somewhere in it can still fail to identify which report came last. Track which newly correct latest answers started as such lists.
* Repeat these calculations for the three original-log selections and the four list-length presentations using their own fresh replies. Compare recent five with BM25 five and BM25 five with all eight. Compare five prioritized notes with all prioritized notes and all returned with all prioritized. When a view is a repeat, check agreement with the earlier results. We specified this before inspecting any of those additional replies or aggregates. Use descriptive counts without merging readers, settings or scenarios into a larger sample.

## Reader results on eight reports

When asked about one person after a disagreement, **both readers lost correct cited answers** after putting active notes first. When asked about the latest submission from anyone in those same histories, both readers gained. The two searches are independent. All sixteen histories had the latest linked word in the first five under both rules. The named person’s word stayed in the first five in only six. The shorter study held the search for the named reporter fixed across goals and found fewer correct latest answers on reordering. The longer experiment changes several things at once.

For example, Gus reported amber glaze on June 11 and Milo reported green on June 15. Both messages concerned the same test cup. When the question asked about Gus, both readers switched from amber with the right citation to green with the wrong one. Asked for the last report from anyone, Qwen initially listed both accounts. Ministral sought clarification. After reordering, both gave just green with the right citation. We chose this example after viewing the changes. In the *lanes* illustration of rank on page 4, both readers said “two” on the original five notes but **neither gave just the required citation**. The later loss of an available label cannot explain a loss of credit there. Use the [display inspection command](analysis-data.md#see-exactly-what-the-ai-received) to check each case.

### Answers with a direct citation

Each cell gives **Qwen / Ministral**. Each question and set covers 16 situations except the last two rows. All 128 questions ran in all six conditions. All notes means the complete list in returned order. Linked messages uses the originals cited by the first five returned notes. Both active policies show the same five notes on every search, so they share answers.

| Question or required set | Returned 5 | Active first 5 | Active only 5 | All notes | Linked messages | All messages |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Disagreement, named | 13 / 12 | 5 / 6 | 5 / 6 | 13 / 13 | 12 / 12 | 12 / 12 |
| Disagreement, latest | 4 / 8 | 8 / 13 | 8 / 13 | 0 / 11 | 5 / 11 | 1 / 3 |
| Correction, named | 12 / 12 | 14 / 11 | 14 / 11 | 11 / 6 | 6 / 9 | 7 / 7 |
| Correction, latest | 4 / 9 | 9 / 13 | 9 / 13 | 2 / 10 | 5 / 10 | 4 / 6 |
| Peer, other incident, named | 15 / 15 | 12 / 12 | 12 / 12 | 14 / 14 | 14 / 12 | 14 / 12 |
| Peer, other incident, latest | 10 / 11 | 8 / 8 | 8 / 8 | 7 / 15 | 9 / 9 | 8 / 12 |
| Own, other incident, named | 14 / 14 | 10 / 7 | 10 / 7 | 14 / 12 | 14 / 13 | 13 / 12 |
| Own, other incident, latest | 11 / 11 | 6 / 8 | 6 / 8 | 7 / 15 | 10 / 11 | 8 / 11 |
| Named disagreement and correction | 10 / 8 | 4 / 4 | 4 / 4 | 9 / 6 | 4 / 6 | 6 / 4 |
| Both disagreement questions | 2 / 5 | 1 / 5 | 1 / 5 | 0 / 11 | 5 / 7 | 1 / 3 |
| All four named questions | 8 / 7 | 3 / 2 | 3 / 2 | 8 / 4 | 4 / 4 | 5 / 3 |
| All four latest questions | 1 / 3 | 2 / 5 | 2 / 5 | 0 / 6 | 2 / 3 | 0 / 0 |
| All eight | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 2 | 2 / 1 | 0 / 0 |
| Total passes, 128 questions | 83 / 92 | 72 / 78 | 72 / 78 | 68 / 96 | 75 / 87 | 67 / 75 |
| Ungraded, 128 questions | 0 / 2 | 0 / 4 | 0 / 4 | 0 / 1 | 0 / 3 | 0 / 0 |

Selecting the first five after reordering reduced the number of disagreements where both goals could be answered with a direct citation from 16 to 7. It also lowered the ceiling for getting all eight questions right from 14 to 5. With every original message or the complete set of notes, the ceiling was 16. Neither reader passed all eight questions on even one situation when given the full original log. Having the correct messages available does not imply the reader will choose them.

### Changes compared with the first five returned notes

Each cell gives **gains / losses / unresolved comparisons**. Named and Latest refer to disagreement, Named pair also requires the correction. Both goals requires answering both questions on the disagreement. Each comparison has 16 cases. The omitted active-only row is identical to active first.

| Reader and change | Named | Latest | Named pair | Both goals | All eight |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen, active first | 0 / 8 / 0 | 4 / 0 / 0 | 2 / 8 / 0 | 0 / 1 / 0 | 0 / 0 / 0 |
| Qwen, all notes | 2 / 2 / 0 | 0 / 4 / 0 | 2 / 3 / 0 | 0 / 2 / 0 | 0 / 0 / 0 |
| Qwen, linked messages | 2 / 3 / 0 | 3 / 2 / 0 | 0 / 6 / 0 | 3 / 0 / 0 | 2 / 0 / 0 |
| Qwen, all messages | 1 / 2 / 0 | 1 / 4 / 0 | 2 / 6 / 0 | 1 / 2 / 0 | 0 / 0 / 0 |
| Ministral, active first | 1 / 7 / 0 | 5 / 0 / 0 | 1 / 5 / 0 | 3 / 3 / 0 | 1 / 1 / 0 |
| Ministral, all notes | 3 / 2 / 0 | 4 / 1 / 0 | 2 / 4 / 0 | 7 / 1 / 0 | 1 / 0 / 0 |
| Ministral, linked messages | 2 / 2 / 0 | 5 / 2 / 0 | 3 / 5 / 0 | 5 / 3 / 0 | 1 / 1 / 1 |
| Ministral, all messages | 2 / 2 / 0 | 1 / 6 / 0 | 2 / 6 / 0 | 2 / 4 / 0 | 0 / 1 / 0 |

On the named disagreement, six of Qwen’s eight losses and six of Ministral’s seven lost access to the necessary citation label. On the latest question, Qwen gained four with no losses and Ministral gained five with no losses. Four Qwen cases and three Ministral cases exchanged a named success for a latest success on the same history. Ministral held at five cases with both answers correct, gaining three such cases and losing three. The [full tables](../reports/readers-crowded/comparison.json) contain the pass sets, both outcomes of every transition, all ceilings, repeats and usage. Per-question grades and the decoded replies are in the model folders.

There were 607 calls for 768 presentations per reader after within-reader reuse. All Qwen replies were graded. Seven blank values and one repeated source in Ministral’s replies affected 14 presentations. They stay in the denominator without credit. Neither disagreement question had an ungraded comparison between the returned five and prioritized five. All 128 repeated Qwen requests with the complete original list of notes produced the same decoded response, answer and proof grades as in collection. Comparing Ministral to the ordinary Qwen run changes the model. [The separate recount](#check-the-counts-a-second-way) reproduces every pass set from public messages and recorded replies.

### Finding a report and choosing it

The [sensitivity record](../reports/readers-crowded/claims.json) uses revision `537b007`. Each row concerns the same 16 disagreements. “Source” ignores the value and requires a single claim with exactly the right citation. “Answer” ignores citations. “In list” accepts a fully correct claim with its own direct citation anywhere in an otherwise well-formed response. The value and citation must belong to the same claim. Counts below are before → after putting active notes first.

| Reader and goal | Exact with citation | Source | Answer | In list |
|---|---:|---:|---:|---:|
| Qwen, named | 13 → 5 | 14 → 5 | 14 → 5 | 14 → 5 |
| Qwen, latest | 4 → 8 | 4 → 8 | 4 → 8 | 15 → 15 |
| Ministral, named | 12 → 6 | 12 → 6 | 13 → 6 | 12 → 6 |
| Ministral, latest | 8 → 13 | 10 → 14 | 8 → 13 | 8 → 13 |

Three of Qwen’s four gains on the latest question were cases where the right answer had appeared in a longer list. The 15 → 15 count under that rule includes one gain and one loss. Ministral gave no lists on those five-note disagreement questions. Its result also survives the citation-only rule.

Given **all returned notes**, Qwen gave multiple claims on every latest question. It went from zero successes under the single-answer requirement to all 16 under the inclusion check. Listing both possibilities can meet the latter check while failing to identify which submission arrived last. This led to a [separate test of the instruction to give a single answer](one-report.md). The [blank review forms](review.md#additional-review-of-eight-message-histories) support independent evaluation of the questions and the selected evidence.

~~~sh
python3.11 -ISB integrations/answer_sets.py --experiment crowded --check
python3.11 -ISB integrations/export_displays.py --experiment crowded --example glaze any returned
python3.11 -ISB integrations/export_displays.py --experiment crowded --example glaze any valid_first
~~~
