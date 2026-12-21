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
        original = [r for r in data['rows'] if "original" in r]
        require(len(original) == control["vs_ordinary_qwen"]["n"] == 2*graph["observed"] and
                all(r["policy"]=="returned" for r in original), "Unexpected control presentation")
        result[name] = dict(policies=policies, filtering=filtering, changes=changes, formats=receipts["call_format"],
                            drift=control["vs_ordinary_qwen"], usage=usage)
    for measure in ("calls", "distinct_inputs", "occurrences"):
        require(result["qwen"]["usage"][measure] == result["ministral"]["usage"][measure],
                "Reader schedules differ")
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


def verify_examples(schedule, rows, branches):
    """Check the literal details narrated in the short paper against the late searches."""
    from membench.trace import contains
    from verify_primary import design, valid
    stories = {(s["name"],s["variant"]):s["ops"] for s in schedule}
    searches = {q["id"]:q for q in rows if q["op"]=="query"}
    values = design()
    lost = {s for s,q in branches["disagree"].items() if q["lost"]}
    for name in lost:
        ops = stories[name,"disagree"]
        first,second = ops[1:3]
        record = searches[branches["disagree"][name]["query"]]
        hits = record["hits"]
        matching = [h for h in hits if first["id"] in h["sources"] and contains(h["text"],values[name][1])]
        require(record["id"]==ops[-1]["id"] and matching and
                all(not valid(h) and h["invalid_at"] and iso(h["invalid_at"])==iso(second["at"]) for h in matching),
                "Check the time of the missing match for "+name)
        if name=="bloom":
            kept = [h["text"] for h in hits if valid(h) and first["id"] in h["sources"]]
            require(kept==["Davi surveyed Bell Meadow on August 4"] and values[name][1]=="poppies",
                    "Check the surviving meadow citation")
    require("bloom" in lost and not lost.intersection({"tracks","window"}) and
            "a otter" in stories["tracks","disagree"][1]["text"] and
            "a oval window" in stories["window","disagree"][2]["text"], "Check reported wording issues")
    corrections = branches["correction"]
    require({s for s,q in corrections.items() if q["lost"]}=={"stamp"} and
            all(row["before"]["direct"] for row in corrections.values()),"Check the missing correction")
    ops = stories["stamp","correction"]
    first,second = ops[1:3]
    query = searches[corrections["stamp"]["query"]]
    old, = [h for h in query["hits"] if contains(h["text"],"acorn")]
    new, = [h for h in query["hits"] if contains(h["text"],"anchor")]
    require(first["author"]==second["author"]=="Arin" and "acorn" in first["text"] and
            "anchor" in second["text"] and old["sources"]==[first["id"]] and new["sources"]==[second["id"]]
            and valid(old) and not valid(new) and iso(new["invalid_at"])==iso(first["at"]),
            "Stamp correction differs from the retained notes")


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
    verify_examples(schedule,rows,by_arm)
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
    joint = read(folder + "/budget.json")
    plan = joint["groups"]["named"]
    require(d["revision"] == joint["revision"] and d["schedule"] == joint["schedule"] and
            plan["missing"] == d["missing_disagree"], "Different fixed-list comparison")
    source = {r["query"]:r["arms"] for r in rows}
    for row in plan["rows"]:
        for arm, ranks in row["literal"].items():
            require(all(ranks[g] == source[row["query"]][arm][g] for g in ("named","latest")),
                    "Fixed ranks changed")
    require(len(source) == len(plan["rows"]) and sorted(plan["screens"]["literal"]["exchange"]) == swap,
            "Different first-position exchanges")
    budget = {k:dict(needed=len(v["two_needed"]), exchanges=len(v["exchange"]), depths=v["ranks"])
              for k,v in plan["screens"].items()}
    return dict(n=len(rows), coverage=counts, swaps=len(swap), agreement=d["matched"],
                revision=d["revision"], budget=budget)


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


def sensitivities(read, phase, readers):
    """Reconstruct four grades and their overlaps, including partially observed pairs."""
    proofs = read(f"readers-{phase}/proofs.json")
    require(proofs["study"] == phase, "Wrong sensitivity phase")
    metrics = ("visible", "includes", "strict", "display")
    tests = ("disagree", "correction", "pair")
    models = ("qwen", "ministral")
    result, losses = {}, {}
    for model in models:
        report = proofs["readers"][model]
        cells = {(r["story"],r["branch"],r["policy"]):r for r in report["rows"]}
        require(len(cells) == len(report["rows"]), "Duplicate grade")
        scores = readers[model]["policies"]
        result[model] = {}
        for test in tests:
            branches = CORE if test == "pair" else (test,)
            part = report["tests"][test]
            stories = {s for s,b,p in cells if b in branches and
                       all((s,k,p) in cells for k in branches)}
            require(len(stories) == part["observed"] == part["n"] - len(part["missing"]),
                    "Wrong proof sensitivity denominator")
            groups = {}
            for policy in POLICIES:
                g = part["policies"][policy]
                key = "peer" if test == "disagree" else test
                require(g["strict"] == scores[policy][key], "Strict scores differ from the main table")
                if test == "pair":
                    require(g["visible"] == scores[policy]["visible_pair"] and
                            g["without_label"] == scores[policy]["blocked"], "Pair grade or label changed")
                for metric in metrics:
                    # A known failure decides a conjunction even when another part is open.
                    status = {}
                    for s in stories:
                        values = [cells[s,b,policy][metric] for b in branches]
                        status[s] = False if False in values else None if None in values else True
                    require(sum(v is True for v in status.values()) == g[metric] and
                            sum(v is None for v in status.values()) == g["open"][metric],
                            "Different counts for a sensitivity criterion")
                    groups[metric,policy] = status
            table = {}
            for metric in metrics:
                changes = part["changes"][metric]
                tallies = transitions(changes)
                a, b = (groups[metric,k] for k in ("returned","valid_only"))
                gained = {s for s in stories if a[s] is False and b[s] is True}
                lost = {s for s in stories if a[s] is True and b[s] is False}
                unknown = {s for s in stories if None in (a[s],b[s])}
                require(gained == set(changes["gains"]) and lost == set(changes["losses"]) and
                        unknown == set(changes["unknown"]) and len(stories) == tallies["n"] and
                        len(gained) == tallies["gain"] and len(lost) == tallies["loss"] and
                        len(unknown) == tallies["open"], "Sensitivity changes differ")
                if metric == "strict":
                    why = changes["why"]
                    blocked = {s for s in lost if any(not cells[s,k,"valid_only"]["label"] for k in branches)}
                    require(set().union(*why.values()) == lost and sum(map(len,why.values())) == len(lost)
                            and blocked == set(changes["blocked"]), "Unexplained lost answer")
                    tallies.update(why={reason:len(v) for reason,v in why.items()}, blocked=len(blocked))
                table[metric] = tallies
                losses[model,test,metric] = stories, lost, unknown
            result[model][test] = table
    overlap = {}
    for test in tests:
        overlap[test] = {}
        for field in metrics:
            (cases,x,u), (other,y,v) = [losses[m,test,field] for m in models]
            unknown = u | v
            bins = dict(both=(x & y)-unknown, qwen_only=x-y-unknown, ministral_only=y-x-unknown,
                        neither=cases-x-y-unknown, unknown=unknown)
            src = proofs["loss_overlap"][test][field]
            require(cases == other and len(cases) == src["observed"] and
                    all(set(src[k]) == values for k,values in bins.items()),
                    "Changed overlap across readers")
            overlap[test][field] = {k:len(v) for k,v in bins.items()}
    return dict(**result, overlap=overlap)


def exchanges(read, phase):
    """Post hoc check of both branch changes on the same items, retaining unanswered cells."""
    data = read(f"readers-{phase}/proofs.json")
    out = {}
    for name,meta in data["readers"].items():
        tests = meta["tests"]
        branch = {b:tests[b]["changes"]["strict"] for b in CORE}
        pair = tests["pair"]["changes"]["strict"]
        cells = {(r["story"],r["branch"],r["policy"]): r for r in meta["rows"]}
        observed = sorted({s for s,b,p in cells if all((s,k,p) in cells for k in CORE)})
        require(len(observed) == tests["pair"]["observed"], "Incomplete exchange audit")
        patterns = defaultdict(list)
        for story in observed:
            states = ["".join({True:"+",False:"-",None:"?"}[cells[story,b,p]["strict"]] for b in CORE)
                      for p in ("returned","valid_only")]
            patterns["/".join(states)].append(story)
        common = set(observed)
        lost = set(branch["disagree"]["losses"]) & common
        flipped = lost & set(branch["correction"]["gains"])
        require(flipped == set(patterns.get("+-/-+",[])), "Different same-item exchange")
        grade_changes = sum(len((set(test["losses"])|set(test["gains"])) & common)
                            for test in branch.values())
        require(grade_changes == sum(len(items) * sum(x!=y and "?" not in (x,y)
                    for x,y in zip(*tag.split("/"),strict=True)) for tag,items in patterns.items()),
                "Different total number changing pass status")
        counts = dict(
            n=len(observed),
            before=sum(cells[s,b,"returned"]["strict"] is True for s in observed for b in CORE),
            after=sum(cells[s,b,"valid_only"]["strict"] is True for s in observed for b in CORE),
            changed=grade_changes,
            unknown=sum(len(set(t["unknown"]) & common) for t in branch.values()),
            exchanges=len(flipped), blocked=len(flipped & set(branch["disagree"]["blocked"])),
            examples=sorted(flipped), patterns=dict(patterns),
            pair_gain=len(pair["gains"]), pair_loss=len(pair["losses"]))
        if phase=="study":
            require(all(len({tuple(t["policies"][p][m] for p in POLICIES)
                             for m in ("visible","includes","strict","display")})==1 for t in tests.values()),
                    "Sensitivity to citation criterion changed")
            require("chime" in flipped and counts["n"]==48, "Wrong first example")
            if name=="ministral":
                require(counts["before"]==counts["after"]==50 and counts["changed"]==40 and
                        counts["exchanges"]==11 and counts["blocked"]==10, "Update cancellation result")
        out[name]=counts
    return out


def inspect_examples(read,reports):
    """Trace actual claims in the opening example and replies to the two collisions."""
    from receipts import load_records
    from verify_primary import design, correct
    first = design()["chime"]
    rows = load_records(reports/"study","graphiti")
    a,b = [r["id"] for r in rows if r["story"]=="chime" and r["op"]=="put" and r["variant"]=="disagree"]
    patterns = read("study/patterns.json")
    result = {}
    for model in ("qwen","ministral"):
        prefix = "readers-study/"+model
        answers = load_records(reports/prefix,"answers")
        data = read(prefix+"/analysis.json")["rows"]
        def lookup(story,branch,policy):
            hit, = [r for r in data if r["story"]==story and r["branch"]==branch and
                   r["cutoff"]=="late" and r["policy"]==policy]
            reply = answers[hit["call"]-1]["result"]
            require(reply["call"]==hit["call"], "Wrong link")
            return reply
        for branch in CORE:
            for policy in ("returned","valid_only","guarded","full"):
                raw = lookup("chime",branch,policy)
                if model=="ministral" and branch=="disagree" and policy=="valid_only":
                    require(raw["reply"]==dict(action="clarify",claims=[]), "Different answer")
                else:
                    second = policy=="valid_only" or (policy!="returned" and branch=="correction")
                    require(correct(raw["reply"],first[2 if second else 1],first[0],b if second else a),
                            "Different gate response")
        result[model]={}
        for c in patterns["collisions"]:
            if c["policy"]!="returned":
                continue
            x,y = [lookup(c["story"],b,"returned") for b in c["branches"]]
            require(x["call"]!=y["call"] and x["reply"]==y["reply"],"Collision answers changed")
            if model=="qwen":
                claim, = x["reply"]["claims"]
                require(claim["value"].lower()==c["values"][0] and claim["sources"]==x["shown"][1:2],
                        "Different collision value")
            else:
                require(x["reply"]==dict(action="clarify",claims=[]), "Check unmatched answers")
            result[model][c["story"]] = [x["call"],y["call"]]
    return result


def answer_checks(read,phase,sensitivity,exchanges):
    """Recount alternative classifications, value screens and relabelled cases."""
    root = f"readers-{phase}/"
    actions = read(root+"actions.json")
    values = read(root+"values.json")
    require(actions["study"]==phase==values["study"], "Wrong answer check")
    result = {}
    for name in ("qwen","ministral"):
        summary = {}
        for branch,block in actions["readers"][name].items():
            strict = sensitivity[name][branch]["strict"]
            require(len(block["rows"])==strict["n"] and len(block["open"])==strict["open"],
                    "Different questions in change audit")
            summary[branch]={}
            for change,which,side in (("losses","loss","valid_only"),("gains","gain","returned")):
                z = block[change]
                rows = [r[side] for r in block["rows"] if r["change"]==change]
                require(len(rows)==strict[which]==z["n"] and Counter(r["kind"] for r in rows)==z["actions"],
                        "Changed action counts")
                copied = [v for v in rows if v["kind"]=="alternative" and
                          v["claims"][0]["references"]=="alternative_only"]
                require(len(copied)==len(z["alternative_only"]) and
                        Counter(r["claims"][0]["author"] for r in copied)==z["cited_alternative_author"],
                        "Unexpected speaker field in alternative answer")
                summary[branch][which] = dict(n=z["n"],cited=len(copied),blocked=z["alternative_no_target"],
                    clarify=z["actions"].get("clarify",0),unknown=z["actions"].get("unknown",0),
                    other=z["n"]-len(copied)-z["actions"].get("clarify",0)-z["actions"].get("unknown",0),
                    names={k:z["cited_alternative_author"].get(k,0) for k in ("requested","peer","empty","other")})
        source = values["readers"][name]
        levels = {}
        for level,data in source["criteria"].items():
            row = data["both_branches"]
            numbers = {}
            for group in (*CORE,"pair"):
                unit = data[group]
                x = transitions(unit["comparison"])
                for side,key in (("before","returned"),("after","valid_only")):
                    baseline = set(source["criteria"]["exact"][group]["passed"][key])
                    observed = set(unit["passed"][key])
                    require(len(observed)==x[side] and baseline<=observed, "Non-monotone criteria")
                    if group in CORE:
                        added = {z["story"] for z in source["added"]
                                 if z["policy"]==key and z["branch"]==group and level in z["added"]}
                        require(observed-baseline==added,"Unexplained gain from changing value rule")
                numbers[group] = x
            require(row["n"]==numbers["pair"]["n"],"Different critical pair count")
            if level=="exact":
                ref=exchanges[name]
                require(row["returned"]==ref["before"] and row["valid_only"]==ref["after"] and
                        row["gain"]+row["loss"]==ref["changed"] and row["exchanges"]==ref["examples"],
                        "Actions and reply grades disagree")
            levels[level]=dict(**numbers,before=row["returned"],after=row["valid_only"],gain=row["gain"],
                               loss=row["loss"],open=row["unknown"],swaps=len(row["exchanges"]))
        if phase=="study" and name=="ministral":
            require(any(z["story"]=="banner" and z["value"]=="a sun" and z["expected"]=="sun"
                    and z["policy"]=="valid_only" and z["branch"]=="correction" and "article" in z["added"]
                    for z in source["added"]),"Changed banner example")
        result[name]=dict(levels=levels,actions=summary)
    return result


def first_source(read,phase,readers,exchanges):
    """Follow the first report in each branch, including where the answer changes."""
    raw = read("readers-"+phase+"/first_source.json")
    keys = ("n","changed_inputs","lost_required")
    def brief(group):
        return {k:group[k] for k in keys}|{m:transitions(row) for m,row in group["readers"].items()}
    out = {b:{k:brief(v) for k,v in groups.items()} for b,groups in raw["strata"].items()}
    for b,groups in out.items():
        n = sum(g["n"] for g in groups.values())
        require(n+len(raw["missing"][b])==raw["scheduled"] and raw["phase"]==phase,
                "Different denominator for first source")
        for model,r in readers.items():
            counts = r["changes"][b]["observed"]
            require(sum(g["changed_inputs"] for g in groups.values())+counts["same_input"]==n and
                    all(counts[k]==sum(g[model][k] for g in groups.values())
                        for k in ("before","after","n","gain","loss","both","neither","open")),
                    "Inconsistent source breakdown")
    for name in ("matched","remainder"):
        group = raw[name]
        out[name] = {b:brief(group[b]) for b in raw["strata"]}
        out[name]["n"] = group["n"]
        out[name]["swaps"] = {m:len(x) for m,x in group["exchanges"].items()}
    for model,v in exchanges.items():
        require(sum(out[k]["n"] for k in ("matched","remainder"))==v["n"] and
                    sum(out[k]["swaps"][model] for k in ("matched","remainder"))==v["exchanges"], "Inconsistent exchange subsets")
    return out


def populations(read,phase,graph,readers):
    """The graph diagnostic uses all attempts. Match readers on complete histories first."""
    data = read("readers-"+phase+"/populations.json")
    require(data["phase"]==phase and len(data["scheduled"])==graph["cases"],"Changed schedule")
    groups = {}
    for tag,denominator in (("complete","complete"),("observed","paired")):
        group = data[tag]
        require(group["n"]==graph[denominator],"Coverage differs from the graph records")
        condensed = {}
        for model,checks in group["readers"].items():
            compact = {}
            for name,row in checks.items():
                table = {k:dict(**transitions(v),blocked=len(v["blocked"])) for k,v in row["changes"].items()}
                table["pooled"] = transitions(row["pooled"])
                table["swaps"] = len(row["exchanges"])
                require(all(table["pooled"][k]==sum(table[b][k] for b in CORE)
                            for k in ("gain","loss","before","after","open","n")),
                        "Pooled answers hide a missing comparison")
                compact[name] = table
            policies = {}
            for key,results in checks["exact"]["policies"].items():
                original = readers[model]["policies"][key]
                require(original["complete_pair" if tag=="complete" else "pair"]==results["pair"],
                        "Changed pair scores")
                policies[key] = dict(results,peer=results["disagree"],observed_pair=original["pair"],
                                     **{k:original[k] for k in ("late","early","all")})
            condensed[model] = dict(policies=policies,**compact)
        groups[tag] = dict(n=group["n"],readers=condensed,
                           lost=group["branches"]["disagree"]["late"]["direct"]["lost"])
    topics = {}
    for k,v in data["topics"].items():
        total = v["disagreements"]
        outcomes = {m:transitions(c["exact"]["changes"]["pair"])
                    for m,c in v["complete"]["readers"].items()}
        require(total["late"]["direct"]["lost"]==graph["topics"][k]["lost"],
                "Different loss count by topic")
        topics[k] = dict(n=len(v["scheduled"]),observed=total["n"],complete=v["complete"]["n"],
                          strict=total["strict"],direct=total["late"]["direct"],
                          named=total["late"]["attributed"],either=total["late"]["either"],**outcomes)
    return dict(topics=topics,**groups)
