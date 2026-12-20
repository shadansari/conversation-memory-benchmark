"""From a stored relationship to the literal visible in a bounded search. No inference."""
from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze as journal
import recheck
import study
import wording
import writer_check
from attribution import POLICIES, corpus
from contrasts import as_of
from membench.fixtures import canonical, fingerprint, iso
from membench.runner import strict_json
from membench.scoring import assess
from membench.trace import contains
from reader import context
from receipts import load_records, require
from two_reports import cases

LOADERS = {"pilot": ("recheck", recheck, cases), "study": ("study", study, corpus),
           "wording": ("wording", wording, wording.corpus),
           "repeat": ("writers/repeat", writer_check, lambda: writer_check.schedule("repeat")),
           "alternate": ("writers/alternate", writer_check, lambda: writer_check.schedule("alternate"))}


def load(root, experiment):
    name, code, plan = LOADERS[experiment]
    record, packets, calls = code.analyze(root / name)
    journal.verify(root / name, record)
    if code is recheck:
        calls = load_records(root / name, "calls")
    if code is writer_check:
        require(record["inputs"]["mode"] == experiment, "Writer check in unexpected folder")
    return plan(), record, packets, calls


def cost(calls):
    return dict(n=len(calls), seconds=round(sum(c["seconds"] for c in calls), 3),
                prompt=sum(c.get("usage", {}).get("prompt_tokens", 0) for c in calls),
                generated=sum(c.get("usage", {}).get("completion_tokens", 0) for c in calls),
                no_usage=sum(not c.get("usage") for c in calls),
                finish=dict(Counter(c.get("finish", "error") for c in calls)))


def resources(record, calls):
    ledger = record["inputs"].get("collection", {})
    partial = [c for f in ledger.get("failures", []) for c in f["calls"]]
    total = cost(calls + partial)
    require(total["n"] == ledger.get("original_calls", len(calls)), "Unbalanced model costs")
    return dict(complete=cost(calls), failed=cost(partial), total=total,
                stages={k:cost([c for c in calls if c["phase"].endswith("/"+k)])
                        for k in sorted({c["phase"].split("/")[-1] for c in calls})})


def excluded_for(hit, before, first, second):
    """A recorded endpoint is a coincidence in time, with no attribution of cause."""
    require(not as_of(hit, before), "Expected an excluded hit")
    future = bool(hit["valid_at"] and iso(hit["valid_at"]) >= before)
    past = bool(hit["invalid_at"] and iso(hit["invalid_at"]) < before)
    if future:
        return "both_bounds" if past else "later_start"
    end = iso(hit["invalid_at"])
    if end == iso(second["at"]):
        return "second_receipt"
    if end == iso(first["at"]):
        return "first_receipt"
    if end.date().isoformat() in {d["facts"][0]["event"] for d in (first, second)}:
        return "event_day"
    return "other_end"


def availability(hits, source, value, speaker):
    matches = [h for h in hits if contains(h["text"], value)]
    exact = [h for h in matches if source in h["sources"]]
    return dict(direct=bool(exact), named=any(contains(h["text"], speaker) for h in exact),
                either=any(source in h["sources"] or contains(h["text"], speaker) for h in matches),
                link=any(source in h["sources"] for h in hits), value=bool(matches),
                units=[h["unit"] for h in exact])


def split_loss(after):
    require(not after["direct"], "Support remains")
    if after["link"]:
        return "split" if after["value"] else "lost_value"
    return "lost_link" if after["value"] else "lost_both"


def early_context(ep, layers):
    first, second = ep["ops"][1:3]
    changed = second["facts"][0]["value"]
    testable = not contains(first["text"], changed)
    out = {}
    for policy, args in layers.items():
        payload, mapping = context(*args)
        visible = payload["evidence"]
        later = second["id"] in mapping.values()
        literal = testable and any(contains(part["text"], changed) for part in visible)
        out[policy] = dict(presentation=fingerprint([payload, mapping]), later_link=later,
                           alternative=(literal if testable else None),
                           alternative_without_link=bool(literal and not later), empty=not visible)
    return out


def inspect(ep, rows):
    transition = recheck.transition(ep, rows)
    first, second = ep["ops"][1:3]
    result = dict(story=ep["name"], branch=ep["variant"], topic=ep.get("family", "pilot"),
                  first=transition["first_state"], strict=transition["strict"], broad=transition["broad"],
                  missing_initial=not transition["mapped"], no_active_initial=not transition["initially_valid"],
                  unnamed_initial=bool(transition["initially_valid"] and not transition["explicit"]),
                  closed=bool(transition["closed"]), vanished=bool(transition["disappeared"]),
                  alternatives=bool(transition["equivalents"]))
    for q, record, docs, gold, layers in study.evidence(ep, rows):
        name = ep["groups"][q["id"]]
        if name == "early":
            result["early_presentations"] = early_context(ep, layers)
        expected, = gold["claims"]
        source, = expected["proofs"][0]
        value = expected["value"]
        speaker = docs[source]["author"]
        raw, kept = (layers[p][-1] for p in ("returned", "valid_only"))
        before = iso(q["target"]["before"])
        start, end = [availability(hits, source, value, speaker) for hits in (raw, kept)]
        require(not end["direct"] or start["direct"], "Filtering added evidence")
        lost = bool(start["direct"] and not end["direct"])
        lost_units = [h for h in raw if h["unit"] in start["units"] and not as_of(h, before)]
        causes = sorted({excluded_for(h, before, first, second) for h in lost_units})
        strict_match = bool(transition["strict"] and
                            set(transition["explicit_closed"]).intersection(start["units"]))
        old_needed = source == first["id"]
        result[name] = dict(query=q["id"], before=start, after=end, lost=lost, original_target=old_needed,
                            kind=split_loss(end) if lost else None,
                            omitted_because=causes if lost else [],
                            closed_first_returned=bool(old_needed and strict_match),
                            strict_path=bool(old_needed and strict_match and lost),
                            initial_supported=bool(old_needed and transition["initially_valid"]),
                            empty_before=not raw, empty_after=not kept)
        if "answers" in record:
            reply = record["answers"]["derived"].get("reply", {"error":"unparseable"})
            verdict = assess(reply, gold, docs)
            result[name].update(visible=verdict["visible"],
                                cited=verdict["visible"] is True and verdict["citations"] is True)
    return result


def support_counts(rows, position):
    items = [r[position] for r in rows]
    lost = [r for r in items if r["lost"]]
    flags = ("initial_supported", "original_target", "empty_before", "empty_after", "lost",
             "closed_first_returned", "strict_path")
    result = {k: sum(x[k] for x in items) for k in flags}
    for arm in ("before","after"):
        result[arm] = {k: sum(x[arm][k] for x in items) for k in ("direct", "named", "either", "value", "link")}
    result.update(loss_kind=dict(Counter(r["kind"] for r in lost)),
                  exclusion=dict(Counter("+".join(r["omitted_because"]) for r in lost)),
                  lost_with_strict=sum(r["strict"] and r[position]["lost"] for r in rows),
                  loss_without_strict=[r["story"] for r in rows if r[position]["lost"] and not r["strict"]],
                  strict_without_loss=[r["story"] for r in rows if r["strict"] and not r[position]["lost"]])
    if any("visible" in r for r in items):
        result.update(correct_lost=sum(r["visible"] is True for r in lost),
                      cited_lost=sum(r["cited"] for r in lost),
                      cited_strict_path=sum(r["cited"] and r["strict_path"] for r in lost),
                      unresolved_lost=sum(r["visible"] is None for r in lost))
    require(result["before"]["direct"] - result["after"]["direct"] == len(lost), "Coverage imbalance")
    return result


def early_counts(rows, branches):
    groups = defaultdict(dict)
    for r in rows:
        groups[r["story"]][r["branch"]] = r
    complete = {s: v for s,v in groups.items() if set(v) == set(branches)}
    identical = {s:v for s,v in complete.items() if len({r["first"] for r in v.values()}) == 1}
    out = dict(complete=sorted(complete), same_first=sorted(identical), policies={})
    for p in POLICIES:
        seen = [r["early_presentations"][p] for r in rows]
        changes = [s for s,v in complete.items() if
                   len({r["early_presentations"][p]["presentation"] for r in v.values()}) > 1]
        out["policies"][p] = dict(n=len(rows), later_link=sum(c["later_link"] for c in seen),
                                  alternative_n=sum(c["alternative"] is not None for c in seen),
                                  alternative=sum(c["alternative"] is True for c in seen),
                                  without_link=sum(c["alternative_without_link"] for c in seen),
                                  empty=sum(c["empty"] for c in seen), changes=sorted(changes),
                                  changes_same_first=sorted(set(changes) & identical.keys()))
    return out


def build(root, experiment):
    planned, report, packets, calls = load(root, experiment)
    rows = [inspect(ep, records) for ep, records in packets]
    branches = sorted({ep["variant"] for ep in planned})
    lookup = {(row["story"], row["branch"]):row for row in rows}
    require(len(rows) == len(lookup), "Duplicate run")
    absent = [[e["name"], e["variant"]] for e in planned if (e["name"], e["variant"]) not in lookup]
    require(len(rows) + len(absent) == len(planned), "Unexpected observations")
    summary = {}
    for k in branches:
        group = [r for r in rows if r["branch"] == k]
        entry = {code:sum(r[code] for r in group) for code in ("strict", "broad", "missing_initial",
                 "no_active_initial", "unnamed_initial", "closed", "vanished", "alternatives")}
        entry.update(planned=sum(e["variant"] == k for e in planned), n=len(group),
                     early=support_counts(group, "early"), late=support_counts(group, "late"))
        if experiment in ("study", "wording"):
            other = report["branches"][k]
            require(other["late"]["direct"]["lost"] == entry["late"]["lost"] and
                    other["late"]["direct"]["before"] == entry["late"]["before"]["direct"] and
                    other["late"]["attributed"]["lost"] ==
                    entry["late"]["before"]["named"] - entry["late"]["after"]["named"],
                    "Alternate count disagrees with original scorer")
        summary[k] = entry
    first = early_counts(rows, branches)
    outcomes = [{k:v for k,v in r.items() if k != "early_presentations"} for r in rows]
    return dict(run=experiment, planned=len(planned), observed=len(rows), absent=absent,
                resources=resources(report, calls), branches=summary, early=first, rows=outcomes)


def run_command():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--experiment", choices=tuple(LOADERS), required=True)
    cli.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    where = cli.add_mutually_exclusive_group(required=True)
    where.add_argument("--out", type=Path)
    where.add_argument("--check", action="store_true")
    args = cli.parse_args()
    result = build(args.reports, args.experiment)
    if args.check:
        file = args.reports / LOADERS[args.experiment][0] / "path.json"
        require(strict_json(file.read_text("utf-8")) == result, "Evidence path differs from receipts")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(result) + "\n"))
    print(args.experiment, result["observed"], "of", result["planned"], "completed")
    print("Late disagreement", result["branches"]["disagree"]["late"])


if __name__ == "__main__":
    run_command()
