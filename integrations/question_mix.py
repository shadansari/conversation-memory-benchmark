"""Reweight the two attributed questions without changing their evidence or grades."""
from __future__ import annotations

import argparse
from fractions import Fraction
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from analyze import safe_payload
from membench.fixtures import canonical
from membench.runner import strict_json
from receipts import require
from value_sensitivity import LEVELS

VIEWS = ("returned", "valid_only")
BRANCHES = ("disagree", "correction")
WEIGHTS = (0, 25, 50, 75, 100)


def tie(d, c):
    """Solve p*d + (1-p)*c = 0 on [0,1] using exact arithmetic."""
    if d == c:
        return "all" if d == 0 else "none"
    p = Fraction(c, c-d)
    return str(p) if 0 <= p <= 1 else "none"


def rates(n, passed, unresolved):
    """Rows in the two 2 × 2 arrays are presentations and columns are D and C."""
    require(n > 0 and len(passed) == len(unresolved) == 2 and
            all(len(row) == 2 for row in [*passed, *unresolved]), "Expect two observed branches")
    require(all(0 <= ok <= ok+other <= n for row, rest in zip(passed, unresolved)
                for ok, other in zip(row, rest)), "Invalid question count")
    diff = [b-a for a, b in zip(*passed)]
    low = [d-u for d, u in zip(diff, unresolved[0])]
    high = [d+u for d, u in zip(diff, unresolved[1])]

    def point(w):
        def weighted(v):
            return Fraction(w*v[0] + (100-w)*v[1], 100*n)
        before, after = map(weighted, passed)
        change = weighted(diff)
        require(weighted(low) <= change == after-before <= weighted(high), "Bad range")
        return dict(before=str(before), after=str(after), change=str(change),
                    bounds=[str(weighted(low)), str(weighted(high))])

    return dict(n=n, passed=passed, unresolved=unresolved, delta=diff, tie=tie(*diff),
                points={str(w):point(w) for w in WEIGHTS})


def count(items, group):
    require(all(not group.intersection(items[b]["missing"]) for b in BRANCHES),
            "Missing branch included")
    def numbers(metric):
        totals = []
        for policy in VIEWS:
            row = []
            for b in BRANCHES:
                tests = items[b]
                successes, ungraded = [tests[k][policy] for k in ("passed","unresolved")]
                require(not set(successes).intersection(ungraded) and
                        all(len(s) == len(set(s)) for s in (successes, ungraded)),
                        "Duplicated grade")
                row.append(len(group.intersection(tests[metric][policy])))
            totals.append(row)
        return totals
    return rates(len(group), numbers("passed"), numbers("unresolved"))


def reconcile(record, table):
    point = record["points"]["50"]
    n = 2 * record["n"]
    pooled = table["pooled"]
    require(n == pooled["n"] and all(Fraction(point[k])*n == pooled[k] for k in ("before", "after"))
            and [Fraction(v)*n for v in point["bounds"]] == pooled["delta_range"] and
            record["delta"] == [table["changes"][b]["delta"] for b in BRANCHES],
            "Equal weights differ from recorded counts")


def build(root, phase):
    def load(label, report):
        return strict_json((root / ("readers-" + label) / (report + ".json")).read_text("utf-8"))
    cohorts = load(phase, "populations")
    first = load("study", "populations")
    require(cohorts["phase"] == phase and first["scheduled"] == cohorts["scheduled"],
            "Different situations")
    data = load(phase, "values")["readers"]
    result = {}
    for key in ("complete", "observed"):
        selected = set(cohorts[key]["cases"])
        groups = {key:selected}
        common = selected.intersection(first[key]["cases"])
        if common != selected:
            groups["common_" + key] = common
        for tag, cases in groups.items():
            models = {}
            for model, values in data.items():
                models[model] = {}
                for rule in LEVELS:
                    row = count(values["criteria"][rule], cases)
                    if tag == key:
                        reconcile(row, cohorts[key]["readers"][model][rule])
                    models[model][rule] = row
            result[tag] = dict(cases=sorted(cases), readers=models,
                               excluded=sorted(set(cohorts["scheduled"])-cases))
    return dict(phase=phase, groups=result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=HERE.parent/"reports")
    parser.add_argument("--experiment", choices=("study", "wording"), required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    table = build(args.reports, args.experiment)
    if args.check:
        path = args.reports / ("readers-"+args.experiment) / "mix.json"
        require(strict_json(path.read_text("utf-8")) == table, "Question weights changed")
    else:
        with args.out.open("xb") as f:
            f.write(safe_payload(canonical(table)+"\n"))
    for tag, group in table["groups"].items():
        print(args.experiment, tag, len(group["cases"]),
              {m:v["exact"]["tie"] for m,v in group["readers"].items()})


if __name__ == "__main__":
    main()
