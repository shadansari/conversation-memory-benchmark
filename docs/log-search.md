# Searching original messages

This is a supplementary check on the [eight-report design](crowded.md). We chose it after inspecting all its templates and the two-message study's graph results, while the original two-reader comparison was still running. No graph in the eight-report design had run. This document records the choice before computing rankings. The extension changes no collection plans or focal outcomes.

## Question and scope

When all eight submitted messages are accessible, how often would a simple log search supply the required original report? This is an alternative to searching extracted facts. Every message has one author and one report ID. The relevant ID appears on an original message that contains its required value verbatim. For graph results, a hit can link to multiple messages, or restate their content differently. Five messages and five facts can differ in length and information. Compare retrieval opportunities only. There is no claim about a reader's ability to answer from these lists.

Use public text, authors, receipt times and the question. Every query is issued after the last message and all reports are authorized, so neither dates nor access need to be inferred. For each question compute all four lists.

1. Order all reports by decreasing receipt time.
2. Use the same order, retaining only reports by an author explicitly named in the question, or all reports when no author is named.
3. Rank the eight reports by BM25.
4. Keep only eligible authors in that BM25 ranking, under the rule in step 2.

Recognize an author by an exact token match ignoring case. Every contributor name is one token. A question names at most one contributor. This advantage would be harder to achieve with pronouns, aliases or overlapping names. Use no parsed target, revision ID, answer word list, incident name list, branch indicator or position rule. The ranker never sees the key.

## Fixed lexical score

Use [BM25](https://doi.org/10.1561/1500000019) with the positive inverse document frequency and constants in the [Lucene 10.3.1 documentation](https://lucene.apache.org/core/10_3_1/core/org/apache/lucene/search/similarities/BM25Similarity.html). This is a direct Python calculation. It does not use Lucene's analyzer or length encoding.

* Tokenize the case-folded strings into runs of ASCII letters and digits. Include the complete question once per distinct term, including function words. Each document consists of one author token followed by its message text. Never include the receipt timestamp or ID as a token.
* Estimate frequencies in that episode's eight reports. For each query term with count `f` in a message of length `L`, let `d` count documents containing the term, `N = 8` and `A` be mean document length. Sum `log(1 + (N - d + 0.5)/(d + 0.5)) × 2.2 f / (f + 1.2 (0.25 + 0.75 L/A))`. Round final scores to 12 decimal places and favor the more recent receipt on ties. Keep all eligible reports including zero-score ones. Apply author restriction after scoring on the same collection.

## Reporting

Count how often the source itself occurs at ranks one and five or earlier. Give results for the named and any-contributor questions by branch, across both questions in the disagreement branch and across all eight questions per situation. Keep the names of situations that pass. Show the distribution of eligible list lengths so a result forced by a short list is obvious. Retain every case even if a separately collected graph fails. The graph comparison must use the intersection when any graphs are missing.

This check can weaken the practical case for a specialized memory system on short histories. It can also reveal that an author match alone is insufficient when the same person describes several events on a single day. Neither observation would identify the best approach to long or private histories. All cases are exclusively synthetic.

## Observations

Design revision `e8aca4c` preceded the rankings. The [record](../reports/log-search.json) contains ordered source IDs and ranks on every question. The full schedule has 64 logs and 128 questions. Each cell below counts successes at one and at five, in that order, out of the same 16 situations. “Author” restricts the ranking when the query names a contributor.

| Required source | Recent | Recent + author | BM25 | BM25 + author |
|---|---:|---:|---:|---:|
| Disagreement, named | 0 / 4 | 0 / 16 | 6 / 16 | 13 / 16 |
| Disagreement, any | 4 / 16 | 4 / 16 | 8 / 16 | 8 / 16 |
| Correction, named | 4 / 16 | 8 / 16 | 8 / 16 | 8 / 16 |
| Correction, any | 4 / 16 | 4 / 16 | 8 / 16 | 8 / 16 |
| Peer, other incident, named | 0 / 4 | 0 / 16 | 8 / 16 | 13 / 16 |
| Peer, other incident, any | 0 / 4 | 0 / 4 | 5 / 16 | 5 / 16 |
| Own, other incident, named | 0 / 4 | 0 / 16 | 6 / 16 | 7 / 16 |
| Own, other incident, any | 0 / 4 | 0 / 4 | 5 / 16 | 5 / 16 |
| Both disagreement questions | 0 / 4 | 0 / 16 | 0 / 16 | 6 / 16 |
| All eight questions | 0 / 4 | 0 / 4 | 0 / 16 | 0 / 16 |

BM25 over all eight reports puts the required submission within the first five on every question. Restricting the named questions to one author's reports guarantees coverage at five for *any* ordering in this design. Of 64 such lists, 32 have three eligible reports and 32 have four. Any-contributor questions always have eight eligible messages.

The two disagreement queries require different sources. Inspecting the first choices afterward, unconditional BM25 picked the same source for both questions 15 times. Its six successes for the named query and eight successes for the latest submission were disjoint. Author restriction left the same first choice in five cases and put both required sources first in six. The paper should give this simple comparator alongside the graph results. Exhaustive access to eight short reports is cheap.

~~~sh
python3.11 -ISB integrations/log_search.py --check
~~~

Use `--out` with a fresh filename to regenerate. The [implementation](../integrations/log_search.py) validates the public-input boundary. [Tests](../tests/test_log_search.py) include a hand-computed score, recency ties, name disambiguation and a complete recount.

## Do readers use those five reports?

We added this secondary question **after inspecting the raw-message ranking counts**, before writing any eight-report graph, collecting the following responses or inspecting the matched reader aggregate for the two-report test. It does not change the graph experiment, its six presentations or its outcomes. The motivating observation is unusually favorable to the simple baseline. All required reports occur within the first five BM25 results. A retrieval-only comparison cannot tell us what a reader will do with that opportunity.

Use a separate set of reader calls on all 128 scheduled queries, even if a graph fails. Give Qwen and Ministral exactly the following presentations of the authorized original messages. Both five-message conditions show the same number of sources.

* The last five by receipt.
* The first five by unconditional BM25 as defined above. The author is one document token. There is no explicit author restriction.
* All eight in receipt order as a fresh control.

In every condition, **present the selected messages in ascending receipt order**. Only selection uses rank. Keep the existing prompt, decoding, source headers and reuse key. For the all-eight control compare matched inputs and replies with the graph experiment wherever both exist. Keep full counts for the raw-message comparison and restrict cross-experiment comparisons to common questions. The external comparison cannot hold the number of tokens, source labels, message types or competing evidence constant.

The main comparison in this supplement is the change in directly cited answers on *both* disagreement questions in the same situation, from recent five to BM25 five. Also give the named disagreement and correction pair, each of the eight individual questions and complete sets. Give paired gains and losses, unresolved comparisons and ceilings from missing labels. Compare BM25 five to all eight. Reconcile each retrieved source against the recorded rankings. A useful failure is a required value and link being available but the model still choosing the wrong report. Use counts on these sixteen authored situations, with no statistical extrapolation or claim about longer histories.

The selection plan requires 382 distinct requests per model for 384 presentations. It is specified in revision `7ee0de0`. The compiled assignment has digest `2b15f65cde1acc4c048bced47ad22161aaa1a3ae2387d385d4d3d9b5ba7b4865`. All three lists can be reconstructed directly from the log.

~~~sh
python3.11 -ISB integrations/log_read.py --plan
python3.11 -ISB integrations/crossread.py --experiment log --plan
~~~

Use `--experiment log` and a new destination with the [local reader procedure](readers.md). Store the portable copy in `reports/readers-log` for comparison. The [analysis](../integrations/log_read.py) reads the separate eight-message graph receipts only after forming the raw-log requests. It requires the matching graph reader records to compare the all-eight control. The graph collection cannot influence the raw-log eligibility list.

~~~sh
python3.11 -ISB integrations/crossread.py --experiment log
python3.11 -ISB integrations/log_read.py --out reports/readers-log/comparison.json
python3.11 -ISB integrations/log_read.py --check
~~~

Use a new output path when regenerating a comparison that already exists. The check runs against the repository path above.

## Reader results

*Can a better selection of five messages help the same AI answer both questions in a disagreement?* Out of 16 situations, Qwen got both right in one with recent messages and four with BM25. Ministral went from two to six. These were gains without losses on the joint test. Switching from BM25 to all eight messages reduced joint successes to one and three respectively.

The two individual questions moved in opposite directions. The named person’s original report reached the reader in four disagreements with recency and in all 16 with BM25. Of nine Qwen gains on this question, all nine recovered a previously missing label. Ten of eleven Ministral gains did so. On the latest-submission question the required message was present in all 16 with either selection, yet Qwen went from nine correct cited answers to five. Ministral went from 14 to eight.

### Exact answers and direct citations

Each cell gives **Qwen / Ministral**. Single questions and required sets have 16 opportunities. The final two rows count individual questions out of 128. Four recent-message replies from Ministral had a blank value and stay in the denominator without credit. All other replies were graded. The [comparison record](../reports/readers-log/comparison.json) lists every eligible case and grade.

| Question or required set | Recent 5 | BM25 5 | All 8 |
| --- | ---: | ---: | ---: |
| Disagreement, named | 4 / 3 | 13 / 14 | 12 / 12 |
| Disagreement, latest | 9 / 14 | 5 / 8 | 1 / 3 |
| Correction, named | 12 / 15 | 8 / 8 | 7 / 7 |
| Correction, latest | 9 / 12 | 7 / 6 | 4 / 6 |
| Peer, other incident, named | 4 / 4 | 14 / 15 | 14 / 12 |
| Peer, other incident, latest | 4 / 3 | 10 / 13 | 8 / 12 |
| Own, other incident, named | 3 / 4 | 12 / 13 | 13 / 12 |
| Own, other incident, latest | 3 / 4 | 10 / 13 | 8 / 11 |
| Named disagreement and correction | 1 / 2 | 7 / 6 | 6 / 4 |
| Both disagreement questions | 1 / 2 | 4 / 6 | 1 / 3 |
| All four named questions | 0 / 2 | 5 / 6 | 5 / 3 |
| All four latest questions | 0 / 0 | 2 / 2 | 0 / 0 |
| All eight | 0 / 0 | 2 / 1 | 0 / 0 |
| Total passes, 128 questions | 48 / 59 | 79 / 90 | 67 / 75 |
| Ungraded, 128 questions | 0 / 4 | 0 / 0 | 0 / 0 |

Across all questions, recency supplied the right report 68 times and BM25 supplied it 128 times. With recent reports, only four situations could meet the citation requirement for both disagreement questions, or for all eight. With BM25 and the full set, all 16 could. Both readers made exactly 31 more correct cited answers with BM25 than with recency. These counts pool different questions that can move in opposite directions.

### Paired changes

Each cell gives **gains / losses / unresolved comparisons** out of 16. Named and Latest refer to disagreement. Named pair requires the named question after disagreement and correction. Both goals requires both questions after disagreement. A known failure on one question makes the set fail even when another is ungraded.

| Reader and change | Named | Latest | Named pair | Both goals | All eight |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen, recent to BM25 | 9 / 0 / 0 | 2 / 6 / 0 | 6 / 0 / 0 | 3 / 0 / 0 | 2 / 0 / 0 |
| Qwen, BM25 to all | 1 / 2 / 0 | 0 / 4 / 0 | 1 / 2 / 0 | 0 / 3 / 0 | 0 / 2 / 0 |
| Ministral, recent to BM25 | 11 / 0 / 0 | 1 / 7 / 0 | 6 / 2 / 0 | 4 / 0 / 0 | 1 / 0 / 0 |
| Ministral, BM25 to all | 1 / 3 / 0 | 0 / 5 / 0 | 1 / 3 / 0 | 1 / 4 / 0 | 0 / 1 / 0 |

We also compared these results with the [graph experiment](crowded.md#reader-results-on-eight-reports). With five returned notes, Qwen and Ministral got both disagreement questions right in two and five situations respectively. With five BM25 messages the counts were four and six. This includes three gains and one loss for Qwen and four gains and three losses for Ministral. Changing from the five prioritized notes to BM25 messages gave three gains and no losses for Qwen and four gains and three losses for Ministral. A message can be longer than a note and different selections can expose different competing claims. The small paired results do not establish a general preference for either approach.

Both readers made 382 calls for 384 presentations each. All 128 full-log comparisons per reader reproduced both grades. All Ministral replies matched. On the *weave* named question with a peer describing another incident, Qwen supplied “Mina” in its optional speaker field on the repeat, previously empty. Both replies said “zigzags” with the same direct citation. No other decoded answer changed.

### Does the correct claim appear anywhere?

The [alternative grades](../reports/readers-log/claims.json) concern the same 16 disagreements. Cited requires a single correct answer with its direct source. Source and Answer check these components separately. Multiple counts replies listing several claims. In list accepts a fully correct claim anywhere in the response, including a correct single reply.

| Reader and display | Question | Cited | Source | Answer | Multiple | In list | Ungraded |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen, Recent 5 | Named | 4 | 4 | 4 | 0 | 4 | 0 |
| Qwen, Recent 5 | Latest | 9 | 10 | 9 | 4 | 13 | 0 |
| Qwen, BM25 5 | Named | 13 | 14 | 13 | 2 | 15 | 0 |
| Qwen, BM25 5 | Latest | 5 | 5 | 7 | 8 | 12 | 0 |
| Qwen, All 8 | Named | 12 | 13 | 12 | 3 | 15 | 0 |
| Qwen, All 8 | Latest | 1 | 2 | 1 | 13 | 13 | 0 |
| Ministral, Recent 5 | Named | 3 | 4 | 3 | 0 | 3 | 0 |
| Ministral, Recent 5 | Latest | 14 | 15 | 14 | 1 | 15 | 0 |
| Ministral, BM25 5 | Named | 14 | 14 | 14 | 0 | 14 | 0 |
| Ministral, BM25 5 | Latest | 8 | 9 | 8 | 1 | 9 | 0 |
| Ministral, All 8 | Named | 12 | 12 | 13 | 0 | 12 | 0 |
| Ministral, All 8 | Latest | 3 | 5 | 3 | 5 | 7 | 0 |

On the latest report, allowing multiple claims narrows the difference between recency and BM25 for Qwen to one. For Ministral the gap is still six. Giving all eight messages to Qwen lets it include the right cited claim on 13 of the 16 latest questions, yet it selects that answer alone just once.

~~~sh
python3.11 -ISB integrations/answer_sets.py --experiment log --check
~~~

The [independent calculation](crowded.md#check-the-counts-a-second-way) recovers the same BM25 ranks, all source IDs and all groups of cited successes from the public inputs and reply journals.

## Checking which other report was present

We added this descriptive check **after** seeing the counts above, looking at the repeat discrepancy and inspecting the ranking for *raceflag*. For each disagreement on the latest question, record whether the first person’s report was present in the recent five, the BM25 five, both or neither. Count gains, losses, unchanged passes, unchanged misses and unresolved comparisons for each group. Record the direction when a named success appears on the same history as a latest loss. Group by the actual display and answer with the original exact rule. Retain all 16. The two displays can differ in other reports, placement and citation numbers. Even a perfect association would not isolate the effect of one competitor.

### Both accounts in view

On the **latest** question the five BM25 messages showed both competing accounts all 16 times. The recent five showed both four times. The [display check](../reports/readers-log/overlap.json) records each position and transition. The remaining groups, where BM25 dropped or never showed the earlier account, were empty. Each row below compares recent five to BM25 five on the same stories. No reply here was ungraded. The rightmost column is a subset of losses.

| Reader | Earlier account | Cases | Right both times | Wrong both times | Gains | Losses | Lost latest and gained named |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen | Added | 12 | 2 | 4 | 0 | 6 | 5 |
| Qwen | Already present | 4 | 1 | 1 | 2 | 0 | 0 |
| Ministral | Added | 12 | 5 | 0 | 0 | 7 | 7 |
| Ministral | Already present | 4 | 2 | 1 | 1 | 0 | 0 |

All new latest-answer losses came from the twelve displays which added the earlier account. Both readers gained a named success and lost a latest success on *raceflag*, *strata* and *weave*. Neither had a change in the opposite direction. The two questions require different sources. A reader that always selected the same report could get at most one of them right.

In *raceflag*, Tavi described the starter’s flag at the dawn race as orange. Mina later reported purple. Both readers picked purple for the latest question with the recent five. Tavi’s message was absent. BM25 supplied both accounts. Both readers now picked orange correctly when asked about Tavi. On the latest question, Ministral also said orange. Qwen gave three claims, including Mina’s purple with the right citation and a white flag from the dusk race. In the latest display Mina’s message moved from second to fourth. Several things besides the choice of accounts changed. We selected this example after inspecting the results.

~~~sh
python3.11 -ISB integrations/log_overlap.py --check
python3.11 -ISB integrations/export_displays.py --experiment log --example raceflag disagree any bm25
~~~
