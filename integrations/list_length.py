"""Check exactly when two selectors present identical evidence as a result limit varies."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze
import check_stalebench as rules
import crowded
import study
from membench.fixtures import canonical, fingerprint, public
from membench.runner import strict_json
from membench.trace import contains
from reader import context
from receipts import require

LIMITS = range(1,11)


def measure(args, value, source):
    payload,mapping = context(*args)
    label = next((k for k,v in mapping.items() if v==source),None)
    supports = [n for n,h in enumerate(payload["evidence"],1)
                if label in h["reports"] and contains(h["text"],value)]
    require(not supports or label, "Unlinked support")
    return dict(word=bool(supports),label=bool(label),n=len(payload["evidence"]),
                presentation=fingerprint([payload,mapping]))


def inspect(ep, q, row, docs, gold, upstream=None):
    hits = row["hits"]
    claim, = gold["claims"]
    (source,), = claim["proofs"]
    choices = rules.selectors(hits)
    if upstream:
        require(choices==upstream(hits[:]),"Different released selector")
    ordered = {p:choices[x] for p,x in rules.ARMS.items()}
    n = len(hits)
    a = len(ordered["valid_only"])
    require(n<=10 and ordered["valid_first"][:a]==ordered["valid_only"],"Active prefix differs")
    curve = {}
    for k in LIMITS:
        selections = {p:v[:k] for p,v in ordered.items()}
        predicted = k<=a or a==n
        frames = {p:measure(("derived",public(q),public(ep["ops"][0]),docs,x),claim["value"],source)
                  for p,x in selections.items()}
        same_hits = selections["valid_first"]==selections["valid_only"]
        same_input = frames["valid_first"]["presentation"]==frames["valid_only"]["presentation"]
        require(predicted==same_hits==same_input and
                frames["valid_first"]["n"]-frames["valid_only"]["n"]==min(n-a,max(k-a,0)),
                "Cutoff equivalence failed")
        curve[str(k)] = dict(equal=same_input,**{p:{f:x[f] for f in ("word","label")} for p,x in frames.items()})
    require(all(curve["10"]["returned"][v]==curve["10"]["valid_first"][v] for v in ("word","label")),
            "Loss with a complete list")
    return dict(story=ep["name"],branch=ep["variant"],query=q["id"],n=n,active=a,curve=curve)


def summarize(rows):
    require(len({r["query"] for r in rows})==len(rows), "Duplicate search")
    counts = {}
    for n in LIMITS:
        k = str(n)
        points = [r["curve"][k] for r in rows]
        totals = {p:{f:sum(u[p][f] for u in points) for f in ("word","label")} for p in rules.ARMS}
        counts[k] = dict(equal=sum(u["equal"] for u in points),**totals)
    histogram = lambda key: dict(sorted(Counter(str(r[key]) for r in rows).items()))
    return dict(n=len(rows),size=histogram("n"),active=histogram("active"),counts=counts)


def build(root,upstream=None):
    studies = {}
    for phase,module in (("study",study),("crowded",crowded)):
        report,packets,_ = module.analyze(root/phase)
        analyze.verify(root/phase,report)
        entries = []
        for ep,records in packets:
            if phase=="study" and ep["variant"]!="disagree":
                continue
            for q,row,docs,gold,_ in module.evidence(ep,records):
                goal = ep["groups"][q["id"]]
                if phase=="study":
                    if goal!="late":
                        continue
                    goal = "named"
                cell = inspect(ep,q,row,docs,gold,upstream)
                entries.append(dict(goal=goal,**cell))
        groups = {g:summarize([r for r in entries if r["goal"]==g and r["branch"]=="disagree"])
                  for g in sorted({e["goal"] for e in entries})}
        studies[phase] = dict(schedule=report["inputs"]["episode_sha256"],
                              all=summarize(entries),disagree=groups,rows=entries)
    require(studies["study"]["all"]["n"]==48 and studies["crowded"]["all"]["n"]==128 and
            all(x["n"]==16 for x in studies["crowded"]["disagree"].values()), "Incomplete extension")
    return dict(revision=rules.REVISION,**studies)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    cli.add_argument("--upstream",type=Path)
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--out",type=Path)
    action.add_argument("--check",action="store_true")
    args = cli.parse_args()
    data = build(args.reports,rules.upstream(args.upstream) if args.upstream else None)
    if args.check:
        require(data==strict_json((args.reports/"list-length.json").read_text("utf-8")), "Different depth curve")
    else:
        with args.out.open("xb") as f:
            f.write(analyze.safe_payload(canonical(data)+"\n"))
    for name in ("study","crowded"):
        print(name,"equal inputs", [x["equal"] for x in data[name]["all"]["counts"].values()])
        for g,table in data[name]["disagree"].items():
            print(g,"linked words, active first", [x["valid_first"]["word"] for x in table["counts"].values()])


if __name__=="__main__":
    main()
