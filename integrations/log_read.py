"""Test two fixed budgets of original messages and an independent full-log control."""
from __future__ import annotations

from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import citation_limit
import crossread
import crowded_compare as compare
import log_search as log
import reader_matrix
from membench.fixtures import canonical, fingerprint, iso, public
from membench.oracle import keys
from membench.runner import strict_json
from reader import context
from receipts import require
from transfer_compare import by_item, changes

VIEWS = ("recent","bm25","full")


def populate(bank, root):
    """Select without labels. Hold presentation order and both prompts fixed."""
    record = strict_json((root/"log-search.json").read_text("utf-8"))
    require(record == log.build(), "Raw-message ranking record changed")
    plan = log.corpus()
    for ep,row in zip(plan,record["rows"],strict=True):
        require((ep["name"],ep["variant"]) == (row["story"],row["branch"]), "Changed ranking schedule")
        reset = public(ep["ops"][0])
        messages = [public(op) for op in ep["ops"] if op["op"] == "put"]
        docs = {m["id"]:m for m in messages}
        require(len(docs) == 8 and messages == sorted(messages,key=lambda m:iso(m["at"])),
                "Missing or unsorted message")
        answers = keys(ep)
        for q in map(public,ep["ops"][9:]):
            goal = ep["groups"][q["id"]]
            order = log.rank(messages,q["text"])
            gold = answers[q["id"]]
            require(list(docs)==gold["allowed"] and order==row[goal]["order"] and q["id"]==row[goal]["query"],
                    "Wrong scope, ranking or request")
            for policy in VIEWS:
                chosen = set(docs) if policy == "full" else set(order[policy][:5])
                selected = [s for s in docs if s in chosen]
                allowed = policy=="full" or row[goal]["ranks"][policy]<=5
                require(allowed == (row[goal]["source"] in selected) and
                        len(selected) == (8 if policy=="full" else 5), "Wrong source or depth")
                args = ("full",q,reset,{s:docs[s] for s in selected},[])
                payload,mapping = context(*args)
                require(list(mapping.values()) == selected and
                        [e["text"] for e in payload["evidence"]] == [docs[s]["text"] for s in selected],
                        "Changed presentation order")
                bank.add(args,docs,gold,"log",ep["name"],ep["variant"],goal,q["id"],policy)
    trial = strict_json((root/"trial"/"analysis.json").read_text("utf-8"))
    return trial["inputs"]["runtime_sha256"]


def plan_digest(jobs):
    pairs = [(x["token"],x["occurrences"]) for x in jobs]
    n = sum(len(c) for _,c in pairs)
    require(n == 384, "Missing original-message presentation")
    return dict(requests=len(pairs),presentations=n,plan_sha256=fingerprint(pairs))


def delta(left,right):
    result = changes(left,right)
    result["open"] = [s for s in result["common"] if None in (left[s],right[s])]
    require(len(result["open"]) == result["n"]-result["scoreable"], "Dropped incomplete comparisons")
    return result


def summarize(cells,layout,limits):
    views = {}
    changes_by_group = {}
    for label,tests in layout.items():
        scores = {p:reader_matrix.rollup(cells,tests,p) for p in VIEWS}
        views[label] = {}
        for p in VIEWS:
            visible = reader_matrix.rollup(cells,tests,p,"visible")
            record = by_item(scores[p],set(tests))
            require(set(scores[p])==set(tests)==set(visible) and not record["missing"],
                    "Missing log presentation")
            record["visible"] = sum(v is True for v in visible.values())
            record["visible_open"] = sum(v is None for v in visible.values())
            views[label][p] = record
        pairs = {}
        for a,b in (("recent","bm25"),("bm25","full"),("recent","full")):
            change = delta(scores[a],scores[b])
            same = [s for s in change["common"] if all(
                cells[s,branch,goal,a]["prompt"] == cells[s,branch,goal,b]["prompt"] for branch,goal in tests[s])]
            require(all(scores[a][s] == scores[b][s] for s in same), "Reused answer changed")
            change["same_input"] = same
            change["regained_label"] = sorted(set(limits[a][label]["no_label"]) & set(change["gains"]))
            pairs[a+"_to_"+b] = change
        changes_by_group[label] = pairs
    return dict(views=views,changes=changes_by_group)


def against_graph(graph,records,layout):
    base = {k:r for k,r in graph.items() if k[-1]=="full"}
    require(set(base)<=records.keys() and all(r["prompt"]==records[k]["prompt"] for k,r in base.items()),
            "Full-log requests do not match across experiments")
    repeat = {f:sum(r[f]!=records[k][f] for k,r in base.items()) for f in ("response","visible","proof")}
    repeat.update(n=len(base),withheld=128-len(base))
    results = {}
    for p in ("returned","valid_first","valid_only","linked"):
        results[p] = {}
        for label,tests in layout.items():
            left = reader_matrix.rollup(graph,tests,p)
            right = reader_matrix.rollup(records,tests,"bm25")
            pair = delta(left,right)
            require(not pair["left_only"], "Graph has unplanned question")
            results[p][label] = pair
    return dict(repeat=repeat,to_bm25=results)


def build(root):
    jobs,binary = crossread.plan(root,"log")
    layout = compare.groups(log.corpus())
    targets = citation_limit.index(jobs,"log")
    require(len(targets)==384, "Wrong reader schedule")
    cells,readers = {},{}
    for name in crossread.MODELS:
        cells[name],usage = compare.read(root,name,jobs,binary,targets,phase="log")
        readers[name] = dict(usage=usage)
    limits = {p:{k:citation_limit.group(targets,cells,tests,p) for k,tests in layout.items()} for p in VIEWS}
    ranked = log.build()["results"]
    for p in ("recent","bm25"):
        for key,entry in ranked[p].items():
            label = {"disagreement_both":"goals","all_eight":"all"}.get(key,key)
            visible = set(layout[label]) - set(limits[p][label]["no_label"])
            require(visible==set(entry["passed"]["5"]), "Ranks differ from displayed labels")
    others,runtime = crossread.plan(root,"crowded")
    require(runtime==binary,"Different runtime for graph and original controls")
    graph_targets = citation_limit.index(others,"crowded")
    for name,observed in cells.items():
        stats = summarize(observed,layout,limits)
        for p,scope in limits.items():
            for k,v in scope.items():
                data = stats["views"][k][p]
                require(v["readers"][name]["passed"] == len(data["passed"]) and
                        v["readers"][name]["visible"] == data["visible"], "Different answer counts")
        graph,_ = compare.read(root,name,others,runtime,graph_targets)
        readers[name].update(stats,graphs=against_graph(graph,observed,layout))
    return dict(**plan_digest(jobs),limits=limits,readers=readers)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--out",type=Path)
    action.add_argument("--check",action="store_true")
    action.add_argument("--plan",action="store_true")
    args = cli.parse_args()
    if args.plan:
        print(plan_digest(crossread.plan(args.reports,"log")[0]))
        return
    result = build(args.reports)
    if args.check:
        path = args.reports / "readers-log/comparison.json"
        require(strict_json(path.read_text("utf-8")) == result,"Different log comparison")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(result)+"\n"))
    for name,data in result["readers"].items():
        print(name,VIEWS,data["graphs"]["repeat"])
        for label,values in data["views"].items():
            print(label,[len(values[p]["passed"]) for p in VIEWS])


if __name__ == "__main__":
    main()
