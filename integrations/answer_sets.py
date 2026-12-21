"""Separate selecting the right report from mentioning it among several claims."""
from __future__ import annotations

from itertools import product
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze
import crossread
import export_displays
from membench.fixtures import canonical
from membench.runner import strict_json
from membench.scoring import assess
from receipts import require
from transfer_compare import changes

GOALS = ("named","any")
TESTS = ("cited","citation_only","visible","in_list")
CONTRASTS = {"crowded":(("returned","valid_first"),),
             "log":(("recent","bm25"),("bm25","full")),
             "depth":(("five","all_first"),("returned","all_first"))}
REPEATS = {"crowded":{}, "log":{"full":"full"}, "depth":{"five":"valid_first","returned":"ten"}}


def member(job,reply):
    """Keep the answer, speaker and citation within the same intact claim."""
    for c in reply["claims"]:
        verdict = assess(dict(action=reply["action"],claims=[c]),job["gold"],job["docs"])
        if verdict["visible"] and verdict["citations"]:
            return True
    return False


def grade(row,item,job):
    marks = {k:row[k] for k in TESTS[:3]}
    if row["status"]=="scored":
        reply = item["reply"]
        many = len(reply["claims"])>1
        inside = member(job,reply)
        require(marks["cited"]==(inside and not many) and
                (not marks["cited"] or (marks["visible"] and marks["citation_only"])),
                "Single-claim pass differs from original")
    else:
        require(all(x is None for x in marks.values()),"Ungraded response received credit")
        many = inside = None
    return dict(**marks,in_list=inside,multiple=many,call=row["call"],status=row["status"])


def collect(root,phase):
    requests,records = export_displays.capture(root,phase)
    jobs,_ = crossread.plan(root,phase)
    data = {m:{} for m in crossread.MODELS}
    for row in records:
        if row["branch"]!="disagree":
            continue
        m,n = row["reader"],row["call"]
        cell = row["story"],row["cutoff"],row["policy"]
        require(cell not in data[m], "Duplicate answer")
        ans = requests[n]["readers"][m]["result"]
        data[m][cell]=grade(row,ans,jobs[n-1])
    return data


def pair(a,b):
    return False if False in (a,b) else None if None in (a,b) else True


def compare(cells,stories,start,end):
    summary = {}
    for test in TESTS:
        by_goal = {}
        for p in (start,end):
            by_goal[p] = {g:{s:cells[s,g,p][test] for s in stories} for g in GOALS}
            left,right = (by_goal[p][g] for g in GOALS)
            by_goal[p]["both"] = {s:pair(left[s],right[s]) for s in stories}
        shifts = {g:changes(table,by_goal[end][g]) for g,table in by_goal[start].items()}
        switches = sorted(set(shifts["named"]["losses"]) & set(shifts["any"]["gains"]))
        from_lists = [s for s in shifts["any"]["gains"] if cells[s,"any",start]["multiple"]]
        summary[test] = dict(**shifts,switches=switches,from_lists=from_lists)
    return summary


def summarize(cells,phase,main,baseline):
    policies = sorted({key[2] for key in cells})
    stories = sorted({key[0] for key in cells})
    require(len(stories)==16 and set(cells)==set(product(stories,GOALS,policies)),"Incomplete answer set")
    controls = {}
    for p,ref in REPEATS[phase].items():
        changes_by_test = {}
        for k in (*TESTS,"multiple"):
            changes_by_test[k] = [[s,g] for s,g in product(stories,GOALS)
                                  if cells[s,g,p][k]!=baseline[s,g,ref][k]]
        controls[p] = dict(n=len(stories)*2,different=changes_by_test)
    by_view = {}
    for p in policies:
        row = {}
        passes = {}
        for g in GOALS:
            group = {s:cells[s,g,p] for s in stories}
            lists = [s for s,r in group.items() if r["multiple"]]
            extra = [s for s in lists if group[s]["in_list"]]
            passed = {k:[s for s,r in group.items() if r[k] is True] for k in TESTS}
            require(set(passed["in_list"])==set(passed["cited"])|set(extra),"Wrong list membership")
            passes["disagree_"+g]=passed["cited"]
            row[g] = dict(passed=passed,multiple=lists,added=extra,
                          ungraded=[s for s,r in group.items() if r["cited"] is None])
        passes["goals"] = sorted(set(passes["disagree_any"])&set(passes["disagree_named"]))
        for k,v in passes.items():
            item = main[p][k] if phase=="crowded" else main[k][p]
            require(item["passed"]==v and item["observed"]==16,"Different primary scores")
        by_view[p] = row
    contrasts = {a+"_to_"+b:compare(cells,stories,a,b) for a,b in CONTRASTS[phase]}
    return dict(views=by_view,changes=contrasts,controls=controls)


def build(root,phase):
    data = collect(root,phase)
    original = collect(root,"crowded") if REPEATS[phase] else None
    main = strict_json((root/("readers-"+phase)/"comparison.json").read_text("utf-8"))
    return {m:summarize(cells,phase,main["readers"][m]["views"],original[m] if original else None)
            for m,cells in data.items()}


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    cli.add_argument("--experiment",required=True,choices=tuple(CONTRASTS))
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--out",type=Path)
    action.add_argument("--check",action="store_true")
    args = cli.parse_args()
    results = build(args.reports,args.experiment)
    if args.check:
        path = args.reports/("readers-"+args.experiment)/"claims.json"
        require(strict_json(path.read_text("utf-8"))==results,"Different claim sensitivity")
    else:
        with args.out.open("xb") as f:
            f.write(analyze.safe_payload(canonical(results)+"\n"))
    for m,r in results.items():
        for name,tests in r["changes"].items():
            print(m,name,"named, any, both, switches, earlier lists")
            for key,z in tests.items():
                print(key,[(z[g]["before"],z[g]["after"]) for g in (*GOALS,"both")],
                      len(z["switches"]),len(z["from_lists"]))
