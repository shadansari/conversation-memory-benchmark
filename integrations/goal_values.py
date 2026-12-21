"""Check whether changing the value criterion hides gains or losses in contributor questions."""
from __future__ import annotations

from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import crossread
import objectives
import value_sensitivity
from membench.fixtures import canonical
from membench.runner import strict_json
from membench.trace import norm
from receipts import require,load_records
from transfer_compare import changes

TESTS = (*value_sensitivity.LEVELS,"citation_only")


def citation_only(cell, result, source):
    """A source selection can be right while the answer is wrong."""
    if cell["cited"] is None:
        return None
    reply = result["reply"]
    claims = reply["claims"]
    return reply["action"] == "answer" and len(claims) == 1 and claims[0]["sources"] == [source]


def evaluate(cells, jobs, answers, reports):
    grades, audit = {}, []
    for cell in cells:
        story,target,p = key = cell["story"],cell["target"],cell["policy"]
        job = jobs[cell["call"]-1]
        require(key not in grades and job["token"] == cell["token"], "Different reader keys")
        claim, = job["gold"]["claims"]
        source, = claim["proofs"][0]
        expected = reports[story][source]
        other, = (v for k,v in reports[story].items() if k != source)
        require(claim["value"] == expected and norm(other) != norm(expected), "Unexpected pair of values")
        result = answers[cell["call"]-1]["result"]
        status, _ = value_sensitivity.grade(cell,result,job,other)
        choice = citation_only(cell,result,source)
        require(not any(status.values()) or choice is True, "Answer passed without the right source")
        grades[key] = dict(status,citation_only=choice)
        if status["exact"] is None or (choice is True and not status["exact"]):
            audit.append(dict(story=story,target=target,policy=p,call=cell["call"],expected=expected,
                              source=source,other=other,format=cell["format"],reply=result.get("reply"),
                              grades=grades[key]))
    return grades,audit


def compare(graded, population, selectors, primary):
    summary = {}
    for policy in objectives.VIEWS[1:]:
        questions = {}
        for target in objectives.TARGETS:
            groups = {"all":population}
            if policy in selectors:
                cases=selectors[policy][target]["cases"]
                groups["promoted"] = [s for s in population if cases[s]["rank"]=="promoted"]
            by_group = {}
            for group,stories in groups.items():
                outcomes = {}
                for test in TESTS:
                    x,y = ({s:graded[s,target,p][test] for s in stories} for p in ("returned",policy))
                    outcomes[test] = changes(x,y)
                by_group[group] = outcomes
            check = primary["vs_returned"][policy]["groups"][target]
            full = by_group["all"]["exact"]
            require(all(full[k] == check[k] for k in ("matrix","n","before","after")) and
                    all(full[k] == sorted(check[k]) for k in ("gains","losses")),
                    "Exact grades differ from the goals comparison")
            if policy in selectors:
                filt = by_group["promoted"]["exact"]
                expected = selectors[policy][target]["matrix"]["promoted"]
                require(filt["gains"]==sorted(expected["gain"]) and filt["losses"]==sorted(expected["loss"]),
                        "Unmatched cases at first place")
            questions[target] = by_group
        summary[policy] = questions
    return summary


def build(root,phase):
    data = objectives.build(root,phase)
    directory = root/("readers-goal-"+phase)
    require(strict_json((directory/"comparison.json").read_text("utf-8")) == data, "Goal answers differ")
    ranks = strict_json((directory/"ranks.json").read_text("utf-8"))
    stories = sorted(data["plan"]["observed"])
    require(ranks["observed"] == stories and ranks["study"] == phase, "Mismatched ranking study")
    jobs,_ = crossread.plan(root,"goal-"+phase)
    reports = {ep["name"]:{o["id"]:o["facts"][0]["value"] for o in ep["ops"][1:3]}
               for ep in crossread.planned_episodes(phase) if ep["variant"]=="disagree"}
    readers = {}
    for model,v in data["readers"].items():
        answers = load_records(directory/model,"answers")
        grades,records = evaluate(v["grades"],jobs,answers,reports)
        scores = compare(grades,stories,ranks["readers"][model],v)
        readers[model] = dict(scores=scores,audit=records)
    return dict(study=phase,observed=stories,missing=data["plan"]["missing"],readers=readers)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--experiment",required=True,choices=("study","wording"))
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--out",type=Path)
    action.add_argument("--check",action="store_true")
    args=cli.parse_args()
    data=build(args.reports,args.experiment)
    if args.check:
        path=args.reports/("readers-goal-"+args.experiment)/"values.json"
        require(strict_json(path.read_text("utf-8")) == data,"Question sensitivity differs from replay")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(data)+"\n"))
    for model,run in data["readers"].items():
        print(model, {k:(x["before"],x["after"]) for k,x in run["scores"]["valid_first"]["any"]["all"].items()})


if __name__ == "__main__":
    main()
