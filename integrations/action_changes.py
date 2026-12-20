"""Separate answer substitutions, abstention and clarification in late scored changes."""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import crossread
import reader_matrix
from membench.fixtures import canonical
from membench.runner import strict_json
from membench.trace import norm
from receipts import load_records, require

VIEWS = ("returned","valid_only")


def fields(claim, target, other):
    name = norm(claim["speaker"])
    author = ("empty" if not name else "requested" if name==norm(target["author"])
              else "peer" if name==norm(other["author"]) else "other")
    value = norm(claim["value"])
    role = ("target" if value==norm(target["facts"][0]["value"]) else
            "alternative" if value==norm(other["facts"][0]["value"]) else "other")
    sources = set(claim["sources"])
    a,b = target["id"],other["id"]
    refs = ("target_only" if sources=={a} else "alternative_only" if sources=={b}
            else "both" if sources=={a,b} else "neither" if not sources & {a,b} else "other")
    return dict(value=role,author=author,references=refs)


def describe(result, status, target, other):
    said = result.get("reply",{})
    claims = []
    if status is None:
        kind = "ungraded"
    elif said["action"] in ("unknown","clarify"):
        kind = said["action"]
    else:
        require(said["action"]=="answer" and said["claims"], "Unrecognized action")
        claims = [fields(c,target,other) for c in said["claims"]]
        kind = "multiple" if len(claims)>1 else claims[0]["value"]
    if status is True:
        require(kind=="target" and claims[0]["references"]=="target_only" and
                claims[0]["author"] in ("empty","requested"), "Incorrect success category")
    return dict(call=result["call"],pass_grade=status,kind=kind,claims=claims,
                target_label=target["id"] in result["shown"],other_label=other["id"] in result["shown"])


def summarize(rows, expected, scheduled):
    changes = {}
    for direction,side in (("losses","valid_only"),("gains","returned")):
        selected = {r["story"]:r[side] for r in rows if r["change"]==direction}
        require(set(selected)==set(expected[direction]), "Different scored changes")
        alternatives = {s:r for s,r in selected.items() if r["kind"]=="alternative"}
        direct = {s:r for s,r in alternatives.items() if r["claims"][0]["references"]=="alternative_only"}
        changes[direction] = dict(n=len(selected),stories=sorted(selected),
            actions=dict(Counter(r["kind"] for r in selected.values())),
            no_target=sum(not r["target_label"] for r in selected.values()),
            alternative_only=sorted(direct),
            cited_alternative_author=dict(Counter(r["claims"][0]["author"] for r in direct.values())),
            alternative_no_target=sum(not r["target_label"] for r in direct.values()))
    opened = sorted(r["story"] for r in rows if r["change"]=="open")
    require(opened==sorted(expected["unknown"]), "Different ungraded comparisons")
    return dict(n=len(rows),missing=sorted(scheduled-{r["story"] for r in rows}),open=opened,**changes)


def build(root,phase):
    jobs, binary = crossread.plan(root,phase)
    plan = crossread.planned_episodes(phase)
    stories = {e["name"] for e in plan}
    folder = root/("readers-"+phase)
    proofs = strict_json((folder/"proofs.json").read_text("utf-8"))
    require(proofs["study"]==phase, "Different study")
    readers = {}
    for model in crossread.MODELS:
        cells,_ = reader_matrix.read(root,phase,model,plan,jobs,binary)
        replies = load_records(folder/model,"answers")
        records = {}
        for b in reader_matrix.CORE:
            rows = []
            for e in plan:
                s = e["name"]
                if e["variant"] != b:
                    continue
                first,second = e["ops"][1:3]
                target,other = (first,second) if b=="disagree" else (second,first)
                require(target["author"]==first["author"] and
                        (target["author"]==other["author"])==(b=="correction"), "Wrong reporter")
                group = [cells.get((s,b,"late",p)) for p in VIEWS]
                if not any(group):
                    continue
                require(all(group), "Partial comparison")
                a,c = [r["cited"] for r in group]
                status = ("open" if None in (a,c) else "losses" if a and not c else "gains" if c and not a
                          else "both" if a else "neither")
                sides = {p:describe(replies[r["call"]-1]["result"],r["cited"],target,other)
                         for p,r in zip(VIEWS,group,strict=True)}
                rows.append(dict(story=s,change=status,**sides))
            test = proofs["readers"][model]["tests"][b]
            result = summarize(rows,test["changes"]["strict"],stories)
            require(result["missing"]==test["missing"] and len(rows)==test["observed"], "Missing question")
            records[b] = dict(rows=rows,**result)
        readers[model] = records
    return dict(study=phase,readers=readers)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    cli.add_argument("--experiment",required=True,choices=tuple(crossread.STUDIES))
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--out",type=Path)
    action.add_argument("--check",action="store_true")
    args = cli.parse_args()
    data = build(args.reports,args.experiment)
    if args.check:
        path = args.reports/("readers-"+args.experiment)/"actions.json"
        require(strict_json(path.read_text("utf-8"))==data, "Changed action audit")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(data)+"\n"))
    for model,results in data["readers"].items():
        for b,block in results.items():
            for label in ("losses","gains"):
                z=block[label]
                print(model,b,label,z["n"],z["actions"],"cited alternative",len(z["alternative_only"]),
                      z["cited_alternative_author"],"no target",z["alternative_no_target"])


if __name__=="__main__":
    main()
