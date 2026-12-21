"""Trace the same source across receipt times, positions and numbers in the balanced layout study."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import crossread
import export_displays
import source_layout as layout
from analyze import safe_payload
from date_positions import compare
from membench.fixtures import canonical
from membench.runner import strict_json
from receipt_order import joint
from receipts import require
from transfer_compare import by_item

FACTORS = ("note","header","label")
METRICS = {"citation":"citation_only","exact":"cited"}


def original_controls(earlier,rows,model,cases):
    """Obtain the old input and grades for the 272 intended fresh repetitions."""
    controls = {}
    for r in rows:
        s,t,q,p = [r[k] for k in ("story","cutoff","branch","policy")]
        if r["reader"]!=model or s not in cases or p=="valid_first":
            continue
        if q not in ("any","first" if t=="swapped" else "peer"):
            continue
        call = earlier[r["call"]]
        n,h,l = layout.locate(call["display"],call["labels"])
        key = s,"any" if q=="any" else "named",t,layout.name(n,h,l)
        require(key not in controls, "Duplicate old display")
        controls[key] = call,r
    require(len(controls)==272, "Wrong original control count")
    return controls


def check_control(model,call,r,old,old_row):
    a,b = [c["readers"][model] for c in (call,old)]
    require(all(call[k]==old[k] for k in ("display","labels","target")) and
            a["input_sha256"]==b["input_sha256"] and a["result"]["shown"]==b["result"]["shown"],
            "Different source, key or request on repeat")
    return (crossread.response_digest(a["result"])==crossread.response_digest(b["result"]),
            all(r[k]==old_row[k] for k in METRICS.values()))


def responses(calls,rows,model,controls):
    cells,checks = {},dict(n=0,reply=[],grade=[])
    for r in rows:
        if r["reader"]!=model:
            continue
        key = tuple(r[k] for k in ("story","branch","cutoff","policy"))
        call = calls[r["call"]]
        n,h,l = layout.locate(call["display"],call["labels"])
        require(r["policy"]==layout.name(n,h,l) and r["label"]==l and
                r["first_linked_word"]==r["first_link"]==n and key not in cells,
                "Response is not for the later note in this position")
        if key in controls:
            same,grades = check_control(model,call,r,*controls.pop(key))
            checks["n"] += 1
            if not same:
                checks["reply"].append(list(key))
            if not grades:
                checks["grade"].append(list(key))
        require((r["status"]!="scored") == (r["cited"] is None) == (r["citation_only"] is None)
                and (r["cited"] is not True or r["citation_only"] is True),"Unexpected grade")
        cells[key] = dict(call=r["call"],choice=r.get("chosen"),status=r["status"],
                          citation=r["citation_only"],exact=r["cited"])
    require(len(cells)==1088 and checks["n"]==272 and not controls,"Missing control observations")
    return cells,checks


def contrasts(scores,cases,q,factor):
    """For each source, hold two factors fixed. Each situation has eight pairs."""
    index = FACTORS.index(factor)
    levels = layout.LABELS if factor=="label" else layout.PLACES
    fixed = [cell for cell in layout.LAYOUTS if cell[index]==levels[0]]
    blocks = {}
    for t,x in product(layout.DATES,fixed):
        y = list(x)
        y[index] = levels[1]
        a,b = [layout.name(*k) for k in (x,y)]
        blocks[t+"-"+a] = compare(*({s:scores[s,q,t,p] for s in cases} for p in (a,b)))
    require(len(blocks)==8, "Missing contrast")
    summary = {k:sum(v[k] for v in blocks.values()) for k in ("before","after","scoreable","n")}
    for key in ("gains","losses","ungraded"):
        summary[key] = sum(len(b[key]) for b in blocks.values())
    directions = {name:[] for name in ("gain","loss","tie","open")}
    affected = {name:set() for name in ("gains","losses","ungraded")}
    for b in blocks.values():
        for k in affected:
            affected[k].update(b[k])
    for s in sorted(cases):
        delta = sum((s in v["gains"])-(s in v["losses"]) for v in blocks.values())
        key = ("open" if s in affected["ungraded"] else
               ("gain" if delta>0 else "loss" if delta<0 else "tie"))
        directions[key].append(s)
    affected["changed"] = affected["gains"] | affected["losses"]
    return dict(pairs=blocks,summary=summary,directions=directions,
                affected={k:sorted(v) for k,v in affected.items()})


def summarize(scores,cases):
    require(set(scores)==set(product(cases,layout.GOALS,layout.DATES,[layout.name(*c) for c in layout.LAYOUTS])),
            "Missing assignment")
    tests = {q:{f:contrasts(scores,cases,q,f) for f in FACTORS} for q in layout.GOALS}
    all_results = {}
    for goal in (*layout.GOALS,"both"):
        goals = layout.GOALS if goal=="both" else [goal]
        flags = {s:joint(scores[s,q,t,layout.name(*c)] for q,t,c in product(goals,layout.DATES,layout.LAYOUTS))
                 for s in cases}
        all_results[goal] = by_item(flags,cases)
    for q in layout.GOALS:
        require(len({v["summary"]["before"]+v["summary"]["after"] for v in tests[q].values()})==1,
                "Different totals across pairings")
    return dict(tests=tests,all=all_results)


def build(root):
    jobs,_ = crossread.plan(root,"layout")
    plan = layout.inventory(root,jobs)
    earlier,base = export_displays.capture(root,"receipt-study")
    calls,rows = export_displays.capture(root,"layout")
    folder = root/"readers-layout"
    readers = {}
    cases = plan["stories"]
    for m in crossread.MODELS:
        controls = original_controls(earlier,base,m,cases)
        cells,checks = responses(calls,rows,m,controls)
        summary = {k:summarize({c:v[k] for c,v in cells.items()},cases) for k in METRICS}
        analysis = strict_json((folder/m/"analysis.json").read_text("utf-8"))
        usage = {k:analysis[k] for k in ("calls","distinct_inputs","occurrences","seconds",
                                         "prompt_tokens","completion_tokens")}
        require(usage["calls"]==usage["distinct_inputs"]==usage["occurrences"]==plan["calls"],"Call accounting")
        values = [dict(zip(export_displays.KEY,k,strict=True),**v) for k,v in sorted(cells.items())]
        readers[m] = dict(**summary,controls=checks,usage=usage,rows=values,
                          formats=dict(Counter(v["status"] for v in cells.values())))
    return dict(plan=plan,readers=readers)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out",type=Path)
    mode.add_argument("--check",action="store_true")
    args = cli.parse_args()
    data = build(args.reports)
    if args.check:
        file = args.reports/"readers-layout/comparison.json"
        require(strict_json(file.read_text("utf-8"))==data,"Different comparisons")
    else:
        with args.out.open("xb") as f:
            f.write(safe_payload(canonical(data)+"\n"))
    for m,r in data["readers"].items():
        print(m,r["formats"],r["citation"]["tests"]["any"]["note"]["summary"])


if __name__=="__main__":
    main()
