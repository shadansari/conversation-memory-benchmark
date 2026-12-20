"""Reconcile the robustness tables with the originally observed situations."""
from __future__ import annotations

from collections import Counter

from paired_tables import graph_comparison, graph_tables, patterns, priorities, transitions
from receipts import require

STATES = ("absent", "lost", "kept")
REPEATS = ("stability-a", "stability-b")


def condition(row):
    late = row["late"]
    before, after = late["before"]["direct"], late["after"]["direct"]
    require((before and not after) == late["lost"] and (before or not after), "Invalid loss transition")
    return "lost" if late["lost"] else "kept" if after else "absent"


def graph_overlap(read, folder, comparison):
    """A change in loss can reflect an initial absence. Keep all nine states observable."""
    def index(name):
        table = read(name + "/path.json")["rows"]
        states = {(r["story"], r["branch"]): condition(r) for r in table}
        require(len(states) == len(table), "Duplicated history")
        return states
    primary, second = index("study"), index(folder)
    common = primary.keys() & second.keys()
    out = {}
    for branch, values in comparison.items():
        data = Counter((primary[k], second[k]) for k in common if k[1] == branch)
        require(sum(data.values()) == values["n"] and data["lost", "lost"] == values["loss"]["both"] and
                data["lost", "absent"] + data["lost", "kept"] == values["loss"]["first_only"] and
                data["absent", "lost"] + data["kept", "lost"] == values["loss"]["second_only"],
                "Mismatched branch intersection")
        out[branch] = {a: {b: data[a, b] for b in STATES} for a in STATES}
        out[branch]["supported"] = sum(n for (a, b), n in data.items() if "absent" not in (a, b))
    require(sum(row["n"] for row in comparison.values()) == len(common), "Missing branch")
    return out


def writer(read, phase):
    folder = "writers/" + phase
    data = graph_tables(read, phase)
    compare = graph_comparison(read(folder + "/comparison.json"))
    result = dict(graph=data, comparison=compare, overlap=graph_overlap(read, folder, compare))
    if phase == "alternate":
        result.update(ranking=priorities(read, folder), patterns=patterns(read, folder))
    else:
        require(phase == "repeat" and data["resources"]["total"]["n"] == 145 and
                data["observed"] == 24 and all(v["first"] == v["second"] == v["changed"] ==
                v["order"] == v["early_changed"] == v["early_order"] == 0 for v in compare.values()),
                "Unchanged-writer verification differs")
    return result


def stability(read):
    data = read("readers-study/stability.json")
    require(set(data["plans"]) == set(REPEATS) and
            all(row["calls"] == 192 and row["inputs"] == 164 for row in data["plans"].values()),
            "Reader repeat plan changed")
    out = {}
    for name, reader in data["readers"].items():
        rows = reader["rows"]
        index = {(r["story"], r["branch"], r["policy"]): r for r in rows}
        stories = {s for s, _, _ in index}
        require(len(rows) == len(index) == reader["n"] == 192 and len(stories) == 48 and
                all(len(r["calls"]) == len(r["status"]) == 3 for r in rows) and
                all({r["calls"][i] for r in rows} == set(range(1, 193)) for i in (1, 2)),
                "Missing independent repeat")
        require(all(sum(field in r["differences"] for r in rows) == n
                    for field, n in reader["different"].items()), "Reader change count")
        require(all(row["n"] == 28 for row in reader["identical_views"].values()), "Unexpected controls")
        groups = {}
        for group, observed in reader["groups"].items():
            bins = observed["stable"]
            require(set().union(*bins.values()) == stories and sum(map(len, bins.values())) == 48,
                    "Inconsistent stability population")
            scores = {run: transitions(v) for run, v in observed["runs"].items()}
            require(all(s["n"] == 48 and s["loss"] >= len(bins["loss"]) and s["gain"] >= len(bins["gain"])
                        for s in scores.values()), "Stable switches absent from a repeat")
            groups[group] = dict(runs=scores, stable={k: len(v) for k, v in bins.items()})
        swaps = (set(reader["groups"]["disagree"]["stable"]["loss"]) &
                 set(reader["groups"]["correction"]["stable"]["gain"]))
        require(sorted(swaps) == reader["stable_exchanges"] and
                all(reader["usage"][k]["calls"] == 192 for k in REPEATS), "Bad repeat schedule or overlap")
        out[name] = dict(groups=groups, different=reader["different"], identical=reader["identical_views"],
                         exchanges=len(swaps), usage=reader["usage"])
    return out

def timeline(read, folder):
    data = read(folder + "/dates.json")
    result = {k: data[k] for k in ("matched", "supported")}
    for key in ("primary", "comparison"):
        item = data[key]
        losses = [row for row in item["rows"] if row["lost"]]
        early = item["all_early"]
        require(len(losses) == early["losses"] == sum(v["losses"] for v in item["early"].values()) and
                len(item["rows"]) == early["n"] and sum(r["dates"] for r in losses) == early["dated"] and
                sum(row["views"]["received"]["direct"] for row in losses) == early["received"],
                "Date losses do not match individual histories")
        result[key] = dict(branches=item["early"], total=early, cases=len({r["story"] for r in losses}))
        if folder == "writers/alternate":
            require(early["losses"] == early["dated"] == early["later"] == early["alternative"] ==
                    early["received"] and all(not r["views"]["received"]["second"] for r in losses),
                    "Inspect alternative-writer dates")
            if key == "comparison":
                case, = [r for r in losses if (r["story"], r["branch"]) == ("chime", "other_event")]
                require(all(edge["start"].startswith("2031-08-04") and edge["end"].startswith("2031-08-11")
                            for edge in case["edges"]), "Chime dates changed")
    return result
