"""Bound the paired score using displayed source labels and equality of actual reader requests."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze as journal
import crossread
import evidence_path
import reader_matrix
from attribution import POLICIES
from membench.fixtures import canonical
from membench.runner import strict_json
from membench.scoring import assess, norm
from reader import context
from receipts import require


def target(job):
    """The unique acceptable (value, display label) pair. The label may be unavailable."""
    gold = job["gold"]
    claim, = gold["claims"]
    proof, = claim["proofs"]
    source, = proof
    require(gold["action"] == "answer" and not claim["speaker"], "Only single-value questions")
    _, mapping = context(*job["args"])
    require(list(mapping.values()) == job["headers"] and len(set(mapping.values())) == len(mapping),
            "Unexpected reader source map")
    label = next((k for k,v in mapping.items() if v == source), None)
    value = norm(claim["value"])
    # A witness for score feasibility, never recorded as an experimental answer.
    reply = dict(action="answer", claims=[dict(speaker="", value=value,
                 sources=[mapping[label]] if label is not None else [])])
    grade = assess(reply, gold, job["docs"])
    require(grade["visible"] is True and grade["citations"] is (label is not None),
            "Cannot construct a scoring witness")
    return dict(request=job["digest"], value=value, label=label)


def index(jobs, section):
    expected = {}
    owner = {}
    for job in jobs:
        events = [r for r in job["occurrences"] if r["section"] == section]
        if not events:
            continue
        entry = target(job)
        for r in events:
            policy = r["policy"]
            story = r["story"]
            key = story, r["branch"], r["cutoff"], policy
            require(key not in expected, "Repeated presentation")
            # A group ceiling can be summed across situations only after this check.
            require(owner.setdefault((policy, entry["request"]), story) == story,
                    "Identical inputs across situations need a joint bound")
            expected[key] = entry
    return expected


def collision(entries, proof):
    seen = {}
    for entry in entries:
        value = (entry["value"], entry["label"]) if proof else entry["value"]
        if seen.setdefault(entry["request"], value) != value:
            return True
    return False


def group(expected, cells, cases, policy):
    buckets = {k:[] for k in ("missing", "no_label", "incompatible", "incompatible_value", "possible")}
    measured = {m:dict(passed=0, visible=0, visible_exception=[], citation_exception=[]) for m in cells}
    for s, tests in sorted(cases.items()):
        keys = [(s,b,t,policy) for b,t in tests]
        if any(k not in expected for k in keys):
            buckets["missing"].append(s)
            continue
        entries = [expected[k] for k in keys]
        no_label = any(e["label"] is None for e in entries)
        conflict = collision(entries, True)
        visible_conflict = collision(entries, False)
        if visible_conflict:
            buckets["incompatible_value"].append(s)
        category = "no_label" if no_label else "incompatible" if conflict else "possible"
        buckets[category].append(s)
        for m, rows in cells.items():
            success = all(rows[k]["cited"] is True for k in keys)
            answers = all(rows[k]["visible"] is True for k in keys)
            require(not success or (answers and not no_label), "Cited without an available label")
            measured[m]["passed"] += success
            measured[m]["visible"] += answers
            if answers and visible_conflict:
                measured[m]["visible_exception"].append(s)
            if success and conflict:
                measured[m]["citation_exception"].append(s)
    n = len(cases)
    available = n - len(buckets["missing"])
    return dict(scheduled=n, observed=available, ceiling=len(buckets["possible"]),
                visible_ceiling=available-len(buckets["incompatible_value"]), readers=measured, **buckets)


def filter_effect(expected, cells, paths, branch, time):
    sample = [r for r in paths if r["branch"] == branch]
    result = {k:[] for k in ("initially_missing", "removed_label", "lost_literal", "removed_and_lost")}
    readers = {m:{k:[] for k in ("regression", "blocked_regression", "lost_pass_to_open",
                                  "blocked_to_open", "visible_no_label")} for m in cells}
    for row in sample:
        s = row["story"]
        key = s, branch, time
        a, b = [key + (p,) for p in ("returned", "valid_only")]
        old, new = (expected[k]["label"] is not None for k in (a,b))
        diag = row[time]
        require((old,new) == (diag["before"]["link"],diag["after"]["link"]) and (old or not new),
                "Link and display label disagree")
        removed = old and not new
        if not old:
            result["initially_missing"].append(s)
        if removed:
            result["removed_label"].append(s)
        if diag["lost"]:
            result["lost_literal"].append(s)
            if removed:
                result["removed_and_lost"].append(s)
        for m, rows in cells.items():
            status = readers[m]
            if rows[a]["cited"] is True and rows[b]["cited"] is not True:
                changed = rows[b]["cited"] is False
                status["regression" if changed else "lost_pass_to_open"].append(s)
                if removed:
                    status["blocked_regression" if changed else "blocked_to_open"].append(s)
            if not new and rows[b]["visible"] is True:
                status["visible_no_label"].append(s)
    return dict(n=len(sample), readers=readers, **result)


def build(root, phase):
    graph = evidence_path.build(root,phase)
    jobs, binary = crossread.plan(root,phase)
    plan = evidence_path.LOADERS[phase][2]()
    section = "feasibility" if phase == "pilot" else "matched"
    expected = index(jobs,section)
    cells = {}
    for name in crossread.MODELS:
        data, _ = reader_matrix.read(root,phase,name,plan,jobs,binary)
        require(data.keys() == expected.keys(), "Unmatched presentations")
        require(all(expected[k]["label"] is not None or data[k]["cited"] is not True for k in data),
                "Impossible citation")
        cells[name] = data
    layout = reader_matrix.groups(plan)
    limits = {}
    for p in POLICIES:
        blocks = {k:group(expected,cells,v,p) for k,v in layout.items()}
        for b in reader_matrix.CORE:
            blocks[b] = group(expected,cells,{s:[(b,"late")] for s in layout["pair"]},p)
        limits[p] = blocks
    filtering = {b:{t:filter_effect(expected,cells,graph["rows"],b,t) for t in reader_matrix.TIMES}
                 for b in graph["branches"]}
    return dict(phase=phase, policies=limits, filtering=filtering)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--experiment", choices=reader_matrix.EXPERIMENTS, required=True)
    cli.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--out", type=Path)
    action.add_argument("--check", action="store_true")
    args = cli.parse_args()
    result = build(args.reports,args.experiment)
    if args.check:
        path = args.reports / ("readers-" + args.experiment) / "limits.json"
        require(strict_json(path.read_text("utf-8")) == result, "Reader score bounds differ from journals")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(result) + "\n"))
    for p, data in result["policies"].items():
        x = data["pair"]
        print(p, x["ceiling"], "possible of", x["observed"], "observed pairs.",
              {m:v["passed"] for m,v in x["readers"].items()})


if __name__ == "__main__":
    main()
