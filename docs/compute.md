# How much work did the local runs take?

**Checking the evidence requires no model calls.** Run `python3.11 -ISB integrations/reproduce.py` in the repository with Python 3.11 and time zone data. Running the experiments from scratch takes longer. Below are recorded request times from the [local inference setup](runtime.md). The three rows for the main comparison are `study`, `readers-study/qwen` and `readers-study/ministral`. They include writing the notes, ordinary reading on successful histories, the failed agreement and the separate eight-view reader comparison.

## What the numbers include

* We count each logged attempt once. A model may receive several requests to write one fact. A new request with the same text in a later run counts again. An identical reply reused for several presentations in a [paired reader run](readers.md) counts once. A presentation is one use of a reply on a particular question and evidence display.
* The total covers the portable journals under `reports/`. It includes the early four-story development study, targeted contrasts, feasibility checks, the main experiment and follow-ups. Exploratory attempts outside the archived journals, setup, embedding, search, model loading and idle time are outside the total. The sum of request durations measures neither time on the clock from start to finish nor GPU time or energy. The models have different tokenizers. Each input count includes the tokens reported in that prompt, including any cached tokens.
* The completed journals omit two kinds of attempts. Each [failed graph](collection.md) has its own call list, including any earlier successful steps in that graph. The pilot [interruption](runtime.md) preserved a separate list of calls outside the merged trial. Errors with missing usage add time and an attempt. We have no token counts for them. The counts below use the available records and include output cut short at the generation limit.
* The [calculation](../integrations/inference_usage.py) checks each compressed journal and completion marker against its manifest, reconciles the separate attempts with the recorded schedule or session counts, and checks the two readers against their own analyses. We sum durations in units of 0.1 milliseconds and round only for display. Some timings can include waiting on the local service. A fresh run can differ on the same machine.

## Archived work

<!-- archive -->
| Journal | Attempts | Input tokens | Output tokens | Request seconds | Missing usage |
| --- | ---: | ---: | ---: | ---: | ---: |
| Completed journals | 36,508 | 29,296,460 | 2,730,146 | 75,511.7 | 0 |
| Failed graphs | 15 | 20,023 | 49,916 | 1,093.7 | 0 |
| Interrupted prefix | 23 | 13,646 | 1,055 | 46.7 | 11 |
| Total | 36,546 | 29,330,129 | 2,781,117 | 76,652.1 | 11 |

| Model | Attempts | Input tokens | Output tokens | Request seconds |
| --- | ---: | ---: | ---: | ---: |
| Qwen3.5-9B-Q4_K_M | 23,986 | 20,975,417 | 1,902,591 | 54,491.4 |
| Ministral-3-8B-Instruct-2512-Q4_K_M | 12,560 | 8,354,712 | 878,526 | 22,160.7 |

The paired reader runs used 21,210 calls for 36,972 presentations. Within those runs, 15,762 presentations reused an answer. The two models have separate calls. The sum of request times across all journals is 21.29 hours.

The main comparison alone used 5,307 attempts, 3,661,107 reported input tokens and 339,078 output tokens. Its request times sum to 2.62 hours.

### Per journal

| Folder in reports | Model | Attempts | Input tokens | Output tokens | Request seconds | Presentations |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `contrasts` | qwen | 416 | 264,458 | 38,742 | 953.9 | — |
| `contrasts/clocks` | qwen | 104 | 62,204 | 9,509 | 226.1 | — |
| `contrasts/language` | qwen | 108 | 46,767 | 7,024 | 172.4 | — |
| `crowded` | qwen | 2,049 | 2,694,629 | 152,435 | 5,429.9 | — |
| `cues` | qwen | 2,295 | 2,839,161 | 188,892 | 6,467.0 | — |
| `readers-crowded/ministral` | ministral | 607 | 520,191 | 29,423 | 867.3 | 768 |
| `readers-crowded/qwen` | qwen | 607 | 517,015 | 44,672 | 1,232.4 | 768 |
| `readers-cues/ministral` | ministral | 262 | 123,023 | 11,048 | 254.4 | 384 |
| `readers-cues/qwen` | qwen | 262 | 124,144 | 15,300 | 379.1 | 384 |
| `readers-depth/ministral` | ministral | 479 | 444,849 | 23,064 | 712.0 | 512 |
| `readers-depth/qwen` | qwen | 479 | 441,422 | 33,875 | 972.6 | 512 |
| `readers-goal-study/ministral` | ministral | 429 | 218,587 | 20,890 | 482.8 | 576 |
| `readers-goal-study/qwen` | qwen | 429 | 220,225 | 24,760 | 638.3 | 576 |
| `readers-goal-wording/ministral` | ministral | 471 | 239,970 | 22,587 | 522.1 | 576 |
| `readers-goal-wording/qwen` | qwen | 471 | 241,795 | 26,941 | 694.0 | 576 |
| `readers-layout/ministral` | ministral | 1,088 | 551,720 | 54,764 | 1,265.2 | 1,088 |
| `readers-layout/qwen` | qwen | 1,088 | 556,496 | 64,565 | 1,654.6 | 1,088 |
| `readers-log/ministral` | ministral | 382 | 324,858 | 18,006 | 528.2 | 384 |
| `readers-log/qwen` | qwen | 382 | 322,880 | 27,512 | 756.5 | 384 |
| `readers-pilot/ministral` | ministral | 471 | 348,327 | 30,744 | 797.6 | 2,056 |
| `readers-pilot/qwen` | qwen | 471 | 347,854 | 37,903 | 986.5 | 2,056 |
| `readers-positions-study/ministral` | ministral | 280 | 131,573 | 11,789 | 276.1 | 336 |
| `readers-positions-study/qwen` | qwen | 280 | 132,741 | 16,242 | 401.9 | 336 |
| `readers-positions-wording/ministral` | ministral | 284 | 133,945 | 11,484 | 269.2 | 334 |
| `readers-positions-wording/qwen` | qwen | 284 | 135,125 | 16,477 | 408.0 | 334 |
| `readers-receipt-study/ministral` | ministral | 624 | 325,720 | 31,145 | 726.5 | 864 |
| `readers-receipt-study/qwen` | qwen | 624 | 327,914 | 37,073 | 952.2 | 864 |
| `readers-receipt-wording/ministral` | ministral | 636 | 334,136 | 31,501 | 733.6 | 864 |
| `readers-receipt-wording/qwen` | qwen | 636 | 336,286 | 37,839 | 975.7 | 864 |
| `readers-single/ministral` | ministral | 242 | 217,182 | 11,885 | 357.7 | 256 |
| `readers-single/qwen` | qwen | 242 | 215,658 | 16,708 | 477.1 | 256 |
| `readers-stability-a/ministral` | ministral | 192 | 89,835 | 8,212 | 193.9 | 192 |
| `readers-stability-a/qwen` | qwen | 192 | 90,699 | 11,228 | 283.1 | 192 |
| `readers-stability-b/ministral` | ministral | 192 | 89,835 | 8,212 | 192.6 | 192 |
| `readers-stability-b/qwen` | qwen | 192 | 90,699 | 11,228 | 287.7 | 192 |
| `readers-study/ministral` | ministral | 1,461 | 699,591 | 63,543 | 1,475.5 | 3,824 |
| `readers-study/qwen` | qwen | 1,461 | 705,349 | 86,301 | 2,152.8 | 3,824 |
| `readers-transfer/ministral` | ministral | 1,017 | 654,599 | 45,959 | 1,180.0 | 1,440 |
| `readers-transfer/qwen` | qwen | 1,017 | 658,649 | 60,257 | 1,572.6 | 1,440 |
| `readers-wording/ministral` | ministral | 1,488 | 715,850 | 64,590 | 1,491.6 | 3,840 |
| `readers-wording/qwen` | qwen | 1,488 | 721,615 | 87,995 | 2,192.0 | 3,840 |
| `recheck` | qwen | 160 | 150,765 | 11,274 | 359.6 | — |
| `recheck/policies` | qwen | 128 | 60,506 | 7,946 | 181.2 | — |
| `study` | qwen | 2,385 | 2,256,167 | 189,234 | 5,815.0 | — |
| `transfer` | qwen | 1,440 | 2,189,936 | 267,856 | 6,703.6 | — |
| `trial` | qwen | 1,721 | 1,744,799 | 182,825 | 5,114.4 | — |
| `wording` | qwen | 2,430 | 2,300,721 | 178,474 | 5,651.1 | — |
| `writers/alternate` | ministral | 1,955 | 2,190,921 | 379,680 | 9,834.4 | — |
| `writers/repeat` | qwen | 145 | 178,738 | 11,504 | 400.2 | — |
<!-- end archive -->

A dash means the folder is outside the paired reader runs. For example, `study` includes both extraction and ordinary answering. The four `contrasts` and `recheck/policies` entries use the same Qwen as their parent experiment. Each row includes its own separately preserved attempts. The [machine-readable record](../reports/inference.json) gives exact timings, completion limits, missing usage and separate totals for writes in completed histories.

~~~sh
python3.11 -ISB integrations/inference_usage.py --check
python3.11 -ISB integrations/inference_usage.py --markdown
~~~

To write a fresh summary, use `--out` with a new filename. The `--reports` option is for a complete set of packed journals. The program has no runtime dependency on the stores or models. It checks resource accounting and leaves answer verification to the other scripts.
