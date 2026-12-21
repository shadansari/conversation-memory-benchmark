"""Test if offering all returned notes in the prioritized order restores cited answers."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import citation_limit
import crossread
import crowded
import crowded_compare
import list_length
import reader_audit
import reader_matrix
from membench.fixtures import canonical,fingerprint
from membench.runner import strict_json
from reader import context
from receipts import load_records,require
from transfer_compare import changes,by_item

VIEWS = ("five","all_first","all_only","returned")
CONTROL = {"five":"valid_first","returned":"ten"}
COMPARISONS = (("five","all_first"),("all_only","all_first"),("returned","all_first"),
               ("five","all_only"),("returned","all_only"))


def populate(bank,root):
    # The earlier schedule contains all questions and hit lists. Only the inputs are needed here.
    jobs,binary = crossread.plan(root,"crowded")
    seen = set()
    for job in jobs:
        for r in job["occurrences"]:
            if r["policy"]!="ten":
                continue
            path,op,reset,docs,hits = job["args"]
            require(path=="derived" and r["id"] not in seen and 8<=len(hits)<=10, "Changed collection")
            seen.add(r["id"])
            h = crowded.bridge.selectors(hits)
            orders = (h["valid_first"][:5],h["valid_first"],h["valid_only"],hits)
            require(orders[0]==orders[2][:5],"Five-hit condition differs")
            for p,items in zip(VIEWS,orders,strict=True):
                args = path,op,reset,docs,items
                bank.add(args,docs,job["gold"],"depth",r["story"],r["branch"],r["cutoff"],r["id"],p)
    require(len(seen)==128,"Missing fixed search")
    return binary


def inventory(root,jobs):
    curve = strict_json((root/"list-length.json").read_text("utf-8"))
    require(curve==list_length.build(root), "Different source curves")
    rows = {r["query"]:r for r in curve["crowded"]["rows"]}
    source = {"five":"valid_first","all_first":"valid_first","all_only":"valid_only","returned":"returned"}
    index = {}
    for job in jobs:
        claim, = job["gold"]["claims"]
        (rid,), = claim["proofs"]
        display = list_length.measure(job["args"],claim["value"],rid)
        labels = context(*job["args"])[1]
        for r in job["occurrences"]:
            q,p = key = r["id"],r["policy"]
            record = rows[q]
            n = (5 if p=="five" else record["active"] if p=="all_only" else record["n"])
            k = "5" if p=="five" else "10"
            expected = record["curve"][k][source[p]]
            require(key not in index and display["n"]==n and
                    (r["story"],r["branch"],r["cutoff"])==(record["story"],record["branch"],record["goal"]) and
                    all(display[k]==v for k,v in expected.items()),"Wrong selector, length or question")
            index[key] = dict(word=display["word"],label=display["label"],mapping=labels,n=n,
                              token=job["token"])
    missing,displaced,absent = [],[],[]
    require(len(index)==4*128,"Incomplete depth design")
    for q,row in rows.items():
        five,first,only,base = (index[q,p] for p in VIEWS)
        require(base["mapping"]==first["mapping"] and first["word"]==base["word"] and
                first["label"]==base["label"] and (first["token"]==only["token"])==
                row["curve"]["10"]["equal"], "Full ranking changed labels or evidence")
        if row["branch"]=="disagree" and row["goal"]=="named":
            initial = row["curve"]["5"]["returned"]["word"]
            if not initial:
                missing.append(row["story"])
            if initial and not five["word"]:
                displaced.append(row["story"])
            if not five["label"]:
                absent.append(row["story"])
    plan = [(x["token"],x["occurrences"]) for x in jobs]
    require(not missing and set(absent)<=set(displaced) and len(displaced)==10 and len(absent)==9,
            "The observed retrieval subsets changed")
    return dict(calls=len(jobs),occurrences=len(index),queries=len(rows),sha256=fingerprint(plan),
                displaced=sorted(displaced),missing_label=sorted(absent),
                different_labels=sum(index[q,"five"]["mapping"]!=index[q,"all_first"]["mapping"] for q in rows),
                relabeled=sum(any(index[q,"all_first"]["mapping"].get(k)!=v
                                  for k,v in index[q,"five"]["mapping"].items()) for q in rows))


def read(root,jobs,name,binary,previous):
    folder = root/"readers-depth"/name
    result = crossread.analyze(jobs,crossread.MODELS[name],folder,binary)
    crossread.policies.verify(folder,result)
    answers = load_records(folder,"answers")
    cells = {}
    checks = {p:dict(n=0,grade=[],response=[]) for p in CONTROL}
    for row in result["rows"]:
        s,b,g,p = key = row["story"],row["branch"],row["cutoff"],row["policy"]
        j = row["call"]-1
        status = reader_audit.format_status(answers[j]["result"])
        require(key not in cells and row["section"]=="depth" and row["answerable"] and
                (status=="scored")== (row["visible"] is not None), "Invalid answer")
        cell = dict(row,cited=reader_audit.joint_grade([row]),format=status,prompt=jobs[j]["token"])
        if p in CONTROL:
            old = previous[s,b,g,CONTROL[p]]
            require(cell["prompt"]==old["prompt"], "Repeat with different input")
            checks[p]["n"]+=1
            for label,fields in (("grade",("visible","proof","cited")),("response",("response",))):
                if any(old[k]!=cell[k] for k in fields):
                    checks[p][label].append(row["id"])
        cells[key] = cell
    require(len(cells)==512 and all(t["n"]==128 for t in checks.values()), "Incomplete controls")
    usage = {k:result[k] for k in ("model","sha256","runtime_sha256","calls","occurrences",
                                  "seconds","prompt_tokens","completion_tokens")}
    usage["format"] = dict(Counter(reader_audit.format_status(r["result"]) for r in answers))
    return cells,dict(usage=usage,controls=checks)


def summarize(cells,layout):
    views,paired = {},{}
    for label,tests in layout.items():
        row = {p:reader_matrix.rollup(cells,tests,p) for p in VIEWS}
        views[label] = {p:by_item(t,set(tests)) for p,t in row.items()}
        shifts = {}
        for a,b in COMPARISONS:
            table = changes(row[a],row[b])
            require(not table["left_only"] and not table["right_only"] and
                    len(tests)==table["n"],"Missing paired observation")
            table["open"] = [s for s in table["common"] if None in (row[a][s],row[b][s])]
            unchanged = [s for s in table["common"] if all(
                cells[s,arm,g,a]["prompt"]==cells[s,arm,g,b]["prompt"] for arm,g in tests[s])]
            require(all(row[a][s]==row[b][s] for s in unchanged), "Reused answer changed")
            table["unchanged_inputs"] = unchanged
            shifts[a+"_to_"+b] = table
        paired[label] = shifts
    return dict(views=views,changes=paired)


def build(root,jobs,binary,plan):
    layout = crowded_compare.groups(crowded.corpus())
    tests = layout["disagree_named"]
    for key in ("displaced","missing_label"):
        layout[key] = {s:tests[s] for s in plan[key]}
    original,executable = crossread.plan(root,"crowded")
    require(executable==binary, "Runtime mismatch")
    ref = citation_limit.index(original,"crowded")
    targets = citation_limit.index(jobs,"depth")
    cells,readers = {},{}
    for name in crossread.MODELS:
        previous,_ = crowded_compare.read(root,name,original,binary,ref)
        cells[name],readers[name] = read(root,jobs,name,binary,previous)
        readers[name].update(summarize(cells[name],layout))
    limits = {p:{k:citation_limit.group(targets,cells,v,p) for k,v in layout.items()} for p in VIEWS}
    for p,tests in limits.items():
        for k,entry in tests.items():
            for m in crossread.MODELS:
                a = readers[m]["views"][k][p]
                require(len(a["passed"])==entry["readers"][m]["passed"] and
                        entry["scheduled"]==entry["observed"]==a["observed"], "Different reader totals")
    return dict(plan=plan,readers=readers,limits=limits)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--plan",action="store_true")
    action.add_argument("--out",type=Path)
    action.add_argument("--check",action="store_true")
    args = cli.parse_args()
    jobs,binary = crossread.plan(args.reports,"depth")
    plan = inventory(args.reports,jobs)
    if args.plan:
        print(canonical(plan))
        return
    data = build(args.reports,jobs,binary,plan)
    if args.check:
        file = args.reports/"readers-depth/comparison.json"
        require(strict_json(file.read_text("utf-8"))==data,"Different reader comparison")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(data)+"\n"))
    print("Order",VIEWS)
    for name,r in data["readers"].items():
        print(name,r["controls"])
        for group in ("disagree_named","displaced","missing_label","disagree_any","correction_named","goals","pair","all"):
            print(group,[len(r["views"][group][p]["passed"]) for p in VIEWS])


if __name__=="__main__":
    main()
