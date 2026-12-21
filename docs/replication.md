# Preparing a credible replication

This is a study design option. The development data have been inspected. No number below is a significance test of the pilot, a target chosen from its results, or a public preregistration.

## A focused question

Does using the report receipt boundary instead of a fact's validity interval change the chance of preserving a speaker's attributed account, while still respecting a genuine correction? Both clocks may be appropriate for different questions. Restrict the primary task to testimony and make questions about the world a separate control.

For each new story, pair an independent disagreement with a correction by the original contributor. Keep the initial report, receipt times, query, reader and topic fixed. Record an agreement condition and a change involving another incident. Separate recognition of a natural deadline from applying a supplied boundary. Ensure that an accessible source remains usable after an unrelated access change. Predefine the role of any missing telemetry or malformed model response.

One possible primary score awards a success only when **both** the disagreement and the genuine correction yield the expected visible answer and direct citations at the late cutoff. Compute one outcome per story per policy, averaging the predeclared variant cells within each story if there are several. Compare two policies on the same story and the same original hit lists. A method that discards everything cannot pass by protecting one source. Keep earlier cutoffs, behavior of different stores, authorization changes and masked evidence as secondary checks.

## Before looking at a new test set

The [blank writing page and interpretation procedure](fresh-stories.md) let a separate writer and two reviewers work from new fictional reports. The organizer tool prepares the assignments without importing a suggested key. No such independent cases have been collected.

1. Have independent contributors write fresh, wholly invented situations. Never adapt a real conversation. Assign whole templates, paraphrase families, mirrored roles and near duplicates together to one split. Record who designed each family and what prior results they saw.
2. Ask two other people to derive the key, ambiguity policy and permissible proofs from the written history before seeing model answers. Resolve disagreements in advance. Preserve other plausible interpretations and rejection counts.
3. Freeze the targets, the privacy and citation contracts, model weights, adapter revisions, budgets, inclusion rules and stop rule. Choose one primary contrast and one analysis population. Decide how to handle ties, refusals, interrupted writes, unavailable instrumentation and omitted support. Keep the frozen test sealed from tuning.
4. Start with a calibration pilot across families. Measure within-family and within-author dependence. Estimate the tie fraction, variation in effect size and the smallest change that would matter to a maintainer. Choose a sample size from that information. The proposed 24-story split in the [roadmap](roadmap.md) leaves six sealed stories, which makes it a feasibility stage.
5. Repeat on a different reader family, with a second operator and multiple store implementations. Include settings in which the intervention should have no effect. Report the exact matched table including ties, per-story differences and uncertainty. Treat the story or a larger shared author/template cluster as the independent unit. [Blind review](review.md) should include suspected problems, a prespecified sample of unflagged items and ambiguous cases.

## A control for order and label effects

For a separate replication of the [date-swap test](receipt-order.md), independently randomize the label assigned to each source and the order of headers. Keep note order as a different factor. A displayed label must still refer to the same underlying report throughout a given request and its evaluation. Check success across swaps that require the latest source to change and across questions where the source must stay fixed. Balance all assignments within each new situation. Do not count repeated orders as separate stories.

[Hu and Ramachandran, Table 4](https://arxiv.org/pdf/2609.01852v2#page=6) separate date from position and source authority. [Park et al., §§3.2–3.4](https://arxiv.org/pdf/2612.25252v1#page=4) randomize identifiers and compare removal of a conflicting record with removal of a filler. To test the [log-search observation](log-search.md#both-accounts-in-view), use a fixed number of displayed messages. Replace the earlier competing account with an irrelevant report from the same contributor about another detail while retaining all other messages, citation numbers, names, positions and dates. Fix the length rule before choosing examples. Only the latest question keeps the same correct source under that change. If the earlier report was required for a named question, removal instead changes answerability.

## Illustration of how story count limits the evidence

Under a simple equal-direction null for independent non-tied stories, observing the same direction on all four has two-sided probability 2/16 = 0.125. Even an apparently unanimous small study may be weak evidence of a general effect. Replaying reader orders does not create new independent stories.

For planning only, suppose directions of the paired differences are independent across stories. Let `p` be the probability that one specified policy wins given a non-tie. Assume a constant probability of tying. The table shows the probability of rejecting the equal-direction null using a two-sided [exact sign test](https://www.itl.nist.gov/div898/software/dataplot/refman1/auxillar/signtest.htm) at 5%. It averages over the possible numbers of non-tied stories.

| Independent stories | p = .75, no ties | p = .75, 25% ties | p = .70, 25% ties |
|---:|---:|---:|---:|
| 4 | 0% | 0% | 0% |
| 6 | 17.8% | 3.2% | 2.1% |
| 24 | 60.7% | 50.7% | 32.6% |
| 48 | 93.0% | 84.0% | 62.6% |
| 72 | 99.4% | 96.1% | 82.3% |
| 96 | 99.9% | 99.1% | 92.2% |
| 120 | 100.0% | 99.8% | 96.7% |

These illustrative assumptions are optimistic if many systems behave identically. Percentages are rounded. A sign test uses direction alone. Report effect magnitudes too. A different sampling design, repeated authors, more ties, multiple primary hypotheses or correlated templates require revisiting the calculation.

```python
from math import comb, fsum
from functools import cache

@cache
def conditional(n, p):
    extreme = 0
    terms = []
    for i in range((n + 1) // 2):
        extreme += 2 * comb(n, i)
        if 20 * extreme > 2**n:
            break
        terms.append(comb(n, i) * (p**i * (1-p)**(n-i) + p**(n-i) * (1-p)**i))
    return fsum(terms)

def power(n, p, tie):
    return fsum(comb(n,k) * (1-tie)**k * tie**(n-k) * conditional(k, p)
                for k in range(n+1))

for n in [4, 6, 24, 48, 72, 96, 120]:
    print(n, *(round(power(n,p,t),3) for p,t in [(0.75,0), (0.75,0.25), (0.70,0.25)]))
```
