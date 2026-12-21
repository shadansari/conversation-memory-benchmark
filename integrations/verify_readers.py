"""Recount the 48 late pairs without importing the experiment, grader or table generators."""
import argparse
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_primary import ROOT, correct, design, valid

BRANCHES = ("disagree","correction")
VIEWS = ("returned","valid_first","valid_only","full")


def raw(path):
    with gzip.open(path) as stream:
        yield from map(json.loads,stream)


def targets(experiment="study"):
    key = design()
    rows = raw(ROOT/"reports"/experiment/"graphiti.jsonl.gz")
    seen = {s:set() for s in key}
    expected = {}
    for _,one,two,_,late in zip(*([rows]*5),strict=True):
        story,branch = late["story"],late["variant"]
        if branch in seen[story]:
            raise ValueError("Duplicate graph")
        seen[story].add(branch)
        if branch not in BRANCHES:
            continue
        owner,a,b = key[story]
        source,value = (one["id"],a) if branch=="disagree" else (two["id"],b)
        for view in VIEWS:
            hits = late["hits"]
            if view == "valid_only":
                hits = [h for h in hits if valid(h)]
            shown = [m["id"] for m in (one,two)
                     if view == "full" or any(m["id"] in h["sources"] for h in hits)]
            expected[story,branch,view] = (late["id"],shown,value,owner,source)
    if len(expected)!=48*len(BRANCHES)*len(VIEWS):
        raise ValueError("Missing case")
    all_five = {"agree","other_event","own_other",*BRANCHES}
    return set(key),expected,{s for s,v in seen.items() if v==all_five}


def recount(model,complete=False,experiment="study"):
    scheduled,expected,all_five = targets(experiment)
    key = all_five if complete else scheduled
    folder = ROOT/"reports"/("readers-"+experiment)/model
    answers = list(raw(folder/"answers.jsonl.gz"))
    links = json.loads((folder/"analysis.json").read_bytes())["rows"]
    results = {}
    for link in links:
        s,b,p = (link[k] for k in ("story","branch","policy"))
        if b not in BRANCHES or p not in VIEWS or link["cutoff"]!="late":
            continue
        # Read only the occurrence-to-call mapping. Compute expected source and value independently.
        question,shown,value,owner,source = expected[s,b,p]
        item = answers[link["call"]-1]["result"]
        if ((s,b,p) in results or link["id"]!=question or item["shown"]!=shown
                or item["call"]!=link["call"]):
            raise ValueError("Check call linkage or displayed labels")
        reply = item.get("reply",{})
        passed = correct(reply,value,owner,source)
        if passed and source not in shown:
            raise ValueError("Unknown citation label")
        results[s,b,p] = passed
    if results.keys()!=expected.keys():
        raise ValueError("Missing response")
    passes = {p:{s for s in key if all(results[s,b,p] for b in BRANCHES)} for p in VIEWS}
    return {p:dict(n=len(key),disagree=sum(results[s,"disagree",p] for s in key),
                   correction=sum(results[s,"correction",p] for s in key),
                   pairs=sorted(passes[p]), count=len(passes[p])) for p in VIEWS}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--experiment",choices=("study","wording"),default="study")
    cli.add_argument("--complete",action="store_true",help="require all five successful graphs")
    cli.add_argument("--brief",action="store_true",help="omit lists of case names")
    args = cli.parse_args()
    result = {m:recount(m,args.complete,args.experiment) for m in ("qwen","ministral")}
    if args.brief:
        for table in result.values():
            for row in table.values():
                del row["pairs"]
    print(json.dumps(result,indent=2,sort_keys=True))
