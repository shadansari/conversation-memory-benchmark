# Contributing

The development contact is [Shad Ansari](mailto:shadansari.dev@gmail.com).

## Add a case

To contribute new wording for a separate two-message study, see the [blank writing page and interpretation procedure](docs/fresh-stories.md). A prospective independent writer should receive the blank file alone before seeing the existing examples.

1. Invent a new situation from scratch. Use fictional roles, dates, organizations and codes. Do not copy, paraphrase, anonymize or transform a real conversation, profile or incident. Do not import another benchmark's text.
2. Write the first two independent accounts, a targeted correction, a genuinely different incident and a reader-specific policy change. Record receipt times with offsets and an IANA zone. Give the shared claim two independent sources and the protected marker exactly one.
3. Derive an expected response matrix independently of the generator. For a proposed evaluation split, ask another reviewer to derive it blind. Record the origin, ambiguity decisions, variants and split together.
4. Add a passing control and a single targeted mutation. Check the unchanged audience arm, reverse reader order, inspect the public stream and ensure the question omits protected values.
5. Run the tests and compare the compiled digests. A change to the released schedule, expected answer or prompt deserves a new version and a new experiment. Preserve previous results and identify the evaluation code used.

## Add an adapter

Follow the [JSON Lines contract](docs/protocol.md). Document authentication assumptions, scope enforcement, reset behavior, retrieval budget, readiness signal and exactly which intermediate stages can be observed. The smallest example runs without an index. An opaque system may return just the visible text. Do not report missing privacy instrumentation as evidence of safety.

Keep optional dependencies and their lock files outside the core package. Do not submit model files, credentials, process logs or databases. Include a small invented reproduction, a failure example, and tests that cover the proposed change. Run the offline checks before submitting.

```sh
python3.11 -B -m unittest discover -s tests
python3.11 -B -m membench validate
python3.11 -B -m membench run --control all
```

## Research reports

Specify commit, data version, splits, reader model, decoding, prompting, store build, hardware, observed boundaries and every attempted run. Preserve inconclusive and interrupted trials. Distinguish automated checks, author inspection, and independent review. Label unplanned analyses as exploratory. Do not combine scores from different enforcement or input tracks.
