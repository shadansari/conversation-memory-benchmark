# Interpreting paired results

These checks supplement the [planned endpoints](attribution-study.md). They were specified during collection, before summarizing the 48 situations, after the pilots and the [word-difference control](paired-adapter.md). They are exploratory. They do not change the stored observations, selection rules or answer grades.

## Where did the evidence go?

For the required proposition, track one hit containing both the literal and the report link. Distinguish initial absence in search from filtering a linked hit out of the supplied list. A surviving link and a surviving mention can occur in different hits. For lost hits report whether the validity ended at the second arrival, at an event date, at some other time or whether the start prevented inclusion. Count each query once and preserve every hit in the underlying journal.

Within each speaker branch inspect the relationship between the strict closure screen and loss of support. A strict closure requires that a matching first edge acquired an end at the second receipt with no active equivalent under the screen. Verify the particular relationship still appears at search before connecting that transition to a retrieved loss. Also report other losses and closures. Use names or source links as alternative tests. Analyze subsets in which ordinary visible answers and citations were correct. Any decomposition is a description of the recorded path, with no proof of which words determined the answer.

## A deadline shared by five different histories

The first message and the earlier question are identical within one situation. The five second messages arrive after this deadline. All five early queries therefore require the same answer and proof. Even a fully authorized later message can be distracting. Count distinct evidence presentations, differences in rendered replies and success with citations across all five. Show how many derived presentations link to later reports and how many contain a distinctive alternative value absent from the timely message. A literal may occur by chance, in negated text or as an unrelated reference. Do not interpret later context as a privacy violation.

The original answers and source order can change when building fresh stores. Check the result separately on situations with identical normalized first snapshots. Within the reader comparison, identical prompts with the same interpretation map and key deliberately share a result. Comparing output variation conditional on a fixed first input and seeing the traces still cannot attribute all later differences to one intervention. Evidence equality is also worth measuring directly.

## Scoring and replication

Give each reader's paired successes on the late contrast, the five late branches, the five early branches and all ten queries. Show the results conditional on all five stores completing and on both critical stores completing. Missing searches and unresolved outputs both prevent a scheduled pass. Distinguish them from a scored failure. Recalculate with explicit speaker names required on top of the original grading rule as a sensitivity check. A single named-speaker question allows omission of the name by design. The stricter count probes formatting, with no claim that an omitted name on such a question amounts to incorrect attribution.

When comparing wording or writing model, intersect the observed counterparts before reporting paired effects. Separately list missing cases and show all scheduled denominators. Compare changed first snapshots with the unmodified repeat as context. Do not assign the same weight to 48 authored situations as to independently sampled participants, or infer population uncertainty from the number of model calls.

See [when any reader could pass](reader-limits.md) for an additional check on the availability of the required citation label. This distinguishes lacking a source label from lacking a literal match.

## Replay and interpretation

```sh
python3.11 -ISB integrations/evidence_path.py --experiment pilot --check
python3.11 -ISB integrations/reader_matrix.py --experiment pilot --check
```

For a separate run substitute `study` or `wording` for either command. For the first command alone, `repeat` and `alternate` audit the two store-only controls. The second command accepts `compare` to compare the two sets of words. Use `--out` with a new filename instead of `--check` to derive a fresh summary from the underlying receipts. A different reports root can be supplied with `--reports`.

The [pilot path summary](../reports/recheck/path.json) links the two snapshots and search outcomes. Of the four late peer disagreements, the three losses each removed the only required literal and every link to its source. All three left a nonempty list. For the four corrections, the target itself changes. An ended original edge can then coexist with continued support for the required new value.

The [pilot answer table](../reports/readers-pilot/matrix.json) shows the effect of requiring an explicit repeated name. For the guarded policy, the original rule gives four cited pairs to each reader. Requiring both successful replies to repeat the name gives Qwen four and Ministral three. The four cases have no additional same-speaker incident. Every policy that produced the same early evidence in all four branches also produced the same graded answers within the comparison, as expected under exact input reuse. Equal replies alone could also be consistently wrong.
