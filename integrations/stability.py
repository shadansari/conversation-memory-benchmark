"""Two fresh sessions per model on every original late disagreement and correction comparison."""
from __future__ import annotations

from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import crossread
import reader_audit
from membench.fixtures import canonical, fingerprint
from membench.runner import strict_json
from reader_matrix import group_pass
from receipts import require, load_records
from transfer_compare import changes

REPEATS = ("stability-a","stability-b")
PHASES = ("study",*REPEATS)
VIEWS = ("returned","valid_only")
CORE = ("disagree","correction")
GROUPS = {"disagree":CORE[:1],"correction":CORE[1:],"pair":CORE}
COMPARE = ("completion","parsed","values","visible","proof","cited")


def relevant(link):
    return link["branch"] in CORE and link["policy"] in VIEWS and link["cutoff"]=="late"


def identity(link):
    return link["story"],link["branch"],link["policy"]


def expand(original,phase):
    """One job per occurrence, even if two presentations happen to match exactly."""
    require(phase in REPEATS,"Wrong repeat")
    jobs = []
    for i,old in enumerate(original,1):
        for link in old["occurrences"]:
            if not relevant(link):
                continue
            token = fingerprint([phase,old["token"],identity(link)])
            keep = {k:link[k] for k in ("story","branch","cutoff","id","policy")}
            location = dict(**keep,section="repeat",reference_call=i)
            jobs.append(dict(old,token=token,occurrences=[location]))
    require(len(jobs)==len({j["token"] for j in jobs})==len({identity(j["occurrences"][0]) for j in jobs}),
            "Duplicate occurrence")
    return sorted(jobs,key=lambda j:j["token"])


def schedule(root):
    original,binary = crossread.plan(root,"study")
    plans = {"study":original}
    report = {}
    for phase in REPEATS:
        jobs=expand(original,phase)
        plans[phase]=jobs
        locations = [identity(j["occurrences"][0]) for j in jobs]
        stories = {k[0] for k in locations}
        require(len(stories)==48 and set(locations)=={(s,b,p) for s in stories for b in CORE for p in VIEWS},
                "Missing critical comparison")
        report[phase] = dict(calls=len(jobs),inputs=len({j["digest"] for j in jobs}),
                             original_calls=len({j["occurrences"][0]["reference_call"] for j in jobs}),
                             order=fingerprint(locations),tokens=fingerprint([j["token"] for j in jobs]))
    require(len({s["order"] for s in report.values()})==len(REPEATS), "Same repeat order")
    return plans,binary,report


def read(root, phase, jobs, binary, name):
    folder = root/("readers-"+phase)/name
    data = crossread.analyze(jobs,crossread.MODELS[name],folder,binary,crossread.planned_episodes(phase))
    crossread.policies.verify(folder,data)
    calls = load_records(folder,"calls")
    replies = load_records(folder,"answers")
    rows = {}
    for r in data["rows"]:
        if not relevant(r):
            require(phase=="study", "Unexpected repeat")
            continue
        k = identity(r)
        i = r["call"]-1
        require(k not in rows and r["answerable"] and r["id"]==jobs[i]["args"][1]["id"],
                "Unexpected question")
        c = calls[i]
        result = replies[i]["result"]
        status = reader_audit.format_status(result)
        reply = result.get("reply",{})
        values = [v["value"] for v in reply["claims"]] if status=="scored" else None
        rows[k] = dict(call=i+1,reference=r.get("reference_call",i+1),question=r["id"],
                       shown=result["shown"],input=c["input_sha256"],completion=c["output_sha256"],
                       parsed=r["response"],values=values,visible=r["visible"],proof=r["proof"],
                       cited=reader_audit.joint_grade([r]),format=status)
    require(len(rows)==192,"Incomplete repeat")
    usage = {k:data[k] for k in ("calls","prompt_tokens","completion_tokens","seconds")}
    return rows,usage


def compact(runs):
    records=[]
    initial=runs["study"]
    for key in sorted(initial):
        group = [runs[p][key] for p in PHASES]
        require(all(v["reference"]==initial[key]["call"] and v["input"]==initial[key]["input"]
                    and v["shown"]==initial[key]["shown"] and v["question"]==initial[key]["question"]
                    for v in group),"The repeat changed the input or label map")
        delta = [m for m in COMPARE if any(v[m]!=group[0][m] for v in group[1:])]
        records.append(dict(story=key[0],branch=key[1],policy=key[2],calls=[r["call"] for r in group],
                            status=[r["cited"] for r in group],formats=[r["format"] for r in group],
                            differences=delta))
    return records


def stability(per_phase,stories):
    """A stable state requires three concordant and scored outcomes."""
    require(len(per_phase)==3,"Expected original and two more evaluations")
    stable = {k:[] for k in ("retained","gain","loss","miss","open","inconsistent")}
    for s in sorted(stories):
        ordered=[pair[s] for pair in per_phase]
        a,b=ordered[0]
        if any(None in pair for pair in ordered):
            bucket="open"
        elif len(set(ordered))!=1:
            bucket="inconsistent"
        else:
            bucket=("retained" if a and b else "loss" if a else "gain" if b else "miss")
        stable[bucket].append(s)
    return stable


def analyze(runs):
    records = compact(runs)
    stories = {s for s,_,_ in runs["study"]}
    changed = {m:sum(m in row["differences"] for row in records) for m in COMPARE}
    same = {}
    for phase,run in runs.items():
        comparisons = [(run[s,b,"returned"],run[s,b,"valid_only"]) for s in sorted(stories) for b in CORE]
        identical = [(a,b) for a,b in comparisons if a["input"]==b["input"] and a["shown"]==b["shown"]]
        require(phase=="study" or all(a["call"]!=b["call"] for a,b in identical), "Reused control answer")
        same[phase] = dict(n=len(identical),**{m:sum(a[m]!=b[m] for a,b in identical) for m in COMPARE})
    layout = {}
    for key,branches in GROUPS.items():
        pairs,reports = [],{}
        for phase,run in runs.items():
            before,after = [{s:group_pass([run[s,b,p] for b in branches]) for s in stories} for p in VIEWS]
            pairs.append({s:(before[s],after[s]) for s in stories})
            reports[phase] = changes(before,after)
        stable = stability(pairs,stories)
        require(set(stable["loss"])<=set(reports["study"]["losses"]) and
                set(stable["gain"])<=set(reports["study"]["gains"]), "New stable event")
        layout[key]=dict(runs=reports,stable=stable)
    swaps = set(layout["disagree"]["stable"]["loss"]) & set(layout["correction"]["stable"]["gain"])
    return dict(n=len(records),different=changed,identical_views=same,groups=layout,
                stable_exchanges=sorted(swaps),rows=records)


def build(root):
    plans,binary,report=schedule(root)
    readers = {}
    previous = strict_json((root/"readers-study"/"proofs.json").read_text("utf-8"))
    for name in crossread.MODELS:
        runs,usage={},{}
        for phase,jobs in plans.items():
            runs[phase],cost=read(root,phase,jobs,binary,name)
            if phase in REPEATS:
                usage[phase]=cost
        summary=analyze(runs)
        for key,item in summary["groups"].items():
            before = previous["readers"][name]["tests"][key]["changes"]["strict"]
            require(item["runs"]["study"]["matrix"]==before["matrix"], "Original comparison changed")
        readers[name]=dict(usage=usage,**summary)
    return dict(plans=report,readers=readers)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    action=cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--plan",action="store_true")
    action.add_argument("--out",type=Path)
    action.add_argument("--check",action="store_true")
    args=cli.parse_args()
    if args.plan:
        print(schedule(args.reports)[2])
        return
    data=build(args.reports)
    if args.check:
        require(strict_json((args.reports/"readers-study/stability.json").read_text("utf-8"))==data,
                "Different reader repeat")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(data)+"\n"))
    for name,result in data["readers"].items():
        print(name,result["different"],"stable exchanges",len(result["stable_exchanges"]))
        for label,group in result["groups"].items():
            print(label,{k:len(v) for k,v in group["stable"].items()})


if __name__=="__main__":
    main()
