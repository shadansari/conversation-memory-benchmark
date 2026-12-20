"""Apply StaleBench's three Graphiti list selectors to our synthetic searches, with no upstream data."""
from __future__ import annotations

import argparse
import ast
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze
import evidence_path
import study
from membench.fixtures import canonical, fingerprint
from membench.runner import strict_json
from membench.trace import contains
from reader import context
from receipts import require

REVISION = "724fccc1ec4caec10b937d7e63159b4f8da7e6e5"
MODULE = "stalebench/diag_graphiti.py"
DIGEST = "0c409235696414c4129b1c387568d895297b77d5cc0acdc5c4983b9797fc8779"
ARMS = {"returned":"as_returned", "valid_first":"valid_first", "valid_only":"valid_only"}
TARGETS = ("named", "latest")
STUDIES = ("study", "wording", "alternate")


def upstream(path):
    """Check the entire source blob. Load just the two inspected, pure list functions."""
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == DIGEST, "Wrong StaleBench diagnostic. Use revision " + REVISION)
    selected = [node for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef)
                and node.name in ("_is_valid","arms_of")]
    require([f.name for f in selected] == ["_is_valid","arms_of"], "Missing policy functions")
    scope = {"__builtins__":{"list":list, "sorted":sorted}}
    exec(compile(ast.Module(body=selected,type_ignores=[]), MODULE, "exec"),scope)
    return scope["arms_of"]


def selectors(hits):
    """Independent local implementation of the published policy definitions."""
    active, ended = [], []
    for h in hits:
        (active if h["invalid_at"] is None else ended).append(h)
    return {"as_returned": hits[:], "valid_first": active + ended, "valid_only": active}


def rank(hits, report):
    rid = report["id"]
    word = report["facts"][0]["value"]
    return next((i for i,h in enumerate(hits,1) if rid in h["sources"] and contains(h["text"],word)), None)


def inspect(ep, records, official=None):
    entries = []
    for q, row, _, _, views in study.evidence(ep,records):
        hits = row["hits"]
        standard = selectors(hits)
        if official:
            observed = official(hits[:])
            require(observed == standard, "Released and local selectors disagree")
            standard = observed
        deadline = ep["groups"][q["id"]]
        branches = {}
        for arm, name in ARMS.items():
            theirs = standard[name]
            ours = views[arm]
            ceiling = (*ours[:-1],theirs[:5])
            branches[arm] = dict(
                equal=theirs == ours[-1],
                equal_at_five=theirs[:5] == ours[-1][:5],
                same_presentation=context(*ceiling) == context(*ours),
                named=rank(theirs,ep["ops"][1]),
                latest=rank(theirs,ep["ops"][2]))
        # The second-target rank is an alternative key only for late peer disagreement.
        if ep["variant"] != "disagree" or deadline != "late":
            for data in branches.values():
                del data["named"], data["latest"]
        entries.append(dict(story=ep["name"],branch=ep["variant"],deadline=deadline,
                            query=q["id"],depth=len(hits),arms=branches))
    return entries


def comparison(rows, arm, target, k):
    bins = {label:[] for label in ("both","gain","loss","neither")}
    for r in rows:
        def ok(p):
            rank = r["arms"][p][target]
            return rank is not None and rank <= k
        before, after = ok("returned"), ok(arm)
        label = "both" if before and after else "loss" if before else "gain" if after else "neither"
        bins[label].append(r["story"])
    return dict(n=len(rows), before=len(bins["both"])+len(bins["loss"]),
                after=len(bins["both"])+len(bins["gain"]), **bins)


def summarize(rows):
    return {p:{field:sum(r["arms"][p][field] for r in rows)
               for field in ("equal","equal_at_five","same_presentation")} | {"n":len(rows)} for p in ARMS}


def build(root, phase, source=None):
    official = upstream(source) if source else None
    schedule, _, packets, _ = evidence_path.load(root,phase)
    rows = [r for ep,records in packets for r in inspect(ep,records,official)]
    require(len(rows) == 2*len(packets), "Missing deadline")
    matches = {}
    for t in ("early","late"):
        block = [r for r in rows if r["deadline"] == t]
        core = [r for r in block if r["branch"] in {"disagree","correction"}]
        matches[t] = dict(all=summarize(block), critical=summarize(core))
    sample = [r for r in rows if r["branch"] == "disagree" and r["deadline"] == "late"]
    require(len({r["story"] for r in sample}) == len(sample), "Repeated question")
    rank_stats = {t:{p:{str(k):comparison(sample,p,t,k) for k in (1,5)} for p in ARMS} for t in TARGETS}
    missing = sorted({e["name"] for e in schedule} - {r["story"] for r in sample})
    return dict(study=phase, revision=REVISION, path=MODULE, sha256=DIGEST, schedule=fingerprint(schedule),
                missing_disagree=missing, matched=matches, ranks=rank_stats, rows=rows)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    cli.add_argument("--upstream",type=Path,help="Optionally verify using the original pinned diag_graphiti.py")
    cli.add_argument("--experiment",choices=STUDIES,required=True)
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--check",action="store_true")
    action.add_argument("--out",type=Path)
    args = cli.parse_args()
    result = build(args.reports,args.experiment,args.upstream)
    if args.check:
        folder = evidence_path.LOADERS[args.experiment][0]
        path = args.reports/folder/"stalebench.json"
        require(strict_json(path.read_text("utf-8")) == result, "Different selector comparison")
    else:
        with args.out.open("xb") as f:
            f.write(analyze.safe_payload(canonical(result) + "\n"))
    print("Source check", REVISION if args.upstream else "local rules")
    for t,v in result["matched"].items():
        print(t, "all, critical", v["all"]["returned"]["n"], v["critical"]["returned"]["n"])
        for k,part in v.items():
            print(k, {p:(x["equal"],x["same_presentation"]) for p,x in part.items()})
    for t,v in result["ranks"].items():
        for p,a in v.items():
            print(t,p,"k=1,5 passes/gains/losses",
                  [(x["after"],len(x["gain"]),len(x["loss"])) for x in a.values()])


if __name__ == "__main__":
    main()
