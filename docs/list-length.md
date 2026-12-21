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

Open [What fits in five notes?](../reports/length.html) locally. We chose the relay example after inspecting the search lists. Otis’s answer about the senior relay starts first. Prioritizing active hits puts it seventh. Moving the slider from five to seven brings the answer back into view. Removing ended hits leaves the note out at every depth. Switch to the latest question or try the other fifteen disagreements. Expand either list to check the original messages and the exact notes linked to them. The page concerns available evidence only.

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
