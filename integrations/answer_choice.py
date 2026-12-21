"""Regrade each latest-report reply against the named author's key as a diagnostic."""
from __future__ import annotations

from itertools import product
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze
import crossread
import export_displays
import one_report
from membench.fixtures import canonical
from membench.runner import strict_json
from membench.scoring import assess
from receipts import require

KINDS = ("latest","earlier","multiple","other","ungraded")


def classify(item,record,now,prior):
    if record["status"]!="scored":
        require(record["cited"] is None,"Unexpected grade")
        return "ungraded"
    response = item["reply"]
    # Test the decoded report IDs and the complete claim, never an R number.
    def accepts(job):
        g = assess(response,job["gold"],job["docs"])
        return g["visible"] and g["citations"]
    current,old = accepts(now),accepts(prior)
    require(current==record["cited"] and not (current and old),"Ambiguous claim or changed primary grade")
    if current:
        return "latest"
    if old:
        return "earlier"
    return "multiple" if len(response["claims"])>1 else "other"


def build(root):
    jobs,_ = crossread.plan(root,"single")
    plan = one_report.inventory(root,jobs)
    by_key = one_report.index(jobs,False)
    calls,rows = export_displays.capture(root,"single")
    data = {}
    for name in crossread.MODELS:
        views = data[name] = {}
        for policy,version in product(one_report.VIEWS,one_report.VERSIONS):
            results = {k:[] for k in KINDS}
            for row in rows:
                if (row["reader"],row["branch"],row["cutoff"],row["policy"])!=(name,"any",version,policy):
                    continue
                story = row["story"]
                job = jobs[row["call"]-1]
                earlier = by_key[story,"named",version,policy]
                require(job is by_key[story,"any",version,policy] and job["docs"]==earlier["docs"],
                        "Unmatched reports")
                result = calls[row["call"]]["readers"][name]["result"]
                results[classify(result,row,job,earlier)].append(story)
            require(sorted(s for group in results.values() for s in group)==plan["stories"],"Missing reply")
            views.setdefault(policy,{})[version] = {k:sorted(a) for k,a in results.items()}
    return data


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out",type=Path)
    mode.add_argument("--check",action="store_true")
    args = cli.parse_args()
    result = build(args.reports)
    if args.check:
        path = args.reports/"readers-single"/"choices.json"
        require(strict_json(path.read_text("utf-8"))==result,"Choice diagnostic differs")
    else:
        with args.out.open("xb") as f:
            f.write(analyze.safe_payload(canonical(result)+"\n"))
    for name,views in result.items():
        for policy,versions in views.items():
            print(name,policy,[[len(row[k]) for k in KINDS] for row in versions.values()])
