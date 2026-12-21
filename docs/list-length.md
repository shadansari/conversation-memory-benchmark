# When can reordering have the same effect as hiding old notes?

This follow-up was chosen **after seeing the eight-message retrieval results**, including the loss of 10 named targets at five, and the [amendment to the depth-one analysis](crowded.md#analysis-amendment-after-collection). The first matched reader run was in progress. We had monitored its call count without examining its answers. The graph journal already contained ordinary Qwen responses. The two-report and three-question results were known. This is exploratory. No earlier outcome or planned reader presentation changes.

## Observation and prediction

The [released StaleBench selectors](position.md) preserve the relative order within two lists. Write A for the active hits and E for the ended ones. “Active first” returns A followed by E. “Active only” returns A. The application takes the first *k* hits, without a new search. These two inputs must coincide whenever A has at least *k* entries or E is empty. Otherwise active first includes the first min(|E|, *k* − |A|) ended entries. This is a property of stable partition followed by a cutoff. It does not depend on the reader.

In the 128 eight-message searches, the active count ranges from five to nine. Thus the two policies show the reader exactly the same notes at five. In all 16 disagreements the named speaker’s linked word was in the first five returned results. Prioritizing active notes left six. The ten other first occurrences then ranked seventh (three), eighth (five) or ninth (two). Nothing in this observation tells us how many additional cited answers a reader will actually give if the other notes return.

## What to vary

* Check the equality rule for each limit from one to ten. Count matching ordered lists, actual identical presentations, presence of the requested source label and presence of its linked word. On the original two-message disagreements use only the named searches. On the new eight-message disagreements give the named and latest searches separately. Check all 128 new searches. Never pool these samples. Confirm each hit selection against the released code.
* Collect fresh answers for the same 128 eight-message searches from each reader. Compare active first at five with active first on the entire returned list. Include all active hits and the entire list in its returned order. These four presentations include two repeat controls from the [six-presentation experiment](crowded.md). Use the same renderer, local models, instructions, exact grade with direct citation, and reuse rule. Do not read earlier grades to select cases.
* The focal comparison is **named disagreement with active first, five to all**. Report changes for all 16 situations and show separately what happened on the ten displaced cases. Of those ten, nine also lost the ability to cite the original report. Separate changes in available labels from changes in answers. Compare with keeping active hits alone at full depth and with reordering the complete list. The latter keeps all the notes and the source headers. The former can retain other sources. Changing depth can also change the number of notes, source headers, citation numbers, and token count.
* Report gains, losses, ties, unresolved outcomes and changes in the two repeat controls. Include all eight question types, both disagreement goals jointly and the named correction/disagreement pair. Account for each occurrence and distinct request. Do not use a result at one limit to choose a different evaluation threshold. The depth curve concerns source availability only. Reader calls test five and the full returned list, which contains eight to ten hits here. This does not test the effect of expanding a store search beyond its returned pool.

## Explore the result

Open [What fits in five notes?](../reports/length.html) locally. We chose the relay example after inspecting the search lists. Otis’s answer about the senior relay starts first. Prioritizing active hits puts it seventh. Moving the slider from five to seven brings the answer back into view. Removing ended hits leaves the note out at every depth. Switch to the latest question or try the other fifteen disagreements. Expand either list to check the original messages and the exact notes linked to them. Select **Show five** or **Show all available** to see both AIs’ recorded answers, their citations translated to original message numbers and the count correct for each model. We ran the readers at these two limits. Other slider settings show the available evidence alone. Each of the 384 grades has a call number in the corresponding reader journal. At five the two active policies share a presentation on every question. The counts include both settings.

## Reconstruct and rerun

Revision `ab908c1` records the follow-up design. The two schedules use the original ranked lists. [The curve](../reports/list-length.json) compares the actual ordered hits, displayed evidence and citation maps with the prediction at each depth. The optional upstream check uses the [pinned selector functions](position.md#reproducing-the-selector-check).

~~~sh
python3.11 -ISB integrations/list_length.py --check
python3.11 -ISB integrations/list_length.py --check --upstream /path/to/diag_graphiti.py
python3.11 -ISB integrations/depth_read.py --plan
~~~

The original two-message study has 48 eligible disagreements at the later cutoff. The second experiment has 64 fresh eight-message histories, with a named and an unrestricted search on each. Each group below uses the same order of limits. “Same” checks the equality of the two active-note policies. The other two rows count where the requested linked word is present after reordering, out of the 16 new disagreements. The numbers are opportunities to read the report. They require no judgment of a model answer.

| Limit on hits | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Same, 48 short disagreements | 48 | 31 | 26 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| Same, 128 longer searches | 128 | 128 | 128 | 128 | 128 | 126 | 106 | 65 | 20 | 12 |
| Named person, longer | 2 | 4 | 5 | 6 | 6 | 6 | 9 | 14 | 16 | 16 |
| Latest submission, longer | 12 | 15 | 15 | 15 | 16 | 16 | 16 | 16 | 16 | 16 |

The first five active hits filled every display in the longer test. At full depth 12 of 128 longer searches had no ended notes. In a longer application the number of active hits, the amount of repetition and the number of ended claims per source could all change.

Use `--experiment depth` with the [local reader procedure](readers.md), storing separate copies for the two models in `reports/readers-depth`. The plan contains 479 distinct requests for 512 presentations per reader. SHA-256 of requests and assignments is `049e55dd21a53bf84611df4f3b4d6562a5bf14daa7e9ec22c7ba8c239028ee14`. On every search, at least one displayed label changes its referent between the first five prioritized hits and the full prioritized list. We rescore against the original report ID. The full list in original and prioritized order has identical headers and label mapping.

~~~sh
python3.11 -ISB integrations/crossread.py --experiment depth --plan
python3.11 -ISB integrations/crossread.py --experiment depth
python3.11 -ISB integrations/depth_read.py --out reports/readers-depth/comparison.json
python3.11 -ISB integrations/depth_read.py --check
~~~

Use the third command on fresh replies only. The final command verifies an existing record.

## Reader results

The main question here was how often increasing the limit recovered a named answer when we put active notes first. On the 16 disagreements, Qwen went from **5 to 12** correct cited answers with eight gains and one loss. Ministral went from **6 to 15** with nine gains and no losses. Every gain came from the ten cases where the shorter list lacked the named reporter’s linked word. The readers recovered seven and eight answers respectively among the nine that had also lost their label. The one remaining case with a label but no linked word was *raceflag*. Both gained it.

The same increase in depth hurt answers to a different question. Asked for the **latest report from anyone**, Qwen went from 8 to 1 and Ministral from 13 to 7. Five Qwen situations and four Ministral situations gained a named success and lost a latest success. The [comparison](../reports/readers-depth/comparison.json) includes every pass set, gain, loss, unresolved answer and label ceiling. These are the same sixteen histories under two separate searches. No history was added after inspecting the results.

### The relay and the test cup

Consider the relay illustrated in the [list explorer](../reports/length.html). At five prioritized notes neither reader could cite Otis’s message. At full depth both correctly answered “two” with his citation. When asked for the latest report of the winning lane, both now gave Otis’s lane and cited his message. Jori’s later account should have supplied the answer. At five both had cited Jori. Qwen had said “four” and Ministral “fourth”. Our exact rule gave credit only to Qwen. The change in source occurred in both. The test concerns the latest reported lane, with the speaker determined by receipt time.

For the glaze example in the [six-presentation comparison](crowded.md#reader-results-on-eight-reports), increasing the limit let both readers recover Gus’s amber and cite his report. This time only Ministral selected Milo’s green with the right report when asked for the latest submission. Qwen listed both accounts with the right citations. We chose both examples for the earlier analyses, before collecting these new replies.

### All questions

Counts are **Qwen / Ministral** out of 16 per question or required set, except as marked. “Active first all” shows all eight to ten returned notes with active notes first. “Active only all” uses the entire active subset. “All returned” preserves the original order. The 10 and 9 rows are subsets of the named disagreements.

| Question or required set | Active first 5 | Active first all | Active only all | All returned |
| --- | ---: | ---: | ---: | ---: |
| Disagreement, named | 5 / 6 | 12 / 15 | 6 / 6 | 13 / 13 |
| Disagreement, latest | 8 / 13 | 1 / 7 | 8 / 12 | 0 / 11 |
| Correction, named | 14 / 11 | 5 / 8 | 14 / 11 | 11 / 6 |
| Correction, latest | 9 / 13 | 1 / 8 | 9 / 12 | 2 / 10 |
| Peer, other incident, named | 12 / 12 | 14 / 14 | 13 / 12 | 14 / 14 |
| Peer, other incident, latest | 8 / 8 | 9 / 15 | 9 / 11 | 7 / 15 |
| Own, other incident, named | 10 / 7 | 13 / 12 | 10 / 7 | 14 / 12 |
| Own, other incident, latest | 6 / 8 | 6 / 15 | 7 / 10 | 7 / 15 |
| Named disagreement and correction | 4 / 4 | 3 / 7 | 5 / 5 | 9 / 6 |
| Both disagreement questions | 1 / 5 | 1 / 6 | 1 / 3 | 0 / 11 |
| All four named questions | 3 / 2 | 3 / 4 | 4 / 3 | 8 / 4 |
| All four latest questions | 2 / 5 | 0 / 4 | 3 / 6 | 0 / 6 |
| All eight | 0 / 1 | 0 / 2 | 1 / 1 | 0 / 2 |
| Ten displaced, named | 0 / 0 | 8 / 9 | 0 / 0 | 8 / 7 |
| Nine missing labels, named | 0 / 0 | 7 / 8 | 0 / 0 | 7 / 6 |
| Total passes, 128 questions | 72 / 78 | 61 / 94 | 76 / 81 | 68 / 96 |
| Ungraded, 128 questions | 0 / 4 | 0 / 0 | 0 / 1 | 0 / 1 |

The number of questions with a usable citation label rose from 98 to 128 when showing all prioritized notes. The complete active subset supplied 101 labels and recovered no named successes on the ten displaced histories. A necessary label was available for both disagreement questions in seven of sixteen histories at five and with all active notes. All sixteen offered it for both questions with either full list.

### Paired changes

Each cell gives **gains / losses / unresolved comparisons** among the same 16 situations. Named and Latest concern disagreement. Named pair adds the named correction. Both goals requires both questions after disagreement. “5 to all” keeps active notes first and expands the display. The second comparison adds the ended notes at the bottom of the full active list. The third puts active notes first with every note, header and citation number held fixed.

| Reader and change | Named | Latest | Named pair | Both goals | All eight |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen, 5 to all | 8 / 1 / 0 | 0 / 7 / 0 | 1 / 2 / 0 | 1 / 1 / 0 | 0 / 0 / 0 |
| Qwen, all active to all | 8 / 2 / 0 | 0 / 7 / 0 | 1 / 3 / 0 | 1 / 1 / 0 | 0 / 1 / 0 |
| Qwen, reorder full list | 1 / 2 / 0 | 1 / 0 / 0 | 0 / 6 / 0 | 1 / 0 / 0 | 0 / 0 / 0 |
| Ministral, 5 to all | 9 / 0 / 0 | 1 / 7 / 0 | 5 / 2 / 0 | 4 / 3 / 0 | 2 / 1 / 0 |
| Ministral, all active to all | 9 / 0 / 0 | 0 / 5 / 0 | 4 / 2 / 0 | 3 / 0 / 0 | 1 / 0 / 0 |
| Ministral, reorder full list | 3 / 1 / 0 | 0 / 4 / 0 | 3 / 2 / 0 | 0 / 5 / 0 | 2 / 2 / 0 |

Qwen succeeded on both disagreement questions in just one case at each limit. It lost *roost* and gained *bib*. Ministral gained four such successes and lost three. With all notes, simply putting active notes first reduced Ministral’s joint successes from 11 to 6, all losses. Both full orders supplied every required citation. A loss of access to the source label cannot explain those five changes.

Each model made 479 calls for 512 presentations. The two control displays each repeated 128 previous requests per reader. All 512 control occurrences across the two readers matched both the decoded replies and the grades. Four blank values and one duplicate source made five Ministral replies ungradable across six presentations. We retained them without credit. None affected the two main disagreement comparisons. All Qwen replies could be graded.

### Lists of claims

The [additional screens](../reports/readers-depth/claims.json) use the same disagreements. Cited requires a single correct answer with the right source. Source checks the single citation alone. Answer ignores citations. Multiple counts replies with several claims. In list looks for a complete correct claim with its own citation anywhere in the reply.

| Reader and display | Question | Cited | Source | Answer | Multiple | In list | Ungraded |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen, Active first 5 | Named | 5 | 5 | 5 | 0 | 5 | 0 |
| Qwen, Active first 5 | Latest | 8 | 8 | 8 | 8 | 15 | 0 |
| Qwen, Active first all | Named | 12 | 13 | 15 | 0 | 12 | 0 |
| Qwen, Active first all | Latest | 1 | 1 | 1 | 14 | 14 | 0 |
| Qwen, Active only all | Named | 6 | 6 | 6 | 0 | 6 | 0 |
| Qwen, Active only all | Latest | 8 | 8 | 8 | 8 | 16 | 0 |
| Qwen, All returned | Named | 13 | 13 | 15 | 1 | 14 | 0 |
| Qwen, All returned | Latest | 0 | 0 | 0 | 16 | 16 | 0 |
| Ministral, Active first 5 | Named | 6 | 6 | 6 | 0 | 6 | 0 |
| Ministral, Active first 5 | Latest | 13 | 14 | 13 | 0 | 13 | 0 |
| Ministral, Active first all | Named | 15 | 15 | 15 | 0 | 15 | 0 |
| Ministral, Active first all | Latest | 7 | 7 | 7 | 2 | 9 | 0 |
| Ministral, Active only all | Named | 6 | 6 | 6 | 0 | 6 | 0 |
| Ministral, Active only all | Latest | 12 | 13 | 12 | 0 | 12 | 0 |
| Ministral, All returned | Named | 13 | 13 | 14 | 1 | 14 | 0 |
| Ministral, All returned | Latest | 11 | 12 | 11 | 0 | 11 | 0 |

On the latest question Qwen’s exact single answers fell by seven when the limit rose. Counting a correct claim anywhere in the reply, the loss was one overall, with one gain and two losses. The corresponding Ministral loss under this broader rule was four overall, with two gains and six losses. The ability to repeat the right claim and the ability to select it need separate checks.

~~~sh
python3.11 -ISB integrations/answer_sets.py --experiment depth --check
python3.11 -ISB integrations/export_displays.py --experiment depth --example lanes disagree named all_first
python3.11 -ISB integrations/export_displays.py --experiment depth --example lanes disagree any all_first
~~~

The [independent recount](crowded.md#check-the-counts-a-second-way) with `--through depth` reproduces both focal subsets and all exact cited pass sets using the public messages, vocabulary and saved replies. The complete-list comparison holds the source IDs and labels fixed. The five-to-all comparison changes the text, the number of notes and which messages the labels denote. Seven, eight and nine are ranks of available evidence. We did not query readers with each intermediate display.
