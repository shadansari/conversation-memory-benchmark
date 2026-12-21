"""Compare the same attributed queries on two stores, using only matching reader policies."""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze as journal
import citation_limit
import crossread
import evidence_path
import reader_audit
import reader_matrix
import transfer
from attribution import BRANCHES
from membench.fixtures import canonical
from membench.runner import strict_json
from receipts import load_records, require

COMMON = ("returned","received")


def read(root, experiment, model, plan, jobs, binary):
    folder = root / ("readers-" + experiment) / model
    second = experiment == "transfer"
    data = crossread.analyze(jobs,crossread.MODELS[model],folder,binary,None if second else plan)
    crossread.policies.verify(folder,data)
    replies = load_records(folder,"answers")
    rows = {}
    for r in data["rows"]:
        k = r["story"], r["branch"], r["cutoff"], r["policy"]
        require(k not in rows and r["section"] == ("transfer" if second else "matched"), "Different input")
        j = jobs[r["call"]-1]
        status = reader_audit.format_status(replies[r["call"]-1]["result"])
        require((status == "scored") == (r["visible"] is not None), "Unfamiliar reader format")
        rows[k] = dict(r, cited=reader_audit.joint_grade([r]), prompt=j["token"], format=status)
    costs = {k:data[k] for k in ("calls","distinct_inputs","occurrences","prompt_tokens",
                                "completion_tokens","seconds")}
    costs["format"] = dict(Counter(reader_audit.format_status(a["result"]) for a in replies))
    return rows,costs


def changes(a,b):
    shared = sorted(set(a) & set(b))
    return dict(reader_audit.paired((a[s],b[s]) for s in shared), common=shared,
                left_only=sorted(set(a)-set(b)), right_only=sorted(set(b)-set(a)),
                gains=[s for s in shared if a[s] is False and b[s] is True],
                losses=[s for s in shared if a[s] is True and b[s] is False])


def score(rows, layout, policy):
    return {g:reader_matrix.rollup(rows, tests, policy) for g,tests in layout.items()}


def by_item(results, scheduled):
    return dict(n=len(scheduled), observed=len(results), passed=sorted(s for s,x in results.items() if x is True),
                unresolved=sorted(s for s,x in results.items() if x is None), missing=sorted(scheduled-results.keys()))


def count(rows):
    return dict(n=len(rows), visible=sum(x["visible"] is True for x in rows),
                cited=sum(x["cited"] is True for x in rows),
                open=sum(x["visible"] is None for x in rows))


def same_prompts(left, right, a, b):
    keys = [k[:3] for k in left if k[-1] == a and k[:3]+(b,) in right]
    same = [k for k in keys if left[k+(a,)]["prompt"] == right[k+(b,)]["prompt"]]
    return dict(common=len(keys), identical=len(same),
                different_reply=sum(left[k+(a,)]["response"] != right[k+(b,)]["response"] for k in same),
                different_grade=sum(left[k+(a,)]["cited"] != right[k+(b,)]["cited"] for k in same))


def layout_for(plan):
    layout = reader_matrix.groups(plan)
    for branch in BRANCHES:
        layout[branch] = {s:[(branch,"late")] for s in layout["pair"]}
        layout["early_"+branch] = {s:[(branch,"early")] for s in layout["pair"]}
    return layout


def summaries(plan, original, second):
    layout = layout_for(plan)
    topics = {e["name"]:e["family"] for e in plan}
    cases = set(topics)
    a = {p:score(original,layout,p) for p in COMMON}
    b = {p:score(second,layout,p) for p in transfer.ARMS}
    def compare(left,right):
        shared = set(left["all"]) & set(right["all"])
        def complete(block):
            return {s:block["pair"][s] for s in shared}
        return {k:changes(left[k],right[k]) for k in layout} | {
            "pair_complete":changes(complete(left),complete(right))}
    within, across, policies = {}, {}, {}
    for p, group in b.items():
        ok = {s:group["pair"][s] for s in group["all"]}
        data = {k:by_item(v,cases) for k,v in group.items()}
        data["pair_complete"] = by_item(ok,cases)
        scores = {arm:{t:count([r for k,r in second.items() if k[1:] == (arm,t,p)])
                       for t in reader_matrix.TIMES} for arm in BRANCHES}
        topic = {t:by_item({s:r for s,r in group["pair"].items() if topics[s] == t},
                          {s for s in cases if topics[s] == t}) for t in sorted(set(topics.values()))}
        policies[p] = dict(groups=data,branches=scores,topics=topic)
        if p != "returned":
            within[p] = compare(b["returned"],group)
        if p in COMMON:
            across[p] = compare(a[p],group)
    repeated = {}
    for p in ("returned","linked"):
        rows = [r for k,r in second.items() if k[-1] == p]
        repeated[p] = dict(n=len(rows),
            replies=sum(r["original_reply"] != r["response"] for r in rows),
            visible=sum(r["original"] != r["visible"] for r in rows),
            proofs=sum(r["original_proof"] != r["proof"] for r in rows))
    return dict(views=policies, within=within, across=across, vs_ordinary_qwen=repeated,
                matched_inputs={p:same_prompts(original,second,p,p) for p in COMMON} |
                               {"full_vs_linked":same_prompts(original,second,"full","linked")})


def build(root):
    plan = transfer.corpus()
    source, _, calls = transfer.analyze(root/"transfer")
    journal.verify(root/"transfer",source)
    study_jobs, binary = crossread.plan(root,"study")
    jobs, other = crossread.plan(root,"transfer")
    require(binary == other, "Different model runtime")
    targets = citation_limit.index(jobs,"transfer")
    readers, cells = {}, {}
    for model in crossread.MODELS:
        graph, _ = read(root,"study",model,plan,study_jobs,binary)
        data, usage = read(root,"transfer",model,plan,jobs,binary)
        require(data.keys() == targets.keys() and len(data) == source["completed"]*2*len(transfer.ARMS),
                "Mismatched transfer sample")
        require(all(targets[k]["label"] or data[k]["cited"] is not True for k in data),
                "Unaddressable citation")
        cells[model] = data
        readers[model] = dict(summaries(plan,graph,data),usage=usage)
    limits = {}
    for p in transfer.ARMS:
        limits[p] = {}
        for key,layout in reader_matrix.groups(plan).items():
            group = citation_limit.group(targets,cells,layout,p)
            limits[p][key] = group
            for model, row in readers.items():
                ref = row["views"][p]["groups"][key]
                require(group["readers"][model]["passed"] == len(ref["passed"]) and
                        group["missing"] == ref["missing"], "Transfer denominator mismatch")
    costs = evidence_path.resources(source,calls)
    return dict(limits=limits, readers=readers, resources=costs)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--out",type=Path)
    args = cli.parse_args()
    report = build(args.reports)
    if args.check:
        path = args.reports / "readers-transfer/comparison.json"
        require(strict_json(path.read_text("utf-8")) == report, "Second-store summary differs from replay")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(report) + "\n"))
    for model, value in report["readers"].items():
        print(model, {p:len(row["groups"]["pair"]["passed"]) for p,row in value["views"].items()})


if __name__ == "__main__":
    main()
