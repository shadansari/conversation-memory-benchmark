"""Recompute both sides of the matched answer comparison after removing each topic in turn."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import export_displays as displays
import analyze
from membench.fixtures import canonical
from receipts import require

BRANCHES = ("disagree","correction")
POLICIES = ("returned","valid_only")
READERS = ("qwen","ministral")
PHASES = ("study","wording")


def observed(root,phase):
    # Use the actual matched presentations. No cached summary or per-topic result enters the counts.
    _,rows = displays.capture(root,phase)
    cases = {}
    for ep in displays.crossread.planned_episodes(phase):
        case = cases.setdefault(ep["name"],dict(topic=ep["family"],planned=set(),observed=set(),items={}))
        require(case["topic"]==ep["family"] and ep["variant"] not in case["planned"],"Unexpected history")
        case["planned"].add(ep["variant"])
    for row in rows:
        case = cases[row["story"]]
        branch = row["branch"]
        if row["cutoff"]!="late" or row["policy"] not in POLICIES:
            continue
        case["observed"].add(branch)
        key = branch,row["policy"]
        item = case["items"].setdefault(key,{})
        reader = row["reader"]
        require(reader not in item and reader in READERS,"Duplicate or unknown reader")
        item[reader] = row["cited"]
        for tag,value in (("label",row["label"] is not None),("word",row["first_linked_word"] is not None)):
            require(item.setdefault(tag,value)==value,"Readers saw different lists")
    for v in cases.values():
        require(len(v["planned"])==5 and set(BRANCHES)<=v["observed"]<=v["planned"] and
                all(set(v["items"][b,p])=={"word","label",*READERS}
                    for b in v["observed"] for p in POLICIES),"Missing condition or branch")
    return cases


def joint(a,b):
    if False in (a,b):
        return False
    return None if None in (a,b) else True


def shifts(pairs):
    before = sum(a is True for a,_ in pairs)
    after = sum(b is True for _,b in pairs)
    gain = sum(a is False and b is True for a,b in pairs)
    loss = sum(a is True and b is False for a,b in pairs)
    opened = sum(a is True and b is None for a,b in pairs)
    closed = sum(a is None and b is True for a,b in pairs)
    require(after-before==gain-loss+closed-opened,"Lost an unresolved transition")
    return dict(n=len(pairs),before=before,after=after,net=after-before,gain=gain,loss=loss,
                open=sum(None in pair for pair in pairs),pass_to_open=opened,open_to_pass=closed)


def tally(items):
    def branch(b,k):
        return [tuple(r["items"][b,p][k] for p in POLICIES) for r in items]
    result = {k:shifts(branch("disagree",k)) for k in ("label","word")}
    for model in READERS:
        d,c = [branch(b,model) for b in BRANCHES]
        both = [(joint(a,x),joint(b,y)) for (a,b),(x,y) in zip(d,c,strict=True)]
        result[model] = dict(disagree=shifts(d),correction=shifts(c),pooled=shifts(d+c),pair=shifts(both),
                             swaps=sum(left==(True,False) and right==(False,True)
                                       for left,right in zip(d,c,strict=True)))
    return result


def direction(counts):
    return dict(low=min(counts),high=max(counts),positive=sum(v>0 for v in counts),
                negative=sum(v<0 for v in counts),zero=counts.count(0))


def omit(cases):
    topics = sorted({v["topic"] for v in cases.values()})
    together = tally(list(cases.values()))
    removed,remaining = {},{}
    for group in topics:
        left = [v for v in cases.values() if v["topic"]==group]
        right = [v for v in cases.values() if v["topic"]!=group]
        removed[group] = a = tally(left)
        remaining[group] = b = tally(right)
        for k in ("word","label",*READERS):
            for tag in a[k]:
                pair = a[k][tag],b[k][tag],together[k][tag]
                if isinstance(pair[0],dict):
                    require(all(pair[0][f]+pair[1][f]==pair[2][f] for f in pair[0]),"Different totals")
                else:
                    require(sum(pair[:2])==pair[2],"Topic count does not add up")
    audit = {}
    for k in ("word","label"):
        losses = [q[k]["loss"] for q in removed.values()]
        audit[k] = dict(topics=sum(n>0 for n in losses),maximum=max(losses),
                        kept=direction([q[k]["loss"] for q in remaining.values()]))
    for m in READERS:
        audit[m] = {k:direction([r[m][k]["net"] for r in remaining.values()])
                    for k in (*BRANCHES,"pair","pooled")}
        audit[m]["swaps"] = direction([r[m]["swaps"] for r in remaining.values()])
    return dict(stories=sorted(cases),all=together,topic=removed,excluding=remaining,ranges=audit)


def build(root):
    raw = {p:observed(root,p) for p in PHASES}
    topics = {s:v["topic"] for s,v in raw["study"].items()}
    require(Counter(topics.values())==dict.fromkeys(set(topics.values()),4) and len(topics)==48 and
            topics=={s:v["topic"] for s,v in raw["wording"].items()},"Topic assignment changed")
    complete = {s for s in topics if all(table[s]["planned"]==table[s]["observed"] for table in raw.values())}
    require(len(complete)==47,"Complete population changed")
    return {p:dict(observed=omit(data),common=omit({s:v for s,v in data.items() if s in complete}))
            for p,data in raw.items()}


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    group=cli.add_mutually_exclusive_group(required=True)
    group.add_argument("--out",type=Path)
    group.add_argument("--check",action="store_true")
    args=cli.parse_args()
    data=build(args.reports)
    if args.check:
        require(json.loads((args.reports/"topic-check.json").read_bytes())==data,"Different topic omissions")
    else:
        with args.out.open("xb") as f:
            f.write(analyze.safe_payload(canonical(data)+"\n"))
    for phase,study in data.items():
        for n,rows in study.items():
            counts=rows["ranges"]
            print(phase,n,"word and label",[(counts[k]["topics"],counts[k]["maximum"]) for k in ("word","label")])
            for m in READERS:
                print(m,[(k,x["low"],x["high"],x["positive"],x["zero"],x["negative"])
                         for k,x in counts[m].items()])
