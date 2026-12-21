# Can the returned facts cover both reports?

This is an exploratory check chosen after the two-key comparison, matched readers and first writer repeat. The second writer was running. Only completion and failure counts had been inspected for that writer. The rephrased runs and eight-report searches had yet to start. This analysis takes no new inference calls. It leaves the existing ranking and reading protocols untouched.

[Zhai, Cohen and Lafferty, SIGIR 2003, pp. 11–12](https://www.cs.cmu.edu/~czhai/paper/sigir2003-bir.pdf#page=2) define subtopic recall at a depth and compare the earliest rank attaining a coverage target with that of an optimal ranking. We use the special case of full coverage with two information needs and a restricted pool. [StaleBench's selectors](position.md) determine the actual lists. Our evaluation asks whether a single selection could accommodate both reports *if it had to serve both questions*. A search made for a particular person has no obligation to provide both.

## Specification

On each **late disagreement** only, the first contributor and the most recent submission require different reports. Use the same 48 first-person searches, repeated separately under the alternative writer and revised wording. For the eight-report extension examine the 16 disagreements twice, once for each issued question, preserving the query distinction. Count scheduled, absent and available cases. Never pool variants of the same item.

A hit covers a report if it links to that exact message and contains its distinctive answer literal, using the original screen. Separately repeat the analysis using the link alone. Both requirements must hold within one hit for each report under the literal rule. The two reports may share a hit. A link and string can coincide without asserting the right proposition.

For each returned list, compute the minimum number of hits, in any order, needed to cover both targets. If one target is absent, no rearrangement can succeed. Otherwise it takes one hit when the target sets intersect and two when they do not. This optimum assumes knowledge of the answers. It judges a list after collection and supplies no input to the store or reader.

Assign each available list to the first applicable category for each selection rule and depth 1, 2, 5 and 10.

1. One or both targets are absent from the entire original list.
2. The original list has both, but the budget is smaller than the minimum number of hits.
3. The budget would suffice on the original list. The selector has removed every occurrence of a target, or removed all single hits sufficient at depth one.
4. The retained candidates suffice at this budget, but their order pushes at least one target past the cutoff.
5. Both targets occur within the displayed prefix.

The five categories sum to observed searches. Count the situations where prioritizing active hits exchanges first-place coverage of the named report for first-place coverage of the latest submission. Give how often a single hit somewhere else on that list could have covered both. At five, compare coverage of both reports before and after each operation. Retain item identifiers and first useful ranks. The upper bound concerns these recorded candidate hits. It says nothing about an unreturned edge, the wording of a generated response or which source a model used.

## Original questions

All 48 lists had both source links. No single hit carried both. Requiring the matching value with each link left 46 lists that could cover both targets. Each of the 20 rank-one exchanges therefore involved a real constraint. Even an ideal choice from the returned set could not have given both source-linked values in one hit.

| Hits | Best possible within each returned list | Returned | Valid first | Valid only |
|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 0 |
| 2 | 46 | 41 | 38 | 21 |
| 5 | 46 | 46 | 46 | 22 |
| 10 | 46 | 46 | 46 | 22 |

These are counts of late disagreements with **both** linked values among 48. At depth two, ordering alone accounts for five misses on the returned lists and eight under valid first, in addition to the two lists missing a target entirely. Valid only removes a target in 24 and pushes one past the second slot in one further case. At five the entire difference is removal. Using links alone, 48, 48 and 28 lists retain both at five under the three policies. This diagnostic uses one disagreement list twice. The reader pair outcome uses two different histories.

The [per-search record](../reports/study/budget.json) preserves first ranks, minimum attainable depths, first actual joint depths and the cases that exchanged targets. Check it from the graph journals with the following command.

~~~sh
python3.11 -ISB integrations/evidence_budget.py --experiment study --check
~~~

## Other writers and wording

On the same 48 disagreements, changing the writer and changing the second message gave different outcomes. Each row gives the count with **both linked values** among the first two or five hits. The columns show the original order, placing valid hits first and removing ended hits. Ten hits gave the same counts as five throughout. No single returned hit supplied both linked values in any run.

| Writer and second message | Returned at 2 | Valid first at 2 | Valid only at 2 | Returned at 5 | Valid first at 5 | Valid only at 5 |
|---|---:|---:|---:|---:|---:|---:|
| Qwen, original | 41 | 38 | 21 | 46 | 46 | 22 |
| Ministral, original | 26 | 24 | 22 | 47 | 47 | 38 |
| Qwen, rephrased | 42 | 35 | 14 | 46 | 46 | 16 |

With [Ministral writing](../reports/writers/alternate/budget.json), a single hit could cover both source links on one list, but it lacked at least one of the two strings. There were two first-place exchanges from the named report to the latest. The net change was zero for each target. With [Qwen and rephrased messages](../reports/wording/budget.json), valid first moved the named count from 42 to 14, and latest from three to 31. There were 27 direct exchanges. At five, keeping only valid facts retained both *links* on 43 and 20 lists, respectively. These are related checks on the same content. See [writer variation](sensitivity.md) and [wording variation](wording.md) for the missing graphs and the repeated first write.
