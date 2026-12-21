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
