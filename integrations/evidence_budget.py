"""Full two-report coverage on a fixed candidate list, including the best possible order."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze
import check_stalebench as bridge
import crowded
import evidence_path
from membench.fixtures import canonical, fingerprint
from membench.runner import strict_json
from membench.trace import contains
from receipts import require

DEPTHS = (1, 2, 5, 10)
SCREENS = ("literal", "label")
CATEGORIES = ("absent", "budget", "removed", "order", "both")
PHASES = (*bridge.STUDIES, "crowded")


def cover_sets(first, latest):
    """Input ranks start at one. A single common hit suffices even if there are earlier separate hits."""
    shared = min(set(first).intersection(latest), default=None)
    best = None if not first or not latest else 1 if shared is not None else 2
    required = max(min(first), min(latest)) if first and latest else None
    return dict(named=min(first, default=None), latest=min(latest, default=None),
                shared=shared, minimum=best, prefix=required)


def category(raw, kept, k):
    if raw["minimum"] is None:
        return "absent"
    if raw["minimum"] > k:
        return "budget"
    if kept["minimum"] is None or kept["minimum"] > k:
        return "removed"
    if kept["prefix"] > k:
        return "order"
    return "both"


def inspect(hits, reports):
    require(len(hits) <= max(DEPTHS) and len(reports) == 2, "Unexpected list or target count")
    require(reports[0]["id"] != reports[1]["id"] and
            reports[0]["facts"][0]["value"] != reports[1]["facts"][0]["value"],
            "Both targets must change")
    lists = bridge.selectors(hits)
    views = {screen: {} for screen in SCREENS}
    for arm, name in bridge.ARMS.items():
        selected = lists[name]
        pairs = {screen: [] for screen in SCREENS}
        for report in reports:
            label = [j for j, h in enumerate(selected, 1) if report["id"] in h["sources"]]
            literal = [j for j in label if contains(selected[j - 1]["text"], report["facts"][0]["value"])]
            require(min(literal, default=None) == bridge.rank(selected, report), "Inconsistent target rank")
            pairs["literal"].append(literal)
            pairs["label"].append(label)
        for screen, ranks in pairs.items():
            views[screen][arm] = cover_sets(*ranks)
    for screen, data in views.items():
        raw = data["returned"]
        require(data["valid_first"]["minimum"] == raw["minimum"], "Order changed attainable coverage")
        for arm, item in data.items():
            for k in DEPTHS:
                reason = category(raw, item, k)
                require((reason == "both") == (item["prefix"] is not None and item["prefix"] <= k),
                        "Incorrect coverage category")
                if screen == "literal" and reason == "both":
                    require(views["label"][arm]["prefix"] <= k, "Value without source")
    return views


def summarize(rows, screen):
    cells = [r[screen] for r in rows]
    changes = {"exchange": [], "one_would_suffice": [], "two_needed": []}
    for r, cell in zip(rows, cells, strict=True):
        before, after = cell["returned"], cell["valid_first"]
        if before["named"] == 1 and before["latest"] != 1 and after["latest"] == 1 and after["named"] != 1:
            require(before["minimum"] in (1, 2), "Exchange on a list without both reports")
            changes["exchange"].append(r["story"])
            group = "one_would_suffice" if before["minimum"] == 1 else "two_needed"
            changes[group].append(r["story"])
    depths = {}
    for arm in bridge.ARMS:
        depths[arm] = {}
        for k in DEPTHS:
            counts = Counter(category(c["returned"], c[arm], k) for c in cells)
            require(sum(counts[s] for s in CATEGORIES) == len(rows), "Incomplete partition")
            depths[arm][str(k)] = {s: counts[s] for s in CATEGORIES}
    return dict(available=len(rows), ranks=depths, **changes)


def folder(phase):
    return "crowded" if phase == "crowded" else evidence_path.LOADERS[phase][0]


def build(root, phase):
    eight = phase == "crowded"
    if eight:
        design = crowded.corpus()
        receipt, packets, _ = crowded.analyze(root / folder(phase))
        analyze.verify(root / folder(phase), receipt)
    else:
        design, _, packets, _ = evidence_path.load(root, phase)
    planned = sorted(e["name"] for e in design if e["variant"] == "disagree")
    require(len(set(planned)) == len(planned) == (16 if eight else 48), "Different disagreement schedule")
    groups = {g: [] for g in (crowded.GOALS if eight else ("named",))}
    for ep, records in packets:
        if ep["variant"] != "disagree":
            continue
        positions = (ep["earlier"], ep["changed"]) if eight else (1, 2)
        reports = [ep["ops"][i] for i in positions]
        for op, row in zip(ep["ops"], records, strict=True):
            if op["op"] != "query":
                continue
            name = ep["groups"][op["id"]]
            if not eight and name != "late":
                continue
            group = name if eight else "named"
            hits = row["hits"]
            groups[group].append(dict(story=ep["name"], query=op["id"], size=len(hits),
                                      **inspect(hits, reports)))
    result = {}
    for group, rows in groups.items():
        observed = {r["story"] for r in rows}
        require(len(rows) == len(observed) and observed <= set(planned), "Unexpected searches")
        result[group] = dict(scheduled=len(planned), missing=sorted(set(planned) - observed),
                             screens={s: summarize(rows, s) for s in SCREENS}, rows=rows)
    if eight:
        require(result["named"]["missing"] == result["any"]["missing"], "Unpaired search")
    return dict(phase=phase, schedule=fingerprint(design), revision=bridge.REVISION, groups=result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    parser.add_argument("--experiment", choices=PHASES, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = build(args.reports, args.experiment)
    if args.check:
        path = args.reports / folder(args.experiment) / "budget.json"
        require(strict_json(path.read_text("utf-8")) == result, "Different coverage partition")
    else:
        with args.out.open("xb") as stream:
            stream.write(analyze.safe_payload(canonical(result) + "\n"))
    for goal, block in result["groups"].items():
        for screen, data in block["screens"].items():
            print(goal, screen, data["available"], "observed,", len(data["exchange"]), "exchanges,",
                  len(data["two_needed"]), "needed two")
            for view, ranks in data["ranks"].items():
                print(view, *[[row[k] for k in CATEGORIES] for row in ranks.values()])


if __name__ == "__main__":
    main()
