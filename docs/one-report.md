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
