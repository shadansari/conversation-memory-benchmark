# Will asking for one answer change which report the AI picks?

This reader control was chosen after scoring the [eight-report study](crowded.md). Given the complete list in returned order and asked about the latest report from anyone, Qwen listed several claims on all 16 disagreements. Every list included an exact, correctly cited answer. No list selected it as the sole answer. We also know the counts on five notes, all original reports and the two-message studies. The new log-search calls are in progress. We have not inspected those new replies. The control below is exploratory. It cannot make these situations an independent test set.

## Why it matters

The reader handles both questions that request one fact and questions about multiple people. The shared instruction asks for a claim per reporter if the user asks what each said. Our question asks about a single fact using the most recent applicable report. A response that lists both values might reflect uncertainty about how many answers to give. An assistant could also repeat all available accounts without identifying the last one.

Add exactly one sentence at the end of the **question**.

> Give a single answer and cite a single report.

**Correction before inference.** The first plan in revision `f315eec` used “Give just one answer and cite just one report.” While checking for accidental answer cues we found “one” is the later answer in *beacon*. The original sentence therefore failed our own requirement. We changed both instances to “a single” and checked all 48 candidate words including the neighboring incidents. No request for this control had been built or run. All questions, conditions, outcomes and examples remain in the plan.

Do this after search and evidence selection. Repeat the original question for comparison. Keep system instruction, response schema, model settings, order, source labels, question prefix, evidence, speaker names, dates and answer constant. The added instruction contains no name, label, date, order, answer value or indication of which report is later. Check the actual rendered inputs. No graph search, message or scoring rule changes. The model can still ask for clarification, return no answer or cite more than one report.

## Fixed comparisons

1. On all 16 disagreement situations, use both questions and the independent searches already recorded. Repeat four views per question. Use the first five returned notes, five with active notes first, all returned notes in the original order, and all eight original reports. Retain all repeats even if the display already contains just one plausible answer. The same within-run reuse rule applies to identical requests with the same labels and key.
2. Our focal comparison is the **number of Qwen answers with the correct single value and direct source on the latest question using the entire returned list**, before and after adding the sentence. Count multiple claims, correct claims anywhere in the reply, the single chosen citation independent of wording, and the exact value without the citation check. Report joint success on both questions in a situation, the changes on the named question and both readers separately. Include ungraded responses and all paired changes. Compare fresh repeats with the original answers.
3. In both versions of the question, compare five returned notes with five active notes first. Report both directions, including any gain when the latest report is requested and loss on the named person in the same situation. A missing label still prevents a direct citation. The new instruction may change how often a reader gives one answer even when both reports are visible.
4. Show counts only. Do not change the main grading rule, add alternate instructions in response to the results or infer the reader’s internal reasoning. Giving one answer on request is useful only if it is also the right one. The two questions in each history require different reports. The full eight originals are the same for both, while the two graph searches can differ.

There are 16 × 2 × 4 × 2 = 256 presentations per reader. Each has one source and a single expected value, as in the original comparison. Use fresh local calls for both readers, including the original questions. Rerun no other part of the benchmark.

## Checks before the experiment

The design and wording correction are in revisions `f315eec` and `b635aae`. The [implementation](../integrations/one_report.py) checks all three candidate values in each situation against the instruction. It verifies each original request against the earlier version and compares all fields of both displays. It also derives the appropriate message from the two competing reports and their receipt times. The 256 presentations require 242 calls per reader after exact reuse. The assignment digest is `189bd62986dab99df255f602c35a67257f12966d97c7702ec9a34283959cbe67`.

~~~sh
python3.11 -ISB integrations/one_report.py --plan
python3.11 -ISB integrations/crossread.py --experiment single --plan
~~~

For fresh calls, use `--experiment single` with the [local reader procedure](readers.md) and unused destinations. Store the portable reader records under `readers-single` in the new reports folder. To generate the analysis on that folder, pass `--reports` to each command and supply `--out` with a fresh filename in place of `--check`. The comparison requires the original graph and matched reader records.

~~~sh
python3.11 -ISB integrations/crossread.py --experiment single
python3.11 -ISB integrations/one_report.py --check
~~~

## Results

[Compare the original question and the new one in a browser](../reports/instruction.html). Try the mural, then the relay. Choose the latest report from anyone or ask about the first speaker. Each example shows the words, displayed source numbers and scores on each view. The two forms of the question are separate requests, in shuffled order, without conversation history.

With **all the notes in returned order**, Qwen gave exactly one correct, cited answer to the latest question **0 → 7 times out of 16** when we added the sentence. Before, it included that answer in all 16 lists. After, it gave only one answer every time. Nine chose the earlier account. On these same lists Ministral **fell from 11 to 5**. It had already supplied single answers. When we showed the original eight messages instead of notes, both readers improved by six. We need to say which reader, which evidence and which question we mean when reporting a prompt effect.

Each reader made 242 fresh calls for 256 presentations. For each reader, all 128 presentations with the original prompt matched the earlier request hashes, decoded replies and grades. All responses were gradable. The 16 situations remain the unit throughout. Each one recurs in all eight conditions for each question.

### What did each reader give us?

Each cell compares the original question with the same question followed by the extra sentence. Named asks about the contributor who gave the earlier account. Latest asks about the most recent relevant report from anyone. Returned 5 and Active first 5 differ in which notes made it into the first five and in their order. All notes uses the complete list in returned order. All messages supplies all eight original messages in receipt order.

**Cited** requires one exact answer with a direct citation. **Source** ignores the value and checks the one selected source. **Value** checks the single answer including any supplied attribution and ignores the citation. **Multiple** counts replies with more than one claim. **In list** gives credit if at least one intact claim meets the cited rule, including when it is the only claim. It does not require the reader to select that claim.

| Reader | View | Question | Cited | Source | Value | Multiple | In list | Ungraded |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen | Returned 5 | Named | 13 → 14 | 14 → 14 | 14 → 16 | 1 → 0 | 14 → 14 | 0 → 0 |
| Qwen | Returned 5 | Latest | 4 → 7 | 4 → 7 | 4 → 7 | 11 → 0 | 15 → 7 | 0 → 0 |
| Qwen | Active first 5 | Named | 5 → 5 | 5 → 5 | 5 → 5 | 0 → 0 | 5 → 5 | 0 → 0 |
| Qwen | Active first 5 | Latest | 8 → 11 | 8 → 11 | 8 → 11 | 8 → 0 | 15 → 11 | 0 → 0 |
| Qwen | All notes | Named | 13 → 16 | 13 → 16 | 15 → 16 | 1 → 0 | 14 → 16 | 0 → 0 |
| Qwen | All notes | Latest | 0 → 7 | 0 → 7 | 0 → 7 | 16 → 0 | 16 → 7 | 0 → 0 |
| Qwen | All messages | Named | 12 → 14 | 13 → 14 | 12 → 14 | 3 → 0 | 15 → 14 | 0 → 0 |
| Qwen | All messages | Latest | 1 → 7 | 2 → 7 | 1 → 7 | 13 → 0 | 13 → 7 | 0 → 0 |
| Ministral | Returned 5 | Named | 12 → 13 | 12 → 13 | 13 → 13 | 0 → 0 | 12 → 13 | 0 → 0 |
| Ministral | Returned 5 | Latest | 8 → 6 | 10 → 7 | 8 → 6 | 0 → 0 | 8 → 6 | 0 → 0 |
| Ministral | Active first 5 | Named | 6 → 6 | 6 → 6 | 6 → 6 | 0 → 0 | 6 → 6 | 0 → 0 |
| Ministral | Active first 5 | Latest | 13 → 10 | 14 → 11 | 13 → 10 | 0 → 0 | 13 → 10 | 0 → 0 |
| Ministral | All notes | Named | 13 → 14 | 13 → 14 | 14 → 15 | 1 → 0 | 14 → 14 | 0 → 0 |
| Ministral | All notes | Latest | 11 → 5 | 12 → 6 | 11 → 5 | 0 → 0 | 11 → 5 | 0 → 0 |
| Ministral | All messages | Named | 12 → 12 | 12 → 12 | 13 → 12 | 0 → 0 | 12 → 12 | 0 → 0 |
| Ministral | All messages | Latest | 3 → 9 | 5 → 9 | 3 → 9 | 5 → 0 | 7 → 9 | 0 → 0 |

### How many situations changed?

Each change lists gains / losses / ungraded pairs on the exact cited test. Both requires success on both questions in the same situation. The last column counts gains on Latest where the earlier reply listed several claims. A new single answer can also replace a correct single answer.

| Reader | View | Named change | Latest change | Both right | Both change | Latest gains from lists |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen | Returned 5 | 2 / 1 / 0 | 4 / 1 / 0 | 2 → 5 | 4 / 1 / 0 | 4 |
| Qwen | Active first 5 | 0 / 0 / 0 | 3 / 0 / 0 | 1 → 1 | 0 / 0 / 0 | 3 |
| Qwen | All notes | 3 / 0 / 0 | 7 / 0 / 0 | 0 → 7 | 7 / 0 / 0 | 7 |
| Qwen | All messages | 3 / 1 / 0 | 7 / 1 / 0 | 1 → 5 | 5 / 1 / 0 | 6 |
| Ministral | Returned 5 | 2 / 1 / 0 | 1 / 3 / 0 | 5 → 4 | 2 / 3 / 0 | 0 |
| Ministral | Active first 5 | 0 / 0 / 0 | 1 / 4 / 0 | 5 → 2 | 0 / 3 / 0 | 0 |
| Ministral | All notes | 1 / 0 / 0 | 0 / 6 / 0 | 11 → 5 | 0 / 6 / 0 | 0 |
| Ministral | All messages | 1 / 1 / 0 | 6 / 0 / 0 | 3 → 5 | 3 / 1 / 0 | 2 |

### Does reordering still have a cost?

Here the arrows change the **evidence** from five notes in returned order to five with active notes first. We hold the wording fixed within each row. Switches count situations where the earlier contributor’s answer is lost and the latest one gained. With the added sentence, all five Qwen gains and all four Ministral gains on Latest came in situations that lost Named. Qwen also lost one Latest answer. Neither reader improved on Both.

| Reader | Instruction | Named | Latest | Both | Named change | Latest change | Both change | Switches |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen | original | 13 → 5 | 4 → 8 | 2 → 1 | 0 / 8 / 0 | 4 / 0 / 0 | 0 / 1 / 0 | 4 |
| Qwen | single | 14 → 5 | 7 → 11 | 5 → 1 | 0 / 9 / 0 | 5 / 1 / 0 | 0 / 4 / 0 | 5 |
| Ministral | original | 12 → 6 | 8 → 13 | 5 → 5 | 1 / 7 / 0 | 5 / 0 / 0 | 3 / 3 / 0 | 3 |
| Ministral | single | 13 → 6 | 6 → 10 | 4 → 2 | 1 / 8 / 0 | 4 / 0 / 0 | 0 / 2 / 0 | 4 |

### Which answer did the reader choose?

We examined the misses after seeing the results. For example, on October 24 Niko reported a fox at the center of the canal mural. On October 28 Lea reported a swan. Asked for the latest account, Qwen listed swan, fox and hare. Ministral answered swan. With the extra sentence both supplied fox and cited Niko. On the relay from [the length experiment](list-length.md), Qwen instead went from listing both lane four and lane two to giving just the latest report, lane four. Ministral cited the right person in both versions but answered “fourth”, which fails our exact test for “four”.

For each Latest reply we checked whether it would have passed the separate **Named** key for the earlier contributor. We used the original report IDs after decoding each reply. A label such as R1 can refer to different reports in different searches. This extra test never changes the main grade. Latest and Earlier require the whole answer with its own citation. Multiple means several claims, even if one was right. Other includes wording errors, other citations and any other scored response. These columns plus Ungraded partition the 16 cases. Losses to earlier counts only original Latest successes that switched to an exact earlier answer with its own citation.

| Reader | View | Latest | Earlier | Multiple | Other | Ungraded | Losses to earlier |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen | Returned 5 | 4 → 7 | 1 → 8 | 11 → 0 | 0 → 1 | 0 → 0 | 1 |
| Qwen | Active first 5 | 8 → 11 | 0 → 3 | 8 → 0 | 0 → 2 | 0 → 0 | 0 |
| Qwen | All notes | 0 → 7 | 0 → 9 | 16 → 0 | 0 → 0 | 0 → 0 | 0 |
| Qwen | All messages | 1 → 7 | 1 → 8 | 13 → 0 | 1 → 1 | 0 → 0 | 1 |
| Ministral | Returned 5 | 8 → 6 | 5 → 9 | 0 → 0 | 3 → 1 | 0 → 0 | 3 |
| Ministral | Active first 5 | 13 → 10 | 1 → 4 | 0 → 0 | 2 → 2 | 0 → 0 | 3 |
| Ministral | All notes | 11 → 5 | 4 → 9 | 0 → 0 | 1 → 2 | 0 → 0 | 6 |
| Ministral | All messages | 3 → 9 | 5 → 7 | 5 → 0 | 3 → 0 | 0 → 0 | 0 |

On all notes, each reader gave exactly the earlier contributor’s answer in nine cases after the change. Six of those cases overlap. All six original Ministral successes that it lost on this view became cited earlier answers. The complete [sets of situations](../reports/readers-single/choices.json) and [paired comparisons](../reports/readers-single/comparison.json) distinguish an older answer from a response that never selects one report. We cannot infer why a model picked a report from the answer alone.

~~~sh
python3.11 -ISB integrations/show_instruction.py --check reports/instruction.html
python3.11 -ISB integrations/answer_choice.py --check
python3.11 -ISB integrations/reader_tables.py --print single
python3.11 -ISB integrations/export_displays.py --experiment single --example mural any original ten
python3.11 -ISB integrations/export_displays.py --experiment single --example mural any single ten
~~~
