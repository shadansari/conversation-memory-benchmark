"""Extract denominators and cross-check the paper's tables against individual observations."""
from __future__ import annotations

from collections import Counter, defaultdict

from attribution import BRANCHES, POLICIES
from membench.fixtures import fingerprint, iso
from receipts import require

CORE = ("disagree", "correction")
WRITERS = ("repeat", "alternate")


def omit(data, *keys):
    return {k: v for k, v in data.items() if k not in keys}


def paired_counts(items, keys):
    """A complete binary table on observed cases. No imputation of missing branches."""
    total = Counter("both" if a and b else keys[0] if a else keys[1] if b else "neither"
                    for a, b in items)
    return {k: total[k] for k in ("both", *keys, "neither")}


def graph_tables(read, phase):
    folder = "writers/" + phase if phase in WRITERS else phase
    info = read(folder + "/analysis.json")
    path = read(folder + "/path.json")
    cases = 12 if phase == "repeat" else 48
    branches = CORE if phase == "repeat" else BRANCHES
    planned = cases * len(branches)
    rows = path["rows"]
    missing = {(f["story"], f["branch"]) for f in info["failed"]}
    require(not info["partial"] and info["planned"] == path["planned"] == planned and
            info["completed"] == path["observed"] == len(rows) == planned - len(missing) and
            path["run"] == phase and missing == {tuple(v) for v in path["absent"]}, "Graph accounting")
    require(info["calls"] == path["resources"]["complete"]["n"] and
            info["inputs"]["collection"]["original_calls"] == path["resources"]["total"]["n"],
            "Model call accounting")
    per_item = defaultdict(dict)
    for r in rows:
        s, b = r["story"], r["branch"]
        require(b in branches and b not in per_item[s] and (s,b) not in missing, "Unexpected graph")
        require(r["late"]["original_target"] == (b != "correction"), "Changed target")
        per_item[s][b] = r
    pairs = {k:v for k,v in per_item.items() if set(CORE) <= v.keys()}
    full = {k:v for k,v in per_item.items() if set(v) == set(branches)}
    same = {k for k,v in full.items() if len({r["first"] for r in v.values()}) == 1}
    require(set(path["early"]["complete"]) == full.keys() and set(path["early"]["same_first"]) == same,
            "Wrong initial comparisons")
    base = info["summary"] if phase in WRITERS else info
    cross = {}
    for metric in ("broad", "strict"):
        for subset, pool in (("", pairs), ("_complete", full)):
            key = metric + subset
            cross[key] = paired_counts(
                ((v["disagree"][metric], v["correction"][metric]) for v in pool.values()),
                ("disagree_only", "correction_only"))
            if phase not in WRITERS:
                require(Counter(cross[key]) == Counter(info["pairs"][key]), "Changed paired transition")
    for stage in ("before", "after"):
        cross[stage] = paired_counts(
            ((v["disagree"]["late"][stage]["direct"], v["correction"]["late"][stage]["direct"])
             for v in pairs.values()), ("disagree_only", "correction_only"))
    counts = {}
    for branch in branches:
        cells = path["branches"][branch]
        late = cells["late"]
        original = base["branches"][branch]
        sample = [r for r in rows if r["branch"] == branch]
        require(cells["n"] == original["n"] == len(sample) and cells["planned"] == cases and
                cells["n"] + sum(b == branch for s,b in missing) == cases, "Branch accounting")
        require(cells["strict"] == sum(r["strict"] for r in sample) and
                cells["broad"] == sum(r["broad"] for r in sample), "Changed transition")
        losses = {}
        for screen, code in (("direct", "direct"), ("named", "attributed"), ("either", "either")):
            observed = [r["late"] for r in sample]
            require(all(not q["after"][screen] or q["before"][screen] for q in observed),
                    "A filter created a new source or value")
            lost = sum(q["before"][screen] and not q["after"][screen] for q in observed)
            require(lost == late["before"][screen] - late["after"][screen] ==
                    original["late"][code]["lost"], "Change in loss screen")
            losses[screen] = lost
        require(late["lost"] == losses["direct"] == sum(late["loss_kind"].values()) ==
                sum(late["exclusion"].values()) == sum(r["late"]["lost"] for r in sample),
                "Missing loss or reason")
        require(late["strict_path"] <= late["lost_with_strict"] <= cells["strict"], "Impossible path")
        counts[branch] = omit(cells, "early", "late") | dict(
            late=omit(late, "loss_without_strict", "strict_without_loss"),
            losses=losses, upper=late["lost"] + cases - len(sample))
    topics = {}
    for name, item in base["topics"].items():
        topic = [r for r in rows if r["topic"] == name and r["branch"] == "disagree"]
        require(item["n"] == len(topic) and item["late"]["direct"]["lost"] ==
                sum(r["late"]["lost"] for r in topic), "Topic mismatch")
        topics[name] = dict(n=len(topic), before=item["late"]["direct"]["before"],
                            lost=item["late"]["direct"]["lost"], strict=item["strict"],
                            path=sum(r["late"]["strict_path"] for r in topic))
    require(sum(t["lost"] for t in topics.values()) == counts["disagree"]["late"]["lost"],
            "Omitted topic")
    early = {p:omit(v, "changes", "changes_same_first") | {
                "changes":len(v["changes"]), "changes_same_first":len(v["changes_same_first"])}
             for p,v in path["early"]["policies"].items()}
    return dict(phase=phase, planned=planned, observed=len(rows), cases=cases, complete=len(full),
                paired=len(pairs), same_first=len(same), missing=info["failed"], cells=counts, cross=cross,
                topics=topics, resources=path["resources"], early=early, input=info["inputs"]["episode_sha256"])


def transitions(table):
    """Collapse each paired table while keeping the difference between misses and unknowns."""
    matrix = table["matrix"]
    a = table["before"]
    b = table["after"]
    both, loss = matrix["pass"]["pass"], matrix["pass"]["miss"]
    gain, neither = matrix["miss"]["pass"], matrix["miss"]["miss"]
    require(a == sum(matrix["pass"].values()) and b == sum(row["pass"] for row in matrix.values()) and
            table["n"] == sum(sum(r.values()) for r in matrix.values()) and
            table["scoreable"] == gain + loss + both + neither, "Inconsistent transition table")
    return dict(n=table["n"], before=a, after=b, gain=gain, loss=loss, both=both, neither=neither,
                open=table["n"] - table["scoreable"], to_open=matrix["pass"]["unresolved"],
                from_open=matrix["unresolved"]["pass"])


def reader_tables(read, phase, graph):
    folder = "readers-" + phase
    matrix = read(folder + "/matrix.json")
    audit = read(folder + "/audit.json")
    limits = read(folder + "/limits.json")
    require(matrix["phase"] == phase and matrix["inputs_sha256"] == fingerprint(read(phase + "/path.json")),
            "Mismatched graph and reader evidence")
    result = {}
    for name in ("qwen", "ministral"):
        data = read(folder + "/" + name + "/analysis.json")
        paper = matrix["readers"][name]
        receipts = audit[name]
        control = receipts["sections"]["matched"]
        require(data["calls"] == receipts["distinct_calls"] == sum(receipts["call_format"].values()) and
                data["occurrences"] == receipts["presentations"] == len(data["rows"]) ==
                graph["observed"] * 2 * len(POLICIES), "Different call or presentation count")
        require(len(paper["complete"]) == graph["complete"] and len(paper["same_first"]) == graph["same_first"]
                and paper["planned"] == graph["cases"], "Different graph denominators")
        policies = {}
        for arm in POLICIES:
            a = paper["policies"][arm]
            groups = a["groups"]
            recorded = control["late"]["policies"][arm]
            raw = [r for r in data["rows"] if r["policy"] == arm]
            by_item = defaultdict(dict)
            for r in raw:
                by_item[r["story"]][r["branch"], r["cutoff"]] = r["visible"] is True and r["proof"] is True
            for group, deadlines in (("pair", ["late"]), ("early", ["early"]), ("late", ["late"]),
                                     ("all", ["early", "late"])):
                branches = CORE if group == "pair" else BRANCHES
                required = {(b,t) for b in branches for t in deadlines}
                observed = {s:v for s,v in by_item.items() if required <= v.keys()}
                passed = sorted(s for s,v in observed.items() if all(v[k] for k in required))
                require(groups[group]["passed"] == passed and groups[group]["observed"] == len(observed) ==
                        graph["paired" if group == "pair" else "complete"], "Cannot reproduce group outcome")
            gain = transitions(recorded["core"]["vs_returned"])
            require(gain["after"] == len(groups["pair"]["passed"]) == recorded["core"]["pass_count"] and
                    recorded["core_on_complete"]["pass_count"] == len(a["pair_on_complete"]),
                    "Wrong pair score")
            values = {b:a["branches"][b]["late"] for b in BRANCHES}
            late = {b:values[b]["cited"] for b in BRANCHES}
            require(all(v["n"] == graph["cells"][b]["n"] for b,v in values.items()), "Missing branch")
            brief = {k:len(v["passed"]) for k,v in groups.items()}
            changed = {k:len(v) for k,v in a["early_variation"].items()}
            cap = limits["policies"][arm]
            for group, count in brief.items():
                measured = cap[group]["readers"][name]
                require(measured["passed"] == count and
                        count <= cap[group]["ceiling"] + len(measured["citation_exception"]),
                        "Check whether readers exceeded a deterministic ceiling")
            policies[arm] = dict(**brief, answers=values, joint=transitions(a["pair_breakdown"]),
                ceiling={k:v["ceiling"] for k,v in cap.items()}, blocked=len(cap["pair"]["no_label"]),
                conflicting=len(cap["pair"]["incompatible"]),
                peer=late["disagree"], correction=late["correction"], visible_pair=len(a["pair_visible"]),
                named_pair=len(a["pair_explicit"]), complete_pair=len(a["pair_on_complete"]),
                open_pair=len(groups["pair"]["open"]), vs_returned=gain,
                vs_valid=transitions(recorded["core"]["vs_valid_only"]), variation=changed,
                unresolved=control["outcomes"][arm]["unresolved"])
        changes = {b:{k:transitions(v["cited"]) | dict(same_input=v["same_input"]) for k,v in table.items()}
                   for b,table in paper["comparisons"].items()}
        usage = {k:data[k] for k in ("calls", "distinct_inputs", "occurrences", "prompt_tokens",
                                     "completion_tokens", "seconds")}
        filtering = {}
        for branch in CORE:
            traces = limits["filtering"][branch]["late"]
            filters = traces["readers"][name]
            require(len(filters["regression"]) == changes[branch]["observed"]["loss"] and
                    len(traces["lost_literal"]) == graph["cells"][branch]["late"]["lost"],
                    "Missing paired regression")
            filtering[branch] = {k:len(v) for k,v in (omit(traces, "n", "readers") | filters).items()}
        result[name] = dict(policies=policies, filtering=filtering, changes=changes, formats=receipts["call_format"],
                            drift=control["vs_ordinary_qwen"], usage=usage)
    return result


def graph_comparison(table):
    def cells(bins, n):
        require(sum(map(len,bins.values())) == len(set().union(*bins.values())) == n,
                "Overlapping or omitted comparison rows")
        return {key:len(items) for key,items in bins.items()}
    out = {}
    for branch, row in table.items():
        n = row["n"]
        require(n == row["scheduled"] - len(set(row["missing_primary"] + row["missing_second"])),
                "Cross-graph intersection")
        out[branch] = dict(n=n, first=len(row["different_first"]), second=len(row["different_second"]),
            changed=row["late"]["changed_candidates"], order=row["late"]["changed_order_only"],
            early_changed=row["early"]["changed_candidates"], early_order=row["early"]["changed_order_only"],
            strict=cells(row["strict"],n), loss=cells(row["late"]["lost"],n))
    return out


def wording_comparison(read):
    comparison = read("wording/comparison.json")
    readers = {name:{p:{g:transitions(v) for g,v in policy.items()} for p,policy in data.items()}
               for name,data in comparison["readers"].items()}
    return dict(graph=graph_comparison(comparison["graph"]), readers=readers,
                paired=len(comparison["paired"]), complete=len(comparison["complete"]))


def main_observations(read, reports):
    """Check the first scheduled example, both late pair scores and every figure annotation."""
    from receipts import load_records
    import verify_primary
    from attribution import corpus
    from reader import context
    from study import evidence
    reference = verify_primary.recount()
    data = read("study/path.json")
    by_arm = defaultdict(dict)
    for r in data["rows"]:
        by_arm[r["branch"]][r["story"]] = r["late"]
    ordinary = {k:sum(q["cited"] for q in v.values()) for k,v in by_arm.items()}
    pair = set(by_arm["disagree"]) & set(by_arm["correction"])
    cited = sum(all(by_arm[b][s]["cited"] for b in CORE) for s in pair)
    bound = sum(all(by_arm[b][s]["after"]["link"] for b in CORE) for s in pair)
    losses = {s for s,q in by_arm["disagree"].items() if q["lost"]}
    require(cited == reference["ordinary_pairs"] == 39 and bound == reference["both_labels_still_available"] == 27
            and sorted(losses) == reference["loss_cases"], "Check paired claims against the raw records")
    require(all(q["before"]["link"] for b in CORE for q in by_arm[b].values()), "Missing initial label")
    schedule = corpus()
    require(schedule[0]["name"] == "chime", "Example selection changed")
    example = {e["variant"]:e for e in schedule[:5]}
    d, c = (example[b]["ops"][2] for b in CORE)
    require(d["text"] == c["text"] and d["author"] == "Ravi" and c["author"] == "Ilia",
            "Different sender illustration")
    cases = {}
    rows = load_records(reports / "study", "graphiti")
    for b, goal, message in (("disagree","bronze","Ravi"), ("correction","copper","Ilia"),
                             ("own_other","bronze","Ilia")):
        ep = example[b]
        events = [r for r in rows if r["story"] == "chime" and r["variant"] == b]
        q, row, _, key, views = list(evidence(ep,events))[-1]
        valid, mapping = context(*views["valid_only"])
        claim, = row["answers"]["derived"]["reply"]["claims"]
        require(key["claims"][0]["value"] == goal and by_arm[b]["chime"]["query"] == q["id"]
                and claim == dict(sources=[events[1]["id"]], speaker="Ilia", value="bronze")
                and mapping == {"R1":events[2]["id"]} and valid["reports"][0]["reporter"] == message
                and len(valid["evidence"]) == 1 and "copper" in valid["evidence"][0]["text"]
                and by_arm[b]["chime"]["strict_path"] == (b != "correction"),
                "Gate chime illustration does not match the receipt")
        initial, = events[1]["snapshot"]
        final, = [h for h in events[2]["snapshot"] if h["unit"] == initial["unit"]]
        require(initial["invalid_at"] is None and iso(final["invalid_at"]) == iso(ep["ops"][2]["at"]) and
                initial["text"] == final["text"] and initial["sources"] == final["sources"] and
                final in row["hits"], "Unverified chime edge")
        cases[b] = dict(query=q["id"], expected=goal, original=claim["value"], kept=valid["evidence"][0]["text"])
    return dict(ordinary=ordinary, example=cases, **reference)


def priorities(read, folder):
    d = read(folder + "/stalebench.json")
    rows = [r for r in d["rows"] if r["branch"] == "disagree" and r["deadline"] == "late"]
    counts = {}
    for goal,selectors in d["ranks"].items():
        for arm,summary in selectors.items():
            for k, observed in summary.items():
                key = goal + k
                hits = {r["story"] for r in rows
                        if (r["arms"][arm][goal] or 99) <= int(k)}
                require(len(hits) == observed["after"] and hits == set(observed["both"]+observed["gain"]) and
                        len(set(observed["both"]+observed["gain"]+observed["loss"]+observed["neither"])) ==
                        observed["n"] == len(rows), "Ranking comparison is unbalanced")
                counts.setdefault(arm,{})[key] = dict(before=observed["before"], after=observed["after"],
                                                      gains=len(observed["gain"]), losses=len(observed["loss"]))
    named = d["ranks"]["named"]["valid_first"]["1"]
    latest = d["ranks"]["latest"]["valid_first"]["1"]
    swap = sorted(set(named["loss"]) & set(latest["gain"]))
    if folder == "study":
        require(len(swap) == 20 and set(named["loss"]) - set(swap) == {"stamp","bloom"} and
                set(latest["gain"]) - set(swap) == {"case"} and
                all(arm["same_presentation"] == arm["n"] == 96 for arm in d["matched"]["late"]["critical"].values()),
                "Update the matched explanation")
    return dict(n=len(rows), coverage=counts, swaps=len(swap), agreement=d["matched"], revision=d["revision"])


def patterns(read, folder):
    data = read(folder + "/patterns.json")
    source = read(folder + "/path.json")
    index = {(r["story"],r["branch"]):r for r in source["rows"]}
    rows = {r["story"]:r["branches"] for r in data["rows"]}
    order = data["order"]
    require(order == ["other_event","disagree","own_other","correction"], "Unexpected branch order")
    result = {}
    for k, scope in data["subsets"].items():
        counts = {}
        for field,bins in scope["patterns"].items():
            cases = {s:"".join(str(int(rows[s][b][field])) for b in order) for s in scope["cases"]}
            require(len(cases) == scope["n"] == sum(map(len,bins.values())) and
                    len(bins) == 16 and all(s in bins[v] for s,v in cases.items()), "Inconsistent patterns")
            counts[field] = {p:len(x) for p,x in bins.items()}
        result[k] = dict(n=scope["n"],counts=counts,eligible={j:v["n"] for j,v in scope["eligible"].items()},
                         uniform=len(scope["identical_first"]))
    for s,group in rows.items():
        for b,r in group.items():
            truth = index[s,b]
            require(r["strict"] == truth["strict"] and r["broad"] == truth["broad"],
                    "Wrong closure screen")
            if b != "correction":
                require(r["literal_lost"] == truth["late"]["lost"],"Different original report screen")
    conflicts = [c for c in data["collisions"] if c["policy"] == "returned"]
    result["returned"] = [dict(story=c["story"], branches=c["branches"], labels=c["labels"], values=c["values"],
                               snapshot=c["snapshots_differ"],hits=c["ranked_differ"]) for c in conflicts]
    if folder == "study":
        require([c["story"] for c in conflicts] == ["heading","window"] and
                all(c["originals_distinct"] and c["labels"] == ["R2","R1"] for c in conflicts) and
                all(c["ranked_differ"] == c["snapshots_differ"] == (c["story"] == "heading")
                    for c in conflicts), "Inspect changed collisions")
        poster, window = conflicts
        require(poster["values"] == ["parade","market"] and window["values"] == ["oval","round"] and
                [m[0][0][:10] for m in poster["selected_intervals"]] == ["2031-08-17","2031-08-11"] and
                [m[0][1][:10] for m in window["selected_intervals"]] == ["2031-08-17"]*2,
                "Changed event date example")
        result["example"] = poster["payload"]
        pool = set(rows)-{"window","tracks"}
        result["omit_articles"] = dict(n=len(pool),lost=sum(index[s,"disagree"]["late"]["lost"] for s in pool),
            passed=sum(all(index[s,b]["late"]["cited"] for b in CORE) for s in pool),
            labels=sum(all(index[s,b]["late"]["after"]["link"] for b in CORE) for s in pool))
    return result
