"""Test whether changes survive a weaker citation rule or an added literal display requirement."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import crossread
import reader_audit
import reader_matrix
import study
from attribution import POLICIES
from membench.fixtures import canonical
from membench.runner import strict_json
from membench.scoring import assess
from reader import context
from receipts import load_records,require

LEVELS = ("visible","includes","strict","display")
CORE = ("disagree","correction")
TESTS = {"disagree":CORE[:1],"correction":CORE[1:],"pair":CORE}


def grade(job, result):
    response = result.get("reply",{"error":"unparseable"})
    key,docs = job["gold"],job["docs"]
    claim, = key["claims"]
    (source,), = claim["proofs"]
    allowed = context(*job["args"])[1].values()
    screen = study.support(job["args"],key,docs)["direct"]
    verdict = assess(response,key,docs)
    value = verdict["visible"]
    label = source in allowed
    require(label or not screen, "Displayed support has no label")
    if value is None:
        return dict.fromkeys(LEVELS) | dict(label=label,literal=screen,reason="unresolved")
    supplied = response["claims"][0]["sources"] if value else []
    includes = value and source in supplied
    strict = value and supplied == [source]
    require(strict == (value and verdict["citations"]) and (not includes or label),
            "Expanded proof cannot arise from the displayed labels")
    display = strict and screen
    reason = ("wrong_answer" if not value else "missing_source" if not includes else
              "extra_sources" if not strict else "no_literal" if not display else "pass")
    return dict(visible=value,includes=includes,strict=strict,display=display,
                label=label,literal=screen,reason=reason)


def compare(rows, names, branch):
    available = [s for s in names if all((s,b,"returned") in rows for b in branch)]
    grouped = {}
    for s in available:
        for p in POLICIES:
            group = [rows[s,b,p] for b in branch]
            grouped[s,p] = {m:reader_matrix.group_pass(group,m) for m in LEVELS}
    policies,changes = {},{}
    for p in POLICIES:
        policy = {}
        for m in LEVELS:
            policy[m] = sum(grouped[s,p][m] is True for s in available)
        require([policy[m] for m in LEVELS] == sorted(policy.values(),reverse=True), "Inconsistent nesting")
        policy["open"] = {m:sum(grouped[s,p][m] is None for s in available) for m in LEVELS}
        policy["without_label"] = sum(any(not rows[s,b,p]["label"] for b in branch) for s in available)
        policies[p] = policy
    for m in LEVELS:
        pairs = {s:(grouped[s,"returned"][m],grouped[s,"valid_only"][m]) for s in available}
        table = reader_audit.paired(pairs.values())
        losses = [s for s,v in pairs.items() if v == (True,False)]
        gains = [s for s,v in pairs.items() if v == (False,True)]
        require(len(losses) == table["matrix"]["pass"]["miss"] and
                len(gains) == table["matrix"]["miss"]["pass"],"Unbalanced change table")
        changes[m] = dict(table,losses=losses,gains=gains,
                          unknown=[s for s,v in pairs.items() if None in v])
    reasons = defaultdict(list)
    for s in changes["strict"]["losses"]:
        count = grouped[s,"valid_only"]
        # A known failure is conclusive for strict matching. Another member can still be ungraded.
        label = ("wrong_answer" if count["visible"] is False else "open_visible" if count["visible"] is None
                 else "missing_source" if count["includes"] is False else "extra_sources")
        reasons[label].append(s)
    changes["strict"]["why"] = {r:reasons[r] for r in ("wrong_answer","missing_source",
                                                        "extra_sources","open_visible")}
    changes["strict"]["blocked"] = [s for s in changes["strict"]["losses"]
                                   if any(not rows[s,b,"valid_only"]["label"] for b in branch)]
    return dict(n=len(names),observed=len(available),missing=sorted(set(names)-set(available)),
                policies=policies,changes=changes)


def build(root, phase):
    plan = crossread.planned_episodes(phase)
    jobs, executable = crossread.plan(root,phase)
    names = sorted({e["name"] for e in plan})
    readers = {}
    for model,backend in crossread.MODELS.items():
        directory = root/("readers-"+phase)/model
        outcome = crossread.analyze(jobs,backend,directory,executable,plan)
        crossread.policies.verify(directory,outcome)
        raw = load_records(directory,"answers")
        cells = {}
        for row in outcome["rows"]:
            if row["branch"] not in CORE or row["cutoff"]!="late":
                continue
            key = row["story"],row["branch"],row["policy"]
            require(key not in cells and row["answerable"],"Wrong late question")
            index = row["call"]-1
            grade_row = grade(jobs[index],raw[index]["result"])
            require(grade_row["visible"] == row["visible"] and
                    grade_row["strict"] == reader_audit.joint_grade([row]), "Changed original grade")
            cells[key] = dict(grade_row,call=row["call"])
        tests = {k:compare(cells,names,v) for k,v in TESTS.items()}
        require(all(tests["pair"]["policies"][p]["strict"] ==
                    outcome["sections"]["matched"]["joint"][p]["passed"] for p in POLICIES),
                "Changed joint result")
        readers[model] = dict(tests=tests,rows=[dict(story=s,branch=b,policy=p,**g)
                                               for (s,b,p),g in sorted(cells.items())])
    overlap = {}
    for test in TESTS:
        require(readers["qwen"]["tests"][test]["missing"]==readers["ministral"]["tests"][test]["missing"],
                "Reader comparison has different missing examples")
        overlap[test] = {}
        for m in LEVELS:
            x,y = [v["tests"][test]["changes"][m] for v in readers.values()]
            observed = set(names)-set(readers["qwen"]["tests"][test]["missing"])
            unknown = set(x["unknown"]) | set(y["unknown"])
            a,b = set(x["losses"])-unknown,set(y["losses"])-unknown
            overlap[test][m] = dict(observed=len(observed),both=sorted(a & b),qwen_only=sorted(a-b),
                ministral_only=sorted(b-a),neither=sorted(observed-a-b-unknown),unknown=sorted(unknown))
    return dict(study=phase,readers=readers,loss_overlap=overlap)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--experiment",required=True,choices=tuple(crossread.STUDIES))
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--out",type=Path)
    action.add_argument("--check",action="store_true")
    args = cli.parse_args()
    report = build(args.reports,args.experiment)
    if args.check:
        path = args.reports/("readers-"+args.experiment)/"proofs.json"
        require(strict_json(path.read_text("utf-8")) == report,"Different scoring comparison")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(report)+"\n"))
    for name,reader in report["readers"].items():
        print(name,LEVELS)
        for test,t in reader["tests"].items():
            print(test,[[t["policies"][p][k] for k in LEVELS] for p in ("returned","valid_only")],
                  {k:len(v) for k,v in t["changes"]["strict"]["why"].items()})


if __name__ == "__main__":
    main()
