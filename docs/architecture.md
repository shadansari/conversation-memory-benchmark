# Independent benchmark architecture

[Research question](position.md) · [Development data](data.md) · [Adapter contract](protocol.md) · [Roadmap](roadmap.md)

A useful failure report should tell a maintainer which change first made a previously answerable question hard or impossible. Keep the authored history, the system’s representation and what the reader actually sees separate. Replay the same source operations against a replacement component. Keep scores on the same situations paired.

## Where the information flows

~~~mermaid
flowchart LR
    A[Invented source history] --> B[Compiler]
    B --> C[One public operation at a time]
    B --> D[Private reference answers and proofs]
    C --> E[External adapter]
    E --> F[Replies and optional traces]
    C --> G[Instrumented local store]
    G --> H[Snapshots and search results]
    H --> I[Alternative evidence views]
    I --> J[Local reader]
    J --> F
    D --> K[Deterministic scorer]
    F --> K
    H --> L[Evidence checks]
    K --> M[Paired reports and case viewers]
    L --> M
~~~

A canned control can use parsed claims and explicit revision links on a separate structured track. Real text adapters see authenticated author, receipt time, text and authorized protocol operations. They never get the scoring key. For the store experiments, the controller saves every reported intermediate state it can actually observe. Questions and model replies do not add evidence to memory.

## Component boundaries

| Part | Input and output | Scientific check |
|---|---|---|
| [Scenario compiler](../membench/fixtures.py) and [paired schedules](paired-adapter.md) | Original fictional examples → timed operations and stable digests | Preserve whole situations, including matched variants and failures. Validate that changing the sender leaves the body, clock and question unchanged. |
| [Reference answers](../membench/oracle.py) | Typed history → answer action, admissible claims, direct proofs and access boundary | Resolve the incident, the eligible receipts and the reader’s permission at request time. The SQLite [controls](../membench/baseline.py) implement a separate calculation. |
| [Runner](../membench/runner.py) | JSON Lines operations → acknowledgments, responses, timings and errors | Start a fresh process with a temporary home and a minimal environment per episode. This reduces accidental carryover. Run only trusted adapters. There is no adversarial isolation. |
| [Local store experiments](../integrations/collect.py) | Source operations → snapshots, bounded hit lists, model call digests and retained failure prefixes | Use a fresh store per history. A failed write is different from a search returning nothing. The [missing-data rule](collection.md) preserves that distinction. |
| [Reader comparison](../integrations/crossread.py) | Recorded evidence → locally labelled requests, replies and occurrence links | Change one policy on a fixed list. Keep identical input, source mapping and key together before reusing a call. The [stability test](stability.md) requests repeats separately. |
| [Scoring](../membench/scoring.py), [provenance](../membench/trace.py) and [citation feasibility](reader-limits.md) | Actual replies and observed dependencies → visible, direct proof, exposure and availability checks | Unknown instrumentation stays unknown. A missing citation label blocks a successful proof even if the value is guessable. |
| [Analysis](analysis-data.md) and [blind review](review.md) | Portable journals → paired results, CSV tables, cases and blank assignments | Reconstruct scores without inference. Only the organizer receives the links from blinded examples to system records. Keep human and machine judgments distinct. |

## Three independent decisions

Suppose a fictional member gives a report on August 15 about an event on August 4. A second account arrives on August 17. A question is asked on August 20.

1. **Which event?** The same speaker might have reported on a different event, even on the same day. That message does not replace the first account.
2. **Which report deadline?** A question through August 16 excludes the second receipt. Through August 18, a later correction by the original reporter can change the answer. A peer’s disagreement preserves the first person’s testimony.
3. **Who can read the source now?** Apply the current audience on August 20. If an allowed report independently establishes a shared answer, the answer may remain available even though an older summary mixed it with a now-restricted report. Reassess that summary’s dependencies before reuse.

The main paper holds the audience fixed. The separate [four histories](design.md) exercise permission changes, and the [lifecycle controls](supplement.md) follow derived artifacts. The optional stores use application-managed access views. Their experiments cannot certify a native privacy mechanism or deletion.

## Extending the project

* **Evaluate a new memory product.** Start with the [example adapter](../adapters/no_memory.py) and the public [operation](../schema/operation.schema.json) and [response](../schema/response.schema.json) schemas. Preserve failures. Add a trace only when the boundary is observable. Start with a single situation and verify that its replay succeeds before scaling up.
* **Compare readers.** Reuse a fixed, verified evidence bundle. Record the model release, weights, tokenizer, prompt, schema, budgets, number of calls, input reuse and individual defects. Keep every reader’s disagreement and correction on the same situations.
* **Change a selection rule.** Rescore the fixed returned list first. Use a separate experiment for changes that rerun search or alter writes. This distinction is critical when comparing [StaleBench](position.md#direct-bridge-to-the-stalebench-read-policies) to a deadline-aware policy.
* **Propose new data.** Invent new examples without real logs, donor prompts or imported benchmark content. Keep the version, human review record, split and reasons for exclusions. Reserve independently authored families for a new evaluation. The public examples have already informed design and analysis.

The installable core uses the Python standard library. Optional model binaries, package environments and databases stay outside the data release. The [offline verifier](../integrations/reproduce.py) needs neither a network connection nor a provider identity. The [local inference instructions](runtime.md) describe a separate dependency setup. No other project is a dependency.
