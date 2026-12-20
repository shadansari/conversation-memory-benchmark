"""Follow the first source through filtering on late disagreements and corrections."""
from __future__ import annotations

from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import crossread
import evidence_path
import reader_matrix
from membench.fixtures import canonical
from membench.runner import strict_json
from receipts import require
from transfer_compare import changes

VIEWS = ("returned","valid_only")
BRANCHES = ("disagree","correction")
GROUPS = ("label_lost","only_literal_lost","retained","absent_at_start")


def inspect(job, message):
    hits = job["args"][-1]
    source = message["id"]
    flag = evidence_path.availability(hits,source,message["facts"][0]["value"],message["author"])
    require(flag["link"] == (source in job["headers"]), "Link and citation map disagree")
    return {k:flag[k] for k in ("link","direct")}


def classify(before,after):
    for k in ("first","second"):
        for row in (before,after):
            require(not row[k]["direct"] or row[k]["link"], "Literal without source")
        require(all(before[k][f] or not after[k][f] for f in ("direct","link")),
                "Filter introduced a source")
    if not before["first"]["direct"]:
        return "absent_at_start"
    if not after["first"]["link"]:
        return "label_lost"
    return "retained" if after["first"]["direct"] else "only_literal_lost"


def matched(a,b):
    """A comparison of recorded screens. Other properties of the evidence may differ."""
    return (a["snapshot"]==b["snapshot"] and all(
        r["group"]=="label_lost" and r["after"]["second"]["direct"] for r in (a,b)))


def summarize(data, names):
    out = {}
    for m in crossread.MODELS:
        vectors = [{s:data[s][m][i] for s in names} for i in range(2)]
        out[m] = changes(*vectors)
    return {"n":len(names),"cases":sorted(names),"readers":out,
            "changed_inputs":sum(data[s]["changed_input"] for s in names),
            "lost_required":sum(data[s]["lost_required"] for s in names)}


def counts(data,names):
    branches = {b:summarize(data[b], names) for b in BRANCHES}
    exchanges = {}
    for m in crossread.MODELS:
        losses = branches["disagree"]["readers"][m]["losses"]
        gains = branches["correction"]["readers"][m]["gains"]
        exchanges[m] = sorted(set(losses)&set(gains))
    return dict(n=len(names),exchanges=exchanges,**branches)


def build(root,phase):
    folder = root/("readers-"+phase)
    jobs,binary = crossread.plan(root,phase)
    schedule = crossread.planned_episodes(phase)
    paths = strict_json((root/phase/"path.json").read_text("utf-8"))
    snapshots = {(p["story"],p["branch"]):p["first"] for p in paths["rows"]}
    initial = strict_json((root/phase/"patterns.json").read_text("utf-8"))
    patterns = {p["story"]:p["branches"] for p in initial["rows"]}
    series = {m:reader_matrix.read(root,phase,m,schedule,jobs,binary)[0] for m in crossread.MODELS}
    results = strict_json((folder/"values.json").read_text("utf-8"))["readers"]
    data = {b:{} for b in BRANCHES}
    names = {e["name"] for e in schedule}
    for ep in schedule:
        name,b = ep["name"],ep["variant"]
        if b not in BRANCHES or (name,b) not in snapshots:
            continue
        key = (name,b,"late")
        rows = {m:[cells[key+(v,)] for v in VIEWS] for m,cells in series.items()}
        views = []
        digests = []
        for i in range(2):
            call, = {rows[m][i]["call"] for m in rows}
            job = jobs[call-1]
            digests.append(job["digest"])
            first,second = ep["ops"][1:3]
            entry = dict(call=call,first=inspect(job,first),second=inspect(job,second))
            required = "first" if b=="disagree" else "second"
            require(entry[required]["link"] or not any(rows[m][i]["cited"] for m in rows),
                    "Success without a direct citation label")
            views.append(entry)
        before,after = views
        group = classify(before,after)
        p = patterns[name][b]
        require(p["initial_literal"]==before["first"]["direct"] and
                p["literal_lost"]==(group in GROUPS[:2]) and p["first"]==snapshots[name,b],
                "First-source or snapshot inconsistency")
        changed = digests[0] != digests[1]
        require(changed == (before["call"] != after["call"]), "Reader key or header map changed")
        data[b][name] = dict(group=group,snapshot=snapshots[name,b],before=before,after=after,
                             changed_input=changed,
                             lost_required=before[required]["link"] and not after[required]["link"],
                             **{m:[r["cited"] for r in pair] for m,pair in rows.items()})

    strata = {}
    missing = {}
    for b,records in data.items():
        missing[b] = sorted(names-records.keys())
        strata[b] = {k:summarize(records,{s for s,r in records.items() if r["group"]==k}) for k in GROUPS}
        for m in series:
            reference = results[m]["criteria"]["exact"][b]
            require(reference["missing"]==missing[b] and
                    summarize(records,records)["readers"][m]==reference["comparison"],
                    "Changed grades or coverage")
    common = set(data["disagree"]) & set(data["correction"])
    same = {s for s in common if matched(*(data[b][s] for b in BRANCHES))}
    require(len(names)==48,"Unexpected denominator")
    return dict(phase=phase,scheduled=len(names),missing=missing,strata=strata,rows=data,
                matched=counts(data,same),remainder=counts(data,common-same))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--experiment",required=True,choices=tuple(crossread.STUDIES))
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--out",type=Path)
    action.add_argument("--check",action="store_true")
    args = cli.parse_args()
    result = build(args.reports,args.experiment)
    if args.check:
        path = args.reports/("readers-"+args.experiment)/"first_source.json"
        require(strict_json(path.read_text("utf-8"))==result,"First-source comparison changed")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(result)+"\n"))
    print("Missing",result["missing"])
    print("Branch, group, n, changed inputs, required labels lost, before/after/gains/losses/unresolved for",*crossread.MODELS)
    for b in BRANCHES:
        for k,group in (result["strata"][b] | {s:result[s][b] for s in ("matched","remainder")}).items():
            print(b,k,group["n"],group["changed_inputs"],group["lost_required"],
                  *[(v["before"],v["after"],len(v["gains"]),len(v["losses"]),
                                     v["n"]-v["scoreable"]) for v in group["readers"].values()])
    for k in ("matched","remainder"):
        print(k,result[k]["exchanges"])


if __name__=="__main__":
    main()
