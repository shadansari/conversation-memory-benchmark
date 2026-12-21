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
