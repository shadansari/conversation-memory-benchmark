"""Use the original late questions on new graphs with both or neither report opening."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import crossread
import export_displays
import study
import version_cues as cues
from membench.fixtures import canonical,fingerprint
from membench.runner import strict_json
from receipt_order import joint
from receipts import require
from transfer_compare import by_item,changes

VERSIONS = ("both","plain")
BRANCHES = cues.BRANCHES
POLICIES = ("returned","valid_only")
GROUPS = (*BRANCHES,"paired")


def populate(bank,root):
    data,packets,_ = cues.analyze(root/"cues")
    journal.verify(root/"cues",data)
    for ep,records in packets:
        story,version = ep["name"].split(".")
        if version not in VERSIONS:
            continue
        for q,_,docs,gold,layers in study.evidence(ep,records):
            if ep["groups"][q["id"]]!="late":
                continue
            for policy in POLICIES:
                bank.add(layers[policy],docs,gold,"cues",story,ep["variant"],version,q["id"],policy)
    return data["inputs"]["runtime_sha256"]


def inventory(jobs,failed):
    cases = sorted({e["name"].split(".")[0] for e in cues.corpus()})
    absent = set()
    for row in failed:
        story,v = row["story"].split(".")
        if v in VERSIONS:
            absent.add((story,row["branch"],v))
    target = {(*k,p) for k in product(cases,BRANCHES,VERSIONS) if k not in absent for p in POLICIES}
    common = sorted(set(cases)-{x[0] for x in absent})
    source = {(ep["name"],ep["variant"]):ep for ep in cues.corpus()}
    observed = set()
    for job in jobs:
        require(job["occurrences"] and job["args"][0]=="derived","Unsupported display")
        show,codes = crossread.context(*job["args"])
        for r in job["occurrences"]:
            s,b,v,p = k = tuple(r[f] for f in export_displays.KEY)
            require(k in target and k not in observed and r["section"]=="cues", "Duplicate or missing search")
            ep = source[s+"."+v,b]
            a,other = ep["ops"][1:3]
            required = a if a["author"]!=other["author"] else other
            ref = job["gold"]["claims"][0]
            require(show["question"]==ep["ops"][4]["text"] and r["id"]==ep["ops"][4]["id"]
                    and ref["value"]==required["facts"][0]["value"] and
                    ref["proofs"]==[[required["id"]]] and set(codes.values())<={a["id"],other["id"]},
                    "Question or correct source changed")
            observed.add(k)
    require(observed==target and len(cases)==48,"Incorrect coverage")
    return dict(stories=cases,common=common,scheduled=384,presentations=len(observed),
                missing=[list(k) for k in sorted(absent)],calls=len(jobs),
                sha256=fingerprint([(j["token"],j["occurrences"]) for j in jobs]))


def scores(cells,stories):
    """Retain all available comparisons for each history. Compare pairs only on observed histories."""
    results = {}
    population = set(stories)
    for v in VERSIONS:
        groups = {}
        for group in GROUPS:
            branches = BRANCHES if group=="paired" else (group,)
            by_policy = {}
            for p in POLICIES:
                flags = {}
                for s in stories:
                    keys = [(s,b,v,p) for b in branches]
                    if all(k in cells for k in keys):
                        flags[s] = joint(cells[k] for k in keys)
                by_policy[p] = flags
            a,b = by_policy.values()
            require(a.keys()==b.keys(),"Missing one policy only")
            groups[group] = {p:by_item(vals,population) for p,vals in by_policy.items()}
            groups[group]["change"] = changes(a,b)
        results[v] = groups
    return results


def controls(calls,cells,base,original,model,plan):
    out = dict(n=0,changed_input=[],changed_mapping=[],changed_reply_same_input=[],
               changed_grade_same_input=[],changed_grade=[])
    for (s,b,v,p),current in sorted(cells.items()):
        if v!="both":
            continue
        out["n"] += 1
        key = [s,b,p]
        prior = original[s,b,"late",p]
        before,after = base[prior["call"]],calls[current["call"]]
        left,right = [c["readers"][model] for c in (before,after)]
        require(before["target"]["required_source"]==after["target"]["required_source"] and
                before["target"]["answer_key"]==after["target"]["answer_key"] and
                before["display"]["question"]==after["display"]["question"],"Changed control key")
        same = left["input_sha256"]==right["input_sha256"]
        require(same==(before["display"]==after["display"]),"Control inputs disagree")
        if not same:
            out["changed_input"].append(key)
        mapping = before["labels"]==after["labels"]
        if not mapping:
            out["changed_mapping"].append(key)
        changed = prior["cited"]!=current["cited"]
        if changed:
            out["changed_grade"].append(key)
        if same and mapping:
            if crossread.response_digest(left["result"])!=crossread.response_digest(right["result"]):
                out["changed_reply_same_input"].append(key)
            if changed:
                out["changed_grade_same_input"].append(key)
    require(out["n"]==192-2*sum(v=="both" for _,_,v in plan["missing"]),"Controls missing")
    return out


def build(root):
    jobs,_ = crossread.plan(root,"cues")
    source = strict_json((root/"cues/analysis.json").read_text("utf-8"))
    plan = inventory(jobs,source["failed"])
    calls,rows = export_displays.capture(root,"cues")
    base,old = export_displays.capture(root,"study")
    evidence = strict_json((root/"cues/evidence.json").read_text("utf-8"))
    links = {(s,b,v,p):r["label_before" if p=="returned" else "label_after"]
             for s,v,b,r in evidence["rows"] if v in VERSIONS for p in POLICIES}
    readers = {}
    for model in crossread.MODELS:
        def select(data):
            return {tuple(r[k] for k in export_displays.KEY):r for r in data if r["reader"]==model}
        cells = select(rows)
        require(set(cells)==set(links) and len(cells)==plan["presentations"] and
                all((r["label"] is not None)==links[k] and (r["cited"] is not True or links[k])
                    for k,r in cells.items()),"Different available label")
        control = controls(calls,cells,base,select(old),model,plan)
        tests = {k:r["cited"] for k,r in cells.items()}
        folder = root/"readers-cues"/model
        analysis = strict_json((folder/"analysis.json").read_text("utf-8"))
        usage = {k:analysis[k] for k in ("calls","occurrences","seconds","prompt_tokens","completion_tokens")}
        rows_out = [[*k,r["call"],r["cited"]] for k,r in sorted(cells.items())]
        readers[model] = dict(controls=control,scheduled=scores(tests,plan["stories"]),
                              common=scores(tests,plan["common"]),usage=usage,rows=rows_out,
                              formats=dict(Counter(r["status"] for r in cells.values())))
    return dict(plan=plan,readers=readers)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out",type=Path)
    mode.add_argument("--plan",action="store_true")
    mode.add_argument("--check",action="store_true")
    args = cli.parse_args()
    if args.plan:
        jobs,_ = crossread.plan(args.reports,"cues")
        source = strict_json((args.reports/"cues/analysis.json").read_text("utf-8"))
        print(canonical(inventory(jobs,source["failed"])))
        return
    data = build(args.reports)
    if args.check:
        require(data==strict_json((args.reports/"readers-cues/comparison.json").read_text("utf-8")),
                "Different scores after removing introductory sentences")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(data)+"\n"))
    for name,r in data["readers"].items():
        for v,d in r["scheduled"].items():
            print(name,v,[(g,x["change"]["before"],x["change"]["after"]) for g,x in d.items()])


if __name__=="__main__":
    main()
