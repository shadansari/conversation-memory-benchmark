"""Check the repeated first write and match disagreement/correction changes across wordings."""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze
import evidence_path
import wording
import writer_check
from attribution import POLICIES
from membench.fixtures import canonical
from membench.runner import strict_json
from receipts import require
from transfer_compare import changes

PHASES = ("study", "wording")
CORE = ("disagree", "correction")


def first_write(ep, records, calls):
    op, record = ep["ops"][1], records[1]
    start, stop = record["calls"]
    batch = calls[start:stop]
    phase = "/".join(("graphiti", ep["name"], ep["variant"], op["id"], "put"))
    require(batch and len(batch) == stop - start and op["id"] == record["id"] and
            all(c["phase"] == phase and c["id"] == i for i, c in enumerate(batch, start + 1)),
            "Wrong first-write call range")
    return dict(input=op, requests=[r["input_sha256"] for r in batch],
                choices=[r["output_sha256"] for r in batch],
                state=writer_check.normalized(record["snapshot"]))


def initial(root):
    check = wording.plan()
    graphs = {}
    for phase in PHASES:
        _, _, packets, calls = evidence_path.load(root, phase)
        graphs[phase] = {(e["name"], e["variant"]): first_write(e, r, calls) for e, r in packets}
        require(len(graphs[phase]) == len(packets), "Repeated first write")
    a, b = (graphs[k] for k in PHASES)
    common = sorted(a.keys() & b.keys())
    rows, requests, different = [], set(), set()
    for key in common:
        first, second = a[key], b[key]
        require(first["input"] == second["input"], "First message changed")
        match = first["requests"] == second["requests"]
        diffs = []
        if match:
            requests.update(first["requests"])
            for j, (x, y) in enumerate(zip(first["choices"], second["choices"], strict=True)):
                if x != y:
                    diffs.append(j+1)
                    different.add(first["requests"][j])
        rows.append(dict(story=key[0], branch=key[1], same_requests=match,
                         calls=[len(first["requests"]), len(second["requests"])],
                         different_choices=diffs if match else None, same_state=first["state"] == second["state"]))
    altered = {r["story"] for r in rows if not r["same_state"]}
    return dict(input_check=check, n=len(common), same_inputs=sum(r["same_requests"] for r in rows),
                calls_compared=sum(r["calls"][0] for r in rows if r["same_requests"]),
                distinct_requests=len(requests), distinct_changed=len(different),
                outputs_changed=sum(len(r["different_choices"] or []) for r in rows),
                states_changed=sum(not r["same_state"] for r in rows), affected=sorted(altered),
                unmatched=[list(k) for k in sorted(a.keys() ^ b.keys())], rows=rows)


def paired(cells, cases):
    result = {}
    for branch in CORE:
        before, after = [{s: cells[s, branch, p]["strict"] for s in cases}
                         for p in ("returned", "valid_only")]
        result[branch] = changes(before, after)
    flips = sorted(set(result["disagree"]["losses"]) & set(result["correction"]["gains"]))
    blocked = [s for s in flips if not cells[s, "disagree", "valid_only"]["label"]]
    pooled = changes(*[{s + "/" + b: cells[s, b, p]["strict"] for s in cases for b in CORE}
                       for p in ("returned", "valid_only")])
    incomplete = sorted(s for s in cases if any(cells[s, b, p]["strict"] is None
                                                 for b in CORE for p in ("returned", "valid_only")))
    return dict(n=len(cases), branches=result, pooled=pooled, exchange=flips, blocked=blocked,
                incomplete=incomplete)


def compare_exchanges(x, y, pool):
    """Keep a situation with any ungraded outcome out of the four definitive cells."""
    unknown = set(x["incomplete"]) | set(y["incomplete"])
    a, b = set(x["exchange"]) - unknown, set(y["exchange"]) - unknown
    require((a | b | unknown) <= pool and x["n"] == y["n"] == len(pool), "Different crossover pool")
    return dict(n=len(pool), both=sorted(a & b), original_only=sorted(a-b), revised_only=sorted(b-a),
                neither=sorted(pool-a-b-unknown), incomplete=sorted(unknown),
                blocked_both=sorted(set(x["blocked"]) & set(y["blocked"])))


def readers(root, control):
    def read(name):
        return strict_json((root / name).read_text("utf-8"))
    prior = read("wording/comparison.json")
    common = set(prior["paired"])
    complete = set(prior["complete"])
    require(complete <= common, "Unexpected complete group")
    stable = common - set(control["affected"])
    groups = dict(paired=common, complete=complete, same_first=stable)
    result = {}
    for model in ("qwen", "ministral"):
        links = {}
        for p in PHASES:
            data = read("readers-" + p + "/proofs.json")["readers"][model]
            cells = {(r["story"], r["branch"], r["policy"]): r for r in data["rows"]}
            require(len(cells) == len(data["rows"]) and all((s, b, policy) in cells for s in common
                    for b in CORE for policy in POLICIES), "Different paired set")
            gaps = defaultdict(list)
            for (s, b, policy), r in sorted(cells.items()):
                for test in ("includes", "strict", "display"):
                    if r["visible"] != r[test]:
                        gaps[test].append([s, b, policy])
            links[p] = dict(visible_differences=dict(gaps),
                            **{tag: paired(cells, cases) for tag, cases in groups.items()})
            scores = read("readers-" + p + "/populations.json")["observed"]
            if common == set(scores["cases"]):
                expected = scores["readers"][model]["exact"]
                require(links[p]["paired"]["exchange"] == expected["exchanges"] and
                        links[p]["paired"]["pooled"]["matrix"] == expected["pooled"]["matrix"],
                        "Different observed change")
        overlap = {}
        for tag, pool in groups.items():
            x, y = (links[p][tag] for p in PHASES)
            overlap[tag] = compare_exchanges(x, y, pool)
        result[model] = dict(versions=links, overlap=overlap)
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    cli.add_argument("--first-only", action="store_true", help="use the two graph journals without reader answers")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", action="store_true")
    args = cli.parse_args()
    control = initial(args.reports)
    print({k: v for k, v in control.items() if k not in ("input_check", "rows")})
    data = control
    name = "first-write.json"
    if not args.first_only:
        data = readers(args.reports, control)
        name = "exchanges.json"
        for model, table in data.items():
            print(model, "same item", table["overlap"]["paired"]["both"])
    if args.check:
        expected = strict_json((args.reports / "wording" / name).read_text("utf-8"))
        require(data == expected, "Different first-write or wording comparison")
    else:
        with args.out.open("xb") as f:
            f.write(analyze.safe_payload(canonical(data) + "\n"))


if __name__ == "__main__":
    main()
