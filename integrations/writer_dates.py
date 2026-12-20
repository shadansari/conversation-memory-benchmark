"""Audit two different clocks on the same retrieved facts and compare peer histories across runs."""
from __future__ import annotations

from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze
import evidence_path
import study
from attribution import BRANCHES
from contrasts import as_of
from membench.fixtures import canonical, iso
from membench.runner import strict_json
from reader import context
from receipts import require

PEERS = ("disagree", "other_event")
VIEWS = ("returned", "valid_only", "received")


def interval(old, hit, reports, bound):
    first, second = reports
    start, end = hit["valid_at"], hit["invalid_at"]
    same = bool(old and as_of(old, bound) and not old["invalid_at"] and end and
                all(old[k] == hit[k] for k in ("text", "sources", "valid_at", "unmapped", "kind", "unit")))
    days = [r["facts"][0]["event"] for r in reports]
    dated = bool(start and end and iso(start).date().isoformat() == days[0] and
                 iso(end).date().isoformat() == days[1] and days[0] != days[1])
    return dict(unit=hit["unit"], start=start, end=end, same_except_end=same,
                events=dated, before_both=bool(end and iso(end) < iso(first["at"])))


def trace(ep, rows):
    item = evidence_path.inspect(ep, rows)
    reports = ep["ops"][1:3]
    first, second = reports
    q, found, docs, key, layers = next(v for v in study.evidence(ep, rows)
                                       if ep["groups"][v[0]["id"]] == "early")
    bound = iso(q["target"]["before"])
    require(iso(first["at"]) < bound < iso(second["at"]) and item["early"]["original_target"],
            "Expected only one timely report")
    views = {}
    for policy in VIEWS:
        args = layers[policy]
        _, labels = context(*args)
        meta = item["early_presentations"][policy]
        views[policy] = dict(direct=study.support(args, key, docs)["direct"],
                             first=first["id"] in labels.values(), second=second["id"] in labels.values(),
                             alternative=meta["alternative"])
        require(views[policy]["second"] == meta["later_link"], "Changed mapping")
    lost = views["returned"]["direct"] and not views["valid_only"]["direct"]
    require(item["early"]["lost"] == lost and not views["received"]["second"], "Incorrect cutoff rule")
    edges = []
    if lost:
        old, final = ({h["unit"]: h for h in r["snapshot"]} for r in rows[1:3])
        hits = {h["unit"]: h for h in found["hits"]}
        units = item["early"]["before"]["units"]
        require(units and all(hits[u] == final[u] and not as_of(hits[u], bound) for u in units),
                "Returned support did not match the final stored edge")
        edges = [interval(old.get(u), hits[u], reports, bound) for u in units]
    dated = lost and all(t["same_except_end"] and t["events"] and t["before_both"] for t in edges)
    return dict(story=ep["name"], branch=ep["variant"], question=q["id"],
                lost=lost, views=views, edges=edges, dates=dated,
                initial_late=item["late"]["before"]["direct"], loss_late=item["late"]["lost"])


def describe(rows):
    changes = [r for r in rows if r["lost"]]
    return dict(n=len(rows), before=sum(r["views"]["returned"]["direct"] for r in rows),
                losses=len(changes), dated=sum(r["dates"] for r in changes),
                no_first=sum(not r["views"]["valid_only"]["first"] for r in changes),
                later=sum(r["views"]["valid_only"]["second"] for r in changes),
                alternative=sum(r["views"]["valid_only"]["alternative"] is True for r in changes),
                received=sum(r["views"]["received"]["direct"] for r in changes),
                other_cases=sorted(r["story"] for r in changes if not r["dates"]))


def shifts(a, b, names, supported):
    pool = []
    for story in sorted(names):
        keys = [(story, branch) for branch in PEERS]
        if not all(key in a and key in b for key in keys):
            continue
        rows = [data[key] for data in (a, b) for key in keys]
        if supported and not all(r["initial_late"] for r in rows):
            continue
        bits = [r["loss_late"] for r in rows]
        pool.append((story, bits))
    totals = [sum(v[i] for _, v in pool) for i in range(4)]
    changes = [[u != w, v != x] for _, (u, v, w, x) in pool]
    move = lambda pattern: [s for s, v in pool if v == pattern]
    return dict(scheduled=len(names), n=len(pool), margins=totals,
                stories=sum(any(c) for c in changes), questions=sum(map(sum, changes)),
                to_other=move([True, False, False, True]), to_same=move([False, True, True, False]),
                excluded=sorted(names - {s for s, _ in pool}))


def load(root, phase):
    plan, _, packets, _ = evidence_path.load(root, phase)
    folder = evidence_path.LOADERS[phase][0]
    saved = strict_json((root / folder / "path.json").read_text("utf-8"))
    items = {(r["story"], r["branch"]): r for r in saved["rows"]}
    rows = [trace(ep, records) for ep, records in packets]
    index = {(r["story"], r["branch"]): r for r in rows}
    require(items.keys() == index.keys() and len(rows) == len(index), "Different schedules")
    for key, r in index.items():
        p = items[key]
        require(p["early"]["lost"] == r["lost"] and p["late"]["lost"] == r["loss_late"] and
                p["late"]["before"]["direct"] == r["initial_late"], "Different evidence paths")
    by_branch = {b: describe([r for r in rows if r["branch"] == b]) for b in BRANCHES}
    return dict(phase=phase, planned=len(plan), early=by_branch, all_early=describe(rows),
                rows=rows), index, {e["name"] for e in plan}


def build(root, phase):
    base, a, names = load(root, "study")
    other, b, second = load(root, phase)
    require(second == names and len(names) == 48, "Different situations")
    return dict(primary=base, comparison=other, matched=shifts(a, b, names, False),
                supported=shifts(a, b, names, True))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    cli.add_argument("--experiment", required=True, choices=("alternate", "wording"))
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--out", type=Path)
    args = cli.parse_args()
    report = build(args.reports, args.experiment)
    if args.check:
        folder = evidence_path.LOADERS[args.experiment][0]
        require(strict_json((args.reports / folder / "dates.json").read_text("utf-8")) == report,
                "Different date or peer comparison")
    else:
        with args.out.open("xb") as f:
            f.write(analyze.safe_payload(canonical(report) + "\n"))
    for k in ("primary", "comparison"):
        print(report[k]["phase"], report[k]["all_early"])
    for k in ("matched", "supported"):
        r = report[k]
        print(k, r["n"], r["margins"], r["stories"], r["questions"], len(r["to_other"]), len(r["to_same"]))


if __name__ == "__main__":
    main()
