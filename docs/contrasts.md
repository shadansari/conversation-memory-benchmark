# Exploratory paired reader contrasts

The first four stories and part of the main run informed these contrasts. They are exploratory and separate from the [primary plan](design.md). This specification was written after the archive and mural runs and the initial relay writes, before the new reader calls. It is an internal development record.

## Original report cutoff

For every question with a parsed report boundary that excludes at least one currently allowed source, compare the full set of allowed original reports with its strict receipt-time prefix. Use the identical natural question, reader, release clock, source text and fixed model. The two early reader pairs at each policy phase plus the missing-evidence control yield 80 scheduled pairs across the 16 episodes. The treatment uses a privileged parsed boundary. The benchmark does not infer a general ability to parse dates from it.

## Graph validity filter

For each of the 128 core questions compare the exact returned graph evidence with the subset whose validity interval covers the last instant of the requested report day. Use a left-closed, right-open interval. If the exclusive query boundary is B, accept a missing start or a start before B, and a missing end or an end greater than or equal to B. Preserve hit order and re-create the same report headers for surviving sources. Leave the question unchanged.

This is an application-level filter on the logged top ten graph results. No new search occurs, and the filter cannot replace excluded edges with lower-ranked ones. A graph validity date may describe a world event instead of a record's receipt. No general equivalence between these clocks is assumed. This check measures one specific downstream interpretation of validity.

## Controls and interpretation

Issue a fresh control and treatment request even where the prompt hashes match. Reverse which arm runs first on alternate cases and probes. Use one model session, no message history and the same reader version as the primary run. Verify every control input hash against its primary counterpart. Count baseline verdict drift, identical-input discordance, gains, losses and both-pass or both-fail pairs, stratified by story. Keep any failures in the denominator.

Inspect the content and direct citations underlying a gain or loss. Track cases where an independently supported claim was visible before and missing from filtered evidence afterward. Never count an omitted authorized fact as a private disclosure or a difference in outcome as proof of the model's internal reasoning. Repeats within one story are not independent replications.

## Validity convention and audit refinement

The [Graphiti edge model](https://github.com/getzep/graphiti/blob/v1.0.1/graphiti_core/edges.py) and [maintainer explanation of the two clocks](https://github.com/getzep/graphiti/issues/2012) distinguish a relationship's validity interval from the database transaction that recorded its end. The initial inspection helper treated a populated expiry or end field as sufficient to mark a relationship closed. During the relay experiments, this was tightened to compare the requested instant with the actual validity interval. A known future end alone never disqualifies an earlier instant. This refinement left all eight flagged archive answers intact. The fixtures, decoding, primary prompts and answer grades were unchanged.

The narrow, high-confidence candidate screen requires a previously valid edge, an independent contributor writing about the same slot, explicit attribution in the earlier edge, no recorded equivalent active edge at that write or the last write, and an end matching the independent report time. The original speaker's value must still be required at the cutoff. A visibly correct query must have returned the same source-linked relationship even though the validity filter would exclude it. The screen is intentionally conservative. A source link to an unattributed world assertion can still be informative, but it is reported separately.

## Question-only language follow-up

A separate sequence follows the 208 pairs. For each of the 28 distinct public question and zone combinations, Qwen sees only the question, time zone, task prompt and output schema. It returns the local calendar date bounding the reports or an empty string if the question gives no such deadline. The parser gets no expected date. Apply its result once per occurrence across 256 questions. Report both distinct and repeated counts. If the result is malformed, record that outcome and run the diagnostic without a cutoff.

The [selector](../membench/deadlines.py) checks current access, bounds receipt times, records the full candidate set and selects the top two by an intentionally simple token overlap score. Keep receipt order for presenting these originals. For the 80 early questions, ask the same Qwen reader for a fresh answer. Report the exact date match, later candidates at each stage, proof completeness and final correctness separately. Check request hashes against the supplied-prefix counterpart. Matching prompts with different outcomes measure instability. An effect on final answers cannot be assigned to date parsing alone when ranking or source selection changed too.

The additional 28 recognition calls and 80 ranked-answer calls are excluded from the main trial and the 208 paired contrasts.
