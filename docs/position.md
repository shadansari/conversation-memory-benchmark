# What would this paper add?

Literature checked through 20 December 2026. This comparison covers selected close results. The primary question is about a **named speaker's most recent report of a specific incident at a stated receipt cutoff**. A witness can remain the source of an earlier report after someone else gives a different account. When the *same* reporter supplies a later version about the *same* incident, the answer can change. Neither answer resolves what actually happened.

## Prior findings that constrain the contribution

| Prior work | Already established or investigated | Distinguishing part of this experiment |
|---|---|---|
| [Consensus glossary, §3](https://www2.cs.arizona.edu/~rts/pubs/SIGMODRecordMarch94p52.pdf), [Zep](https://arxiv.org/abs/2501.13956) and the [Graphiti edge implementation](https://github.com/getzep/graphiti/blob/v1.0.1/graphiti_core/edges.py) | The time a fact holds and the time a database records it have different meanings. | A natural-language report deadline is an application attribute. Here it uses fictional receipts supplied by the log. We test the consequences of substituting a graph interval for that boundary. |
| [StaleBench, Table 20](https://arxiv.org/pdf/2611.19752) | An invalidated graph edge can still be found. Prioritizing active edges helped retrieval of current states in the authors' setup. | Keep the returned list fixed. Separate reordering it from discarding hits, then inspect the last source-linked occurrence of a value. Ask for testimony. Our reader receives an entire selected list, and we score both a peer report and a self-correction together. |
| [Deng and Sinchaisri, §§3–4 and 7.2](https://arxiv.org/pdf/2610.10265) | Active records help when keyed correctly. Erroneous consolidation can hide a record that is still current. | Detect an interval change in a running graph, then distinguish it from loss at search, loss under a particular filter and failure to supply a direct citation. |
| [Rahbar, §§1–3](https://arxiv.org/pdf/2612.25673) | Matched wording comparisons, store inspection and answer checks already diagnose speaker-relative referents merging across people. | The two senders describe the same object. In the key comparison, changing only the second sender changes whether to replace the answer. A merge into one entity is often desirable here. |
| [GroupMemBench, §2](https://arxiv.org/pdf/2605.14498), [TrackMem](https://arxiv.org/abs/2611.02001) and [PERSIST](https://arxiv.org/abs/2610.07725) | Concurrent beliefs, per-speaker revision histories and past versus current states have dedicated evaluations. | Remove the challenges of identifying a voice, resolving an unknown identity and finding an incident in a long history. Hold the second statement constant while varying its author. |
| [MemOps](https://arxiv.org/abs/2607.12893), [MemShift](https://arxiv.org/pdf/2611.02338) and [MemTrace](https://arxiv.org/abs/2606.17328) | Process scoring, synthetic forks, separating detection from repair and grouping related probes are established. In MemShift a writer switch changes the model that writes memory. | The change in this experiment is the sender of the message. The writing model remains fixed. The endpoint couples preservation and revision of the same first account. |
| [MemConflict](https://arxiv.org/abs/2605.20926) and [TANGLE](https://arxiv.org/abs/2608.13921) | Relevance can depend on context. A conflict can have no well-defined resolution. | Under this benchmark contract there is a unique direct source for what the named speaker reported at the requested time. The underlying world state can be unknowable. |
| [GateMem](https://arxiv.org/abs/2606.18829) and [Losing Track of Sources](https://arxiv.org/abs/2612.28144) | Permission-aware evaluation, loss of valid support and retention of revoked claims in memory systems have been studied directly. | The main experiment holds all access constant. The separate controls illustrate request-time restrictions on a stored derivation even if an alternative proof supports the same words. They do not test native erasure. |

## Other checks that affect the claim

[Gardner et al.](https://aclanthology.org/2020.findings-emnlp.117/) and [Ribeiro et al.](https://aclanthology.org/2020.acl-main.442/) established contrast sets and behavioral testing as ways to find local failures in NLP. The new element to evaluate is whether using two reporters with interchangeable message bodies helps diagnose the path from graph validity through search and evidence selection to an attributed answer. A paired design by itself is established practice.

[Niksarli and Baheti, Table I and §V-E](https://arxiv.org/pdf/2607.26520) previously found that time-aware post-filtering can reduce retrieval recall in a conversational store. Their table changes the denominator for two empty results. On the same eight temporal questions the text reports five versus three retrieval hits. Their candidate pool, memory model and answer-overlap criterion differ. The present answer test applies multiple views to one observed list and includes failures in the scheduled counts.

[DISCERN](https://arxiv.org/abs/2611.15729) retains competing versions for resolution at read time. [RECON](https://arxiv.org/abs/2607.16716) tests conflict, cascading invalidations and the survival of downstream conclusions through independent evidence. Neither preserving old records in general nor exploring the downstream consequences of revisions is a new proposal here.

[Wallat et al.](https://doi.org/10.1145/3731120.3744592) distinguish citation correctness from faithful use of the cited evidence. The [difference adapter](paired-adapter.md) provides a transparent temporal example. It needs the timely report that it cites and also a second, later report to locate the answer word. This diagnosis follows from inspecting the actual algorithm and withholding the later text. It cannot be inferred from the model's citations alone.

[ALCE, Figure 4](https://aclanthology.org/2023.emnlp-main.398.pdf#page=8) compares reader correctness to the coverage available from retrieval. [Zhu et al., §3](https://arxiv.org/pdf/2612.17422v1#page=5) resolve submitted local labels into stable source records and distinguish provenance from correctness. Both ideas have precedent. In the [paired analysis](reader-limits.md), the source that must remain citable changes with the sender. We check which of the *same* situations permit a correct proof in both branches and how often losing a linked literal makes supplying the required label impossible.

## Counterevidence matters

* A graph edge may express the world state. The log author can also be an incidental mention. A state flag requires independent interpretation before alleging a bad update.
* The representation may survive under a pronoun, synonym, node summary or unreturned edge. An automated test for a literal and link is limited to the inspected representation. Missing the literal is not proof of deletion.
* A different score with identical text and different headers may be attributable to the header, or to order and relabeling. A masked sentence changes length too. The experiments support only the actual interventions tested.
* Speaker and date alone may select the right original directly. Such a result would support a simple engineering choice in this setting and weaken claims about the difficulty of general memory reasoning.
* A frequency in authored examples does not estimate prevalence. The templates reuse a single language, calendar, extraction prompt and controller. A different writing model, fresh stores, concealed scenarios and unaffiliated adjudicators would strengthen independent evidence.

The [new study](attribution-study.md) was specified after the four-story observations. Its primary count stays primary even if small or zero. Report positive results alongside the agreement and different-event controls, the complete paired transitions, ambiguities and reader-specific failures. Document further probes as exploratory.

## Direct bridge to the StaleBench read policies

This comparison was specified **after** the main source-loss result, while the two readers were running. It is exploratory. It uses [Table 20 and its caption](https://arxiv.org/pdf/2611.19752v1#page=26) and the authors' [released Graphiti diagnostic](https://github.com/thenexuslab/stalebench-release/blob/724fccc1ec4caec10b937d7e63159b4f8da7e6e5/stalebench/diag_graphiti.py#L43-L53). The implementation revision is `724fccc1ec4caec10b937d7e63159b4f8da7e6e5`. No StaleBench examples, prompts or scores enter our empirical counts.

* Use the published functions on our recorded hits, preserving their order. Compare all three lists against the benchmark policies hit by hit, both untruncated and at five. The prior code tests absence of a validity end. Our test uses the entire recorded interval relative to a supplied report deadline. Separate the two deadlines. Test whether the reader inputs we actually ran would have been identical under the released selectors and a five-hit limit, retaining our renderer.
* At the late cutoff in each disagreement, the two reports concern the same incident and have different values. On exactly the same retrieved list ask where each source-linked literal ranks. Compute coverage at one and five hits of the **named speaker's account** and of the **last submission by anyone**. The second is a counterfactual relevance key, never a claim about what actually happened. Do not score the original reader answer against that second key. The search query always concerned the named reporter.
* Report matched gains and losses, including ties, under both keys. Repeat the diagnostic under the alternate writer and the changed wording. Contrast the late result with the early deadline. Report the reader results only for evidence actually shown. Do not attribute differences on distinct data, versions, renderers, retrieval budgets or models to differences in task definition alone.

The original study evaluated current facts. Its reader consumed five items and compared the returned and prioritized variants. It reported retrieval measures for the filtered variant. Our point of contact is the selection operation. A direct numerical comparison of headline dataset scores would conflate targets and architectures.

### Reproducing the selector check

The [comparison script](../integrations/check_stalebench.py) defaults to a local implementation of the three rules. The optional `--upstream` check verifies the full file's SHA-256 before loading only the two pure list functions `_is_valid` and `arms_of`. This requires just [one source file at the pinned revision](https://raw.githubusercontent.com/thenexuslab/stalebench-release/724fccc1ec4caec10b937d7e63159b4f8da7e6e5/stalebench/diag_graphiti.py). Obtain that file separately to repeat the upstream check. The release's dependencies, example data, model weights and services are unnecessary. The local check uses only this repository.

~~~sh
python3.11 -ISB integrations/check_stalebench.py --experiment study --check
python3.11 -ISB integrations/check_stalebench.py --experiment study --check --upstream /path/to/diag_graphiti.py
~~~

Use `--experiment alternate` or `--experiment wording` for that schedule. Use `--out` and a fresh filename in place of `--check` to write a new analysis. The complete offline replay accepts the same file via `--stalebench`. The [original study record](../reports/study/stalebench.json) includes the revision and source hash. See the [matched outcomes](../reports/matched.md) for the empirical comparison and the [question change](objectives.md) for the subsequent controlled reader test.
