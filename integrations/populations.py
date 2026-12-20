"""Separate all scheduled graphs, observed critical pairs and complete five-branch situations."""
from __future__ import annotations

from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze
import crossread
import reader_audit
import reader_matrix
import study
import value_sensitivity
from attribution import BRANCHES, POLICIES
from membench.fixtures import canonical
from membench.runner import strict_json
from receipts import require
from transfer_compare import changes

CORE = reader_matrix.CORE
RULES = ("visible",*value_sensitivity.LEVELS)
VIEWS = ("returned","valid_only")


def partition(names,available):
    """Membership depends only on observed graphs, independent of reader outputs."""
    pool = set(names)
    observed = {s for s in pool if all((s,b) in available for b in CORE)}
    complete = {s for s in pool if all((s,b) in available for b in BRANCHES)}
    return {"complete":complete,"observed":observed}


def grades(cells,criteria):
    """Check exact membership against the grade reconstructed from each model reply."""
    out = {}
    for (s,b,t,p),cell in cells.items():
        if b not in CORE or t!="late":
            continue
        result = dict(visible=cell["visible"])
        for k,record in criteria.items():
            item = record[b]
            require(s not in item["missing"],"Incorrectly omitted response")
            result[k] = None if s in item["unresolved"][p] else s in item["passed"][p]
        require(result["exact"] is cell["cited"],"Different primary verdict")
        out[s,b,p] = result
    return out


def compare(cells,names,criterion,limits,all_views):
    cases = sorted(names)
    groups = value_sensitivity.GROUPS
    policies = {}
    tables = {}
    for p in (POLICIES if all_views else VIEWS):
        successes = {}
        ceiling = len(names.intersection(limits[p]["pair"]["possible"]))
        for label,branches in groups.items():
            values = {s:reader_matrix.group_pass([cells[s,b,p] for b in branches],criterion) for s in cases}
            tables[p,label] = values
            successes[label] = sum(v is True for v in values.values())
        policies[p] = dict(**successes,ceiling=ceiling,open=sum(v is None for v in tables[p,"pair"].values()))
    transitions = {}
    for label in groups:
        events = changes(*(tables[p,label] for p in VIEWS))
        blocked = sorted(set(events["losses"]) & set(limits["valid_only"][label]["no_label"]))
        transitions[label] = dict(events,blocked=blocked)
    swaps = sorted(set(transitions["disagree"]["losses"]) & set(transitions["correction"]["gains"]))
    pooled = reader_audit.paired((tables["returned",b][s], tables["valid_only",b][s]) for s in cases for b in CORE)
    return dict(n=len(cases),policies=policies,changes=transitions,pooled=pooled,exchanges=swaps)


def subset(rows,names,readers,limits,detailed):
    filtered = [v for (s,b),v in rows.items() if s in names]
    arms = {b:study.summarize([v for v in filtered if v["branch"]==b]) for b in CORE}
    pairs = study.summarize_pairs(filtered)
    require(pairs["paired"]==len(names),"Wrong paired sample")
    scores = {m:{k:compare(cells,names,k,limits,detailed and k=="exact")
                 for k in (RULES if detailed else ("exact",))} for m,cells in readers.items()}
    return dict(cases=sorted(names),n=len(names),branches=arms,pairs=pairs,readers=scores)


def build(root,phase):
    folder = root/("readers-"+phase)
    schedule = crossread.planned_episodes(phase)
    jobs,binary = crossread.plan(root,phase)
    graph = strict_json((root/phase/"analysis.json").read_text("utf-8"))
    audit = strict_json((folder/"values.json").read_text("utf-8"))
    limits = strict_json((folder/"limits.json").read_text("utf-8"))["policies"]
    matrix = strict_json((folder/"matrix.json").read_text("utf-8"))["readers"]
    topics = {ep["name"]:ep["family"] for ep in schedule}
    rows = {(r["story"],r["branch"]):r for r in graph["rows"]}
    require(len(rows)==len(graph["rows"]) and set(rows)=={(e["name"],e["variant"]) for e in schedule}
            - {(f["story"],f["branch"]) for f in graph["failed"]},"Graph coverage")
    readers = {}
    for model in crossread.MODELS:
        original,_ = reader_matrix.read(root,phase,model,schedule,jobs,binary)
        readers[model] = grades(original,audit["readers"][model]["criteria"])
    def report(names,detailed):
        groups = partition(names,rows)
        available = [v for (s,b),v in rows.items() if s in names and b=="disagree"]
        return dict(scheduled=sorted(names),disagreements=study.summarize(available),
                    **{k:subset(rows,items,readers,limits,detailed) for k,items in groups.items()})
    full = report(set(topics),True)
    per_topic = {t:report({s for s,k in topics.items() if k==t},False) for t in sorted(set(topics.values()))}
    for k in ("complete","observed"):
        total = full[k]
        require(set(total["cases"])==set(topics)-set(graph["pairs"]["incomplete" if k=="complete"
                            else "missing_pair"]), "Changed population")
        require(sorted(s for rec in per_topic.values() for s in rec[k]["cases"])==total["cases"],
                "Topic coverage")
        for model,checks in total["readers"].items():
            exact = checks["exact"]
            for p,rec in exact["policies"].items():
                prev = matrix[model]["policies"][p]
                reference = prev["pair_on_complete"] if k=="complete" else prev["groups"]["pair"]["passed"]
                require(len(reference)==rec["pair"] and set(reference)<=set(total["cases"]),
                        "Different matched pair total")
            for label,row in exact["changes"].items():
                for r,counts in row["matrix"].items():
                    for c,n in counts.items():
                        require(sum(x[k]["readers"][model]["exact"]["changes"][label]["matrix"][r][c]
                                    for x in per_topic.values())==n,"Topics do not reproduce transition counts")
            for rule,check in checks.items():
                for value in ("before","after"):
                    require(sum(check["changes"][b][value] for b in CORE)==check["pooled"][value],
                            "Pooled comparison mismatch")
                if rule!="visible" and k=="observed":
                    before = audit["readers"][model]["criteria"][rule]
                    require(before["pair"]["comparison"]["matrix"]==check["changes"]["pair"]["matrix"] and
                            before["both_branches"]["exchanges"]==check["exchanges"],"Different pair outcomes")
    require(all(graph["topics"][t]==v["disagreements"] for t,v in per_topic.items()),
            "Mismatch with original topic comparison")
    return dict(phase=phase,**full,topics=per_topic)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    cli.add_argument("--experiment",choices=tuple(crossread.STUDIES),required=True)
    target = cli.add_mutually_exclusive_group(required=True)
    target.add_argument("--out",type=Path)
    target.add_argument("--check",action="store_true")
    args = cli.parse_args()
    result = build(args.reports,args.experiment)
    if args.check:
        file = args.reports/("readers-"+args.experiment)/"populations.json"
        require(strict_json(file.read_text("utf-8"))==result,"Matched populations changed")
    else:
        with args.out.open("xb") as f:
            f.write(analyze.safe_payload(canonical(result)+"\n"))
    print("All scheduled",len(result["scheduled"]),result["disagreements"]["late"]["direct"])
    for k in ("complete","observed"):
        group = result[k]
        print(k,group["n"],"absent",sorted(set(result["scheduled"])-set(group["cases"])))
        for m,checks in group["readers"].items():
            for level,table in checks.items():
                print(m,level,[(tag,rec["before"],rec["after"],len(rec["gains"]),len(rec["losses"]))
                               for tag,rec in table["changes"].items()],len(table["exchanges"]))


if __name__=="__main__":
    main()
