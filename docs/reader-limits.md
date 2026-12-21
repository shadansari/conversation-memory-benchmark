# When could any reader pass?

This is an exploratory check motivated by the pilots and inspection of the reader interface. It was specified during collection, after the failed agreement write and before summarizing the larger study. It leaves the [primary endpoint](attribution-study.md), all evidence and all grades unchanged.

The ordinary literal screen can miss a synonym. A different diagnostic needs no judgment about the words. In the [reader interface](../integrations/reader.py), the only legal way to name a source in an answer is to give its local report label. A label is assigned only to a displayed source. A guessed raw ID or any other unknown label becomes an unmapped citation. Each question in the two-message experiment has one correct source and requires it without extras.

[Zhang, Observation 1](https://arxiv.org/pdf/2609.20045v1#page=4) gives the identical-input argument for paired histories and a shared future update. We use it on actual post-search requests, including headers and local source labels. The following criterion is specific to our single-value scoring contract. Its lookup construction uses privileged answers.

## Two constraints

* **Missing label.** If the correct report has no label in the presentation, no answer can receive full citation credit. This holds regardless of the reader, even with the answer value supplied. The question might still be answered correctly without proof.
* **Incompatible requests.** A deterministic reader without persistent state returns one reply for a given input. For each policy, group the questions within a situation by the exact request body available to the reader. Use the serialized request alone, omitting the evaluator's hidden source map and key. If two equal inputs require different normalized answer values, no such reader can get both visible answers right. If both sources are available but the required local label differs, no such reader can get both proofs right.

For these single-value questions the converse holds for the formal score. If every required source has a label and every set of identical requests agrees on the normalized value and local label, a lookup of one response per distinct input can score perfectly. Use an empty speaker, that value and that one label. Validate this witness by scoring it for every occurrence. Check that no identical input crosses situation boundaries within a policy before summing these maxima. Compute each maximum separately for the late pair, all late branches, all early branches and all questions. The same construction applies to the visible score with the label requirement removed.

This is an upper bound on the specified task for a reader restricted to the supplied interface. The construction uses the scoring key and measures the possibility of passing, never reader quality or whether the evidence entails an answer. It does not apply to an agent allowed to retrieve new sources. Two independent, stochastic attempts can give different answers to identical requests. Report any observed violations of the deterministic bound separately. Stochastic guessing cannot produce an absent citation label.

## Breakdown

For each policy, retain the missing searches, observed cases with an absent label, remaining cases with incompatible output requirements and the resulting ceiling. Show how many observed paired passes each model obtained. For the late disagreement, compare the unfiltered and validity-filtered inputs. Among lost direct literals, count how often the original report becomes unaddressable. Separate measured regressions with and without that structural obstacle. A blocked citation can rule out a pass but cannot explain why a model chose particular words.

Apply the checks separately to the four-situation pilot, the 48 new situations and the second wording. Report them alongside the [evidence path and deadline diagnostics](secondary.md). These calculations use no new model calls.

## Replay

~~~sh
python3.11 -ISB integrations/citation_limit.py --experiment pilot --check
~~~

For the other phases replace `pilot` with `study` or `wording`. To write a new summary, replace `--check` with `--out` followed by a fresh path. Direct the command to a different reports folder with `--reports`.

In the [explicit-correction pilot](../reports/readers-pilot/limits.json), the unfiltered evidence permitted both late citations on all four pairs. Neither reader passed a pair. After filtering, only the walk still permitted both citations. Both readers passed exactly that pair. Every other disagreement lost a correct, directly cited answer and its only possible source label. The exploratory guard restored label availability on all four pairs, and both readers passed all four. The pilot involved a wording change as well as a sender change.

## A small independent calculation

The [primary script](../integrations/verify_primary.py) uses the original input list and graph journal to recount the main loss. The [matched reader script](../integrations/verify_readers.py) additionally reads the answer records and the occurrence-to-call mapping in each model's analysis file. It checks the question IDs, report IDs and label sets for the two late branches, then derives cited successes from the replies. It ignores precomputed answer and proof grades. These checks use only the Python standard library.

~~~sh
python3.11 -ISB integrations/verify_primary.py
python3.11 -ISB integrations/verify_readers.py
~~~

The short scripts count passing pairs. A non-pass can be wrong or ungradable. The full replay verifies the mapping from reconstructed requests to raw calls and distinguishes unknowns. An alternative calculation in the same project cannot supply independent replication or human judgment.

## Which report did the filter remove?

We added this diagnostic after seeing the original two-reader results, the overlap of answer changes and the value checks. The decision precedes collection of the rephrased statements. It is a descriptive follow-up on the same 48 situations. The primary outcome still tracks the required answer. Here we follow **the same first source even after a correction**. That source is required after disagreement and superseded after correction.

For each branch split the observed late comparisons by what happened to the first source. Separate (1) loss of both its linked literal and its label, (2) loss of its linked literal with the label still present, (3) retention of a linked literal and (4) lack of such evidence at the start. Include all gains, losses, repeated passes, repeated misses and ungraded outcomes within those groups. Preserve each reader’s original rules. Check required source availability independently. In particular, a lost first label in the correction branch need not block a pass.

To compare like changes, find the subset with a matching first graph snapshot across both branches, both values linked to their own sources before filtering in both searches, and only the second label and its linked literal surviving in each branch. Report the two questions separately on that subset, with any cases losing the disagreement and gaining the correction. Keep the remaining cases visible. Report missing searches and avoid combining the two wordings.

This comparison describes what else changed when a label disappeared. It cannot isolate the effect of hiding a label from the effect of hiding a sentence, shortening a list or remapping the surviving label. Subsets selected by a graph outcome are unsuitable for estimating a treatment effect.

The [original breakdown](../reports/matched.md#the-same-first-source-can-play-opposite-roles) also records whether each actual request changed. Recompute from the completed journals with `python3.11 -ISB integrations/first_source.py --experiment study --check`. Use `wording` for the separate rephrasing check after computing its pattern and grading tables.

## Recounting the rephrased second reports

The same small scripts accept `--experiment wording`. The messages change but the correct reports, values and senders do not. Using the graph journal alone with the fixed answer design, we counted 37 ordinary cited pairs before filtering. In 20 of 48 pairs both correct citations were still accessible after removing ended facts. On disagreement the same removal excluded the last required label in 28 situations, 23 of which had a correct answer and citation in the ordinary run. The [rephrasing analysis](wording.md) checks the first write before the changed words appeared.
