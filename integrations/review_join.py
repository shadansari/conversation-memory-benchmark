"""Combine two locked question forms and two evidence forms. Organizer use only."""
from __future__ import annotations

from itertools import product
from pathlib import Path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import blind
import crossread
import state_review as study
from receipts import require

# The two experiments test different policies and different numbers of questions.
DESIGNS = {
    "focus": ("study",48,"late","valid_only",("disagree","correction")),
    "crowded": ("crowded",16,"named","valid_first",("disagree","correction","latest")),
}


def assignment(root, scope):
    """Reconcile the hidden assignment with the actual source labels before joining any judgments."""
    phase, count, goal, policy, tests = DESIGNS[scope]
    keys = study.material(root,"key",scope)
    sets = study.material(root,"evidence",scope)
    rows = {}
    for code,item in keys.items():
        question, = item["links"]
        name = "latest" if question.get("goal")=="any" else question["branch"]
        row = rows.setdefault(question["story"],dict(questions={},sets={}))
        require(name not in row["questions"], "Unexpected duplicate question")
        row["questions"][name] = dict(item=code,source=question["expected"],query=question["query"])
    require(len(rows)==count and all(set(r["questions"])==set(tests) for r in rows.values()),
            "Incomplete question assignments")
    for code,item in sets.items():
        require(len({v["story"] for v in item["links"]})==1, "Set shared across situations")
        for link in item["links"]:
            row = rows[link["story"]]
            view = link["view"]
            require(view not in row["sets"] and link["branch"]=="disagree", "Duplicate evidence")
            row["sets"][view] = dict(item=code,literal=link["original_literal"])
    used = set()
    for job in crossread.plan(root,phase)[0]:
        for use in job["occurrences"]:
            s,p = use["story"],use["policy"]
            if (use["branch"],use["cutoff"])!=("disagree",goal) or p not in ("returned",policy):
                continue
            ref = rows[s]["questions"]["disagree"]
            claim, = job["gold"]["claims"]
            (source,), = claim["proofs"]
            order = list(job["docs"])
            name = (("first","second")[order.index(source)] if scope=="focus" else
                    "M"+str(order.index(source)+1))
            require((s,p) not in used and ref["query"]==use["id"] and ref["source"]==name,
                    "Question and evidence target different messages")
            used.add((s,p))
            panel = rows[s]["sets"][p]
            panel["label"] = source in job["headers"]
            require(not panel["literal"] or panel["label"], "Cannot have a linked word without that label")
    require(used==set(product(rows,("returned",policy))),"Missing evidence displays")
    for r in rows.values():
        require(set(r["sets"])=={"returned",policy}, "Unexpected view")
        x,y = r["sets"]["returned"], r["sets"][policy]
        require(x["item"]!=y["item"] or x==y, "Identical judgments have different source availability")
    return keys,sets,rows


def inventory(rows, policy):
    pairs = [(v["sets"]["returned"],v["sets"][policy]) for v in rows.values()]
    return dict(situations=len(pairs),identical=sum(a["item"]==b["item"] for a,b in pairs),
                lost_literal=sum(a["literal"] and not b["literal"] for a,b in pairs),
                lost_label=sum(a["label"] and not b["label"] for a,b in pairs),
                questions=sum(len(v["questions"]) for v in rows.values()),
                sets=len({v["item"] for pair in pairs for v in pair}))


def forms(scope, kind, originals, paths):
    require(len(paths)==2 and not paths[0].samefile(paths[1]), "Need independent forms")
    task = study.assignment_task(scope,kind)
    columns,choices = study.fields(task),study.LABELS[task]
    return [blind.read_form(p,columns,choices,expected=originals) for p in paths]


def question(ref, ratings):
    two = [r[ref["item"]] for r in ratings]
    return all(a["wording"]=="clear" and a["required_source"]==ref["source"] for a in two)


def support(panel, ratings):
    two = [r[panel["item"]] for r in ratings]
    answers = {a["first_source"] for a in two}
    meanings = {a["meaning"] for a in two}
    flags = []
    if len(meanings)!=1:
        flags.append("meaning differs")
    if len(answers)!=1:
        flags.append("support differs")
    if "uncertain" in answers or "uncertain" in meanings:
        flags.append("uncertain")
    conflict = any(a["first_source"]=="yes" and (a["meaning"]=="absent" or not panel["label"]) for a in two)
    if conflict:
        flags.append("yes without text or link")
    agreed = None
    if not conflict and len(answers)==1 and "uncertain" not in meanings|answers:
        agreed = answers=={"yes"}
    # The absence of a label limits what an adjudicator could recover. It is not a rating.
    possible = {agreed} if agreed is not None else {True,False}
    if not panel["label"]:
        possible = {False}
    return agreed,possible,flags


def transition(before, after, evidence, clear):
    a,possible_a,_ = before
    b,possible_b,_ = after
    if clear and a is not None and b is not None:
        return {(True,False):"loss",(False,True):"gain",(True,True):"retained",(False,False):"absent"}[a,b]
    x,y = evidence
    could_lose = x["item"]!=y["item"] and True in possible_a and False in possible_b
    return "unresolved_possible" if could_lose else "unresolved_other"


def summarize(rows, policy, key_forms, evidence_forms):
    names = ("loss","gain","retained","absent","unresolved_possible","unresolved_other")
    results = {}
    details = {}
    for s,data in sorted(rows.items()):
        questions = data["questions"]
        pending = {q:v["item"] for q,v in questions.items() if not question(v,key_forms)}
        x,y = (data["sets"][p] for p in ("returned",policy))
        a,b = (support(v,evidence_forms) for v in (x,y))
        review = {z["item"]:flags for z,(_,_,flags) in ((x,a),(y,b)) if flags}
        conditions = {}
        for test,clear in (("named","disagree" not in pending),("whole",not pending)):
            conditions[test] = dict(clear=clear,status=transition(a,b,(x,y),clear))
        literal = x["literal"] and not y["literal"]
        named = conditions["named"]["status"]
        differs = (not named.startswith("unresolved") and (named=="loss") != literal)
        reversal = policy=="valid_only" and a[0] is False and b[0] is True
        details[s] = dict(conditions=conditions,literal_loss=literal,unverified_questions=pending,
                          evidence_issues=review,before=x["item"],after=y["item"],
                          differs_from_literal=differs,gain_after_removal=reversal)
    for test in ("named","whole"):
        groups = {k:[s for s,v in details.items() if v["conditions"][test]["status"]==k] for k in names}
        resolved = [s for k in names[:4] for s in groups[k]]
        both = [s for s in groups["loss"] if details[s]["literal_loss"]]
        literal_only = sorted(s for s in resolved if s not in both and details[s]["literal_loss"])
        open_cases = set(rows)-set(resolved)
        require(sum(map(len,groups.values()))==len(rows), "Nonexhaustive judgment counts")
        low = len(groups["loss"])
        results[test] = dict(clear=sum(r["conditions"][test]["clear"] for r in details.values()),
                             resolved=len(resolved),counts={k:len(v) for k,v in groups.items()},groups=groups,
                             overlap=dict(both=both,review_only=sorted(set(groups["loss"])-set(both)),
                                          literal_only=literal_only,
                                          neither=sorted(set(resolved)-set(literal_only)-set(groups["loss"])),
                                          open_literal=sorted(s for s in open_cases if details[s]["literal_loss"])),
                             loss_range=[low,low+len(groups["unresolved_possible"])])
    queue = [s for s,d in details.items() if d["unverified_questions"] or d["evidence_issues"] or
             d["differs_from_literal"] or d["gain_after_removal"]]
    return dict(inventory=inventory(rows,policy),conditions=results,inspect=queue,details=details)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    cli.add_argument("--scope",required=True,choices=tuple(DESIGNS))
    cli.add_argument("--inventory",action="store_true",help="Verify counts only, no human judgments required")
    cli.add_argument("--questions",type=Path,nargs=2,metavar=("A","B"))
    cli.add_argument("--evidence",type=Path,nargs=2,metavar=("A","B"))
    args = cli.parse_args()
    if not ((args.inventory and not args.questions and not args.evidence) or
            (not args.inventory and args.questions and args.evidence)):
        cli.error("Use --inventory alone or provide both pairs of completed forms")
    scope = args.scope
    policy = DESIGNS[scope][3]
    keys,sets,rows = assignment(args.reports,scope)
    if args.inventory:
        output = inventory(rows,policy)
    else:
        output = summarize(rows,policy,forms(scope,"key",keys,args.questions),
                           forms(scope,"evidence",sets,args.evidence))
    print(json.dumps(output,sort_keys=True,indent=2))


if __name__=="__main__":
    main()
