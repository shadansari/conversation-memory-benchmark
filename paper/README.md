# When Temporal Filtering Hides What a Speaker Said

[ICLR-format draft](iclr-draft.pdf) · [LaTeX and build instructions](iclr/README.md) · [One-page explanation for non-specialists](explained.pdf) · [Try the chime example](../reports/chime.html) · [Change the deadline](../reports/when.html) · [Illustrated paper](memory-benchmark.pdf) · [Technical report](technical-report.pdf) · [Numerical tables](evidence.json)

The [academic draft](iclr-draft.pdf) follows a speaker’s report from the graph to the evidence a reader can cite. It uses the ICLR 2027 format with line numbers for feedback. Pages 1–4 contain the main argument, page 5 has the disclosure and references, and pages 6–7 give the messages, exact reader prompt and additional results. See the [author brief](author-brief.md) for claims to check before revising.

The [illustrated paper](memory-benchmark.pdf) follows one story from the first message to the AI’s reply. Page 2 shows where the useful note goes missing. Page 3 explains how the overall score can improve while answers about one person get worse. The [technical report](technical-report.pdf) gives the full protocol, earlier experiments, evidence checks and additional results. Appendices and tables in the research notes refer to that report. Open the PDF’s bookmark panel to jump to any experiment.

**For the organizer** · See the [plan for independent review, publication and the next experiment](next-steps.md). Give each volunteer only their assigned worksheet. This page reveals results.

## A browser bookmark

Open [the local reading page](index.html) in a web browser for the paper, all the examples and the evidence explorers. The page uses relative links within a full checkout. On macOS, run `open paper/index.html` from the project root. If your chat app opens file paths in Terminal, open the page from Finder or use the browser’s **File → Open File** command. Bookmark the page once it opens.

## Research record

This draft asks whose report a memory system can still cite after it receives a conflicting claim. It starts from [StaleBench’s current-fact experiment](https://arxiv.org/pdf/2611.19752v1#page=26) and checks the author’s [published selection rules](../integrations/check_stalebench.py) on our own searches. The central evidence comes from [48 matched synthetic situations](../reports/matched.md). The Qwen extractor failed on one agreement. The second extractor, Ministral, failed on one same-speaker report about another event. Both produced all 48 disagreement and revision pairs. The [planned reader comparison](../reports/matched.md#which-situations-count) uses the 47 situations with all five histories. On these, one net gain conceals 39 changed answers for Ministral. [Interactive Figure 3](../reports/transitions.html) switches between this comparison and the 48 observed pairs. Its [weighting control](../docs/mix.md) shows how the direction of the aggregate result can change with the relative weight of the questions. [Inspect a pair locally](../reports/paired.html).

[The eight-message follow-up](../docs/crowded.md) uses fresh searches for both questions in 16 new disagreements. Selecting the first five after prioritizing active notes displaced ten named answers below fifth place. [Change the limit](../reports/length.html) to see where they went and compare the recorded answers at five and at full length. Page 4 uses the relay example. Page 6 shows why matching only a person and the day of the event picks the wrong message about that relay.

[Table 2 on page 4](memory-benchmark.pdf) gives both goals on those 16 disagreements. With current notes first, the two readers gave fewer correct answers about the named person and more about the latest report from anyone. [Checking for multiple claims](../docs/crowded.md#finding-a-report-and-choosing-it) shows why Qwen’s increase on the second question needs care. It often listed both accounts. Appendix T follows the test cup from two reports to two different questions. The [additional human review](../docs/review.md#additional-review-of-eight-message-histories) covers each of these situations.

[Ask for a single answer](../docs/one-report.md#results) without changing any notes. With the whole list in returned order, Qwen started selecting the latest report in 7 of 16 disagreements. Ministral fell from 11 to 5. Both gave the earlier speaker’s answer with a citation nine times. Appendix Y shows the two outcomes for the same instruction. [Try the fox and the swan](../reports/instruction.html) and inspect every question and reply.

[Searching the original messages](../docs/log-search.md#reader-results) offered another way to answer the same 128 questions. The top five keyword matches contained the necessary message for every question. Qwen got 79 fully right and Ministral got 90. On the 16 disagreements both gained answers about a named person and lost answers about the latest report from anyone compared with the five most recent messages. Appendix U follows a starter’s flag through this change.

[Showing every note](../docs/list-length.md#reader-results) let the AIs cite a named person correctly in eight and nine of the ten displaced cases. It also hurt both readers when asked for the latest submission. Appendix V follows both questions and compares two orders of the complete list. The [relay example](../reports/length.html) lets you try each order and see the original messages behind the citations.

[Goyal’s speaker-link study](https://aclanthology.org/2026.nora-1.10.pdf#page=4) shows why the overall score alone can mislead. On page 3 we ask whether a single topic could explain the opposing changes. Leaving out [each topic in turn](../docs/concentration.md) preserves both directions for Ministral in both wordings. The [presentation export](../docs/analysis-data.md#see-exactly-what-the-ai-received) reconstructs exactly what each AI was shown and connects each label to the original report.

[Remove the first sentence of either message](../docs/version-cues.md#results-on-the-stored-notes) to test whether “initial” and “final” encourage replacement. We rebuilt all 384 histories. Without either opening, filtering still hid the last linked word in 27 of the 48 disagreements. The 96 repeated histories matched the original graphs and ordered searches after normalization. Page 5 of the short paper explains the result. Tables 8 and 9 of the technical report separate what the software showed from what each reader answered.

[Changing the wording](../docs/wording.md#results-on-the-stored-facts) of the second message while keeping the first and the answers fixed produced 30 lost disagreement values in 48 situations. Nineteen of those losses were common to both wordings. Appendix O illustrates why the literal criterion can pass when the surviving text changes the meaning. Appendix P gives [both readers on the rephrased reports](../docs/wording.md#reader-results). On the same 47 situations, Ministral lost 25 disagreements and gained 19 corrections. Qwen lost ground on disagreement with unchanged correction totals.

[Asking about the latest submission](../docs/objectives.md#does-first-place-help-answer-the-latest-report-question) tests whether a better rank helps a reader use the result. Reordering put the last speaker’s word and source first in 25 lists instead of four. Both AIs gave four fewer correct responses to the latest-submission question. Page 4 follows a single roof example. Appendix S compares the three questions with both wordings.

[Swap the receipt dates](../reports/order.html) while keeping the notes and citations fixed. With the original dates and order, both AIs cited the later message in 47 of 48 disagreements. Requiring that choice under both date assignments and in both directions of the list left [15 for Qwen and 33 for Ministral](../docs/receipt-order.md#original-wording). On the same four displays, requiring both people’s sources when asked separately by name left 47 and 44. With [rephrased reports](../docs/receipt-order.md#rephrased-reports), the corresponding latest-source scores were 13 and 24, and the named scores 48 and 40. Page 4 explains the question. Appendix W gives the comparison, and Appendix X follows the note tied to the later report in both positions.

[Change the citation numbers](../reports/numbers.html) without changing the dates or the order of the two notes. In the chime story both readers switched from copper to bronze. Appendix Z checks [16 arrangements](../docs/source-layout.md#the-chime-in-all-16-arrangements) of each of 34 two-note cases. Neither reader cited the later source on every arrangement of any story. When that same person was named, Qwen succeeded in all arrangements of 32 stories and Ministral in 33. A [follow-up using identical screens except for dates](../docs/source-layout.md#did-the-citation-switch-when-the-date-switched) checks whether each reader switched or stuck with the bottom note.

[Keeping every label and list position](../docs/fixed-positions.md#original-wording) while hiding the text reproduced all 19 of Ministral’s disagreement losses on the 48 original pairs. Appendix R shows the same comparison after rephrasing. The label check uses both questions wherever both were available.

[Giving both readers the same evidence again](../docs/stability.md#outcomes) reproduced all 768 recorded choices across two additional runs per reader. This check uses the same hardware and decoding settings.

[Changing the writer](../docs/sensitivity.md#alternative-writer-results) gives a useful limit. The primary ranking result did not repeat with Ministral writing. Fewer disagreements lost support and more reports about different days lost it. The [date audit](../docs/writer-dates.md) traces how an interval about an event can hide the only report received by the question’s cutoff.

[Hindsight on the same 48 situations](../docs/transfer.md#what-changed-with-hindsight) gives the paper a second memory system. Appendix Q shows what happens if we ask about information available before a correction. Hiding reports received after that date raised Ministral’s correct cited answers from 4 to 39 out of 48 on that question. Qwen went from 39 to 40. The application already knew the cutoff. This is a different test from hiding older graph notes.

The [four-history trial](../reports/README.md) and the separate [pilot with explicit corrections](../docs/two-reports.md) motivated the design. The [matched study](../docs/attribution-study.md), [writer check](../docs/sensitivity.md) and [reader question change](../docs/objectives.md) have separate specifications and denominators.

* [Decisions for a human author](author-brief.md) and [evidence budget](../docs/evidence-budget.md)
* [Plan and amendments](design-history.md), [historical content check](check_history.py), [research record](record.typ), [compute by experiment](../docs/compute.md)
* [What prior work establishes](../docs/position.md) and [claim checks](../docs/paper.md)
* [Paired runs](../docs/contrasts.md) and [local replication](../docs/runtime.md)
* [Text-only shortcut and typed controls](../docs/paired-adapter.md), [reviewer forms](../docs/review.md) and [two readers](../docs/readers.md)
* [When a direct citation is possible](../docs/reader-limits.md) and the [evidence path](../docs/secondary.md)
* [Blank independent reviewer worksheets](../rating/README.md) and [organizer instructions](../docs/review.md#focused-audit-for-the-paper), including an [optional reply audit](../docs/review.md#optional-reply-review-after-the-primary-results)
* [ICLR manuscript](iclr/main.tex), [appendix](iclr/appendix.tex), [illustrated paper source](main.typ), [technical report source](report.typ) and [one-page guide source](explained.typ)
* [Sources cited](references.json), [BibTeX](references.bib), [figures](figures.typ) and [local typesetting](render.py)

This is a public working draft for feedback. An AI assistant helped design the experiments, generate synthetic examples, write code, analyze results, select literature and prepare the text and diagrams. Human review and authorship are pending. No venue has been contacted. Follow the [publication notes](../docs/publishing.md) before using any of these materials for submission.

## Check and rebuild

A [small standalone check](../docs/quick-check.md) covers the main findings on pages 2 and 3. Run `python3.11 -ISB integrations/quick_archive.py --out memory-check.zip` in the project root. Extract to a separate folder and run `python3.11 -ISB check.py --story chime` there, then `python3.11 -ISB check.py` for the totals. The checker recovers the two candidates from the public text and looks up the replies using the request bytes and the ordered source IDs. It needs no stored grades. The broader comparison below also covers other baselines and experiments.

From the repository root, use the standard library to verify the original journals and numerical inputs. The first command runs the second one as part of the final check when the manuscript is present.

```sh
python3.11 -ISB integrations/reproduce.py
python3.11 -ISB paper/tables.py --check
python3.11 -ISB paper/bibliography.py --check
```

The reader and graph libraries are unnecessary for typesetting. A separate Python environment with the two [pinned packages](requirements.txt) can rebuild and inspect the PDF. Installation of the packages needs a wheel source. The actual compilation uses embedded fonts and local files.

```sh
python3.11 -m venv .runs/typeset
.runs/typeset/bin/python -m pip install -r paper/requirements.txt
.runs/typeset/bin/python -IB paper/render.py --check paper/memory-benchmark.pdf
.runs/typeset/bin/python -IB paper/render.py --source paper/report.typ --check paper/technical-report.pdf
.runs/typeset/bin/python -IB paper/render.py --source paper/explained.typ --check paper/explained.pdf
.runs/typeset/bin/python -IB paper/render.py --proofs .runs/page-proofs
```

The proof directory must be new. It receives the PDF, text and a page image per sheet. Use `--output` with a new filename for a separate PDF. The compiler ignores system fonts and uses a fixed date. `--check` performs a byte comparison. The tables command compares the derived evidence file with a fresh summary of the records in this checkout. It checks numerical inputs, not the meaning of every sentence. Inspect the prose, limitations, source papers and examples before sharing.

The [bibliography tool](bibliography.py) checks the short paper’s reading list in order of first citation and all the references in the technical report. The full BibTeX file follows the report’s numbering. The report names the six editors of the 1994 glossary. The BibTeX entry also includes the contributing authors on its title page. The StaleBench reference identifies the [version containing Table 20](https://arxiv.org/pdf/2611.19752v1#page=26). A separate link in the paper identifies the exact source revision used for list selection.

The [history of technical failures](../docs/collection.md) records how interrupted or unobserved cells enter the denominators. The benchmark uses exclusively synthetic conversation data. Bibliographic names describe cited works.
