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
