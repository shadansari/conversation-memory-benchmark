"""Search each question in its own right, then cap the three StaleBench selections at five."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import attempts
import check_stalebench as bridge
import evidence_path
import study
from attribution import select_originals
from crowded_cases import BRANCHES, GOALS, corpus
from host import MODEL, digest
from membench.fixtures import fingerprint, public, iso
from membench.oracle import keys
from membench.runner import strict_json
from membench.scoring import assess
from reader import context
from receipts import load_records, replay_engine, require
from writer_check import normalized

VIEWS = (*bridge.ARMS,"ten","linked","full")
DEPTHS = (1,5,10)


def design(episodes):
    files = ("host.py","harness.py","reader.py","store.py","crowded_cases.py","crowded_cases.json")
    return dict(experiment="same-day-eight-reports",engines=["graphiti"],model=MODEL,layers="all",
                episode_sha256=fingerprint(episodes),worker_sha256={f:digest(HERE/f) for f in files},
                episodes=[[e["name"],e["variant"]] for e in episodes],rules=bridge.REVISION,
                presentations=list(VIEWS),depths=list(DEPTHS))


def evidence(ep, records):
    docs = {d["id"]:public(d) for d in ep["ops"] if d["op"] == "put"}
    gold = keys(ep)
    for q, row in zip(ep["ops"],records,strict=True):
        if q["op"] != "query":
            continue
        require(list(docs) == row["scope"] == gold[q["id"]]["allowed"] and len(docs) == 8,
                "Unexpected audience or missing source")
        args = public(q), public(ep["ops"][0]), docs
        hits = row["hits"]
        lists = bridge.selectors(hits)
        views = {arm:("derived", *args, lists[key][:5]) for arm,key in bridge.ARMS.items()}
        views.update(ten=("derived",*args,hits),
                     linked=("originals",*args,hits[:5]),
                     full=("full",*args,[]))
        require(tuple(views) == VIEWS,"Wrong depth comparison")
        yield q,row,docs,gold[q["id"]],views


def rank(hits, source):
    return dict(literal=bridge.rank(hits,source),
                label=next((i for i,h in enumerate(hits,1) if source["id"] in h["sources"]),None))


def inspect(ep, records):
    i,j = ep["earlier"],ep["changed"]
    first, second = ep["ops"][i],ep["ops"][j]
    result = dict(story=ep["name"],topic=ep["family"],branch=ep["variant"],earlier=i,changed=j)
    stages = {}
    for name,pos in (("initial",i),("before",j-1),("after",j),("final",8)):
        snap = records[pos]["snapshot"]
        stages[name] = dict(n=len(snap),digest=normalized(snap),**{
            tag:{k:v for k,v in evidence_path.availability(snap,op["id"],op["facts"][0]["value"],
                                                            op["author"]).items() if k!="units"}
            for tag,op in (("earlier",first),("changed",second))})
    result["stages"] = stages
    for q,row,docs,gold,views in evidence(ep,records):
        goal = ep["groups"][q["id"]]
        claim, = gold["claims"]
        (source,), = claim["proofs"]
        require(source in (first["id"],second["id"]),"Unexpected source")
        target = "earlier" if source == first["id"] else "changed"
        hits = row["hits"]
        ranks = {}
        for arm, key in bridge.ARMS.items():
            selected = bridge.selectors(hits)[key]
            ranks[arm] = dict(n=len(selected),earlier=rank(selected,first),changed=rank(selected,second))
        screens = {}
        for policy, args in views.items():
            payload, mapping = context(*args)
            literal = study.support(args,gold,docs)["direct"]
            has_label = source in mapping.values()
            require(not literal or has_label,"Literal without source")
            if policy in bridge.ARMS or policy == "ten":
                stat = ranks["returned" if policy == "ten" else policy][target]
                k = 10 if policy == "ten" else 5
                require(literal == ((stat["literal"] or 11) <= k) and has_label == ((stat["label"] or 11) <= k),
                        "Rank and rendered evidence disagree")
            screens[policy] = dict(depth=len(payload["evidence"]),literal=literal,label=has_label,
                                   presentation=fingerprint([payload,mapping]))
        require(screens["full"]["literal"] and screens["linked"]["label"] == screens["returned"]["label"]
                and screens["linked"]["literal"] == screens["linked"]["label"], "Bad original comparison")
        ordinary = {}
        for path,response in row["answers"].items():
            grade = assess(response.get("reply",{"error":"unparseable"}),gold,docs)
            ordinary[path] = dict(visible=grade["visible"],proof=grade["citations"],call=response["call"])
        result[goal] = dict(query=q["id"],target=target,source=source,ranked=normalized(hits,ranked=True),
                            hits=len(hits),ranks=ranks,views=screens,ordinary=ordinary)
        if goal == "named":
            selected = select_originals(q["text"],docs,iso(q["target"]["before"]),True)
            require(len(selected) == 1, "Name and date should identify one last report")
            result[goal]["name_day"] = source in selected
    return result


def transitions(rows, goal, arm, k, criterion, fixed=None):
    bins = {key:[] for key in ("both","gain","loss","neither")}
    displaced, removed, lower_copy = [], [], []
    for r in rows:
        point = r[goal]
        target = fixed or point["target"]
        old = point["ranks"]["returned"][target][criterion]
        new = point["ranks"][arm][target][criterion]
        if arm=="valid_only" and new is not None:
            # Removing ended hits keeps the entire active prefix in exactly the valid-first order.
            require(new==point["ranks"]["valid_first"][target][criterion] and old is not None,
                    "Active-prefix rank or support changed")
        before, after = (old or 11) <= k, (new or 11) <= k
        group = "both" if before and after else "loss" if before else "gain" if after else "neither"
        bins[group].append(r["story"])
        if group == "loss":
            if new is None:
                removed.append(r["story"])
            elif arm=="valid_only":
                # The original match was filtered out. A different match survives below k.
                lower_copy.append(r["story"])
            else:
                displaced.append(r["story"])
    require(not (arm=="valid_first" and removed), "Reordering removed a hit")
    require(not (k==10 and (displaced or lower_copy)), "A match cannot survive below maximum depth")
    return dict(n=len(rows),before=len(bins["both"])+len(bins["loss"]),
                after=len(bins["both"])+len(bins["gain"]),**bins,displaced=displaced,removed=removed,
                lower_copy=lower_copy)


def depth(rows, goal, fixed=None):
    return {arm:{str(k):{c:transitions(rows,goal,arm,k,c,fixed) for c in ("literal","label")}
                  for k in DEPTHS} for arm in bridge.ARMS}


def summary(rows):
    stats = dict(n=len(rows), same_search=[r["story"] for r in rows if r["named"]["ranked"]==r["any"]["ranked"]],
                 name_day=[r["story"] for r in rows if r["named"]["name_day"]])
    stats["stages"] = {stage:{field:sum(r["stages"][stage]["earlier"][field] for r in rows)
                              for field in ("direct","named","link")} for stage in ("initial","before","after","final")}
    for goal in GOALS:
        views = {p:{k:sum(r[goal]["views"][p][k] for r in rows) for k in ("literal","label")} for p in VIEWS}
        observed = {p:dict(visible=sum(r[goal]["ordinary"][p]["visible"] is True for r in rows),
                      cited=sum(r[goal]["ordinary"][p]["visible"] is True and
                                r[goal]["ordinary"][p]["proof"] is True for r in rows),
                      unresolved=sum(r[goal]["ordinary"][p]["visible"] is None for r in rows))
                    for p in ("derived","originals")}
        stats[goal] = dict(above_five=[r["story"] for r in rows if r[goal]["hits"]>5],
                           full_ten=[r["story"] for r in rows if r[goal]["hits"]==10],
                           retrieval=depth(rows,goal),views=views,ordinary=observed)
    return stats


def summarize(plan, rows):
    groups = {b:[r for r in rows if r["branch"] == b] for b in BRANCHES}
    contrast = groups["disagree"]
    topics = sorted({e["family"] for e in plan})
    target = {g:{key:depth(contrast,g,key) for key in ("earlier","changed")} for g in GOALS}
    base = {b:summary(v) for b,v in groups.items()}
    # The other relevance key is counted only on the same list at disagreement.
    require(base["disagree"]["named"]["retrieval"] == target["named"]["earlier"] and
            base["disagree"]["any"]["retrieval"] == target["any"]["changed"],"Incorrect disagreement key")
    primary = base["disagree"]["named"]["retrieval"]["valid_first"]["5"]["literal"]
    missing = sorted({e["name"] for e in plan}-{r["story"] for r in contrast})
    by_topic = {t:transitions([r for r in contrast if r["topic"]==t],"named","valid_first",5,"literal")
                for t in topics}
    label = "named, disagreement, literal, returned to valid first, depth five"
    return dict(primary=dict(description=label,**primary,missing=missing,
                              loss_range=[len(primary["loss"]),len(primary["loss"])+len(missing)]),
                branches=base,both_keys=target,topics=by_topic)


def analyze(folder):
    plan = corpus()
    spec = strict_json((folder/"run.json").read_text("utf-8"))
    expected = design(plan)
    require(set(spec) - {"collection","runtime_sha256"} == expected.keys() and spec.get("runtime_sha256") and
            all(spec[k] == v for k,v in expected.items()), "Different same-day schedule")
    calls = load_records(folder,"calls")
    require([c["id"] for c in calls] == list(range(1,len(calls)+1))
            and int((folder/"finished").read_text()) == len(calls), "Incomplete model call journal")
    retained = attempts.observed(spec, plan, calls)
    packets, used = replay_engine("graphiti",load_records(folder,"graphiti"),retained,calls)
    require(Counter(used) == Counter(c["id"] for c in calls), "Unassigned calls")
    rows = [inspect(e,r) for e,r in packets]
    stats = dict(inputs=spec,partial=False,planned=len(plan),completed=len(rows),calls=len(calls),
                 failed=attempts.missing(spec),reader_calls=4*len(rows),rows=rows,**summarize(plan,rows))
    stats["resources"] = evidence_path.resources(stats,calls)
    require(stats["reader_calls"] == sum(c["phase"].endswith(("/derived","/originals")) for c in calls),
            "Missing reader call")
    return stats,packets,calls


def populate(bank, packets, calls, reference):
    for ep, rows in packets:
        for q, row, docs, gold, views in evidence(ep,rows):
            for p, args in views.items():
                baseline = reference(row["answers"]["derived"],calls) if p == "ten" else None
                bank.add(args,docs,gold,"crowded",ep["name"],ep["variant"],ep["groups"][q["id"]],
                         q["id"],p,baseline)


def check_policies(packets, selector):
    n = 0
    for _, records in packets:
        for r in records:
            if r["op"] == "query":
                hits = r["hits"]
                require(bridge.selectors(hits) == selector(hits[:]), "Different released ranking")
                n += 1
    return n


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",type=Path,default=HERE.parent/"reports/crowded")
    cli.add_argument("--upstream",type=Path)
    cli.add_argument("--plan",action="store_true")
    args = cli.parse_args()
    if args.plan:
        spec = design(corpus())
        print(len(spec["episodes"]),"graphs",spec["episode_sha256"],spec["presentations"])
        return
    stats,packets,_ = analyze(args.out)
    journal.verify(args.out,stats)
    print(stats["completed"],"of",stats["planned"],"graphs,",stats["calls"],"completed calls")
    if args.upstream:
        n = check_policies(packets,bridge.upstream(args.upstream))
        require(n == 2*stats["completed"], "Unevaluated search")
        print("Checked",n,"searches against",bridge.REVISION)
    print(stats["primary"])


if __name__ == "__main__":
    main()
