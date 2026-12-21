# How much does the mix of questions matter?

**Exploratory.** We chose this check after seeing the original reader results, the grading sensitivities and both graph runs with Qwen writing. The readers were running on the rephrased reports. We had checked progress and had not examined their replies or scores. This check takes no new model calls. It leaves all planned endpoints intact.

[Ethayarajh and Jurafsky](https://aclanthology.org/2020.emnlp-main.393/) discuss the difference between a benchmark score and what matters to a user. [Jung et al.](https://arxiv.org/abs/2604.21769v1) let people change the relative weight of different kinds of prompts. We use that idea to ask how the balance of two questions affects a comparison of evidence policies with the reader held fixed.

## Comparison

Use the same late disagreement and correction questions as in [Figure 3](../reports/transitions.html). Show each reader separately. Compare the complete five-branch situations in the original study, all observed pairs there, and the corresponding two populations for the rephrased messages. If the populations differ between wordings, use the intersection for a direct comparison. Keep the exact rule primary. Include the two earlier supplementary value checks. A pass requires an acceptable answer and its direct source. Leave the grade for a malformed response open and assign no pass.

Let `p` be the share of weight assigned to disagreement, from zero to one. Weight correction by `1 − p`. Let `D` and `C` be the respective counts of passes after filtering minus those on the returned evidence. With `N` observed pairs, the difference in weighted pass rates is

~~~text
change = [p D + (1 − p) C] / N.
~~~

Show the direction and size at one quarter, one half and three quarters. Give the exact weight for a tie within this interval of possible weights from zero to one. Resolve ties at either end, a tie at every weight and the absence of a tie. Also bound the change allowing ungraded responses to pass or fail. These bounds are deliberately conservative. They allow unresolved answers to get credit even if a required label was unavailable. Preserve missing searches and every individual grade separately. Confirm that equal weighting recovers the two observed pass counts out of `2N`.

This varies the mathematical weight of one question type, keeping situations equally weighted within each branch. It does not simulate a new retrieval or a new conversation. Equal weighting in the experiment is a design choice. No proportion estimates how often users ask either question. A joint test still asks how many situations pass **both** questions. No choice of single-question weights can replace that check.

## Original outcomes

For the 47 complete situations, Ministral gained 19 correction passes and lost 18 disagreement passes on net. With equal weights this adds one pass in 94 questions. The two policies tie at a disagreement weight of 19/37, about 51.4%. Above this the returned evidence has the higher rate. For Qwen the corresponding point is 1/21, about 4.8%. These are conditional summaries of the measured pass counts.

| Reader | Situations | 25% disagreement | 50% disagreement | 75% disagreement | Exact tie |
|---|---|---:|---:|---:|---:|
| Ministral | Complete 47 | +20.7 | +1.1 | −18.6 | 19/37 |
| Qwen | Complete 47 | −9.0 | −20.2 | −31.4 | 1/21 |
| Ministral | Observed 48 | +19.8 | 0.0 | −19.8 | 1/2 |
| Qwen | Observed 48 | −9.4 | −20.8 | −32.3 | 1/22 |

Each entry reports **percentage points after filtering minus before**, using the exact rule. Crediting the ungraded Qwen response would shift its equal-weight rate change from −20.2 to −19.1 points for the 47. Under the two additional value rules the corresponding tie for Ministral occurs at 21/40 and 13/24. The [full calculations](../reports/readers-study/mix.json) retain unrounded fractions and bounds at both endpoints and each quarter. In the [interactive chart](../reports/transitions.html) expand “What if more questions were about disagreements?” to try other weights. The selected case and tile filter do not change the score.

~~~sh
python3.11 -ISB integrations/question_mix.py --experiment study --check
~~~

## Rephrased messages

| Reader | Same situations | 25% disagreement | 50% disagreement | 75% disagreement | Tie |
|---|---|---:|---:|---:|---:|
| Ministral | Common 47 | +17.0 | −6.4 | −29.8 | 19/44 |
| Qwen | Common 47 | −12.8 | −25.5 | −38.3 | 0 |
| Ministral | All 48 | +18.2 | −5.2 | −28.6 | 4/9 |
| Qwen | All 48 | −13.0 | −26.0 | −39.1 | 0 |

The same units apply. On the common 47, the equal-weight change for Ministral switches from +1.1 to −6.4 percentage points despite the same direction within each branch. Qwen ties only at zero disagreement weight under the exact rule because the correction count is unchanged. The 48 are all complete on the new run. In the [rephrased calculations](../reports/readers-wording/mix.json), `common_complete` restricts to the 47 complete in both. The [chart](../reports/transitions.html) uses each run’s own populations. See [the two-wording comparison](wording.md#which-individual-questions-changed) for the same 47 by question.
