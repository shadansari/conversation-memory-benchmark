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
