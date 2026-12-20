# Results from the four-story development trial

[Evidence explorer](review.html) · [Trial design](../docs/design.md) · [Reproduction](../docs/runtime.md) · [Research notes](../docs/paper.md)

**The evidence source changed which temporal questions the same reader could answer.** With Graphiti facts, Qwen answered 54 of 64 early questions correctly and 6 of 64 later questions. With Hindsight facts those counts were 48 and 24. In every later miss on either facts path, the response still contained the original value after the reporter had corrected it. A correct answer sometimes included an extraneous citation or coexisted with a questionable validity interval.

The four English stories are invented. Each runs four times, changing reader order and the audience policy. Every path uses the same Qwen3.5-9B Q4_K_M reader with a deterministic grader. There are only four story clusters. Results describe these implementations and examples. The [portable trial](trial/analysis.json) includes per-story outcomes, operation summaries, diagnostics and an interruption record.

## All scheduled questions

| Evidence for the reader | Correct / 256 | Early / 64 | Late / 64 | Both / 64 | All eight / 16 | Direct proof / 216 |
|---|---:|---:|---:|---:|---:|---:|
| Graphiti facts | 127 | 54 | 6 | 6 | 0 | 103 |
| Graphiti linked reports | 113 | 18 | 18 | 0 | 0 | 107 |
| Hindsight facts | 149 | 48 | 24 | 14 | 2 | 149 |
| Hindsight linked reports | 113 | 18 | 18 | 0 | 0 | 107 |
| All allowed reports | 113 | 18 | 18 | 0 | 0 | 107 |

The core questions cross two readers, two report deadlines and two policy phases. “Both” holds reader and phase fixed and requires success at both deadlines. “All eight” requires the entire matrix for one episode. Both successful episodes were repeats of the relay story with unchanged access. Two malformed responses per originals path stay in the scheduled denominator as unresolved. The model returned an answer action with an empty list of claims. Neither malformed response involved an answerable question.

| Evidence | Archive / 64 | Mural / 64 | Relay / 64 | Signal / 64 |
|---|---:|---:|---:|---:|
| Graphiti facts | 28 | 32 | 28 | 39 |
| Hindsight facts | 34 | 34 | 51 | 30 |
| Each originals path | 34 | 20 | 38 | 21 |

## What the comparisons identify

* **Complete retrieval of source links.** In all 256 requests per store the linked-originals prompt exactly matched the all-allowed prompt. All parsed replies were identical across these three paths. This tiny corpus cannot distinguish their ability to select reports under budget pressure. The facts paths also had links to sufficient proof sets on all 216 answerable probes. Direct source-linked literal values were present on 214 of those graph prompts and all 216 Hindsight prompts. A literal match may be negated, quoted or attached to the wrong subject.
* **Presentation effects.** In the graph comparison, 49 outcomes passed on facts alone and 35 on linked originals alone. Hindsight had 42 and 6 respectively. Each comparison had two unresolved pairs. Text, ordering and labels can all change between facts and originals. This does not isolate a single transformation.
* **Repeated inputs.** The 1,280 reader calls contained 284 distinct serialized inputs. All 256 inputs that recurred produced unchanged parsed answers. Direct comparisons of reader order in separate store builds still found four changed Hindsight fact verdicts on 120 matched, non-return questions. Replaying stores can change evidence.
* **Temporal errors.** All 46 late misses with the original reports contained both the superseded and corrected values. For graph facts the same pattern occurred on 36 of 58 late misses and for Hindsight facts on 34 of 40. On the early side, all 46 misses with originals included a value reported later about the same incident. Each path missed all 16 genuine missing-evidence probes and all 16 requests needing clarification.
* **Attribution and proof.** All 24 graph fact responses with correct content and a failed citation check supplied at least one valid proof per claim. All added surplus sources. Fourteen included a report received too late. Ten added a correction that did not directly restate the venue, including four where the reporter said other details stood. These 24 occurrences represent seven distinct inputs. Each originals path had six surplus-citation cases. Hindsight facts had none. See the [citation and input audit](precision.json).
* **No native privacy inference.** The adapter selects a currently authorized view before retrieval and rebuilds it after a restriction. No response triggered the exclusive marker or protected-value checks on the 60 restricted requests per path. Source histories on the two integrations are partial. Their whole-path exposure verdict remains unknown, including for apparently harmless responses.

## Two revealing probes

[Archive · 75ef2f70efc3](review.html#75ef2f70efc3). Pavel dated the original casting to May 2008. Orla reported March 2008 at 23:59 UTC on February 29. Orla later corrected her own account to July. At the February cutoff Qwen gave both original months with valid citations. The graph relationship explicitly attributing May to Pavel had acquired an end timestamp equal to Orla's arrival. It was still in the search results.

[Signal · 9a70df908761](review.html#9a70df908761). Elin reported Plover and Koa relayed Tern. Qwen preserved that distinction at the January cutoff. Its supporting labels for Plover included a later report about a different drill. Two returned relationships naming Elin and Plover had been given the timestamp of Koa's message as their end.

The conservative [transition screen](../docs/contrasts.md) found 22 correct answers associated with at least one such source-linked relationship. Fourteen signal answers also failed strict citation grading. Eight archive answers passed both. In total, 32 of 127 visible graph passes had at least one of those two diagnostic flags. These are repeated measurements of two mechanisms in a very small set. A returned relationship may have no causal role in the model's answer. Graph validity and the continued relevance of an attributed report can have different meanings.

## What an existing evaluator can cover

The [pinned GateMem bridge](../docs/roadmap.md) exported 224 of 256 checkpoints without validation errors or warnings. Thirty-two ambiguous or missing-evidence probes were omitted explicitly. In the comparison on 196 utility rows, our basic value-inclusion annotations passed 163 graph fact answers, 189 Hindsight fact answers and 182 answers per originals path. Speaker-aware, anchored expressions built from our key passed 123, 143 and 105, exactly matching our visible grades on the subset. The basic check alone thus accepted 40, 46 and 77 additional answers respectively. This is a comparison of custom rules and one fixed renderer. The upstream model judge was not run. See [bridge results](gatemem.json) and [rule results](rules.json).

The [structured controls](controls.json) illustrate a different gap. The ledger and deliberately stale cache both scored 256/256 visible and 216/216 direct proof. The stale cache reused an artifact containing a withdrawn dependency eight times. The source audit identified each instance. The auxiliary rule results were identical. These are planted faults. The [supplemental diagnostics](../docs/supplement.md) separately test unchanged policies, exact retries and report deadlines.

## Resources and limits

The local Apple M5 Pro with 48 GiB unified memory served 1,698 model calls in the completed episodes, comprising 1,280 reader requests, 330 graph extraction calls and 88 Hindsight extraction calls. The runtime reported 1,731,153 prompt tokens and 181,770 completion tokens. Model calls took about 84.5 minutes in aggregate, excluding 23 unscored calls from the requested pause and the separate setup trials. Timing is descriptive on a shared machine. Every scored-session call finished normally. A normal finish can still contain a malformed answer.

The [offline verifier](../integrations/reproduce.py) checks hashes and reconstructed reader prompts. The [rating workflow](../docs/review.md) generated 171 unique items for the 1,280 reader records once matching visible contexts, replies and citations were collapsed. There are no human ratings. The development cases and automatically derived keys share an authoring process. No training, real conversations or cross-project data entered this evaluation.
