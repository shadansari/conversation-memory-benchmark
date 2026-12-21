"""Check and compress supplementary reader comparisons for the technical report."""
from __future__ import annotations

from collections import Counter

from paired_tables import transitions
from receipts import require

MODELS = ("qwen","ministral")
CORE = ("disagree","correction")
LEVELS = ("exact","article","term")
BRANCHES = (*CORE,"own_other","other_event","agree")
GROUPS = ("pair","late","early","all",*BRANCHES,*("early_"+b for b in BRANCHES))


def change(v):
    result = transitions(v)
    require(result["loss"] == len(v["losses"]) and result["gain"] == len(v["gains"]) and
            not set(v["losses"]) & set(v["gains"]), "Incorrect direction of pair changes")
    return result


def partition(record):
    """Count the additional acceptances and the remaining source errors, once each."""
    data = {}
    for t, row in record["deadlines"].items():
        fields = ("exact","article","term","wrong_report","further","ungraded")
        audit = [x for x in record["audit"] if x["cutoff"] == t]
        c = Counter(x["reason"] for x in audit)
        expanded = {x["story"] for x in audit if x["reason"] in ("article","term")}
        require(row["n"] == sum(row[k] for k in fields) and sorted(expanded) == row["expanded_stories"] and
                all(row[k] == c[k] for k in fields[1:]) and
                sum(r["other_value"] for r in audit) == row["other_value"] <= row["wrong_report"],
                "Extra acceptances differ from the individual cases")
        data[t] = dict(n=row["n"],correct=row["exact"],article=row["article"],term=row["term"],
                       extra=row["article"]+row["term"],stories=len(expanded),
                       wrong=row["wrong_report"],other=row["other_value"],rest=row["further"],
                       own=row["branches"]["own_other"]["wrong_report"],ungraded=row["ungraded"])
    return data


def second_store(read):
    bank = read("transfer/analysis.json")
    base = read("study/analysis.json")
    compare = read("readers-transfer/comparison.json")
    check = read("readers-transfer/values.json")
    require(bank["inputs"]["episode_sha256"] == base["inputs"]["episode_sha256"] and
            bank["calls"] == compare["resources"]["total"]["n"], "Mismatched second store")
    readers = {}
    for name in MODELS:
        v,probe = compare["readers"][name],check["readers"][name]
        views = {}
        for p,results in v["views"].items():
            groups = results["groups"]
            screen = probe["transfer"][p]
            grades = {k:len(x["passed"]) for k,x in groups.items()}
            require(all(x["n"] == x["observed"] + len(x["missing"]) for x in groups.values()) and
                    all(groups[k]["passed"] == screen["groups"]["exact"][k]["passed"] for k in GROUPS),
                    "Inconsistent transfer denominators or scores")
            errors = [x for x in screen["audit"] if (x["branch"],x["cutoff"]) == ("correction","early")]
            rejected = Counter(x.get("detail",{}).get("action","ungraded") for x in errors)
            wrong = sum(x["reason"] == "wrong_report" and x["other_value"] for x in errors)
            require(grades["early_correction"]+len(errors)==groups["early_correction"]["observed"],
                    "Incomplete early correction partition")
            early = dict(clarify=rejected["clarify"],later=wrong,
                         other=len(errors)-wrong-rejected["clarify"],
                         term=len(screen["groups"]["term"]["early_correction"]["passed"]))
            views[p] = dict(passed=grades,counts=partition(screen),early=early,
                            denominators={k:x["observed"] for k,x in groups.items()})
        across = {p:{l:{g:change(d) for g,d in groups.items()} for l,groups in levels.items()}
                  for p,levels in probe["across"].items()}
        for p,tr in v["across"].items():
            for g in GROUPS:
                require(across[p]["exact"][g] == change(tr[g]), "Different cross-store grades")
            across[p]["complete"] = change(tr["pair_complete"])
        for p,x in v["matched_inputs"].items():
            require(x["common"] == 2*base["completed"] and x["different_grade"] <=
                    x["different_reply"] <= x["identical"] <= x["common"], "Reader control mismatch")
        all_ten = v["across"]["returned"]["all"]
        readers[name] = dict(views=views,across=across,usage=v["usage"],matched=v["matched_inputs"],
            all_gained=all_ten["gains"],all_lost=all_ten["losses"],
            study_counts=partition(probe["study"]["returned"]),repeats=v["vs_ordinary_qwen"],
            within={p:{k:change(x) for k,x in table.items()} for p,table in v["within"].items()})
    dates = {}
    for phase,source in check["dates"].items():
        dates[phase] = {}
        for b,info in source.items():
            for mark in ("named","plain"):
                require(info["overall"][mark]["both"] == sum(
                    bool(case["first"][mark]) and bool(case["second"][mark]) for case in info["hits"].values()),
                    "Date count differs from the reported positions")
            dates[phase][b] = dict(overall=info["overall"],wrong={k:x["named"] for k,x in info["wrong_report"].items()})
    return dict(ordinary=partition(check["ordinary"]),coverage=bank["overall"],dates=dates,readers=readers,
                completed=bank["completed"],calls=bank["calls"],resources=compare["resources"]["total"])


def load_readers(read,task,phase):
    folder = "readers-"+task+"-"+phase
    source = read(folder+"/comparison.json")
    plan,raw = source["plan"],source["readers"]
    require(source["experiment"] == task+"-"+phase and set(raw) == set(MODELS) and
            all(plan[k] == raw[m]["usage"][k] for k in ("occurrences","calls") for m in MODELS),
            "Readers differ from the schedule")
    return plan,raw


def fixed_positions(read,phase):
    plan,raw = load_readers(read,"positions",phase)
    result = {}
    for m,reader in raw.items():
        control = reader["controls"]
        require(control["n"] == 2*sum(len(x) for x in plan["observed"].values()) and
                len(reader["rows"]) == plan["occurrences"], "Missing fixed-position presentation")
        changes = {}
        for key,x in reader["changes"].items():
            shifts = {g:change(x[g]) for g in ("pair","pooled",*CORE)}
            require(shifts["pooled"]["n"] == 2*shifts["pair"]["n"] == 2*len(plan["paired"]) and
                    sorted(set(x["disagree"]["losses"]) & set(x["correction"]["gains"])) == x["swaps"],
                    "Unpaired masking comparison")
            changes[key] = dict(shifts, swaps=len(x["swaps"]))
        masked,removed,next_step = [changes[k] for k in ("hide","remove","delete_after_mask")]
        for g in ("pair","pooled",*CORE):
            require(masked[g]["before"] == removed[g]["before"] and masked[g]["after"] == next_step[g]["before"]
                    and removed[g]["after"] == next_step[g]["after"], "Inconsistent presentations")
        subset = {}
        for b in CORE:
            opp = reader["opposite"][b]
            require(sorted(opp["common"]) == sorted(plan["opposite"][b]), "Unmatched two-note subset")
            subset[b] = dict(change(opp),literal=opp["literal"])
        missing = reader["removed"]["disagree"]
        left = {k:{field:value for field,value in v.items() if field != "cases"} for k,v in missing.items()}
        invalid = Counter(row["status"] for row in reader["rows"] if row["cited"] is None)
        result[m] = dict(shifts=changes,opposite=subset,lost=left,ungraded=dict(invalid),
                         overlap={b:{k:len(v) for k,v in t.items()} for b,t in reader["overlap"].items()},
                         repeats=control["n"],drift=len(control["replies"]),regraded=len(control["grades"]),
                         usage=reader["usage"])
    return dict(paired=len(plan["paired"]),unchanged=len(plan["identical"]),readers=result,
                calls=plan["calls"],presentations=plan["occurrences"])


def objectives(read,phase):
    plan,raw = load_readers(read,"goal",phase)
    out = {}
    for model,r in raw.items():
        views = {}
        for p,view in r["views"].items():
            groups = view["groups"]
            scores = {k:len(v["pass"]) for k,v in groups.items()}
            pair = set(groups["first"]["pass"]) & set(groups["any"]["pass"])
            require(pair == set(groups["pair"]["pass"]) and
                    (pair & set(groups["peer"]["pass"])) == set(groups["all"]["pass"]) and
                    all(x["n"] == len(plan["observed"]) for x in groups.values()), "Different goal units")
            views[p] = dict(passed=scores,limit={k:data["available"] for k,data in groups.items()},
                            peer=change(view["any_to_peer"]),changed=len(view["any_to_peer"]["different_reply"]))
        delta = {}
        for p,x in r["vs_returned"].items():
            d = {k:dict(change(y),blocked=len(y["label_blocked_losses"])) for k,y in x["groups"].items()}
            require(all(z["before"] == views["returned"]["passed"][k] and z["after"] == views[p]["passed"][k]
                        for k,z in d.items()), "Different changed question scores")
            delta[p] = dict(d, swaps={k:len(v) for k,v in x["switches"].items()})
        out[model] = dict(views=views,changes=delta,usage=r["usage"])
    return dict(n=len(plan["observed"]),missing=plan["missing"],calls=plan["calls"],revision=plan["revision"],
                questions=plan["questions"],presentations=plan["occurrences"],readers=out)


def position_changes(groups):
    rows = groups["cases"]
    out = {}
    for name,bins in groups["matrix"].items():
        keys = sorted(s for v in bins.values() for s in v)
        require(keys == sorted(s for s,x in rows.items() if x["rank"]==name) and
                all(rows[s]["answer"] == k for k,v in bins.items() for s in v),
                "Rank change table differs from observed questions")
        out[name] = dict(n=len(keys),before=sum(rows[s]["before"] is True for s in keys),
                         after=sum(rows[s]["after"] is True for s in keys),
                         gain=len(bins["gain"]),loss=len(bins["loss"]),open=len(bins["ungraded"]))
    require(sum(v["n"] for v in out.values()) == len(rows), "Omitted rank transition")
    return out


def goals(read,phase):
    report = objectives(read,phase)
    ranks = read(f"readers-goal-{phase}/ranks.json")
    wording = read(f"readers-goal-{phase}/values.json")
    require(ranks["observed"] == wording["observed"] and wording["study"] == phase,
            "Unmatched answer screens")
    require(phase == ranks["study"] and report["n"] == len(ranks["observed"]) and
            report["missing"] == ranks["missing"], "Different question and rank schedules")
    for m,reader in report["readers"].items():
        raw = ranks["readers"][m]["valid_first"]
        reader["sensitivity"] = {g:{k:change(v) for k,v in tests.items()} for g,tests in
            wording["readers"][m]["scores"]["valid_first"]["any"].items()}
        require(reader["sensitivity"]["all"]["exact"] ==
                {k:v for k,v in reader["changes"]["valid_first"]["any"].items() if k!="blocked"},
                "Main question scores differ")
        groups = {k:position_changes(v) for k,v in raw.items()}
        for k,g in groups.items():
            base = reader["changes"]["valid_first"][k]
            require(all(sum(z[field] for z in g.values()) == base[field]
                        for field in ("n","before","after","gain","loss","open")),
                    "Missing displayed rank or paired response")
        later = raw["any"]["cases"]
        peer = raw["peer"]["cases"]
        require(all(x["same_notes"] and x["same_headers"] and x["presentation"] != "content"
                    for x in later.values()),"Review reordered evidence")
        losses = sorted(s for s,x in later.items() if x["answer"] == "loss")
        named = [s for s in losses if peer[s]["before"] is True and peer[s]["after"] is True]
        cited = [s for s in losses if later[s]["responses"][1]["cites_other"]
                 and not later[s]["responses"][1]["cites_target"]]
        reader["ranking"] = dict(groups=groups,loss_stories=losses,peer_both=named,other_report=cited,
            changed=sum(x["presentation"] == "order" for x in later.values()))
    left,right = [report["readers"][m]["ranking"] for m in MODELS]
    require(left["changed"] == right["changed"] and all(
        left["groups"][k][g]["n"] == right["groups"][k][g]["n"]
        for k,groups in left["groups"].items() for g in groups), "Different lists sent to the two readers")
    report["shared_losses"] = sorted(set(left["loss_stories"]) & set(right["loss_stories"]))
    if phase=="study":
        require(report["shared_losses"] == ["roof"], "Inspect the roof example")
        for model in MODELS:
            rows = ranks["readers"][model]["valid_first"]
            case = rows["any"]["cases"]["roof"]
            require((case["first"],case["second"]) == (2,1) and case["presentation"] == "order"
                    and all(rows[k]["cases"]["roof"]["answer"] == "pass" for k in ("first","peer"))
                    and [(r["claims"][0]["speaker"],r["claims"][0]["value"]) for r in case["responses"]] ==
                    [("Ada","tile"),("Arin","slate")], "Roof responses differ")
    return report


def count_items(records, scheduled, subsets=None):
    totals = {}
    for key,x in records.items():
        size = (subsets or {}).get(key,scheduled)
        passed,missing,unresolved = (set(x[k]) for k in ("passed","missing","unresolved"))
        require(x["n"]==size==x["observed"]+len(missing) and
                sum(len(x[k]) for k in ("passed","missing","unresolved"))==
                len(passed|missing|unresolved)<=size, "Incomplete or overlapping answer sets")
        totals[key] = dict(n=x["observed"],passed=len(passed),missing=len(missing),open=len(unresolved))
    return totals


def eight_scores(data,by_group=False,subsets=None):
    """Compare the same named, latest, pair and joint tests in the two experiments."""
    out = {}
    individual = [b+"_"+g for b in ("disagree","correction","own_other","other_event") for g in ("named","any")]
    for p,limits in data["limits"].items():
        out[p] = {}
        for name in MODELS:
            views = data["readers"][name]["views"]
            source = {g:v[p] for g,v in views.items()} if by_group else views[p]
            tests = count_items(source,16,subsets)
            require(tests.keys()==limits.keys(),"Different question groups")
            for g,limit in limits.items():
                require(tests[g]["passed"]==limit["readers"][name]["passed"] and
                        tests[g]["n"]==limit["observed"] and
                        tests[g]["passed"]<=limit["ceiling"]<=tests[g]["n"] and
                        not limit["readers"][name]["citation_exception"],"Different cited score or bound")
            totals = {k:sum(tests[g][k] for g in individual) for k in ("n","passed","missing","open")}
            require(totals["n"]+totals["missing"]==128, "Missing questions")
            out[p][name] = dict(tests=tests,total=totals)
        out[p]["ceiling"] = {g:v["ceiling"] for g,v in limits.items()}
        out[p]["all_labels"] = sum(limits[g]["observed"]-len(limits[g]["no_label"]) for g in individual)
    return out


def crowded_search(read):
    study = read("crowded/analysis.json")
    budget = read("crowded/budget.json")
    ranking = read("log-search.json")
    require(study["planned"]==len(study["failed"])+study["completed"]==64 and
            study["inputs"]["episode_sha256"]==budget["schedule"]==ranking["suite_sha256"] and
            study["inputs"]["rules"]==budget["revision"],"Separate search schedules or different selector")
    rows = study["rows"]
    disagreement = study["branches"]["disagree"]
    focal = disagreement["named"]["retrieval"]["valid_first"]["5"]["literal"]
    require(all(study["primary"][k]==v for k,v in focal.items()), "Different primary transition")
    out = {}
    for g in ("named","any"):
        original = disagreement[g]
        ranks = {}
        for p,depths in original["retrieval"].items():
            ranks[p] = {}
            for k,screen in depths.items():
                counts = {}
                for key,tr in screen.items():
                    x = {kind:len(tr[kind]) for kind in ("gain","loss","both","neither","displaced","removed","lower_copy")}
                    require(x["both"]+x["gain"]==tr["after"] and x["both"]+x["loss"]==tr["before"] and
                            x["loss"]==x["removed"]+x["displaced"]+x["lower_copy"] and
                            x["neither"]+x["gain"]+tr["before"]==tr["n"]==disagreement["n"],
                            "Incomplete depth transition")
                    counts[key] = dict(before=tr["before"],after=tr["after"],**x)
                ranks[p][k] = counts
            for screen in ("literal","label"):
                require(ranks[p]["5"][screen]["after"]==original["views"][p][screen],
                        "Rank and displayed evidence differ")
        both = budget["groups"][g]["screens"]["literal"]["ranks"]
        require(all(sum(b["5"].values())==disagreement["n"] for b in both.values()),"Incomplete coverage")
        out[g] = dict(ranks=ranks,both={p:d["5"] for p,d in both.items()},
                      above_five=len(original["above_five"]),ten=len(original["full_ten"]))
    all_searches = [r[g] for r in rows for g in ("named","any")]
    counts = {p:{k:sum(r["views"][p][k] for r in all_searches) for k in ("literal","label")}
              for p in study["inputs"]["presentations"]}
    return dict(scheduled=128,queries=len(all_searches),graphs=study["completed"],calls=study["calls"],
                resources=study["resources"]["total"],n=disagreement["n"],same=len(disagreement["same_search"]),
                name_day=sum(r["named"]["name_day"] for r in rows),
                more=sum(r["hits"]>5 for r in all_searches),ten=sum(r["hits"]==10 for r in all_searches),
                stages=disagreement["stages"],coverage=counts,**out)


def crowded_readers(read,search):
    data = read("readers-crowded/comparison.json")
    scores = eight_scores(data)
    for p,v in scores.items():
        require(v["all_labels"]==search["coverage"][p]["label"] and
                all(v[m]["total"]["n"]==search["queries"] for m in MODELS), "Different list or scope")
    out = {}
    for model in MODELS:
        x = data["readers"][model]
        checks = x["compared_to_first_qwen"]
        comparisons = {}
        for p,v in x["vs_returned"].items():
            comparisons[p] = {}
            for g,item in v.items():
                tr = change(item)
                require(tr["before"]==scores["returned"][model]["tests"][g]["passed"] and
                        tr["after"]==scores[p][model]["tests"][g]["passed"], "Different pair summary")
                comparisons[p][g] = dict(tr,blocked=len(item["blocked_losses"]),same=len(item["same_input"]))
        require(x["usage"]["occurrences"]==6*search["queries"] and checks["n"]==search["queries"],
                "Different matched reader schedule")
        out[model] = dict(usage=x["usage"],controls=checks,changes=comparisons)
    return dict(views=scores,readers=out)


def log_readers(read,graph):
    search = read("log-search.json")
    data = read("readers-log/comparison.json")
    scores = eight_scores(data,by_group=True)
    rank,observed = {},{}
    require(len(search["rows"])==64 and data["presentations"]==384,"Different original log schedule")
    for p,v in search["results"].items():
        rank[p] = {g:dict(first=len(x["passed"]["1"]),five=len(x["passed"]["5"])) for g,x in v.items()}
        questions = [r[g] for r in search["rows"] for g in ("named","any")]
        first,five = [sum(q["ranks"][p]<=k for q in questions) for k in (1,5)]
        same = sum(r["named"]["order"][p][0]==r["any"]["order"][p][0]
                   for r in search["rows"] if r["branch"]=="disagree")
        rank[p]["total"] = dict(first=first,five=five,same=same)
        if p in scores:
            require(scores[p]["all_labels"]==five,"Different selection or message presence")
    for m,x in data["readers"].items():
        pairs = {g:{p:change(item) for p,item in v.items()} for g,v in x["changes"].items()}
        for g,comparisons in pairs.items():
            for key,item in comparisons.items():
                a,b = key.split("_to_")
                require((item["before"],item["after"])==(scores[a][m]["tests"][g]["passed"],
                        scores[b][m]["tests"][g]["passed"]), "Different log-change count")
        controls = x["graphs"]["repeat"]
        require(controls["n"]==graph["views"]["full"][m]["total"]["n"] and
                controls["n"]+controls["withheld"]==128 and
                x["usage"]["calls"]==data["requests"] and x["usage"]["occurrences"]==384, "Control changed")
        between = {p:{g:change(v) for g,v in tests.items()} for p,tests in x["graphs"]["to_bm25"].items()}
        observed[m] = dict(changes=pairs,controls=controls,from_graph=between,usage=x["usage"])
    groups = read("readers-log/overlap.json")["groups"]
    require(groups["both"]["n"]+groups["added"]["n"]==16 and
            not groups["removed"]["n"] and not groups["neither"]["n"],"Different competing accounts")
    for m,summary in observed.items():
        fresh = groups["added"][m]
        prior = groups["both"][m]
        changes = summary["changes"]["disagree_any"]["recent_to_bm25"]
        require(len(fresh["latest"]["loss"])==changes["loss"] and
                len(prior["latest"]["gain"])==changes["gain"] and not changes["open"] and
                not fresh["latest"]["gain"] and not prior["latest"]["loss"],
                "Changed assignment of latest losses")
        summary["overlap"] = dict(added=groups["added"]["n"],lost=changes["loss"],
                                  named_gain=len(fresh["named_gained_latest_lost"]))
    return dict(ranking=rank,views=scores,readers=observed)


def receipt_order(read,phase):
    data = read("readers-receipt-"+phase+"/comparison.json")
    plan = data["plan"]
    cases = set(plan["scheduled"])
    subset = set(plan["two_notes"])
    require(len(cases)==48 and plan["presentations"]==48*3*2*3 and subset<=cases,
            "Missing date-swap comparison")
    rows = {}
    for name in MODELS:
        r = data["readers"][name]
        require(r["usage"]["calls"]==plan["calls"] and r["usage"]["occurrences"]==plan["presentations"]
                and r["repeats"]["n"]==48*3*2, "Different reader calls")
        out = {}
        for metric in ("exact","citation"):
            block = {}
            for group,tests in r[metric].items():
                overall = tests["four"]
                pair = tests["two_notes"]
                by_dates = {}
                for t,d in tests["by_dates"].items():
                    options = count_items(d["orders"],48)
                    shifts = {k:change(x) for k,x in d["vs_returned"].items()}
                    require(all((v["before"],v["after"])==
                                (options["returned"]["passed"],options[p]["passed"]) for p,v in shifts.items()),
                            "Inconsistent order effect")
                    by_dates[t] = dict(orders=options,shifts=shifts)
                both = tests["both_dates"]
                require(overall["n"]==overall["observed"]==48 and pair["n"]==len(subset) and
                        set(overall["passed"])==set(both["returned"]["passed"])&set(both["reverse"]["passed"]) and
                        set(pair["passed"])==subset&set(overall["passed"]), "Different four-way comparison")
                block[group] = dict(dates=by_dates,four=len(overall["passed"]),open=len(overall["unresolved"]),
                                    two=len(pair["passed"]),both=count_items(both,48))
            out[metric] = block
        choices = r["patterns"]["any"]
        counts = {k:len(v) for k,v in choices["groups"].items()}
        pairs = {k:len(v) for k,v in choices["two_notes"].items()}
        require(sum(counts.values())==len(cases) and sum(pairs.values())==len(subset) and
                counts["later"]==out["citation"]["any"]["four"] and
                pairs["later"]==out["citation"]["any"]["two"], "Patterns and joint scores differ")
        rows[name] = dict(**out,patterns=counts,pairs=pairs,usage=r["usage"],repeats=r["repeats"])
    return dict(n=len(cases),two=len(subset),calls=plan["calls"],presentations=plan["presentations"],readers=rows)


def cutoff_curve(read,search):
    data = read("list-length.json")
    studies = {}
    for phase in ("study","crowded"):
        exp = data[phase]
        require(len(exp["rows"])==exp["all"]["n"]==(48 if phase=="study" else 128),
                "Unexpected retrieval schedule")
        for row in exp["rows"]:
            for limit,counts in row["curve"].items():
                require(counts["equal"]==(int(limit)<=row["active"] or row["active"]==row["n"]),
                        "Active prefix differs from the prediction")
        studies[phase] = {key:exp[key] for key in ("all","disagree")}
    expanded = data["crowded"]
    for g,block in expanded["disagree"].items():
        for k,point in block["counts"].items():
            if k in ("1","5","10"):
                for p in ("valid_first","valid_only","returned"):
                    rank = search[g]["ranks"][p][k]
                    require(point[p]["word"]==rank["literal"]["after"] and
                            point[p]["label"]==rank["label"]["after"],"Ranking summary differs")
    row, = [r for r in expanded["rows"] if (r["story"],r["branch"],r["goal"])==("lanes","disagree","named")]
    ranks = {p:next((i for i in range(1,11) if row["curve"][str(i)][p]["word"]),None)
             for p in ("returned","valid_first","valid_only")}
    require(ranks==dict(returned=1,valid_first=7,valid_only=None) and
            not row["curve"]["5"]["valid_first"]["label"], "Inspect the swimming example")
    return dict(lanes=ranks,**studies)


def depth_readers(read,search):
    data = read("readers-depth/comparison.json")
    plan = data["plan"]
    subsets = {key:len(plan[key]) for key in ("displaced","missing_label")}
    views = eight_scores(data,by_group=True,subsets=subsets)
    named = search["named"]["ranks"]["valid_first"]["5"]
    require(subsets["displaced"]==named["literal"]["displaced"] and
            subsets["missing_label"]==named["label"]["loss"] and
            plan["queries"]==search["queries"]==128 and plan["occurrences"]==4*plan["queries"] and
            set(plan["missing_label"])<=set(plan["displaced"]) and
            data["limits"]["five"]["disagree_named"]["no_label"]==plan["missing_label"] and
            views["five"]["all_labels"]==search["coverage"]["valid_first"]["label"] and
            views["returned"]["all_labels"]==views["all_first"]["all_labels"]==
            search["coverage"]["ten"]["label"],"Different depth or source display")
    out = {}
    for model,r in data["readers"].items():
        usage,controls = r["usage"],r["controls"]
        require(usage["occurrences"]==plan["occurrences"] and usage["calls"]==plan["calls"] and
                set(controls)=={"five","returned"} and
                all(t["n"]==plan["queries"] and set(t["grade"])<=set(t["response"])
                    for t in controls.values()),"Different depth controls")
        changes = {}
        for g,tests in r["changes"].items():
            changes[g] = {}
            for contrast,item in tests.items():
                a,b = contrast.split("_to_")
                v = change(item)
                require(v["before"]==views[a][model]["tests"][g]["passed"] and
                        v["after"]==views[b][model]["tests"][g]["passed"] and
                        v["open"]==len(item["open"]) and v["n"]==subsets.get(g,16) and
                        (g not in subsets or item["common"]==plan[g]),"Incomplete list comparison")
                changes[g][contrast] = dict(v,same=len(item["unchanged_inputs"]))
        out[model] = dict(controls=controls,usage=usage,changes=changes)
    return dict(plan=plan,views=views,readers=out)


def topic_ranges(read,populations):
    source = read("topic-check.json")
    out = {}
    for tag,group in (("common","complete"),("observed","observed")):
        item = source["study"][tag]
        baseline = populations[group]
        require(len(item["stories"])==baseline["n"] and
                item["all"]["word"]["loss"]==baseline["lost"] and
                set(item["topic"])==set(item["excluding"])==set(populations["topics"]),
                "Different topic membership or coverage")
        for m in MODELS:
            table = baseline["readers"][m]["exact"]
            require(all(table[b][k]==item["all"][m][b][k]
                        for b in (*CORE,"pooled","pair")
                        for k in ("n","before","after","gain","loss","open")),"Topic outcomes changed")
            for b in (*CORE,"pooled","pair"):
                measurements = [v[m][b]["after"]-v[m][b]["before"] for v in item["excluding"].values()]
                bounded = item["ranges"][m][b]
                require((min(measurements),max(measurements))==(bounded["low"],bounded["high"]) and
                        bounded["positive"]+bounded["negative"]+bounded["zero"]==len(measurements)==12,
                        "Different topic range")
        out[tag]=item["ranges"]
    return out


def claim_sets(read,phase,summary):
    data = read("readers-"+phase+"/claims.json")
    result = {}
    for model,r in data.items():
        views,shifts = {},{}
        for p,groups in r["views"].items():
            views[p]={}
            for k,v in groups.items():
                sets = {g:set(s) for g,s in v["passed"].items()}
                primary = summary["views"][p][model]["tests"]["disagree_"+k]
                require(len(sets["cited"])==primary["passed"] and len(v["ungraded"])==primary["open"]
                        and sets["cited"]<=sets["citation_only"] and sets["cited"]<=sets["visible"]
                        and sets["in_list"]-sets["cited"]==set(v["added"])<=set(v["multiple"])
                        and sets["in_list"]==sets["cited"]|set(v["added"]),"Different claim totals")
                views[p][k] = dict({g:len(s) for g,s in sets.items()},ungraded=len(v["ungraded"]),
                                    added=len(v["added"]),multiple=len(v["multiple"]))
        for key,tests in r["changes"].items():
            start,end = key.split("_to_")
            shifts[key] = {}
            for test,row in tests.items():
                cases = {g:change(row[g]) for g in ("named","any","both")}
                for g in ("named","any"):
                    require((cases[g]["before"],cases[g]["after"])==
                            (views[start][g][test],views[end][g][test]),"Different choice comparison")
                require(set(row["switches"])==set(row["named"]["losses"]) & set(row["any"]["gains"]),
                        "Unmatched named and latest changes")
                shifts[key][test]=dict(**cases,swaps=len(row["switches"]),from_lists=len(row["from_lists"]))
        result[model]=dict(views=views,changes=shifts,controls=r["controls"])
    require(set(result)==set(MODELS),"Missing claim reader")
    return result


def instruction(read,claims,graph):
    data = read("readers-single/comparison.json")
    choices = read("readers-single/choices.json")
    base,readers = {},{}
    plan = data["plan"]
    require(len(plan["stories"])==16 and plan["occurrences"]==256 and
            set(data["readers"])==set(MODELS),"Different instruction schedule")
    for name,r in data["readers"].items():
        earlier = claims[name]
        base[name] = {}
        require(r["repeats"]["n"]==128 and r["usage"]["calls"]==plan["calls"] and
                sum(r["formats"].values())==r["usage"]["occurrences"]==plan["occurrences"],
                "Missing instruction checks")
        views = {}
        for p,v in r["views"].items():
            counts = {}
            original = earlier["views"][p]
            for t,by_goal in v["counts"].items():
                counts[t] = {g:{k:len(a) for k,a in groups.items()} for g,groups in by_goal.items()}
                counts[t]["both"] = len(set(by_goal["named"]["cited"]) & set(by_goal["any"]["cited"]))
                which = choices[name][p][t]
                require(sorted(s for a in which.values() for s in a)==plan["stories"] and
                        all(which[u]==by_goal["any"][k] for u,k in
                            (("latest","cited"),("multiple","multiple"),("ungraded","ungraded"))),
                        "Different choice partition")
                counts[t]["any"]["earlier"] = len(which["earlier"])
            changes = {}
            for test,record in v["changes"].items():
                changes[test] = {}
                for goal in ("named","any","both"):
                    pair = change(record[goal])
                    if goal!="both" or test=="cited":
                        expected = [counts[t][goal] if goal=="both" else counts[t][goal][test]
                                    for t in ("original","single")]
                        require([pair["before"],pair["after"]]==expected and pair["n"]==16,
                                "Instruction comparison differs from answer sets")
                    changes[test][goal] = pair
            if not r["repeats"]["response"]:
                require(all(counts["original"][g][k]==original[g][k]
                            for g in ("named","any") for k in ("multiple","cited","visible","citation_only","in_list")),
                        "Earlier claims and repeat control differ")
            former = set(choices[name][p]["single"]["earlier"])
            lost = set(v["changes"]["cited"]["any"]["losses"])
            views[p] = dict(counts=counts,changes=changes,losses_to_earlier=len(former & lost))
            base[name][p] = dict(original)
        tr = earlier["changes"]["returned_to_valid_first"]["cited"]["both"]
        base[name]["returned"]["both"]=tr["before"]
        base[name]["valid_first"]["both"]=tr["after"]
        for p in ("ten","full"):
            base[name][p]["both"]=graph["views"][p][name]["tests"]["goals"]["passed"]
        reordered = {version:{goal:change(tests["cited"][goal]) for goal in ("named","any","both")}
                     for version,tests in r["reordered"].items()}
        readers[name]=dict(views=views,reordered=reordered,repeats=r["repeats"],usage=r["usage"],formats=r["formats"])
    return dict(base=base,readers=readers,calls=plan["calls"],presentations=plan["occurrences"])

def note_positions(read,dates):
    data = read("receipt-positions.json")
    out = {}
    for phase in ("study","wording"):
        doc = data[phase]
        target = dates[phase]
        n = len(doc["two_notes"])
        require(n==target["two"], "Unexpected position sample")
        rows = {}
        for model in MODELS:
            r = doc["readers"][model]
            base = target["readers"][model]
            require(sum(r["patterns"].values())==48 and
                    r["patterns"].get("2121",0)==base["citation"]["any"]["four"],
                    "Different citation patterns")
            result = {}
            for test in ("citation","exact"):
                entries = r[test]
                effects = {}
                for label,group in entries["positions"].items():
                    cells = {k:change(x) for k,x in group.items()}
                    for i,side in enumerate(("before","after"),1):
                        contrast = cells["latest_to_named_"+str(i)]
                        require(contrast["before"]==cells["latest"][side] and
                                contrast["after"]==cells["named"][side] and
                                all(pair["n"]==n for pair in cells.values()),
                                "Different paired question totals")
                    effects[label] = cells
                for k,subset in (("names_to_latest","two"),("all_names_to_latest","four")):
                    comp = change(entries[k])
                    require(comp["before"]==base[test]["names"][subset] and
                            comp["after"]==base[test]["any"][subset], "Different all-display scores")
                    effects[subset] = comp
                result[test] = effects
            rows[model] = dict(result,patterns=r["patterns"])
        out[phase] = dict(n=n,readers=rows)
    common = set(data["study"]["two_notes"])&set(data["wording"]["two_notes"])
    require(sorted(common)==data["across"]["common_two_notes"],"Different notes in common")
    out["common"] = len(common)
    for model,row in data["across"]["readers"].items():
        for metric,results in row.items():
            for goal,entry in results.items():
                effect = change(entry)
                require(effect["n"]==48 and [effect["before"],effect["after"]]==[
                    dates[phase]["readers"][model][metric][goal]["four"] for phase in ("study","wording")],
                        "Different wording comparisons")
    return out


def layout_results(read):
    import layout_dates
    data = read("readers-layout/comparison.json")
    plan = data["plan"]
    cases = set(plan["stories"])
    require(cases==set(read("receipt-positions.json")["study"]["two_notes"]) and
            plan["calls"]==32*len(cases) and plan["controls"]==8*len(cases),"Different layout controls")
    readers = {}
    for model,r in data["readers"].items():
        require(r["usage"]["calls"]==sum(r["formats"].values())==plan["calls"] and
                r["controls"]["n"]==plan["controls"],"Missing layout call")
        out = {}
        for metric in ("citation","exact"):
            tests = {}
            for goal,factors in r[metric]["tests"].items():
                summary = {}
                for factor,record in factors.items():
                    a = record["summary"]
                    d = {k:len(ids) for k,ids in record["directions"].items()}
                    pairs = {k:change(p) for k,p in record["pairs"].items()}
                    require(len(pairs)==8 and all(p["n"]==len(cases) for p in pairs.values()) and
                            all(a[x]==sum(p[y] for p in pairs.values()) for x,y in
                                (("before","before"),("after","after"),("gains","gain"),
                                 ("losses","loss"),("ungraded","open"))) and
                            sum(d.values())==len(cases) and
                            {s for ids in record["directions"].values() for s in ids}==cases,
                            "Inconsistent paired layout changes")
                    summary[factor] = dict(a,directions=d,changed=len(record["affected"]["changed"]),pairs=pairs)
                tests[goal] = summary
            all_cases = r[metric]["all"]
            require(set(all_cases["both"]["passed"])==
                    set(all_cases["any"]["passed"])&set(all_cases["named"]["passed"]),
                    "Wrong joint layout pass set")
            tests["all"] = count_items(all_cases,len(cases))
            out[metric] = tests
        readers[model] = dict(out,controls=r["controls"],formats=r["formats"],usage=r["usage"],
                              date_pairs=layout_dates.summarize(r["rows"],cases))
    require(set(readers)==set(MODELS), "Missing layout reader")
    return dict(n=len(cases),calls=plan["calls"],controls=plan["controls"],readers=readers)


def openings(read):
    """Count each later question once within each version and sender."""
    data = read("cues/evidence.json")
    by_story = {(s,v,b):row for s,v,b,row in data["rows"]}
    require(len(by_story)==len(data["rows"])==data["observed"] and
            len(by_story)+len(data["failed"])==data["planned"]==384,
            "Incomplete opening experiment")
    versions = {}
    require(set(data["versions"])=={"both","initial","final","plain"},"Different openings")
    for v,items in data["versions"].items():
        cases = {}
        for b in (*CORE,"paired"):
            row = items[b]
            fields = ["before","after","label_before","label_after"]
            if b!="paired":
                fields.extend(["lost","lost_label","end_at_second","all_end_at_second","strict"])
            groups = (b,) if b!="paired" else CORE
            present = set.intersection(*[{s for s,t,h in by_story if t==v and h==g} for g in groups])
            require(len(present)==row["observed"]==48-len(row["missing"]) and
                    not present.intersection(row["missing"]) and all(
                        row[k]==sorted(s for s in present if all(by_story[s,v,g][k] for g in groups))
                        for k in fields),"Mismatched observation under a report opening")
            counts = {k:len(row[k]) for k in fields}
            if b!="paired":
                require(counts["lost"]==counts["before"]-counts["after"] and
                        counts["lost_label"]<=counts["lost"] and
                        row["loss_bounds"]==[counts["lost"],counts["lost"]+len(row["missing"])],
                        "Invalid loss bounds")
            cases[b] = dict(counts,observed=row["observed"],missing=len(row["missing"]))
        versions[v] = cases
    groups = {"control":data["control"],**data["comparisons"]}
    comparisons = {}
    for label,items in groups.items():
        summaries = {}
        for b in CORE:
            x = items[b]
            flips = {k:len(s) for k,s in x["lost"].items()}
            require(sum(flips.values())==x["n"]==48-len(set(x["missing_a"]+x["missing_b"])) and
                    len(set().union(*x["lost"].values()))==x["n"],"Unpaired observations")
            if label!="control":
                a,z = label.split("_to_")
                av,bv = (set(data["versions"][t][b]["lost"]) for t in (a,z))
                shared = set(s for s,t,h in by_story if t==a and h==b) & set(
                    s for s,t,h in by_story if t==z and h==b)
                require(x["lost"]["both"]==sorted(av&bv) and
                        x["lost"]["first_only"]==sorted((av-bv)&shared) and
                        x["lost"]["second_only"]==sorted((bv-av)&shared),"Different loss sets")
            summaries[b] = dict(flips,n=x["n"],changed={k:len(s) for k,s in x["changed"].items()})
        comparisons[label] = summaries
    # Exploratory. Restrict to initially covered cases in *each* version of a branch.
    common = {}
    for b in CORE:
        groups = {t:a[b] for t,a in data["versions"].items()}
        overlap = {k:set.intersection(*(set(v[k]) for v in groups.values()))
                   for k in ("before","lost","lost_label")}
        require(overlap["lost_label"]<=overlap["lost"]<=overlap["before"],"Uncovered shared loss")
        common[b] = dict(n=len(overlap["before"]),lost=len(overlap["lost"]),labels=len(overlap["lost_label"]),
                         by_version={t:len(overlap["before"]&set(g["lost"])) for t,g in groups.items()})
    return dict(versions=versions,comparisons=comparisons,planned=data["planned"],observed=data["observed"],
                common=common,first={k:dict(n=v["comparisons"],different=v["different"]) for k,v in data["same_first"].items()})


def opening_readers(read,graph):
    data = read("readers-cues/comparison.json")
    plan = data["plan"]
    require(set(data["readers"])==set(MODELS) and len(plan["stories"])==48 and
            plan["scheduled"]==384==plan["presentations"]+2*len(plan["missing"]) and
            plan["common"]==sorted(set(plan["stories"])-{a[0] for a in plan["missing"]}),
            "Different opening reader assignment")
    outputs = {}
    for name,record in data["readers"].items():
        controls = record["controls"]
        require(controls["n"]==2*sum(graph["versions"]["both"][b]["observed"] for b in CORE)
                and record["usage"]["calls"]==plan["calls"] and
                record["usage"]["occurrences"]==sum(record["formats"].values())==plan["presentations"],
                "Missing control or unaccounted call")
        r = {"controls":{k:len(v) if type(v)==list else v for k,v in controls.items()}}
        for pop,size in (("scheduled",48),("common",len(plan["common"]))):
            summary = r[pop] = {}
            for version in ("both","plain"):
                cell = summary[version] = {}
                views = record[pop][version]
                for key in (*CORE,"paired"):
                    item = views[key]
                    pair = change(item["change"])
                    labels = graph["versions"][version][key]
                    values = count_items({p:item[p] for p in ("returned","valid_only")},size)
                    require(pair["n"]==(labels["observed"] if pop=="scheduled" else size) and
                            all(pair[side]==values[p]["passed"]<=labels["label_"+side] and
                                values[p]["n"]==pair["n"] for side,p in
                                (("before","returned"),("after","valid_only"))),
                            "Answer exceeds available labels or paired observations")
                    cell[key] = pair
                for p in ("returned","valid_only"):
                    require(set(views["paired"][p]["passed"])==
                            set.intersection(*(set(views[k][p]["passed"]) for k in CORE)),
                            "Incorrect joint response count")
        outputs[name] = r
    return dict(readers=outputs,common=len(plan["common"]),
                calls=plan["calls"],presentations=plan["presentations"])


def opening_checks(read):
    """Post hoc value screens for the messages without introductions."""
    values = read("readers-cues/values.json")["readers"]
    support = read("cues/evidence.json")["versions"]["plain"]["disagree"]
    counts = {}
    for model in MODELS:
        result = counts[model] = {}
        for key in LEVELS:
            pairs = values[model]["criteria"][key]["plain"]
            d,c = [change(pairs[b]["change"]) for b in CORE]
            result[key] = dict(disagree=d,correction=c,delta=d["after"]+c["after"]-d["before"]-c["before"])
            if model=="qwen" and key=="term":
                require(all(set(pairs["disagree"][policy]["passed"])==set(support[side])
                            for policy,side in (("returned","before"),("valid_only","after"))),
                        "Term answers and covered disagreements differ")
    return counts
