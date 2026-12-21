"""Describe note positions in the previously specified two-note subset of the date experiment."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
from analyze import safe_payload
from export_displays import capture
from membench.fixtures import canonical, iso
from membench.runner import strict_json
from receipts import require
from transfer_compare import changes

READERS = ("qwen","ministral")
TESTS = {"citation":"citation_only","exact":"cited"}
DATES = {"recorded":("R2","peer"),"swapped":("R1","first")}
ORDERS = ("returned","reverse")


def grades(result,group):
    passed,unknown = (set(result[k]) for k in ("passed","unresolved"))
    require(not result["missing"] and not passed & unknown and
            passed | unknown <= group and result["observed"]==len(group), "Missing joint grade")
    return {s:(None if s in unknown else s in passed) for s in group}


def compare(a,b):
    require(a.keys()==b.keys() and a,"Unpaired observations")
    diff = changes(a,b)
    return {k:diff[k] for k in ("n","before","after","gains","losses","matrix","scoreable")} | {
        "ungraded":sorted(s for s in a if a[s] is None or b[s] is None)}


def choice(row):
    if row["status"]!="scored":
        return "?"
    if row.get("response")!="answer" or row.get("chosen") not in ("R1","R2"):
        return "-"
    return row["chosen"][-1]


def positions(calls,rows,model,subset):
    """Locate each required note from its own link. Search rank can differ across situations."""
    locations = {}
    for s,(date,(label,named)),order in product(subset,DATES.items(),ORDERS):
        latest,personal = [rows[model,s,goal,date,order] for goal in ("any",named)]
        a,b = [calls[x["call"]] for x in (latest,personal)]
        show = a["display"]
        labels = [e["reports"] for e in show["evidence"]]
        original = subset[s]
        expected = original if order=="returned" else original[::-1]
        later = max(show["reports"],key=lambda r:iso(r["received"]))["label"]
        require(len(labels)==2 and sorted(original)==["R1","R2"] and labels==[[l] for l in expected]
                and later==label and a["target"]==b["target"] and a["labels"]==b["labels"]
                and a["display"]==dict(b["display"],question=show["question"])
                and show["question"]!=b["display"]["question"],"Check dates, source, question and evidence")
        position = expected.index(label)+1
        require(all(t["label"]==label and t["first_link"]==t["first_linked_word"]==position
                    for t in (latest,personal)),"Different requested note or position")
        for goal,row in (("latest",latest),("named",personal)):
            k = s,label,goal,position
            require(k not in locations,"Repeated position")
            locations[k]=row
    require(len(locations)==8*len(subset),"Incomplete two-note crossing")
    return locations


def within(cells,subset,metric):
    result = {}
    for label in ("R1","R2"):
        def column(q,p):
            return {s:cells[s,label,q,p][metric] for s in subset}
        result[label] = {q:compare(column(q,1),column(q,2)) for q in ("latest","named")}
        for p in (1,2):
            result[label]["latest_to_named_"+str(p)] = compare(column("latest",p),column("named",p))
    return result


def summarize(root,phase):
    experiment = "receipt-"+phase
    source = strict_json((root/("readers-"+experiment)/"comparison.json").read_text("utf-8"))
    plan = source["plan"]
    stories = set(plan["scheduled"])
    subset = plan["two_notes"]
    require(plan["phase"]==phase and set(subset)<=stories and len(stories)==48,"Different study")
    calls,records = capture(root,experiment)
    rows = {tuple(r[k] for k in ("reader","story","branch","cutoff","policy")):r for r in records}
    require(len(rows)==len(records)==2*plan["presentations"],"Repeated response")
    results = {}
    for model in READERS:
        old = source["readers"][model]
        cells = positions(calls,rows,model,subset)
        patterns = {s:"".join(choice(rows[model,s,"any",t,p]) for p,t in product(ORDERS,DATES))
                    for s in stories}
        require(patterns==old["patterns"]["any"]["choices"],"Unexpected citation pattern")
        result = dict(patterns=dict(Counter(patterns.values())))
        for metric,field in TESTS.items():
            groups = {g:grades(old[metric][g]["four"],stories) for g in ("any","names","all")}
            for s in stories:
                require((groups["all"][s] is True)==(groups["any"][s] is True and groups["names"][s] is True),
                        "Different joint requirement")
            by_position = within(cells,subset,field)
            expected = {s for s in subset if all(cells[s,r,"latest",p][field] for r,p in
                                                 product(("R1","R2"),(1,2)))}
            require(expected==set(old[metric]["any"]["two_notes"]["passed"]),"Different two-note success")
            names = {s:groups["names"][s] for s in subset}
            latest = {s:groups["any"][s] for s in subset}
            result[metric]=dict(positions=by_position,names_to_latest=compare(names,latest),
                                all_names_to_latest=compare(groups["names"],groups["any"]))
        results[model]=result
    return dict(two_notes=sorted(subset),readers=results),source


def across(a,b):
    stories = set(a["plan"]["scheduled"])
    require(stories==set(b["plan"]["scheduled"]),"Different situations across wordings")
    common = sorted(set(a["plan"]["two_notes"])&set(b["plan"]["two_notes"]))
    output = {m:{} for m in READERS}
    for m,metric in product(READERS,TESTS):
        def paired(goal):
            return compare(*(grades(x["readers"][m][metric][goal]["four"],stories) for x in (a,b)))
        output[m][metric]={g:paired(g) for g in ("any","names","all")}
    return dict(common_two_notes=common,readers=output)


def build(root,study_only=False):
    original,a = summarize(root,"study")
    if study_only:
        return dict(study=original)
    second,b = summarize(root,"wording")
    return dict(study=original,wording=second,across=across(a,b))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out",type=Path)
    mode.add_argument("--study-only",action="store_true",help="Print the original summary without reading the second run")
    mode.add_argument("--check",action="store_true")
    args = cli.parse_args()
    data = build(args.reports,args.study_only)
    if args.study_only:
        print(canonical(data))
        return
    if args.check:
        saved = strict_json((args.reports/"receipt-positions.json").read_text("utf-8"))
        require(saved==data,"Different two-note breakdown or wording comparison")
    else:
        with args.out.open("xb") as f:
            f.write(safe_payload(canonical(data)+"\n"))
    print("Verified both note positions, both receipt assignments and four-display comparisons across wordings")


if __name__=="__main__":
    main()
