"""Audit wording and source selection under both stores without changing a primary grade."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze as journal
import crossread
import reader_audit
import reader_matrix
import transfer
import transfer_compare as comparison
import value_sensitivity as screens
from attribution import BRANCHES
from membench.fixtures import canonical
from membench.runner import strict_json
from membench.scoring import assess
from membench.trace import norm
from receipts import load_records, require

VIEWS = {"returned":"returned", "received":"received", "full":"linked"}
TYPES = screens.LEVELS + ("wrong_report", "further", "ungraded")


def options(plan):
    return {e["name"]:tuple(m["facts"][0]["value"] for m in e["ops"][1:3])
            for e in plan if e["variant"] == "disagree"}


def classify(ep, choices, cell, result, job):
    """Exclusive first successful screen, otherwise inspect the one competing citation."""
    target, = job["gold"]["claims"]
    expected = target["value"]
    source, = target["proofs"][0]
    reports = {m["id"]:m for m in ep["ops"][1:3]}
    require(len(reports) == 2 and source in reports and
            norm(reports[source]["facts"][0]["value"]) == norm(expected), "Unknown source key")
    other, = (m for k,m in reports.items() if k != source)
    second_value = other["facts"][0]["value"]
    alternatives = [word for word in choices if norm(word) != norm(expected)]
    require(len(alternatives) == 1 and norm(second_value) in {norm(x) for x in choices},
            "Unexpected choice set")
    grades, _ = screens.grade(cell, result, job, alternatives[0])
    success = next((k for k in screens.LEVELS if grades[k]), None)
    reason = success or ("ungraded" if cell["cited"] is None else "further")
    row = dict(grades, call=cell["call"], reason=reason, other_value=False)
    if reason in ("exact","ungraded"):
        return row
    response = result["reply"]
    detail = dict(expected=expected, source=source, author=reports[source]["author"],
                  other=other["id"], alternative=alternatives[0], action=response["action"],
                  claims=response["claims"])
    if response["action"] == "answer" and len(response["claims"]) == 1:
        claim, = response["claims"]
        if claim["sources"] == [other["id"]]:
            require(success is None, "Competing source passed")
            row["reason"] = "wrong_report"
            row["other_value"] = norm(second_value) != norm(expected) and screens.values(
                claim["value"],second_value,expected)["term"]
    return dict(row, detail=detail)


def count(rows):
    reasons = Counter(r["reason"] for r in rows)
    require(sum(reasons[k] for k in TYPES) == len(rows), "Incomplete partition")
    return dict(n=len(rows), **{k:reasons[k] for k in TYPES},
                other_value=sum(r["other_value"] for r in rows))


def summarize(rows, policy, layout, reference=None):
    by_time = {}
    for t in reader_matrix.TIMES:
        by_time[t] = count([v for k,v in rows.items() if k[2:] == (t,policy)])
        by_time[t]["expanded_stories"] = sorted({s for (s,_,when,p),v in rows.items()
                                                 if (when,p) == (t,policy) and v["term"] and not v["exact"]})
        by_time[t]["branches"] = {
            b:count([v for k,v in rows.items() if k[1:] == (b,t,policy)]) for b in BRANCHES}
        if reference:
            for b,x in by_time[t]["branches"].items():
                base = reference["branches"][b][t]
                require((x["n"],x["exact"],x["ungraded"]) ==
                        (base["n"],base["cited"],base.get("open",base.get("ungraded"))),
                        "Exact branch grades differ")
    cases = set(layout["pair"])
    results = {level:{g:reader_matrix.rollup(rows,scope,policy,level) for g,scope in layout.items()}
               for level in screens.LEVELS}
    grouped = {k:{g:comparison.by_item(v,cases) for g,v in groups.items()}
               for k,groups in results.items()}
    if reference:
        for g,x in grouped["exact"].items():
            if g not in reference["groups"]:
                require(g in BRANCHES, "Missing primary group")
                continue
            base = reference["groups"][g]
            require((x["observed"],x["passed"],x["unresolved"]) ==
                    (base["observed"],base["passed"],base.get("unresolved",base.get("open"))),
                    "Exact group grades differ")
    audit = [dict(story=s,branch=b,cutoff=t,**r) for (s,b,t,p),r in sorted(rows.items())
             if p == policy and r["reason"] != "exact"]
    return dict(deadlines=by_time,groups=grouped,audit=audit), results


def ordinary(packets, plan, source):
    choices = options(plan)
    cells = {}
    for ep,rows in packets:
        for q,row,docs,gold,_ in transfer.evidence(ep,rows):
            record = row["answers"]["derived"]
            grade = assess(record.get("reply",{"error":"unparseable"}),gold,docs)
            exact = reader_audit.joint_grade([dict(visible=grade["visible"], proof=grade["citations"])])
            item = classify(ep,choices[ep["name"]],dict(call=record["call"],cited=exact),
                            record,dict(gold=gold,docs=docs))
            cells[ep["name"],ep["variant"],ep["groups"][q["id"]],"returned"] = item
    data, _ = summarize(cells,"returned",reader_matrix.groups(plan))
    for t,x in data["deadlines"].items():
        ref = source["overall"][t]["ordinary"]["derived"]
        require((x["n"],x["exact"],x["ungraded"]) == (source["completed"],ref["cited"],ref["open"]),
                "Different initial answers")
    return data


def analyze(root, experiment, model, plan, jobs, binary, primary):
    cells,_ = comparison.read(root,experiment,model,plan,jobs,binary)
    answers = load_records(root/("readers-"+experiment)/model,"answers")
    episodes = {(e["name"],e["variant"]):e for e in plan}
    choices = options(plan)
    views = VIEWS if experiment == "study" else VIEWS.values()
    rows = {}
    for k,cell in cells.items():
        if k[-1] in views:
            idx = cell["call"]-1
            rows[k] = classify(episodes[k[:2]],choices[k[0]],cell,answers[idx]["result"],jobs[idx])
    layout = reader_matrix.groups(plan)
    for b in BRANCHES:
        layout[b] = {s:[(b,"late")] for s in layout["pair"]}
    report, states = {}, {}
    for policy in views:
        report[policy], states[policy] = summarize(rows,policy,layout,primary[policy])
    return report,states


def build(root):
    plan = transfer.corpus()
    source, packets, _ = transfer.analyze(root/"transfer")
    journal.verify(root/"transfer",source)
    original = strict_json((root/"readers-study/matrix.json").read_text("utf-8"))
    new = strict_json((root/"readers-transfer/comparison.json").read_text("utf-8"))
    jobs, binary = crossread.plan(root,"study")
    second, check = crossread.plan(root,"transfer")
    require(binary == check, "Different runtimes")
    readers = {}
    for model in crossread.MODELS:
        study,a = analyze(root,"study",model,plan,jobs,binary,original["readers"][model]["policies"])
        target = new["readers"][model]
        transfer_scores,b = analyze(root,"transfer",model,plan,second,binary,target["views"])
        across = {}
        for p,q in VIEWS.items():
            across[p] = {level:{g:comparison.changes(x,b[q][level][g]) for g,x in groups.items()}
                         for level,groups in a[p].items()}
            if p in comparison.COMMON:
                for g,v in across[p]["exact"].items():
                    require(v == target["across"][p][g], "Comparison differs from primary grades")
        readers[model] = dict(study=study, transfer=transfer_scores, across=across)
    return dict(ordinary=ordinary(packets,plan,source), readers=readers)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--check",action="store_true")
    action.add_argument("--out",type=Path)
    args = cli.parse_args()
    report = build(args.reports)
    if args.check:
        path = args.reports/"readers-transfer/values.json"
        require(strict_json(path.read_text("utf-8")) == report, "Value analysis differs from replay")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(report)+"\n"))
    for model,r in report["readers"].items():
        print(model,{k:x["pair"]["delta"] for k,x in r["across"]["returned"].items()})


if __name__ == "__main__":
    main()
