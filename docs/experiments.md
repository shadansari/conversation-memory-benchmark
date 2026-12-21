# Explore the experiments

Start with the [two-message example](../reports/chime.html). Change who sent the second message and watch which report the AI needs to cite. Download any demo below and open the HTML file in a browser to replay the recorded answers offline.

## What happens when an older note disappears?

The [main study](attribution-study.md) uses 48 fictional stories. Each has five versions and two deadlines, for 480 questions. In the key comparison, only the second sender changes. Both messages are available to the person asking.

* **Search.** Graphiti returned the requested detail with its source in 46 of 48 disagreements. Hiding notes marked out of date left 22. [See the evidence for all five versions](../reports/matched.md#primary-evidence-and-controls).
* **Citation.** In 20 of those 24 losses, the original report’s citation label disappeared entirely. [Inspect the notes and replies](../reports/paired.html) or read [what the AI could still cite](reader-limits.md).
* **Answers.** In the 47 stories with all five versions complete, Ministral’s correct, cited answers fell from 35 to 17 on disagreements and rose from 14 to 33 on corrections. Its total rose by one, yet 39 answers changed between right and wrong. Qwen answered both questions correctly with citations in 38 stories before filtering and 20 afterward. [Compare the two models](readers.md).

One [failed write](collection.md) affected an agreement. The disagreement and correction still ran. Counting [all 48 pairs](../reports/matched.md#what-changed-for-two-readers) gives Ministral 50 correct answers out of 96 both times, with 40 changes. [Change the mix of questions](../reports/transitions.html) or inspect the [grading rules](../reports/matched.md#how-strict-is-the-answer-rule).

## What else did we change?

| Question | Try it or read the result |
|---|---|
| What did the speaker say by an earlier date? | [Move the deadline](../reports/when.html) and [swap dates or reverse the notes](../reports/order.html). See the [order experiment](receipt-order.md#original-wording). |
| Does the word “final” matter? | [Remove the opening sentences](version-cues.md#results-on-the-stored-notes) or [rephrase the second report](wording.md#reader-results). |
| Does a different model write different notes? | [Compare the writers](sensitivity.md#alternative-writer-results) and [inspect the dates they assigned](writer-dates.md). |
| What if the question asks for the latest report by anyone? | [Compare the two questions](objectives.md#original-wording). [Keep every citation label](fixed-positions.md#original-wording) or [swap the numbers on two labels](../reports/numbers.html). |
| What if eight messages describe two incidents on the same day? | [Change the number of visible notes](../reports/length.html), [ask for one answer](../reports/instruction.html) or [search the original messages](log-search.md#reader-results). See [the eight-message results](crowded.md#reader-results-on-eight-reports), [list length](list-length.md#reader-results) and [answer instructions](one-report.md#results). |

## What happens when access changes?

The [four-story trial](design.md) asks 256 questions per method. Two readers can ask the same historical question after one loses access to a report. A system can give the right answer and still rely on a source that reader can no longer use. [Run the mural example](running.md#change-who-can-see-a-report) or [inspect the recorded results](../reports/README.md).

The Graphiti and Hindsight integrations rebuild each reader’s permitted view in the application. The trial cannot establish how either store enforces access on its own. The [supplemental controls](supplement.md) include deliberately planted failures.

## Research background

The sender test builds on [StaleBench’s current-fact experiment](https://arxiv.org/pdf/2611.19752v1#page=26). We ask whether an earlier report remains available when the question names its author. See [how the study differs from prior work](position.md), the [initial comparisons](contrasts.md), the [two-report pilot](two-reports.md) and the [research roadmap](roadmap.md).

To check the work, [export the analysis tables](analysis-data.md), [inspect the exact model inputs](analysis-data.md#see-exactly-what-the-ai-received) or [run the checks locally](running.md). The [research notes](paper.md) and [blind review plan](review.md) describe open questions. These are development experiments on synthetic conversations.
