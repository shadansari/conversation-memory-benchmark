# Does the reader follow the date or the order of the notes?

This is an exploratory check at the reader interface. We wrote it after seeing both [three-question results](objectives.md), the *roof* example and the alternative grading checks. It uses those same 48 fictional disagreements and two sets of extracted notes. We examined the notes for dates and language about timing before choosing this design. The source headers contain the receipt times. No stored passage showed either receipt date. The original *loaf* notes do contain the words “final report”. They stay in the test. No grades from the new prompts were available when we wrote the plan. Nothing here changes an earlier result.

## Why this test

When the latest submission moved into first place, both readers sometimes switched to the wrong message. Changing a search ranking can move several notes together. A high rank can coincide with an order of presentation the reader finds difficult. A different issue is that the first report in our earlier tests always had the first citation number and the earlier timestamp. Can a reader tell which report came last when these clues disagree?

[Oh et al., §3](https://arxiv.org/pdf/2610.32191v1#page=3) exchange collection dates between two versions of a source and test both presentation orders. Their reference answer stays the same. They ask about a version at a particular time, so a new collection date cannot establish a change in the text. We adapt this control to a case where the *role* of receipt time changes with the question. [Kurfali and Östling, pp. 34366–34367](https://aclanthology.org/2025.emnlp-main.1742.pdf#page=6) report that the order of contradictory passages can matter and that positions differ across models and layouts. We expect neither a universal preference for the last passage nor an explanation of internal attention from two readers.

## Follow a single case

Keep the slate note linked to Arin’s R1 and the tile note to Ada’s R2. Assign August 15 to one message and August 17 to the other. Ask what arrived last by August 18. Then ask for each person by name. Nobody corrects their own report. The illustrated pattern applies even if the reader sees the notes in reverse.

| Report that arrived last | Latest from anyone | Arin | Ada |
|---|---|---|---|
| R2 | tile, R2 | slate, R1 | tile, R2 |
| R1 | slate, R1 | slate, R1 | tile, R2 |

Use the two orders of the entire displayed note list, as returned and reversed. Swapping the values of the two `received` fields must leave the source header order, citation map, names, question, note texts, note order and event date unchanged. Reversing the notes must leave the headers and the link from each note to its source unchanged. Apply the same date swap to the recorded current-first order as a secondary link back to the earlier ranking comparison. Its order stays fixed across the date switch. It can coincide with one of the other orders. Never recalculate graph validity or run another search. These altered displays are controlled inputs for testing the reader, with no claim that writing the reports in reverse would produce that graph.

## What to count

For each model and wording separately, count all 48 situations in the denominator. For the four combinations of date assignment and forward or reverse note order, our first question is **how often the reader cites the later submission on all four** when asked for the most recently received report from anyone. Use [the same citation-only rule](objectives.md#does-the-answer-wording-explain-the-ranking-result). Count how often the reader can also select both people’s messages by name throughout. Compare with exact answer and source credit. The latter requires each person's own value when named and the later person's value for “any contributor”. Include each question, date and order, missing or ungraded responses, and gains and losses after reversing the notes. Repeat the earlier returned versus current-first check under each date assignment and compare fresh matching responses with the previous study.

Keep the four citation choices for each case. Distinguish always citing R1, always citing R2, consistently using the later or earlier receipt, changing only with note order, other patterns, and no single mapped source in one or more replies. In a descriptive subset where there are exactly two notes, each with its own sole source and linked answer word, mark choosing the first or last *displayed* note on all four. Determine that subset using evidence only, before collecting new answers. Do not remove any other example from the full analysis. The exact-credit check may reject an otherwise reasonable wording. A correct citation alone is insufficient evidence of a correct answer.

Use the same local Qwen and Ministral readers, instructions, decoding, input limits and question strings. Gather fresh replies for all combinations, including controls. Reuse only byte-identical prompts with identical label maps and keys within the same phase. Each wording gives 48 × 3 questions × 2 dates × 3 orders = 864 presentations per model. Preserve every response and the link to the call that generated it. Give counts only. A reader can fail by favoring a label, a list position, an association with a name or a common value. These factors can coincide here. Holding both headers and label numbers fixed cannot separate them.

## Fixed requests

The design is in revision `0a628d8`. We constructed all inputs and selected the two-note subset before running either reader. There are 34 such lists with original wording and 29 with reworded reports. These are the cases where each of two notes links to a different single source and contains the required word for that source. This automatic screen cannot detect every case of misattribution. The order of the links relative to the labels can differ by situation.

| Second message | Presentations | Calls per reader | SHA-256 of requests and assignments |
|---|---:|---:|---|
| Original | 864 | 624 | `1a02ff6c9872476c75afab0b0937747ff185d042e914632dc2ceebd7d4b6f0dd` |
| Rephrased | 864 | 636 | `f17ea38aec5caa37449ec4110521e8e848ba54df45667852d96d4fe8e29053e7` |

Reconstruct the assignment and choose the phase with these commands. Use `wording` in place of `study` for the second run. The [reader procedure](readers.md) describes the assets and local loopback runtime. Use fresh output folders for live calls.

~~~sh
python3.11 -ISB integrations/receipt_order.py --experiment study --plan
python3.11 -ISB integrations/crossread.py --experiment receipt-study --plan
~~~

The [audit](../integrations/receipt_order.py) rebuilds each request with the frozen renderer. It checks the report labels and question against a separate reconstruction of the original answer words and key. It then verifies the saved replies and compares the fresh controls with the earlier [three-question study](objectives.md). To replay the stored replies use the commands below. To create a comparison file from a new run, replace `--check` with `--out` and a fresh filename.

~~~sh
python3.11 -ISB integrations/crossread.py --experiment receipt-study
python3.11 -ISB integrations/receipt_order.py --experiment study --check
~~~

The four choices in each record use the order (returned, original dates), (returned, swapped dates), (reverse, original dates), (reverse, swapped dates). A choice of `1` means R1, `2` means R2, `-` marks no single mapped source and `?` marks an ungraded reply. Thus `2121` always selects the later message. `1122` changes only with display order. The same four choices are stored for each named question.

## Reading the displays by where the required note appears

We added the following breakdown **after** seeing the full original tables and the new *roof* replies. On the original text we had seen Qwen cite the right latest source on 47 returned lists with recorded dates and 23 with exchanged dates. Reversing the notes gave 40 and 44. The first analysis assigned 28 cases to Other. We knew the aggregate four-way grades, including 12 Qwen citation successes across all four displays on the 34 two-note cases. The rephrased run was under way. We had not examined its replies. This breakdown uses the saved displays only.

With exactly two notes and a different word and link on each one, we can identify the position of the required source independently of the original search ranking. Use the **existing two-note subsets** (34 and 29) without changing membership. Every disagreement presents the required word once in each position under each date assignment. For each model and wording, report correct single citations and exact cited answers to Latest separately by which source arrives later (R1 or R2) and whether its note comes first or last. Compare first to last within each source. Count gains, losses and ungraded pairs. Give the corresponding named question, which has the same required answer and source for that display. Compare the same situations on both questions. Count how often the reader gets both names right throughout yet misses Latest in at least one display.

Also count the exact four-choice patterns for Latest across all 48, including any unmatched or unreadable reply. Cross the two wordings by joint four-display success on the same 48 situations, keeping ungraded comparisons distinct. Give the intersection of the two-note sets for context. Changes in the graph text, number and order of notes can accompany rephrasing. R1 and R2 are also fixed source-list positions. These counts cannot separate a label preference from a header-position effect, establish that an answer was inferred from a note or validate any result on new cases.

## Original wording

Both readers cited the correct latest message in **47 of 48** disagreements with the original dates and order. Across all four displays of the same stories, Qwen followed the later date in **15** and Ministral in **33**. The AIs could still identify both people by name on all four displays in 47 and 44 situations. Getting the source right for all three questions throughout left 15 and 31 successes. Requiring the exact answer too left 13 and 25.

### An example to try

Open [Which report arrived last?](../reports/order.html) locally. Arin’s report describes slate. Ada’s describes tile. With Ada’s receipt later, both readers cited her in the original order. Reversing the notes kept Ministral on tile and moved Qwen to slate. Now give Arin the later date. Both cited Arin in either order. When asked for a specific person, both readers selected that person’s message throughout the four displays. This is the same example chosen after the earlier ranking results. It has four notes, so it is outside the two-note subset.

Try **Current notes first** with the original dates. Both readers cite Arin, even though Ada’s later report now appears first. With the dates exchanged, the same answer about Arin is correct. **Right source** and **Answer and source** change the criterion on the summary across all 48. They agree for this roof example. The displayed note order is the one the reader actually received. The graph and search remain unchanged.

### Success on each question

In each cell below **source / exact** counts two ways of grading the *same* answers. Source requires a single claim citing only the requested message. Exact also requires the short answer and accepts an omitted speaker or the correct one. An ungraded reply earns no credit. Each of the first four columns uses **48 situations**. Recorded has R2 arriving last, Swapped has R1 arriving last. Found uses the returned note order. Reversed flips that order while keeping the source headers fixed.

First reporter always asks for the person linked to R1. Second reporter always asks for the person linked to R2, even after swapping dates. Latest asks about the last submission from either person. Both names requires both named questions. All three also requires Latest. All four requires the same situation to pass every combination of dates and order. The last column repeats that joint test on the specified two-note subset. Here that subset has **34** situations.

| Reader | Question | Recorded, found | Recorded, reversed | Swapped, found | Swapped, reversed | All four | Two notes |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen | Latest | 47 / 41 | 40 / 34 | 23 / 20 | 44 / 38 | 15 / 13 | 12 / 10 |
| Qwen | First reporter | 48 / 41 | 47 / 41 | 48 / 41 | 47 / 41 | 47 / 41 | 34 / 29 |
| Qwen | Second reporter | 48 / 41 | 48 / 42 | 48 / 41 | 48 / 42 | 48 / 41 | 34 / 29 |
| Qwen | Both names | 48 / 40 | 47 / 41 | 48 / 40 | 47 / 41 | 47 / 40 | 34 / 29 |
| Qwen | All three | 47 / 39 | 39 / 33 | 23 / 20 | 43 / 38 | 15 / 13 | 12 / 10 |
| Ministral | Latest | 47 / 36 | 39 / 31 | 43 / 36 | 42 / 36 | 33 / 27 | 27 / 22 |
| Ministral | First reporter | 47 / 37 | 46 / 40 | 48 / 39 | 48 / 40 | 46 / 37 | 34 / 27 |
| Ministral | Second reporter | 48 / 40 | 48 / 39 | 47 / 39 | 47 / 38 | 46 / 37 | 32 / 25 |
| Ministral | Both names | 47 / 37 | 46 / 37 | 47 / 36 | 47 / 36 | 44 / 35 | 32 / 25 |
| Ministral | All three | 46 / 36 | 37 / 30 | 42 / 33 | 41 / 32 | 31 / 25 | 25 / 20 |

### Which citations repeated?

The first seven counts partition all 48 situations using the four citations on Latest. Later and Earlier follow a date. R1 and R2 always choose that label, even when the date changes. Order only changes the label with the direction of the notes and ignores the dates. Other covers remaining complete patterns. No choice means at least one reply lacked a single mapped citation, including a request for clarification or an ungraded reply. The final two counts apply only to the two-note subset and identify the same displayed position in all four replies.

| Reader | Later | Earlier | R1 | R2 | Order only | Other | No choice | First note | Last note |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen | 15 | 0 | 0 | 0 | 5 | 28 | 0 | 0 | 3 |
| Ministral | 33 | 0 | 1 | 2 | 1 | 10 | 1 | 0 | 1 |

Only five Qwen patterns and one Ministral pattern changed exclusively with note order. A blanket rule of always selecting the last displayed note matches three Qwen cases and one Ministral case in the two-note subset. Neither reader always picked the first note in any of those cases. An order change can matter for one date assignment and leave the other unaffected.

### Did reversing the list help?

With recorded dates, Qwen gained one and lost eight latest citations after reversal. With the same notes but exchanged receipt dates it gained 25 and lost four. Its score went from 23 to 44 in the latter comparison. For Ministral the first change was from 47 to 39 and the second from 43 to 42. The latter comparison includes one ungraded response. Each result uses the same 48 situations.

The next table changes the note order starting from the returned list. Each change is **gains / losses / unresolved comparisons** out of 48. Source checks a single citation. Cited checks the exact answer with citation. The middle column headed Active first gives the new **source / exact** totals. Other columns compare reversing the whole list or moving active notes first with the same dates, question and evidence.

| Reader | Dates | Question | Reverse, source | Reverse, cited | Active first | Active first, source | Active first, cited |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen | Recorded | Latest | 1 / 8 / 0 | 1 / 8 / 0 | 43 / 37 | 0 / 4 / 0 | 0 / 4 / 0 |
| Qwen | Recorded | First reporter | 0 / 1 / 0 | 0 / 0 / 0 | 48 / 41 | 0 / 0 / 0 | 0 / 0 / 0 |
| Qwen | Recorded | Second reporter | 0 / 0 / 0 | 1 / 0 / 0 | 48 / 42 | 0 / 0 / 0 | 1 / 0 / 0 |
| Qwen | Swapped | Latest | 25 / 4 / 0 | 21 / 3 / 0 | 36 / 31 | 13 / 0 / 0 | 11 / 0 / 0 |
| Qwen | Swapped | First reporter | 0 / 1 / 0 | 0 / 0 / 0 | 48 / 41 | 0 / 0 / 0 | 0 / 0 / 0 |
| Qwen | Swapped | Second reporter | 0 / 0 / 0 | 1 / 0 / 0 | 48 / 42 | 0 / 0 / 0 | 1 / 0 / 0 |
| Ministral | Recorded | Latest | 0 / 8 / 0 | 1 / 6 / 0 | 41 / 32 | 0 / 6 / 0 | 0 / 4 / 0 |
| Ministral | Recorded | First reporter | 0 / 0 / 2 | 3 / 0 / 2 | 47 / 38 | 0 / 0 / 0 | 1 / 0 / 0 |
| Ministral | Recorded | Second reporter | 0 / 0 / 0 | 0 / 1 / 0 | 48 / 40 | 0 / 0 / 0 | 0 / 0 / 0 |
| Ministral | Swapped | Latest | 2 / 3 / 1 | 2 / 2 / 1 | 45 / 38 | 2 / 0 / 1 | 2 / 0 / 1 |
| Ministral | Swapped | First reporter | 0 / 0 / 0 | 1 / 0 / 0 | 48 / 39 | 0 / 0 / 0 | 0 / 0 / 0 |
| Ministral | Swapped | Second reporter | 1 / 1 / 0 | 1 / 2 / 0 | 47 / 39 | 1 / 1 / 0 | 1 / 1 / 0 |

Prioritizing active notes changed 23 of the 48 lists. With original dates it cost both readers four correct answers with citations, as in the [earlier comparison](objectives.md#does-first-place-help-answer-the-latest-report-question). With the header dates exchanged it gained Qwen eleven and Ministral two. In the swapped test the graph still treats the same notes as active.

Every reader made 624 calls covering 864 presentations. There were 288 control presentations per reader across 213 distinct inputs. Every control reproduced its earlier reply and grade. All Qwen replies could be graded. Three blank values in Ministral’s replies affected four presentations. Two occurred under the recorded dates and reversed order when asking for R1. One affected both the returned and active-first orders on Latest with exchanged dates. There were no missing presentations. The [full record](../reports/readers-receipt-study/comparison.json) includes the source patterns, each pass set, the members of every paired change and all unresolved cases. The [independent recount](analysis-data.md#recount-the-date-and-instruction-comparisons) reproduced the credited sets from the exported inputs and replies.

### Put the later report first or last

The chime shows why we checked the actual note order. We gave Ilia’s bronze report the later receipt date. The source list began with Ilia and ended with Ravi. We kept it that way. With bronze above copper, Qwen answered copper and cited Ravi. With copper above bronze, Qwen answered bronze and cited Ilia. Asked for Ilia by name instead, it cited Ilia’s report on both displays. The instructions specified receipt dates and gave no rule connecting the order of notes to those dates.

Only 31 of the 34 returned lists in this subset started with the note linked to R1. For *clock*, *soundcheck* and *tracks*, it came second. Looking up the note by its link, we found the following.

* When R1 was later, Qwen picked that source 14 times with its note first and 34 times with its note last. Ministral went from 32 to 34. All changes here were gains.
* When R2 was later, the corresponding changes were 29 to 34 and 28 to 34. Again there were no losses.
* With the *same target in the same display*, naming that later person gave 34 correct citations under each combination of receipt assignment and note order for each reader. Exact answers were less consistent. For example, on the R1 comparison Qwen went from 12 to 29 exact answers with a citation on Latest and gave 29 in either order when asked by name.

The difference can appear even with only two short notes in view. A label that happens to be first in our source list has a fixed number. Here we can change the position of the note without changing that number. The two sources still differ in author, text and which report the memory store processed first.

## Rephrased reports

We rewrote the second report and rebuilt the graph. The event, senders, intended values and questions stayed the same. In the earlier run [we also varied which question the reader saw](objectives.md). As before, a cell gives **the right source / the exact answer with that source**. All four requires the same story to succeed with either date assignment and either order. Each total is out of 48, except the two-note column, which uses 29.

| Reader | Question | Recorded, found | Recorded, reversed | Swapped, found | Swapped, reversed | All four | Two notes |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen | Latest | 48 / 41 | 39 / 33 | 21 / 19 | 42 / 36 | 13 / 10 | 9 / 6 |
| Qwen | First reporter | 48 / 41 | 48 / 42 | 48 / 41 | 48 / 42 | 48 / 41 | 29 / 25 |
| Qwen | Second reporter | 48 / 41 | 48 / 40 | 48 / 42 | 48 / 40 | 48 / 40 | 29 / 24 |
| Qwen | Both names | 48 / 38 | 48 / 38 | 48 / 39 | 48 / 38 | 48 / 37 | 29 / 22 |
| Qwen | All three | 48 / 38 | 39 / 31 | 21 / 18 | 42 / 32 | 13 / 10 | 9 / 6 |
| Ministral | Latest | 43 / 34 | 34 / 24 | 41 / 33 | 42 / 35 | 24 / 16 | 20 / 14 |
| Ministral | First reporter | 47 / 37 | 46 / 39 | 47 / 37 | 46 / 39 | 46 / 37 | 29 / 23 |
| Ministral | Second reporter | 48 / 38 | 45 / 33 | 48 / 40 | 42 / 31 | 42 / 31 | 29 / 22 |
| Ministral | Both names | 47 / 36 | 43 / 33 | 47 / 36 | 40 / 31 | 40 / 30 | 29 / 21 |
| Ministral | All three | 42 / 32 | 32 / 23 | 41 / 31 | 36 / 27 | 23 / 15 | 20 / 13 |

Qwen cited each named author on every one of the four displays for all 48 situations. It picked the right source on all four displays of Latest in 13. On the returned order alone, it cited the right latest source in 48 cases with the recorded dates and 21 with the dates swapped. Ministral changed less in that one comparison, from 43 to 41. Its four-way success count on Latest was 24.

### Which source appeared four times?

The first seven columns use all 48. The two position checks on the right use only the 29 two-note situations.

| Reader | Later | Earlier | R1 | R2 | Order only | Other | No choice | First note | Last note |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen | 13 | 0 | 0 | 3 | 4 | 28 | 0 | 0 | 2 |
| Ministral | 24 | 0 | 4 | 3 | 1 | 16 | 0 | 0 | 0 |

### Changes after reordering

As in the original comparison, the change columns show **gains / losses / ungraded comparisons**. Active first gives the new source and exact totals.

| Reader | Dates | Question | Reverse, source | Reverse, cited | Active first | Active first, source | Active first, cited |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen | Recorded | Latest | 0 / 9 / 0 | 0 / 8 / 0 | 39 / 34 | 0 / 9 / 0 | 1 / 8 / 0 |
| Qwen | Recorded | First reporter | 0 / 0 / 0 | 1 / 0 / 0 | 48 / 42 | 0 / 0 / 0 | 1 / 0 / 0 |
| Qwen | Recorded | Second reporter | 0 / 0 / 0 | 0 / 1 / 0 | 48 / 41 | 0 / 0 / 0 | 1 / 1 / 0 |
| Qwen | Swapped | Latest | 24 / 3 / 0 | 20 / 3 / 0 | 36 / 32 | 15 / 0 / 0 | 13 / 0 / 0 |
| Qwen | Swapped | First reporter | 0 / 0 / 0 | 1 / 0 / 0 | 48 / 42 | 0 / 0 / 0 | 1 / 0 / 0 |
| Qwen | Swapped | Second reporter | 0 / 0 / 0 | 0 / 2 / 0 | 48 / 41 | 0 / 0 / 0 | 1 / 2 / 0 |
| Ministral | Recorded | Latest | 1 / 10 / 0 | 2 / 12 / 0 | 40 / 29 | 2 / 5 / 0 | 2 / 7 / 0 |
| Ministral | Recorded | First reporter | 0 / 0 / 2 | 2 / 0 / 2 | 47 / 38 | 0 / 0 / 1 | 1 / 0 / 1 |
| Ministral | Recorded | Second reporter | 0 / 3 / 0 | 0 / 5 / 0 | 46 / 34 | 0 / 2 / 0 | 0 / 4 / 0 |
| Ministral | Swapped | Latest | 4 / 3 / 0 | 4 / 2 / 0 | 42 / 35 | 2 / 1 / 0 | 2 / 0 / 0 |
| Ministral | Swapped | First reporter | 0 / 0 / 2 | 2 / 0 / 2 | 47 / 38 | 0 / 0 / 1 | 1 / 0 / 1 |
| Ministral | Swapped | Second reporter | 0 / 6 / 0 | 0 / 9 / 0 | 46 / 36 | 0 / 2 / 0 | 0 / 4 / 0 |

With recorded dates, moving active notes to the front changed 30 lists. On Latest, Qwen gained one exact cited answer and lost eight. Ministral gained two and lost seven. Swapping dates but keeping those same priorities produced 13 gains with no losses for Qwen and two gains with no losses for Ministral.

There were 636 calls for 864 displays per reader. Every one of the 288 repeated presentations, made from 234 distinct inputs, reproduced its earlier response and grade. All Qwen replies could be scored. Six Ministral replies had a blank value, affecting eight presentations. Each was on the first reporter question. Neither reader missed a scheduled presentation. The [rephrased record](../reports/readers-receipt-wording/comparison.json) gives the replies by case and grade.

## Compare positions and questions

Only the note linked to the required source changes its position relative to the other note. The source list stays fixed. When the question changes from Latest to the named question, we choose the sender of that same later report. Keep the same note, date and number in each comparison. The two-note screen used no answers.

Each cell gives **before → after (gains / losses / ungraded pairs)**. Source counts just the citation. Cited also requires the correct answer. N is 34 for original reports and 29 for rephrased reports.

| Wording | Reader | Later | Test | Latest, first to last | Named, first to last | Latest to named, first | Latest to named, last |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Original | Qwen | R1 | Source | 14 → 34 (20 / 0 / 0) | 34 → 34 (0 / 0 / 0) | 14 → 34 (20 / 0 / 0) | 34 → 34 (0 / 0 / 0) |
| Original | Qwen | R1 | Cited | 12 → 29 (17 / 0 / 0) | 29 → 29 (0 / 0 / 0) | 12 → 29 (17 / 0 / 0) | 29 → 29 (0 / 0 / 0) |
| Original | Qwen | R2 | Source | 29 → 34 (5 / 0 / 0) | 34 → 34 (0 / 0 / 0) | 29 → 34 (5 / 0 / 0) | 34 → 34 (0 / 0 / 0) |
| Original | Qwen | R2 | Cited | 24 → 29 (5 / 0 / 0) | 29 → 29 (0 / 0 / 0) | 24 → 29 (5 / 0 / 0) | 29 → 29 (0 / 0 / 0) |
| Original | Ministral | R1 | Source | 32 → 34 (2 / 0 / 0) | 34 → 34 (0 / 0 / 0) | 32 → 34 (2 / 0 / 0) | 34 → 34 (0 / 0 / 0) |
| Original | Ministral | R1 | Cited | 28 → 30 (2 / 0 / 0) | 29 → 30 (1 / 0 / 0) | 28 → 29 (1 / 0 / 0) | 30 → 30 (0 / 0 / 0) |
| Original | Ministral | R2 | Source | 28 → 34 (6 / 0 / 0) | 34 → 34 (0 / 0 / 0) | 28 → 34 (6 / 0 / 0) | 34 → 34 (0 / 0 / 0) |
| Original | Ministral | R2 | Cited | 23 → 27 (5 / 1 / 0) | 27 → 28 (1 / 0 / 0) | 23 → 27 (5 / 1 / 0) | 27 → 28 (1 / 0 / 0) |
| Rephrased | Qwen | R1 | Source | 11 → 29 (18 / 0 / 0) | 29 → 29 (0 / 0 / 0) | 11 → 29 (18 / 0 / 0) | 29 → 29 (0 / 0 / 0) |
| Rephrased | Qwen | R1 | Cited | 10 → 26 (16 / 0 / 0) | 25 → 26 (1 / 0 / 0) | 10 → 25 (15 / 0 / 0) | 26 → 26 (0 / 0 / 0) |
| Rephrased | Qwen | R2 | Source | 25 → 29 (4 / 0 / 0) | 29 → 29 (0 / 0 / 0) | 25 → 29 (4 / 0 / 0) | 29 → 29 (0 / 0 / 0) |
| Rephrased | Qwen | R2 | Cited | 21 → 25 (4 / 0 / 0) | 24 → 25 (1 / 0 / 0) | 21 → 24 (3 / 0 / 0) | 25 → 25 (0 / 0 / 0) |
| Rephrased | Ministral | R1 | Source | 28 → 29 (1 / 0 / 0) | 29 → 29 (0 / 0 / 0) | 28 → 29 (1 / 0 / 0) | 29 → 29 (0 / 0 / 0) |
| Rephrased | Ministral | R1 | Cited | 24 → 25 (1 / 0 / 0) | 23 → 25 (2 / 0 / 0) | 24 → 23 (0 / 1 / 0) | 25 → 25 (0 / 0 / 0) |
| Rephrased | Ministral | R2 | Source | 21 → 29 (8 / 0 / 0) | 29 → 29 (0 / 0 / 0) | 21 → 29 (8 / 0 / 0) | 29 → 29 (0 / 0 / 0) |
| Rephrased | Ministral | R2 | Cited | 15 → 24 (10 / 1 / 0) | 22 → 24 (2 / 0 / 0) | 15 → 22 (8 / 1 / 0) | 24 → 24 (0 / 0 / 0) |

All 29 two-note cases after rephrasing also met the original screen. When R1 arrived last, moving its note from first to last changed Qwen’s source count from 11 to 29. When R2 arrived last it went from 25 to 29. For Ministral the changes were 28 to 29 and 21 to 29. When the later sender was named, every one of these source counts was 29. A correct citation could still accompany the wrong value.

### Can the reader consistently find both people but miss the latest?

Here Both names requires success on all **eight** named questions, including when the requested person sent the earlier report. Latest requires success on **four** questions. We compare both sets on the same stories. A loss means the reader passed every named question but missed at least one Latest. A gain means it got every Latest question but missed at least one named question. An unresolved comparison is a separate category. A known failure on any display rules out passing a set even if another display in that set is ungraded.

| Wording | Reader | Test | Both names to Latest, all 48 | Both names to Latest, two notes |
| --- | --- | --- | --- | --- |
| Original | Qwen | Source | 47 → 15 (0 / 32 / 0) | 34 → 12 (0 / 22 / 0) |
| Original | Qwen | Cited | 40 → 13 (0 / 27 / 0) | 29 → 10 (0 / 19 / 0) |
| Original | Ministral | Source | 44 → 33 (2 / 13 / 1) | 32 → 27 (2 / 7 / 0) |
| Original | Ministral | Cited | 35 → 27 (2 / 10 / 0) | 25 → 22 (2 / 5 / 0) |
| Rephrased | Qwen | Source | 48 → 13 (0 / 35 / 0) | 29 → 9 (0 / 20 / 0) |
| Rephrased | Qwen | Cited | 37 → 10 (0 / 27 / 0) | 22 → 6 (0 / 16 / 0) |
| Rephrased | Ministral | Source | 40 → 24 (1 / 17 / 2) | 29 → 20 (0 / 9 / 0) |
| Rephrased | Ministral | Cited | 30 → 16 (1 / 15 / 0) | 21 → 14 (1 / 8 / 0) |

On the original 34 two-note cases, Qwen cited both people throughout yet missed Latest on at least one display in 22 cases. The reverse never happened. The corresponding counts for Ministral were seven and two. With the second reports rephrased, every reader cited both people throughout the 29 two-note cases. Twenty cases for Qwen and nine for Ministral had at least one miss on Latest.

### Which exact four choices did the readers make?

The digits give the source numbers in returned order (recorded then swapped dates) followed by reversed order (recorded then swapped). The four correct choices are `2121`. One question mark indicates an ungraded response.

| Code | Original Qwen | Original Ministral | Rephrased Qwen | Rephrased Ministral |
| --- | --- | --- | --- | --- |
| 1111 | 0 | 1 | 0 | 4 |
| 1121 | 0 | 0 | 0 | 1 |
| 1122 | 1 | 0 | 0 | 0 |
| 2111 | 4 | 6 | 5 | 9 |
| 2112 | 0 | 1 | 0 | 0 |
| 2121 | 15 | 33 | 13 | 24 |
| 2122 | 3 | 2 | 3 | 3 |
| 2211 | 4 | 1 | 4 | 1 |
| 2221 | 21 | 1 | 20 | 3 |
| 2222 | 0 | 2 | 3 | 3 |
| 2?22 | 0 | 1 | 0 | 0 |

Qwen’s most common pattern was `2221` in both runs. It followed the dates after reversal, but cited R2 under both assignments in the returned order. That pattern differed from consistently taking the last note. The latter matched three original two-note cases and two rephrased ones.

### What changed in the same 48 stories?

Here the comparison is original → rephrased, using the joint scores across four displays throughout. The counts in parentheses retain both directions and unresolved pairs.

| Reader | Test | Latest | Both names | All three |
| --- | --- | --- | --- | --- |
| Qwen | Source | 15 → 13 (4 / 6 / 0) | 47 → 48 (1 / 0 / 0) | 15 → 13 (4 / 6 / 0) |
| Qwen | Cited | 13 → 10 (4 / 7 / 0) | 40 → 37 (0 / 3 / 0) | 13 → 10 (4 / 7 / 0) |
| Ministral | Source | 33 → 24 (3 / 12 / 0) | 44 → 40 (2 / 6 / 2) | 31 → 23 (4 / 12 / 0) |
| Ministral | Cited | 27 → 16 (3 / 14 / 0) | 35 → 30 (3 / 8 / 0) | 25 → 15 (3 / 13 / 0) |

Qwen’s small net change in following the date with its citation, from 15 to 13, includes six newly failing cases and four newly passing ones. Ministral went from 33 to 24, losing twelve and gaining three. Rebuilding a graph can change the number, text and order of the notes. The repeated situations give no independent estimate of accuracy on new stories.

The [paired results](../reports/receipt-positions.json) give each change by story. The [position script](../integrations/date_positions.py) checks the two displays for each question against the source list and links. The [second implementation](../integrations/verify_displays.py) reconstructs subset membership and grades from the public messages and displayed evidence. Each comparison agreed. Run the following after the [display export](analysis-data.md#recount-the-date-and-instruction-comparisons).

~~~sh
python3.11 -ISB integrations/date_positions.py --check
python3.11 -ISB integrations/verify_displays.py .runs/changed-dates --originals .runs/original-displays --by-position
~~~

After seeing the original position results we specified a [separate check of numbers and header order](source-layout.md). We chose it before inspecting responses to the rephrased date test.
