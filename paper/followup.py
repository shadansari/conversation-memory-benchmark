"""Reconcile the robustness tables with the originally observed situations."""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from hashlib import sha256

import paired_tables as paired

from paired_tables import graph_comparison, graph_tables, patterns, priorities, transitions
from receipts import require, load_records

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


def mix(read, phase, scores):
    """Check the slider's weights from counts with a separate exact calculation."""
    data = read("readers-" + phase + "/mix.json")
    output = {}
    for group, table in data["groups"].items():
        cases = set(table["cases"])
        n = len(cases)
        require(n + len(table["excluded"]) == 48 and data["phase"] == phase, "Wrong slider population")
        summary = {}
        for model, rules in table["readers"].items():
            summary[model] = {}
            for k, record in rules.items():
                (a, b), (x, y) = record["passed"]
                d, c = record["delta"]
                require((x-a, y-b) == (d, c) and n == record["n"], "Wrong weighted count")
                if group in ("observed", "complete"):
                    raw = scores[group]["readers"][model][k]
                    require(all(raw[t][v] == record["passed"][i][j]
                                for i, v in enumerate(("before", "after"))
                                for j, t in enumerate(("disagree", "correction"))),
                            "Weighted rates not derived from cited answers")
                tie = record["tie"]
                if tie == "none":
                    require(d*c > 0, "A tie is possible")
                elif tie == "all":
                    require(d == c == 0, "Different rates")
                else:
                    t = Fraction(tie)
                    require(d != c and 0 <= t <= 1 and t*d + (1-t)*c == 0, "Incorrect tie")
                offsets = {}
                for w, v in record["points"].items():
                    p = Fraction(int(w),100)
                    after = (p*x+(1-p)*y)/n
                    before = (p*a+(1-p)*b)/n
                    diff = after-before
                    low, high = map(Fraction, v["bounds"])
                    require(low <= diff <= high and diff == Fraction(v["change"]) and
                            before == Fraction(v["before"]) and after == Fraction(v["after"]),
                            "Weighted scores inconsistent")
                    offsets[w] = dict(change=round(float(diff*100), 1), low=round(float(low*100), 1),
                                      high=round(float(high*100),1))
                summary[model][k] = dict(n=n, disagree=d, correction=c, tie=tie, changes=offsets)
        output[group] = summary
    return output


def wording_graph(read, root):
    graph = graph_tables(read, "wording")
    check = read("wording/first-write.json")
    initial = {k:v for k,v in check.items() if k != "rows"}
    first = {(row["story"],row["branch"]):row["first"] for row in read("study/path.json")["rows"]}
    other = {(row["story"],row["branch"]):row["first"] for row in read("wording/path.json")["rows"]}
    shared = first.keys() & other.keys()
    unequal = {k for k in shared if first[k] != other[k]}
    require(len(shared) == len(check["rows"]) == initial["n"] == initial["same_inputs"] and
            len(unequal) == initial["states_changed"] and sorted({s for s,_ in unequal}) == initial["affected"] and
            unequal == {(r["story"], r["branch"]) for r in check["rows"] if not r["same_state"]} and
            sum(r["calls"][0] for r in check["rows"]) == initial["calls_compared"] and
            sum(len(r["different_choices"]) for r in check["rows"]) == initial["outputs_changed"] and
            initial["input_check"]["episode_sha256"] == graph["input"], "First-write control mismatch")
    history = {}
    for phase in ("study","wording"):
        history[phase] = {r["story"]:r["late"] for r in read(phase+"/path.json")["rows"]
                          if r["branch"]=="disagree"}
    before, after = history.values()
    require(before.keys()==after.keys() and all(v["before"]["direct"]==after[s]["before"]["direct"]
            for s,v in before.items()), "Disagreement coverage comparison changed")
    overlap = Counter((v["lost"],after[s]["lost"]) for s,v in before.items() if v["before"]["direct"])
    late = dict(both=overlap[True,True], first=overlap[True,False], second=overlap[False,True],
                neither=overlap[False,False], absent=len(before)-sum(overlap.values()),
                no_label=sum(r["lost"] and r["cited"] and not r["after"]["link"] for r in after.values()))
    require(late["both"]+late["second"]==graph["cells"]["disagree"]["late"]["lost"] and
            before["tune"]["lost"] and not after["tune"]["lost"] and
            all(rows["roof"]["lost"] and rows["roof"]["after"]["link"] for rows in history.values()),
            "Disagreement example changed")
    for phase in ("study","wording"):
        folder = root / phase
        raw = load_records(folder,"graphiti")
        for story, quote in (("tune","Lian wrote the tune Wanderer"),
                             ("roof","Arin visited Thatch Point on August 4")):
            rows = [r for r in raw if r["story"]==story and r["variant"]=="disagree"]
            source = rows[1]["id"]
            active = [h["text"] for h in rows[-1]["hits"] if source in h["sources"] and not h["invalid_at"]]
            require(active == ([] if story=="tune" and phase=="study" else [quote]),"Check quoted graph fact")
        checks = read(phase + "/checksums.json")
        require(sha256((folder/"graphiti.jsonl.gz").read_bytes()).hexdigest() == checks["graphiti.jsonl.gz"],
                "Changed graph file digest")
    return dict(graph=graph, ranking=priorities(read, "wording"), first=initial, repeated=late,
                dates=timeline(read, "wording"))


def wording(read, root):
    graph = wording_graph(read, root)
    data = graph["graph"]
    readers = paired.reader_tables(read, "wording", data)
    sensitivity = paired.sensitivities(read, "wording", readers)
    exchanges = paired.exchanges(read, "wording")
    answers = paired.answer_checks(read, "wording", sensitivity, exchanges)
    comp = paired.wording_comparison(read)
    matched = paired.populations(read, "wording", data, readers)
    out = {}
    for model, table in read("wording/exchanges.json").items():
        versions = table["versions"]
        counts = {}
        gaps = {p:{k:len(v) for k,v in row["visible_differences"].items()} for p,row in versions.items()}
        for tag, overlap in table["overlap"].items():
            n = overlap["n"]
            cells = ("both","original_only","revised_only","neither","incomplete")
            require(len(set.union(*(set(overlap[k]) for k in cells))) == n ==
                    sum(len(overlap[k]) for k in cells), "Incomplete wording comparison")
            change = {}
            for phase, row in versions.items():
                v = row[tag]
                require(n == v["n"] == v["pooled"]["n"]/2, "Paired comparison uses different cases")
                change[phase] = dict(swaps=len(v["exchange"]), blocked=len(v["blocked"]),
                                     pooled=transitions(v["pooled"]),
                                     **{k:transitions(r) for k,r in v["branches"].items()})
            counts[tag] = dict(n=n,versions=change,**{k:len(v) for k,v in overlap.items() if k!="n"})
        current = counts["paired"]["versions"]["wording"]
        require(current["swaps"] == exchanges[model]["exchanges"] and
                current["blocked"] == exchanges[model]["blocked"] and
                comp["complete"] == counts["complete"]["n"] and comp["paired"] == counts["paired"]["n"],
                "Changed number of exchanges")
        out[model] = dict(gaps=gaps, groups=counts)
    return dict(**graph,comparison=comp,overlap=graph_overlap(read,"wording",comp["graph"]),
                matched=readers, populations=matched, checks=answers, cross=out,
                patterns=patterns(read,"wording"),sensitivity=sensitivity,
                first_source=paired.first_source(read, "wording", readers, exchanges),
                mix=mix(read,"wording",matched))
