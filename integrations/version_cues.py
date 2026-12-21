"""Remove the two introductory sentences independently, keeping original operations and keys."""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from itertools import permutations,product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import attempts
import attribution
import host
import study
import writer_check as writer
from diagnostics import resources
from membench.fixtures import canonical, fingerprint, public
from membench.oracle import keys
from membench.runner import strict_json
from receipts import load_records, require

BRANCHES = ("disagree","correction")
OPENINGS = ("This is my initial report. ","This is my final report. ")
KEEP = {"both":(True,True),"initial":(True,False),"final":(False,True),"plain":(False,False)}
CONDITIONS = tuple(product(KEEP,BRANCHES))
FIRST_ROW = (0,1,7,2,6,3,5,4)


def change(original,version):
    ep = deepcopy(original)
    # Only the journal gets a distinct story identifier. All operation IDs stay fixed.
    ep["name"] += "."+version
    for msg,prefix,keep in zip(ep["ops"][1:3],OPENINGS,KEEP[version],strict=True):
        require(msg["text"].startswith(prefix),"Expected the original opening")
        if not keep:
            msg["text"] = msg["text"][len(prefix):]
    require(keys(ep)==keys(original),"Changed key")
    return ep


def check(original,ep):
    story,version = ep["name"].split(".")
    restored = deepcopy(ep)
    restored["name"] = story
    for msg,prefix,keep in zip(restored["ops"][1:3],OPENINGS,KEEP[version],strict=True):
        if not keep:
            msg["text"] = prefix+msg["text"]
    require(canonical(restored)==canonical(original),"Changed something besides a report opening")


def corpus():
    cases = {}
    for ep in attribution.corpus():
        if ep["variant"] in BRANCHES:
            cases.setdefault(ep["name"],{})[ep["variant"]] = ep
    episodes,positions,following = [],Counter(),Counter()
    for i,group in enumerate(cases.values()):
        order = [CONDITIONS[(i+k)%8] for k in FIRST_ROW]
        positions.update(enumerate(order))
        following.update(zip(order,order[1:]))
        block = {}
        for version,branch in order:
            item = change(group[branch],version)
            check(group[branch],item)
            block[version,branch] = [public(op) for op in item["ops"]]
            episodes.append(item)
        for version in KEEP:
            a,b = [block[version,k] for k in BRANCHES]
            require(a[:2]==b[:2] and a[2]["author"]!=b[2]["author"] and
                    dict(a[2],author=b[2]["author"])==b[2] and
                    [q["text"] for q in a[3:]]==[q["text"] for q in b[3:]],
                    "Different public reports or questions between senders")
    require(len(cases)==48 and len(episodes)==384 and
            positions==Counter({k:6 for k in product(range(8),CONDITIONS)}) and
            following==Counter({k:6 for k in permutations(CONDITIONS,2)}),
            "Position or preceding treatment imbalance")
    return episodes


def design(episodes):
    return dict(study.design(episodes),experiment="attribution-report-openings",reader_calls=0,
                controller="version_cues/1",weights_sha256=writer.WEIGHTS[writer.BASE],
                schedule_sha256=host.digest(HERE/"version_cues.py"))


def analyze(folder):
    spec = strict_json((folder/"run.json").read_text("utf-8"))
    episodes = corpus()
    expected = design(episodes)
    require(set(spec)==set(expected)|{"runtime_sha256","collection"} and
            all(spec[k]==v for k,v in expected.items()),"Different version schedule")
    calls = load_records(folder,"calls")
    require(len(calls)==int((folder/"finished").read_text("utf-8")),"Missing calls")
    kept = attempts.observed(spec,episodes,calls)
    packets = writer.replay(kept,load_records(folder,"graphiti"),calls)
    groups = {v:[] for v in KEEP}
    for ep,records in packets:
        name,version = ep["name"].split(".")
        groups[version].append(dict(writer.diagnostics(ep,records),story=name))
    summary = {v:writer.summarize(rows) for v,rows in groups.items()}
    return dict(inputs=spec,partial=False,calls=len(calls),resources=resources("graphiti",packets,calls),
                errors=sum("error" in c for c in calls),rows=groups,summary=summary,
                planned=len(episodes),completed=len(kept),failed=attempts.missing(spec)),packets,calls


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--plan",action="store_true")
    cli.add_argument("--out",type=Path,default=HERE.parent/"reports/cues")
    args = cli.parse_args()
    if args.plan:
        episodes = corpus()
        print("Planned",len(episodes),"graphs",fingerprint(episodes))
    else:
        data,_,_ = analyze(args.out)
        journal.verify(args.out,data)
        print("Scheduled",data["planned"],"completed",data["completed"],"failed",len(data["failed"]))


if __name__=="__main__":
    main()
