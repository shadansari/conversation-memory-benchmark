"""Check whether short noncanonical values change the reported late contrasts."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import argparse
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import crossread
import reader_matrix
from attribution import POLICIES
from membench.fixtures import canonical
from membench.runner import strict_json
from membench.scoring import assess
from membench.trace import contains, norm
from receipts import require, load_records
from transfer_compare import changes

LEVELS = ("exact","article","term")
CORE = ("disagree","correction")
GROUPS = {"disagree":CORE[:1],"correction":CORE[1:],"pair":CORE}


def values(reply,expected,alternative):
    """These screens are applied only to a single well-formed claim."""
    answer,goal = norm(reply),norm(expected)
    exact = answer==goal
    article = exact or re.sub(r"^(?:a|an|the) ","",answer,count=1)==goal
    term = exact or (contains(answer,goal) and not contains(answer,alternative))
    return dict(exact=exact,article=article,term=term)


def grade(cell, result, job, other):
    original = cell["cited"]
    status = dict.fromkeys(LEVELS,original)
    if original is None:
        return status,None
    response = result["reply"]
    if response["action"]!="answer" or len(response["claims"])!=1:
        require(original is False, "Unexpected pass")
        return status,None
    key,docs = job["gold"],job["docs"]
    claim, = response["claims"]
    expected = key["claims"][0]["value"]
    accepted = values(claim["value"],expected,other)
    # Test all other conditions with the original scorer and an exact value in a copy.
    shadow = dict(response,claims=[dict(claim,value=expected)])
    test = assess(shadow,key,docs)
    possible = test["visible"] is True and test["citations"] is True
    status = {k:possible and v for k,v in accepted.items()}
    require(status["exact"] is original, "Exact grade differs")
    extra = [k for k,v in status.items() if v and not original]
    marker = None if not extra else dict(call=cell["call"],value=claim["value"],expected=expected,
                                       alternative=other,added=extra)
    return status,marker


def aggregate(scores, stories, level):
    results = {}
    for label,branches in GROUPS.items():
        observed = [s for s in stories if all((s,b,"returned") in scores for b in branches)]
        by_policy = {}
        for p in POLICIES:
            by_policy[p] = {s:reader_matrix.group_pass([scores[s,b,p] for b in branches],level)
                            for s in observed}
        successes = {p:sorted(s for s,v in items.items() if v is True) for p,items in by_policy.items()}
        open_cases = {p:sorted(s for s,v in items.items() if v is None) for p,items in by_policy.items()}
        pair = changes(by_policy["returned"],by_policy["valid_only"])
        results[label] = dict(passed=successes,unresolved=open_cases,comparison=pair,
                              missing=sorted(set(stories)-set(observed)))
    common = results["pair"]["comparison"]["common"]
    swaps = set(results["disagree"]["comparison"]["losses"]) & set(results["correction"]["comparison"]["gains"])
    delta = {}
    for p in ("returned","valid_only"):
        delta[p] = sum(scores[s,b,p][level] is True for s in common for b in CORE)
    movement = defaultdict(int)
    for s in common:
        for b in CORE:
            old,new = [scores[s,b,p][level] for p in ("returned","valid_only")]
            outcome = "unknown" if None in (old,new) else "gain" if new and not old else (
                      "loss" if old and not new else "retained" if old else "miss")
            movement[outcome]+=1
    counts = {k:movement[k] for k in ("retained","miss","gain","loss","unknown")}
    require(sum(counts.values())==2*len(common),"Wrong pooled count")
    results["both_branches"] = dict(n=len(common),**delta,**counts,exchanges=sorted(swaps))
    return results


def build(root, phase):
    jobs,binary = crossread.plan(root,phase)
    schedule = crossread.planned_episodes(phase)
    stories = sorted({e["name"] for e in schedule})
    folder = root/("readers-"+phase)
    proof = strict_json((folder/"proofs.json").read_bytes().decode("utf-8"))
    require(proof["study"]==phase, "Wrong proof record")
    readers = {}
    for name in crossread.MODELS:
        cells,_ = reader_matrix.read(root,phase,name,schedule,jobs,binary)
        records = load_records(folder/name,"answers")
        triples,added = {},[]
        for ep in schedule:
            s,b = ep["name"],ep["variant"]
            if b not in CORE or (s,b,"late","returned") not in cells:
                continue
            other = ep["ops"][2 if b=="disagree" else 1]["facts"][0]["value"]
            for p in POLICIES:
                cell = cells[s,b,"late",p]
                idx = cell["call"]-1
                status,marker = grade(cell,records[idx]["result"],jobs[idx],other)
                triples[s,b,p] = status
                if marker:
                    added.append(dict(story=s,branch=b,policy=p,**marker))
        data = {level:aggregate(triples,stories,level) for level in LEVELS}
        for test in GROUPS:
            check = proof["readers"][name]["tests"][test]
            exact = data["exact"][test]
            require(exact["missing"]==check["missing"] and
                    all(len(exact["passed"][p])==check["policies"][p]["strict"] for p in POLICIES) and
                    exact["comparison"]["matrix"]==check["changes"]["strict"]["matrix"],
                    "Original outcomes changed")
            for level in LEVELS[1:]:
                variant = data[level][test]
                require(all(set(exact["passed"][p])<=set(variant["passed"][p]) for p in POLICIES),
                        "Relaxation removed passes")
                if test in CORE:
                    require(variant["unresolved"]==exact["unresolved"],"Different ungraded response")
        readers[name] = dict(criteria=data,added=added)
    return dict(study=phase,readers=readers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment",required=True,choices=tuple(crossread.STUDIES))
    parser.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--out",type=Path)
    action.add_argument("--check",action="store_true")
    args = parser.parse_args()
    result = build(args.reports,args.experiment)
    if args.check:
        path = args.reports/("readers-"+args.experiment)/"values.json"
        require(strict_json(path.read_text("utf-8"))==result, "Value audit changed")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(result)+"\n"))
    for model,row in result["readers"].items():
        for key,data in row["criteria"].items():
            counts = data["both_branches"]
            print(model,key,{k:v for k,v in counts.items() if k!="exchanges"},
                  [data[part]["comparison"]["after"] for part in GROUPS],len(counts["exchanges"]))
        print("New passes",len(row["added"]),sorted({(r["value"],r["expected"]) for r in row["added"]}))


if __name__=="__main__":
    main()
