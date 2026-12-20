"""Blind audit of reply meaning and report choice on the original late comparison."""
from __future__ import annotations

from collections import Counter

import crossread
import value_sensitivity
from membench.runner import strict_json
from receipts import load_records, require
from transfer_compare import changes

BRANCHES = ("disagree","correction")
VIEWS = ("returned","valid_only")
LABELS = {name:("pass","fail","uncertain") for name in ("meaning_grade","source_grade")}
FIELDS = ["first_message","second_message","question","asked_at","zone",
          "action","speaker","value","citations"]
MARKS = {"pass":True,"fail":False,"uncertain":None}


def response(result, sources):
    """Keep withheld labels out of the display. Cite originals in receipt order by name."""
    reply = result["reply"]
    action = reply["action"]
    if action in ("unknown","clarify"):
        require(not reply["claims"],"Nonanswer carries a claim")
        return dict(action=action,speaker="",value="",citations="None")
    require(action=="answer" and len(reply["claims"])==1,"Inspect unfamiliar response layout")
    claim, = reply["claims"]
    labels = [sources.get(k,"Unmapped") for k in claim["sources"]]
    return dict(action=action,speaker=claim["speaker"],value=claim["value"],
                citations=", ".join(labels) or "None")


def items(root,insert,message):
    """Re-evaluate the automatic criteria, then keep them only in the organizer mapping."""
    folder = root/"readers-study"
    original = value_sensitivity.build(root,"study")
    require(original==strict_json((folder/"values.json").read_text("utf-8")),"Answer grades changed")
    observed = strict_json((root/"study/path.json").read_text("utf-8"))
    complete = set(observed["early"]["complete"])
    episodes = {(ep["name"],ep["variant"]):ep for ep in crossread.planned_episodes("study")}
    out = {}
    for model in crossread.MODELS:
        criteria = original["readers"][model]["criteria"]
        rows = strict_json((folder/model/"analysis.json").read_text("utf-8"))["rows"]
        replies = load_records(folder/model,"answers")
        covered = set()
        for r in rows:
            s,b,p = r["story"],r["branch"],r["policy"]
            if b not in BRANCHES or p not in VIEWS or r["cutoff"]!="late":
                continue
            ep = episodes[s,b]
            reset,a,c = ep["ops"][:3]
            q, = [x for x in ep["ops"] if ep["groups"].get(x["id"])=="late"]
            result = replies[r["call"]-1]["result"]
            require(result["call"]==r["call"] and q["id"]==r["id"] and (s,b,p) not in covered,
                    "Repeated or mismatched response")
            covered.add((s,b,p))
            sources = {a["id"]:"First message",c["id"]:"Second message"}
            visible = dict(first_message=message(a),second_message=message(c),question=q["text"],
                           asked_at=q["at"],zone=reset["zone"],**response(result,sources))
            grades = {}
            for level,group in criteria.items():
                require(s not in group[b]["missing"],"Question incorrectly marked absent")
                grades[level] = None if s in group[b]["unresolved"][p] else s in group[b]["passed"][p]
            insert(out,visible,dict(story=s,branch=b,model=model,policy=p,grades=grades,
                                    call=r["call"],query=q["id"],complete=s in complete))
        require(len(covered)==192,"Incomplete set of original responses")
    return out


def joint(pair):
    if False in pair:
        return False
    return None if None in pair else True


def disagreement(selections, automatic):
    require(selections.keys()==automatic.keys(),"Missing machine grades")
    bins = Counter()
    audit = []
    def tag(grade):
        return "pass" if grade is True else "fail" if grade is False else "open"
    for key in sorted(selections):
        rated,auto = selections[key],automatic[key]
        bins[tag(rated),tag(auto)] += 1
        if rated is None or auto is None or rated!=auto:
            audit.append(dict(story=key[0],branch=key[1],policy=key[2],rated=rated,machine=auto))
    order = ("pass","fail","open")
    matrix = {a:{b:bins[a,b] for b in order} for a in order}
    return dict(rated_by_machine=matrix,inspect=audit)


def contrast(rows):
    stories = sorted({s for s,_,_ in rows})
    expected = {(s,b,p) for s in stories for b in BRANCHES for p in VIEWS}
    require(rows.keys()==expected,"Incomplete reply comparison")
    out = {}
    for key,branches in (("disagree",BRANCHES[:1]),("correction",BRANCHES[1:]),("pair",BRANCHES)):
        before,after = [{s:joint([rows[s,b,p] for b in branches]) for s in stories} for p in VIEWS]
        out[key] = changes(before,after)
    swaps = set(out["disagree"]["losses"]) & set(out["correction"]["gains"])
    return dict(observed=len(stories),exchanges=sorted(swaps),**out)


def summary(ratings, originals):
    require(ratings.keys()==originals.keys(),"Missing reply assignments")
    models = {}
    for model in crossread.MODELS:
        human = {}
        complete = {}
        machine = {v:{} for v in value_sensitivity.LEVELS}
        for code,entry in originals.items():
            graded = joint([MARKS[ratings[code][k]] for k in LABELS])
            for link in entry["links"]:
                if link["model"]!=model:
                    continue
                key = link["story"],link["branch"],link["policy"]
                require(key not in human,"Repeated response")
                human[key] = graded
                if link["complete"]:
                    complete[key] = graded
                for level,items_ in machine.items():
                    items_[key] = link["grades"][level]
        require(len(human)==192,"Incomplete reader assignments")
        comparisons = {k:disagreement(human,values) for k,values in machine.items()}
        models[model] = dict(**contrast(human),automatic=comparisons,complete=contrast(complete))
    return dict(unique=len(originals),occurrences=sum(len(v["links"]) for v in originals.values()),
                readers=models)
