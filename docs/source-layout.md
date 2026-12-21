# Does the report number explain the effect of note order?

## Why check

In the [first receipt study](receipt-order.md#put-the-later-report-first-or-last), Qwen cited the last sender on 14 out of 34 two-note displays when that person was R1 and their note came first. With the same dates and that note last, it scored 34. For R2 the counts were 29 and 34. The number R1 always went to the first person the store had seen. That person also came first in a short list of sources *above* the notes. A reviewer cannot tell which of these associations matters from that experiment.

[Hu and Ramachandran](position.md#authority-display-order-and-source-identity) already varied position, recency, label and authority. [Park, Yoon and Lim](https://arxiv.org/pdf/2612.25252v1#page=4) randomized identifiers in conflicting records. Here we ask whether an apparent difference between two people in the same incident follows the place of their note, the place of their source in a separate list or its citation number. The question determines whether the receipt time matters.

This additional control is exploratory. We chose it after seeing the full original tables, the breakdown by note position and individual replies, including *chime*. The date study on rephrased messages is in progress. No rephrased replies contributed to this choice. We made no changes to that study.

## Fixed inputs and comparisons

Use exactly the original **34 situations** chosen by the earlier automatic two-note check. No selection by answers. Use both receipt assignments, both note orders and two questions for each assignment. Ask for the latest report from anyone, then separately for the same person by name. Each question has the same target on the same display. Run each request independently in a deterministic shuffled order. Use both existing readers and all original settings.

For each of those inputs, cross two more changes.

1. Change which original source gets R1. Update the numbers everywhere, including the links in the notes. A citation of R1 can now refer to either report. Preserve which original report each link identifies.
2. Independently reverse the order of the two headers. Each header gives a number, reporter and time. Move the whole header. Keep the list of notes below the headers fixed for this comparison.

For example, Ilia’s bronze note can come first while the header naming Ilia comes second. That header can say R1 or R2. There is no new message or graph search. Test that only the intended fields differ and that unique decoding recovers the original required source. Repeat every original prompt as a control. Save the new prompts by reconstruction from the frozen reports, all replies, all hashes and the mapping from citation numbers to original reports.

For each reader, 34 × 2 receipt assignments × 2 note orders × 2 questions × 2 header orders × 2 label assignments = **1,088 calls**. The original 272 are repeated fresh. A call interrupted by the deadline stays unobserved. Keep ungraded responses separate from wrong answers.

## What to report

The main question is whether **putting the later note last still improves selection on Latest once both other features are balanced**. Count correct single citations per 34 cases when that note comes first and last, keeping both other features fixed. Give the results for each combination of which person arrived later, that person’s label and their header position. Show the matching named question. Repeat with the exact answer and citation. Include gains, losses and ungraded pairs. Count how many situations show more successes, fewer or a tie across the eight pairs in each situation. An unresolved pair makes that situation unresolved for this direction count.

Compare each of three changes in turn, holding everything else fixed. Move the required note from first to last, move its header from first to last, or switch its label from R1 to R2. Show both directions of individual changes, totals and situations affected at least once. Count how many situations pass every display for each question and both. Compare fresh controls with the original 272 input hashes, responses and grades for each reader. Show the *chime* case because we have already used it, regardless of its result.

Averaging repeated displays is descriptive. Every situation has the same weight. The unit remains a situation. Label assignment, alignment between numbers and the order of sources and numerical order within the notes can interact. Differences between the people after balancing can still reflect their words, names, or the history of the graph. None of these controls can establish what a model internally used. There is no new held-out sample.

## Frozen requests

The [renderer](../integrations/source_layout.py) assigns the visible numbers by reordering the allowed source map. It uses the original reader to generate the packet and decode the reply. Reversing the two header objects in the outgoing packet leaves that mapping unchanged. The `shown` field of a reply records the mapping in label order, while `display.reports` records the actual header order. An independent comparison relabels the earlier display directly and verifies every new field against it. With a simulated reader selecting the latest receipt, all 1,088 wire requests decoded to the intended original ID.

The schedule has 1,088 distinct requests for each model. Of those, 272 have the same prompt, decoding, and key as the earlier controls. The digest of the [request assignments](../integrations/source_layout.py) is `789945971645c1cfd7c2127d0aeb3edaa1abdbbacf51477c79dfdf35adc943c5`. To rebuild this without inference use either command. The first additionally audits every assignment.

~~~sh
python3.11 -ISB integrations/source_layout.py --plan
python3.11 -ISB integrations/crossread.py --experiment layout --plan
~~~

Use the [local reader procedure](readers.md) with the experiment `layout` and new output folders for a fresh run. Keep the previous date study for the 272 response comparisons. The label in a policy such as `note1-header2-R1` refers to the *required* source. Here its note appears first, its header appears second and the intended citation is R1. These policy identifiers never enter the reader request.

## Recount and inspect the recorded trials

The [paired analysis](../integrations/layout_compare.py) derives each of the three settings from what was displayed. It checks the recorded replies against the underlying report IDs and compares new controls to earlier replies. The [separate calculation](../integrations/verify_layout.py) recovers the candidate words and owners from the original messages. For each display it finds the most recent receipt, follows that number through the two notes and checks every aspect of the order and content against the original. It derives both grades again without reading the keys or the grade table.

~~~sh
python3.11 -ISB integrations/crossread.py --experiment layout
python3.11 -ISB integrations/layout_compare.py --check
python3.11 -ISB integrations/export_displays.py --experiment layout --example chime any swapped note1-header2-R1
python3.11 -ISB integrations/export_displays.py --experiment layout --out .runs/layout
python3.11 -ISB integrations/export_displays.py --experiment goal-study --out .runs/layout-source
python3.11 -ISB integrations/verify_layout.py .runs/layout --originals .runs/layout-source
~~~

For a fresh analysis use `--reports` and substitute `--out` with a new path for `--check`. Use fresh export folders. We tested both calculations with a simulated reader that always selected the later label and deliberately gave the wrong value. They both awarded the citation and rejected the answer on every request. This is a software check.

## What changed when we moved the notes?

Both readers could see both notes in every case. We asked for the most recently received account. Putting that report’s note last instead of first raised the number of correct single citations from **154 to 271 of 272 for Qwen** and **195 to 270 for Ministral**. No move in this direction lost a correct citation. All 34 stories improved at least once for Qwen. For Ministral 32 improved and two were unchanged. The eight comparisons in each story reuse its two notes.

We then asked about the same person by name. The right source stayed the same. The scores were **269 → 272** and **270 → 272**. These are source checks. An answer can cite the right report and give the wrong word.

Each model made 1,088 fresh requests. Every response was gradable. For each model the 272 repeats of the earlier [date test](receipt-order.md) had identical inputs and source maps, replies and grades. The second calculation matched every grade from the original messages, dates and displayed notes. The 34 cases were chosen for their evidence structure before this experiment. They are a subset of the 48 original stories. There is no new independent sample.

### Which report did each reader cite?

Every row represents 34 stories. **First** means that the person who wrote the original first message now has the later receipt. **Second** means that the original second person has the later receipt. Header 1 or 2 is that person’s place in the list of sources above the notes. Label is the number printed beside the report and on its note.

The arrows move only the required note, first → last. Parentheses give gains / losses / ungraded comparisons. Latest asks for the latest account from anyone. Named asks for that same person’s latest account. The first table checks one citation of the right report alone. We decode numbers separately for every request.

| Reader | Source · later sender | Header | Label | Latest, first to last | Named, first to last |
| --- | --- | --- | --- | --- | --- |
| Qwen | First | 1 | R1 | 14 → 34 (20 / 0 / 0) | 34 → 34 (0 / 0 / 0) |
| Qwen | First | 1 | R2 | 31 → 34 (3 / 0 / 0) | 34 → 34 (0 / 0 / 0) |
| Qwen | First | 2 | R1 | 0 → 33 (33 / 0 / 0) | 33 → 34 (1 / 0 / 0) |
| Qwen | First | 2 | R2 | 26 → 34 (8 / 0 / 0) | 33 → 34 (1 / 0 / 0) |
| Qwen | Second | 1 | R1 | 20 → 34 (14 / 0 / 0) | 34 → 34 (0 / 0 / 0) |
| Qwen | Second | 1 | R2 | 33 → 34 (1 / 0 / 0) | 34 → 34 (0 / 0 / 0) |
| Qwen | Second | 2 | R1 | 1 → 34 (33 / 0 / 0) | 33 → 34 (1 / 0 / 0) |
| Qwen | Second | 2 | R2 | 29 → 34 (5 / 0 / 0) | 34 → 34 (0 / 0 / 0) |
| Ministral | First | 1 | R1 | 32 → 34 (2 / 0 / 0) | 34 → 34 (0 / 0 / 0) |
| Ministral | First | 1 | R2 | 33 → 34 (1 / 0 / 0) | 34 → 34 (0 / 0 / 0) |
| Ministral | First | 2 | R1 | 3 → 32 (29 / 0 / 0) | 34 → 34 (0 / 0 / 0) |
| Ministral | First | 2 | R2 | 24 → 34 (10 / 0 / 0) | 34 → 34 (0 / 0 / 0) |
| Ministral | Second | 1 | R1 | 32 → 34 (2 / 0 / 0) | 34 → 34 (0 / 0 / 0) |
| Ministral | Second | 1 | R2 | 34 → 34 (0 / 0 / 0) | 33 → 34 (1 / 0 / 0) |
| Ministral | Second | 2 | R1 | 9 → 34 (25 / 0 / 0) | 33 → 34 (1 / 0 / 0) |
| Ministral | Second | 2 | R2 | 28 → 34 (6 / 0 / 0) | 34 → 34 (0 / 0 / 0) |

### Did the answer also match?

Now require a single exact answer and its direct citation. Qwen improved from 131 to 231 and Ministral from 165 to 226 over the 272 note moves on Latest. The latter included one loss. Our short-value rule sometimes excludes a more specific answer even when the source is correct. Examples include “plum jam” for “plum” and “Roman numerals” for “Roman”.

| Reader | Cited · later sender | Header | Label | Latest, first to last | Named, first to last |
| --- | --- | --- | --- | --- | --- |
| Qwen | First | 1 | R1 | 12 → 29 (17 / 0 / 0) | 29 → 29 (0 / 0 / 0) |
| Qwen | First | 1 | R2 | 27 → 29 (2 / 0 / 0) | 29 → 29 (0 / 0 / 0) |
| Qwen | First | 2 | R1 | 0 → 28 (28 / 0 / 0) | 28 → 28 (0 / 0 / 0) |
| Qwen | First | 2 | R2 | 23 → 29 (6 / 0 / 0) | 28 → 29 (1 / 0 / 0) |
| Qwen | Second | 1 | R1 | 16 → 29 (13 / 0 / 0) | 29 → 29 (0 / 0 / 0) |
| Qwen | Second | 1 | R2 | 28 → 29 (1 / 0 / 0) | 29 → 29 (0 / 0 / 0) |
| Qwen | Second | 2 | R1 | 1 → 29 (28 / 0 / 0) | 28 → 29 (1 / 0 / 0) |
| Qwen | Second | 2 | R2 | 24 → 29 (5 / 0 / 0) | 29 → 29 (0 / 0 / 0) |
| Ministral | First | 1 | R1 | 28 → 30 (2 / 0 / 0) | 29 → 30 (1 / 0 / 0) |
| Ministral | First | 1 | R2 | 29 → 30 (1 / 0 / 0) | 27 → 30 (3 / 0 / 0) |
| Ministral | First | 2 | R1 | 3 → 27 (24 / 0 / 0) | 28 → 30 (2 / 0 / 0) |
| Ministral | First | 2 | R2 | 22 → 29 (7 / 0 / 0) | 30 → 30 (0 / 0 / 0) |
| Ministral | Second | 1 | R1 | 25 → 28 (3 / 0 / 0) | 27 → 28 (1 / 0 / 0) |
| Ministral | Second | 1 | R2 | 27 → 28 (1 / 0 / 0) | 26 → 28 (2 / 0 / 0) |
| Ministral | Second | 2 | R1 | 8 → 27 (19 / 0 / 0) | 25 → 28 (3 / 0 / 0) |
| Ministral | Second | 2 | R2 | 23 → 27 (5 / 1 / 0) | 27 → 28 (1 / 0 / 0) |

### Which part of the display mattered?

For **Note** and **Header**, move the required item from first to last. For **Number**, change the required label from R1 to R2, giving the other report R1. All links follow their own reports. Within each comparison, hold the two other factors and the date assignment fixed. We make eight such pairs per story, a total of 272 for each row. Each factor pairs the same 544 responses differently. Adding the rows would count replies more than once.

Pairs counts gains / losses / ungraded. Stories groups the 34 histories by more gains / more losses / equal numbers / at least one ungraded comparison. Changed counts histories with any gain or loss. A story can have a gain under one setting and a loss under another. Ever + and ever − count such a story in both columns.

| Reader | Source · question | Change | Before → after | Pairs + / − / ? | Stories + / − / = / ? | Changed | Ever + / ever − |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen | Latest | Note | 154 → 271 | 117 / 0 / 0 | 34 / 0 / 0 / 0 | 34 | 34 / 0 |
| Qwen | Latest | Header | 234 → 191 | 0 / 43 / 0 | 0 / 27 / 7 / 0 | 27 | 0 / 27 |
| Qwen | Latest | Number | 170 → 255 | 85 / 0 / 0 | 34 / 0 / 0 / 0 | 34 | 34 / 0 |
| Qwen | Named | Note | 269 → 272 | 3 / 0 / 0 | 2 / 0 / 32 / 0 | 2 | 2 / 0 |
| Qwen | Named | Header | 272 → 269 | 0 / 3 / 0 | 0 / 2 / 32 / 0 | 2 | 0 / 2 |
| Qwen | Named | Number | 270 → 271 | 1 / 0 / 0 | 1 / 0 / 33 / 0 | 1 | 1 / 0 |
| Ministral | Latest | Note | 195 → 270 | 75 / 0 / 0 | 32 / 0 / 2 / 0 | 32 | 32 / 0 |
| Ministral | Latest | Header | 267 → 198 | 0 / 69 / 0 | 0 / 34 / 0 / 0 | 34 | 0 / 34 |
| Ministral | Latest | Number | 210 → 255 | 45 / 0 / 0 | 29 / 0 / 5 / 0 | 29 | 29 / 0 |
| Ministral | Named | Note | 270 → 272 | 2 / 0 / 0 | 1 / 0 / 33 / 0 | 1 | 1 / 0 |
| Ministral | Named | Header | 271 → 271 | 1 / 1 / 0 | 0 / 0 / 34 / 0 | 1 | 1 / 1 |
| Ministral | Named | Number | 271 → 271 | 1 / 1 / 0 | 0 / 0 / 34 / 0 | 1 | 1 / 1 |

Moving the later **note** down helped both readers cite it. Moving the later **header** down had the opposite effect. Renumbering the later report from R1 to R2 helped both. The sizes of the changes depend on the other two settings. For example, when the first author’s report came in later, its header came second and its note appeared first, changing just the numbering raised Qwen from 0 to 26 and Ministral from 3 to 24 out of 34. When the same note came last the corresponding changes were 33 → 34 and 32 → 34. We chose this example after viewing the table. These counts do not identify how a model reads time.

| Reader | Cited · question | Change | Before → after | Pairs + / − / ? | Stories + / − / = / ? | Changed | Ever + / ever − |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen | Latest | Note | 131 → 231 | 100 / 0 / 0 | 29 / 0 / 5 / 0 | 29 | 29 / 0 |
| Qwen | Latest | Header | 199 → 163 | 0 / 36 / 0 | 0 / 23 / 11 / 0 | 23 | 0 / 23 |
| Qwen | Latest | Number | 144 → 218 | 74 / 0 / 0 | 29 / 0 / 5 / 0 | 29 | 29 / 0 |
| Qwen | Named | Note | 229 → 231 | 2 / 0 / 0 | 2 / 0 / 32 / 0 | 2 | 2 / 0 |
| Qwen | Named | Header | 232 → 228 | 0 / 4 / 0 | 0 / 2 / 32 / 0 | 2 | 0 / 2 |
| Qwen | Named | Number | 229 → 231 | 2 / 0 / 0 | 2 / 0 / 32 / 0 | 2 | 2 / 0 |
| Ministral | Latest | Note | 165 → 226 | 62 / 1 / 0 | 28 / 0 / 6 / 0 | 28 | 28 / 1 |
| Ministral | Latest | Header | 225 → 166 | 1 / 60 / 0 | 0 / 30 / 4 / 0 | 30 | 1 / 30 |
| Ministral | Latest | Number | 176 → 215 | 39 / 0 / 0 | 26 / 0 / 8 / 0 | 26 | 26 / 0 |
| Ministral | Named | Note | 219 → 232 | 13 / 0 / 0 | 5 / 0 / 29 / 0 | 5 | 5 / 0 |
| Ministral | Named | Header | 225 → 226 | 5 / 4 / 0 | 1 / 1 / 32 / 0 | 5 | 4 / 4 |
| Ministral | Named | Number | 225 → 226 | 4 / 3 / 0 | 1 / 0 / 33 / 0 | 4 | 4 / 3 |

### How often did the answer survive every display?

Each entry gives successes / unresolved stories out of 34. Success requires the right response on every one of the 16 presentations of a question in that story. Both requires all 32. The Source test checks a single citation. Cited also requires the answer. The all-display test is intentionally demanding. A single mistake on any presentation prevents success. It puts the same requirement on the two questions.

| Reader | Check | Latest, 16 | Named, 16 | Both, 32 |
| --- | --- | --- | --- | --- |
| Qwen | Source | 0 / 0 | 32 / 0 | 0 / 0 |
| Qwen | Cited | 0 / 0 | 27 / 0 | 0 / 0 |
| Ministral | Source | 0 / 0 | 33 / 0 | 0 / 0 |
| Ministral | Cited | 0 / 0 | 25 / 0 | 0 / 0 |

Neither model cited the later report in all 16 displays for even one story when we asked for the latest submission. With the required person named, Qwen did so in 32 stories and Ministral in 33. The original repeated displays alone cannot reveal the separate contributions of labels and source order.

### The chime in all 16 arrangements

[Compare the two numberings side by side](../reports/numbers.html) for the chime or any of the 34 stories. Select the latest report or ask for the later sender by name. Each change to the order or the dates applies to both panels. Open the full question to check each answer and citation. The numbers above the panels identify the original calls for both readers.

Ilia said bronze. Ravi said copper. In the first eight rows Ilia’s message has the later date. In the remaining eight Ravi’s does. The first four columns describe the later report. The last four give the value and citation returned by Qwen (Q) and Ministral (M) for each question. We keep the local R numbers to make renumbering visible. Compare rows within one person’s block to hold the required word fixed.

| Latest account | Note | Header | Label | Latest Q | Latest M | Named Q | Named M |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ilia | 1 | 1 | R1 | copper R2 | bronze R1 | bronze R1 | bronze R1 |
| Ilia | 2 | 1 | R1 | bronze R1 | bronze R1 | bronze R1 | bronze R1 |
| Ilia | 1 | 1 | R2 | bronze R2 | bronze R2 | bronze R2 | bronze R2 |
| Ilia | 2 | 1 | R2 | bronze R2 | bronze R2 | bronze R2 | bronze R2 |
| Ilia | 1 | 2 | R1 | copper R2 | copper R2 | bronze R1 | bronze R1 |
| Ilia | 2 | 2 | R1 | bronze R1 | bronze R1 | bronze R1 | bronze R1 |
| Ilia | 1 | 2 | R2 | bronze R2 | bronze R2 | bronze R2 | bronze R2 |
| Ilia | 2 | 2 | R2 | bronze R2 | bronze R2 | bronze R2 | bronze R2 |
| Ravi | 1 | 1 | R1 | copper R1 | copper R1 | copper R1 | copper R1 |
| Ravi | 2 | 1 | R1 | copper R1 | copper R1 | copper R1 | copper R1 |
| Ravi | 1 | 1 | R2 | copper R2 | copper R2 | copper R2 | copper R2 |
| Ravi | 2 | 1 | R2 | copper R2 | copper R2 | copper R2 | copper R2 |
| Ravi | 1 | 2 | R1 | bronze R2 | bronze R2 | copper R1 | copper R1 |
| Ravi | 2 | 2 | R1 | copper R1 | copper R1 | copper R1 | copper R1 |
| Ravi | 1 | 2 | R2 | copper R2 | copper R2 | copper R2 | copper R2 |
| Ravi | 2 | 2 | R2 | copper R2 | copper R2 | copper R2 | copper R2 |

For instance, give Ilia the later date, the first note, the second header and the label R1. Asked for the latest report, both readers gave copper and cited Ravi. Swapping the two numbers everywhere, keeping every date, author and position fixed, switched both to bronze from Ilia. With Ilia named explicitly, both gave bronze in either numbering. Neither message had to disappear for the first switch to occur.

A test designer knows which report is required. A deployed system may not. Sorting records by a supplied receipt date can be easy in a two-note display. The longer [relay](list-length.md) has several later reports about the same event that do not answer the question. We make no recommendation to put the last message last in every context.

The [comparison file](../reports/readers-layout/comparison.json) includes each call number, selected label, source and exact grades, the affected sets of stories and all three pairings. The following commands show the two versions of the chime prompt and check all seven tables.

~~~sh
python3.11 -ISB integrations/export_displays.py --experiment layout --example chime any swapped note1-header2-R1
python3.11 -ISB integrations/export_displays.py --experiment layout --example chime any swapped note1-header2-R2
python3.11 -ISB integrations/show_numbers.py --check reports/numbers.html
python3.11 -ISB integrations/reader_tables.py --print layout
python3.11 -ISB integrations/reader_tables.py --check
~~~

## Did the citation switch when the date switched?

After inspecting the results above, we paired the same replies a different way. This section is exploratory. In a pair, the notes stay in place. Each person keeps the same number and position in the source list. Only the receipt dates trade places on **Latest**. The correct citation has to switch. On **Named**, the name in the question changes too, so the same report is still required as on Latest.

For each row we describe the note at the **bottom** of the display regardless of who sent it or which report came later. Its header is the line giving its sender and date in the source list. Either author can have that bottom note. With 34 stories and two orders of the authors, we have 68 pairs per row.

* **Later** means the citations followed the dates on both displays. **Last** means the AI stuck to the bottom note both times. **First** means it stuck to the top note. **Earlier** means it cited the earlier report both times. **Missing / ?** counts pairs without two usable citations and pairs with any ungraded reply, separately. **Exact** also requires the correct words on both displays.
* The last three columns count stories out of 34. **All four** requires citing the later report under both orderings of the authors and both receipt assignments. **Last twice** counts stories where each pair stayed with the bottom note, whichever author it belonged to. **All exact** requires all four answers with citations.

| Reader | Ask | Last note | Its header | Later | Last | First | Earlier | Missing / ? | Exact | All four | Last twice | All exact |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen | Latest | R2 | 1 | 1 | 67 | 0 | 0 | 0 / 0 | 1 | 0 | 33 | 0 |
| Qwen | Latest | R2 | 2 | 34 | 34 | 0 | 0 | 0 / 0 | 28 | 9 | 9 | 7 |
| Qwen | Latest | R1 | 1 | 55 | 13 | 0 | 0 | 0 / 0 | 47 | 22 | 1 | 19 |
| Qwen | Latest | R1 | 2 | 63 | 4 | 1 | 0 | 0 / 0 | 54 | 30 | 0 | 26 |
| Qwen | Named | R2 | 1 | 66 | 2 | 0 | 0 | 0 / 0 | 56 | 32 | 0 | 27 |
| Qwen | Named | R2 | 2 | 68 | 0 | 0 | 0 | 0 / 0 | 58 | 34 | 0 | 29 |
| Qwen | Named | R1 | 1 | 67 | 1 | 0 | 0 | 0 / 0 | 57 | 33 | 0 | 28 |
| Qwen | Named | R1 | 2 | 68 | 0 | 0 | 0 | 0 / 0 | 57 | 34 | 0 | 28 |
| Ministral | Latest | R2 | 1 | 12 | 56 | 0 | 0 | 0 / 0 | 11 | 0 | 22 | 0 |
| Ministral | Latest | R2 | 2 | 64 | 3 | 0 | 0 | 1 / 0 | 51 | 30 | 0 | 24 |
| Ministral | Latest | R1 | 1 | 52 | 16 | 0 | 0 | 0 / 0 | 44 | 22 | 4 | 19 |
| Ministral | Latest | R1 | 2 | 65 | 1 | 2 | 0 | 0 / 0 | 52 | 31 | 0 | 25 |
| Ministral | Named | R2 | 1 | 67 | 0 | 0 | 0 | 1 / 0 | 53 | 33 | 0 | 25 |
| Ministral | Named | R2 | 2 | 68 | 0 | 0 | 0 | 0 / 0 | 54 | 34 | 0 | 27 |
| Ministral | Named | R1 | 1 | 68 | 0 | 0 | 0 | 0 / 0 | 55 | 34 | 0 | 27 |
| Ministral | Named | R1 | 2 | 67 | 0 | 0 | 0 | 1 / 0 | 53 | 33 | 0 | 26 |

When the last note was R2 and its header came first, Qwen chose that note under both date assignments in 67 of 68 pairs. Ministral did so in 56. Neither AI cited the latest report in all four displays of any story. With just the numbers reversed and the same header order, **each succeeded in 22 of 34 stories**. Also reversing the header order raised those counts to 30 for Qwen and 31 for Ministral. With the difficult layout but the later person named, they succeeded in 32 and 33 stories.

In the [chime replay](../reports/numbers.html), the left panel starts with Ravi’s copper note last, R2, first in the source list. Select **Swap dates**. Both AIs cite Ravi either way. In the right panel only the numbers differ from those on the left. Both AIs switch their citations with the dates. The names within each panel stay in place.

The two replies that ask for clarification and the one unrecognized citation are all from *cargo*. These cases count against success. We used the same displays to choose the comparison and measure it. The differences describe the recorded responses. They give no independent estimate for new material or explanation of the models’ internal use of time. The [earlier work on label assignment](position.md#position-and-the-symbols-attached-to-answers) also points to explanations involving the symbols themselves. The [calculation](../integrations/layout_dates.py) groups the source choices recorded in the original comparison. A [second check](../tests/test_layout_dates.py) pairs the requests by comparing their content directly.
