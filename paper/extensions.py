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
