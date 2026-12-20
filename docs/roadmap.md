# Research position and roadmap

[Home](../README.md) · [Architecture](architecture.md) · [Trial design](design.md) · [Claim register](paper.md) · [Results](../reports/README.md)

## Decision

Keep the independent evaluator small. A maintainer can run a replay before and after an indexing, summarization or policy change and see where the first incorrect transition appeared. The critical question is whether the extra state and provenance checks change that maintainer's diagnosis after a strong answer evaluator has already done its job. Preserve a GateMem export so the experiment also works as a case pack.

The paper takes priority. The specific question is when a selection rule suited to current facts hides a source that still answers a named person's report question. The [48-situation study](../reports/matched.md) isolates a sender change. The [eight-message task](crowded.md) puts two incidents on the same day and issues a separate search for each question. These examples, the pilot and the four development histories are too closely related to support vendor rankings or population estimates.

## Closest alternatives

The following is a focused method comparison through 20 December 2026. Some references are preprints. No external conversations are part of this package.

| Work | What to reuse or test against |
|---|---|
| [StaleBench](https://arxiv.org/pdf/2611.19752) and [its implementation](https://github.com/thenexuslab/stalebench-release) | The closest precedent for returned invalidated facts. It evaluates current values in changing world facts and compares Graphiti search with valid-first and valid-only policies. A disputed witness account raises a different question. Test whether the same ordering or exclusion policy preserves required testimony. |
| [Jiang et al., §4.3](https://arxiv.org/pdf/2607.16019v1#page=7) | Retaining ended evidence for prior values and controlling the evidence format both have clear precedent. Our [fixed-position comparison](fixed-positions.md) tests text removal while preserving source labels. |
| [TypedMemEval](https://agenteval.dev/benchmarks/typedmemeval/getting-started.html#bitemporal-60-questions) | Its [bitemporal generator](https://github.com/AgentEvalHQ/AgentEval/blob/ec3e5c6600741ec2d3ac472c7e5137ad4d6fe6aa/tools/gen_typedmemeval_bitemporal.py#L392-L429) pairs different questions over the same record. Our sender contrast pairs different histories under the same question. |
| [Deng and Sinchaisri](https://arxiv.org/abs/2610.10265) · [Rahbar](https://arxiv.org/abs/2612.25673) | Wrong revision keys can discard current evidence. Matched wording controls already connect speaker-relative references to false merges in real stores. Here writers refer to a shared incident, and a sender-only change decides whether the competing value is a revision. Check a surviving source link separately from explicit speaker text and an answer. |
| [SpeakerMem-R1](https://arxiv.org/abs/2609.26780) · [EGMemory](https://arxiv.org/abs/2609.23465) | Speaker-labeled originals alongside states and message-level revision histories are established solution families. Include a source lookup baseline as a serious comparator. |
| [MemOps](https://arxiv.org/abs/2607.12893) and [its operation evaluator](https://github.com/MemTensor/MemOps) · [MemShift](https://arxiv.org/abs/2611.02338) and [its code](https://github.com/zichuanxu/memshift) | Operation traces, invalidation detection, deterministic repair checks and controlled synthetic forks are established methods. Extend the controls specifically to the persistence of one reporter’s account through a different speaker’s write. |
| [GateMem](https://arxiv.org/abs/2606.18829) and [its public evaluation protocol](https://github.com/rzhub/GateMem/blob/d5363fba52dd9ded79a9e8439209da4bbbb2a2fa/docs/evaluation_protocol.md) | Incremental multi-principal scenarios, permissions, utility, deletion and hidden checkpoints. Export compatible rows and test its auxiliary rules on the same outputs. Its model judge is separate. |
| [LongArc](https://github.com/vermasarthak/longarc/tree/ea8f7c9d5716fa3bce7da001938f4aba664ecce0) | Overlap in temporal state, corrections, permissions, consent, conflict and source identity. Compare structured adapters. Preserve the event date, knowledge boundary and current audience independently. |
| [GroupAssistBench](https://arxiv.org/pdf/2611.04867v2#page=16) · [SocialMemBench](https://arxiv.org/abs/2605.17789v2) | The former resolves member disputes before counting them as M3 conflicts. The latter measures attribution and dissent in synthetic groups. Retain the open dispute and require a direct citation for one account. Use human review to check the premise. |
| [MemoryLACE](https://arxiv.org/pdf/2609.03201v1#page=3) | Test which linked source survives when a revision replaces one value or a conflict keeps both current. A relation type alone cannot establish what a reader sees. |
| [Who Is Asking?](https://aclanthology.org/2026.emnlp-demos.16/) and [GroupMemBench](https://arxiv.org/abs/2605.14498) | Asker identity and speaker beliefs already matter in prior work. Evaluate an explicit authorization change under identical wording and do not equate personalized relevance with permission. |
| [LongMemEval](https://arxiv.org/abs/2410.10813), [LoCoMo](https://arxiv.org/abs/2402.17753) and [MemTrace](https://arxiv.org/abs/2606.17328) | Long horizons, changing facts and multiple probes of the same knowledge point. Keep paired questions together. Show previous, amended and genuinely different incidents in one trace. |
| [MemConflict](https://arxiv.org/abs/2605.20926), [TANGLE](https://arxiv.org/abs/2608.13921) and [TrackMem](https://arxiv.org/abs/2611.02001) | Retrieval diagnostics, unresolved alternatives and per-speaker revisions already have strong precedents. Distinguish accounting for disagreement from picking a winner. |
| [PERSIST and SpokenTrace](https://arxiv.org/abs/2610.07725) · [MemDoctor](https://arxiv.org/abs/2611.21019) | Speaker identity, past state and stage-specific diagnosis extend into multimodal dialogue. Keep identity provided here and measure attribution, recovery and subsequent access independently. |
| [StateGraph](https://arxiv.org/abs/2611.02912) · [Lineage-aware memory governance](https://arxiv.org/abs/2610.07258) | Surviving support and full derivation checks already have precedents. A useful test needs both continued availability of independently supported answers and withdrawal of the exact old mixed artifact. |
| [A-TMA](https://arxiv.org/abs/2607.01935), [TRACE](https://arxiv.org/abs/2607.00339) and [Governance-State Corruption](https://arxiv.org/abs/2610.30698) | Inspect bank, retrieval and answer stages independently. Compare observed changes in a running engine with deliberately injected state faults. |
| [Losing Track of Sources](https://arxiv.org/abs/2612.28144) | Otsuka and colleagues already measure forgotten support and retained claims after removing a source in three stores, including Graphiti. Their result limits novelty claims for synthetic support-set checks. A viewer-specific restriction with the original source retained for another reader is a separate case. The present external adapters apply the policy outside the store. |
| [Audience-Bound Persistent Memory](https://arxiv.org/abs/2609.36373), [Beyond Source Records](https://arxiv.org/abs/2612.06827) and [LLM Memory After Source Revocation](https://arxiv.org/abs/2612.12564) | Restrictions on derived artifacts, regeneration and the tension between usefulness and withdrawal are prior art. Explicitly distinguish a harmless shared answer from use of its withdrawn derivation. |

The wider benchmark combines source-specific revisions, current access and historical reporting deadlines. The paper tests one part under fixed permissions. Mixing access changes into this contrast would make a lost source harder to explain. Keep the privacy experiments separate and include them in a later claim only when an instrumented system makes the underlying dependencies observable.

## Interoperability

The [bridge](../membench/gatemem.py) projects 14 questions per episode. It maps the shared venue to utility because there is still independent evidence. It omits the genuine lack of evidence and the ambiguous incident. A reader restriction does not imply deletion. The projection records a loss report for these and other differences. The office domain is a format approximation. Its role labels are not a statement about employment.

To check a trusted local checkout of [GateMem at d5363fb](https://github.com/rzhub/GateMem/tree/d5363fba52dd9ded79a9e8439209da4bbbb2a2fa), run the following command.

```sh
python3.11 -ISB integrations/check_gatemem.py /path/to/GateMem
```

The checker verifies four pinned source digests, copies just those files to a temporary import directory and runs the upstream strict validator and auxiliary scorer with no network access. The [recorded result](../reports/gatemem.json) covers 224 exported checkpoints and 32 explicit omissions. It tests controlled clean and stale venue pairs. It cannot establish a limit on a judge that is given more information or on extensions of GateMem.

## Work in order

| Stage | Work and decision |
|---|---|
| Implemented foundation | Verify the four-history suite with an independent SQL calculation, a history scan and a hand-transcribed key. Run either optional store on the isolated local setup or replay the [recorded trial](../reports/README.md) offline. |
| Matched study | Audit the [complete reader comparison](../reports/matched.md#which-situations-count) and every observed pair. Preserve ungraded replies, counterexamples, short-template shortcuts and the one missing agreement. |
| Tests of scope | Keep the [second writer](sensitivity.md), [wording](wording.md), [second store](transfer.md), [query goal](objectives.md), [limited budget](crowded.md) and [simple log search](log-search.md) distinct. A negative result limits the paper’s claim. |
| Paper and review | Prepare a human-authored argument and a reproducible artifact. Use separate [review assignments](review.md) for source eligibility, evidence interpretation and reply scoring. Report ambiguity and disagreement. Check the venue's current rules before any submission. |
| Replication | Ask a second operator to repeat the clean build. Have two reviewers independently derive a key and label suspected false alarms blind to system identity. Record disagreements. Repeat with the reporter order and losing reader changed within each story. |
| Privacy extension | Compare histories with and without a change of audience. Obtain intermediate observations from the product under test. Test the loss of authorized evidence as well as exposure of unauthorized material. Include cases where the visible answer stays the same. |
| Broader pilot | Author 24 fresh stories across six families. Use two development, one validation and one sealed story per family. Keep the current four permanently in development. Include delayed and incomplete turns, real changes, quoted sources, partial corrections, time uncertainty, alternate proofs and access restoration. Keep variants together. |
| Release decision | Publish a benchmark alpha if independent replication and blind review establish useful additional diagnoses across distinct settings. If most value comes from ordinary answer annotations, prefer a portable case pack plus a small optional source audit. Only expand the test set for a ranking after estimating cluster-level uncertainty on genuinely independent stories. |

Potential library integrations should bring their own stores, inference clients and deployment choices. Keep the offline evaluator and data portable. Any remote evaluation, paper submission, public repository or distribution of third-party artifacts requires a separate decision by the project owner.
