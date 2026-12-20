"""Read both independently issued eight-report questions and compare selection at depth five."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import citation_limit
import crossread
import crowded
import reader_audit
import reader_matrix
from crowded_cases import BRANCHES, GOALS, corpus
from membench.fixtures import canonical
from membench.runner import strict_json
from receipts import load_records, require
from transfer_compare import changes, by_item


def groups(plan):
    cases = sorted({e["name"] for e in plan})
    criteria = {b+"_"+t:[(b,t)] for b in BRANCHES for t in GOALS}
    criteria.update(pair=[(b,"named") for b in ("disagree","correction")],
                    all_named=[(b,"named") for b in BRANCHES],
                    all_latest=[(b,"any") for b in BRANCHES],
                    goals=[("disagree",t) for t in GOALS],
                    all=[(b,t) for b in BRANCHES for t in GOALS])
    return {key:{s:tests for s in cases} for key,tests in criteria.items()}


def read(root, model, jobs, executable, target, phase="crowded"):
    require(phase in ("crowded","log"), "Unexpected eight-message reader phase")
    folder = root/("readers-"+phase)/model
    result = crossread.analyze(jobs,crossread.MODELS[model],folder,executable)
    crossread.policies.verify(folder,result)
    answers = load_records(folder,"answers")
    cells = {}
    for r in result["rows"]:
        k = r["story"],r["branch"],r["cutoff"],r["policy"]
        idx = r["call"]-1
        require(k not in cells and k in target and r["section"] == phase and r["answerable"],
                "Unexpected or duplicate question")
        status = reader_audit.format_status(answers[idx]["result"])
        require((status == "scored") == (r["visible"] is not None),"Unknown reply state")
        cited = reader_audit.joint_grade([r])
        require(cited is not True or target[k]["label"] is not None,"Impossible proof")
        cells[k] = dict(r,format=status,prompt=jobs[idx]["token"],cited=cited)
    require(cells.keys() == target.keys(),"Omitted comparison")
    usage = {k:result[k] for k in ("model","sha256","runtime_sha256","calls","distinct_inputs",
                                  "occurrences","seconds","prompt_tokens","completion_tokens")}
    usage["format"] = dict(Counter(reader_audit.format_status(r["result"]) for r in answers))
    return cells,usage


def summarize(cells, layout, limits):
    cases = set(layout["pair"])
    views, results, paired = {}, {}, {}
    for p in crowded.VIEWS:
        results[p] = {}
        views[p] = {}
        for k,tests in layout.items():
            score = reader_matrix.rollup(cells,tests,p)
            visible = reader_matrix.rollup(cells,tests,p,field="visible")
            require(score.keys() == visible.keys(),"Mismatched grades")
            results[p][k] = score
            data = by_item(score,cases)
            require(set(data["missing"]) == set(limits[p][k]["missing"]),"Wrong missing cases")
            data.update(visible=sum(v is True for v in visible.values()),
                        visible_open=sum(v is None for v in visible.values()))
            views[p][k] = data
    for p in crowded.VIEWS[1:]:
        paired[p] = {}
        for key, view in results[p].items():
            item = changes(results["returned"][key],view)
            require(not item["left_only"] and not item["right_only"],"Unpaired policy comparison")
            blocked = set(limits[p][key]["no_label"])
            item["blocked_losses"] = sorted(blocked & set(item["losses"]))
            item["open"] = [s for s in item["common"] if view[s] is None or results["returned"][key][s] is None]
            same = [s for s in item["common"] if all(
                cells[s,b,t,"returned"]["prompt"] == cells[s,b,t,p]["prompt"] for b,t in layout[key][s])]
            require(all(view[s] == results["returned"][key][s] for s in same),"Identical prompt changed")
            item["same_input"] = same
            paired[p][key] = item
    baseline = [r for r in cells.values() if "original" in r]
    require(len(baseline)*len(crowded.VIEWS) == len(cells) and all(r["policy"]=="ten" for r in baseline),
            "Missing ordinary answer")
    repeats = dict(n=len(baseline),response=sum(r["response"]!=r["original_reply"] for r in baseline),
                   visible=sum(r["visible"]!=r["original"] for r in baseline),
                   proof=sum(r["proof"]!=r["original_proof"] for r in baseline))
    return dict(views=views,vs_returned=paired,compared_to_first_qwen=repeats)


def build(root):
    plan = corpus()
    data,_,_ = crowded.analyze(root/"crowded")
    journal.verify(root/"crowded",data)
    layout = groups(plan)
    jobs,binary = crossread.plan(root,"crowded")
    targets = citation_limit.index(jobs,"crowded")
    require(len(targets) == data["completed"]*2*len(crowded.VIEWS),"Incomplete evidence bank")
    for r in data["rows"]:
        for t in GOALS:
            for p in crowded.VIEWS:
                available = targets[r["story"],r["branch"],t,p]["label"] is not None
                require(available == r[t]["views"][p]["label"],"Different evidence boundary")
    cells,readers = {},{}
    for name in crossread.MODELS:
        cells[name],usage = read(root,name,jobs,binary,targets)
        readers[name] = dict(usage=usage)
    limits = {p:{k:citation_limit.group(targets,cells,tests,p) for k,tests in layout.items()}
              for p in crowded.VIEWS}
    for name,observed in cells.items():
        readers[name].update(summarize(observed,layout,limits))
        for p,scope in limits.items():
            for k,v in scope.items():
                observed = readers[name]["views"][p][k]
                require(v["readers"][name]["passed"] == len(observed["passed"]) and
                        v["readers"][name]["visible"] == observed["visible"] and
                        observed["observed"] == v["observed"], "Grade reconstruction mismatch")
    return dict(limits=limits,readers=readers)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--out",type=Path)
    action.add_argument("--check",action="store_true")
    args = cli.parse_args()
    result = build(args.reports)
    if args.check:
        path = args.reports / "readers-crowded/comparison.json"
        require(strict_json(path.read_text("utf-8")) == result,"Different same-day comparison")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(result)+"\n"))
    for name,data in result["readers"].items():
        keys = ("disagree_named","correction_named","pair","all_named","all_latest","goals","all")
        print(name,keys)
        for p,block in data["views"].items():
            print(p,[len(block[k]["passed"]) for k in keys])


if __name__ == "__main__":
    main()
