"""Generate an offline, case-level version of the two-reader figure from verified replies."""
from __future__ import annotations

from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent),str(HERE)]
import crossread
import question_mix
import value_sensitivity
from analyze import safe_payload
from membench.fixtures import canonical, fingerprint
from membench.runner import strict_json
from receipts import load_records,require

TEMPLATE=HERE/"transition-template.html"
VIEWS=("returned","valid_only")
BRANCHES=("disagree","correction")
MODELS=("qwen","ministral")
LEVELS=value_sensitivity.LEVELS


def public_claim(c, messages):
    indices = [m["id"] for m in messages]
    return dict(value=c["value"],speaker=c["speaker"],
                sources=[indices.index(k)+1 if k in indices else None for k in c["sources"]])


def extract(reply, messages, expected, grades, exact):
    mapping=[m["id"] for m in messages if m["id"] in reply["shown"]]
    require(mapping==reply["shown"] and expected in (1,2), "Unknown display source")
    label=messages[expected-1]["id"] in mapping
    require(grades["exact"] is exact and (label or not any(grades.values())),
            "Impossible proof or different original grade")
    response=reply.get("reply",{})
    claims=[public_claim(c,messages) for c in response.get("claims",[]) if exact is not None]
    return dict(action=response.get("action") if exact is not None else "ungraded",
                claims=claims,call=reply["call"],label=label,grades=grades)


def details(root,phase):
    path=root/("readers-"+phase)
    test=value_sensitivity.build(root,phase)
    require(test==strict_json((path/"values.json").read_text("utf-8")),"Changed answer audit")
    schedule=crossread.planned_episodes(phase)
    index={(e["name"],e["variant"]):e for e in schedule}
    names=list(dict.fromkeys(e["name"] for e in schedule))
    readings={}
    for model in MODELS:
        rows=strict_json((path/model/"analysis.json").read_text("utf-8"))["rows"]
        library=load_records(path/model,"answers")
        readings[model]={}
        for r in rows:
            if r["cutoff"]!="late" or r["branch"] not in BRANCHES or r["policy"] not in VIEWS:
                continue
            s,b,p=r["story"],r["branch"],r["policy"]
            record=library[r["call"]-1]["result"]
            first,second=index[s,b]["ops"][1:3]
            expected=1 if b=="disagree" else 2
            levels=test["readers"][model]["criteria"]
            grades={}
            for level in LEVELS:
                item=levels[level][b]
                require(s not in item["missing"],"Question marked missing despite logged answer")
                grades[level]=None if s in item["unresolved"][p] else s in item["passed"][p]
            exact=None if r["visible"] is None else (r["visible"] and r["proof"])
            require(r["call"]==record["call"] and (s,b,p) not in readings[model],"Wrong response")
            readings[model][s,b,p]=extract(record,[first,second],expected,grades,exact)
    items=[]
    for s in names:
        peer,self_=[index[s,b] for b in BRANCHES]
        first,second=peer["ops"][1:3]
        require(first==self_["ops"][1] and second["text"]==self_["ops"][2]["text"] and
                first["author"]==self_["ops"][2]["author"]!=second["author"],"Sender contrast changed")
        require(first["at"]=="2031-08-15T14:00:00Z" and
                second["at"]==self_["ops"][2]["at"]=="2031-08-17T14:00:00Z",
                "Receipt date changed")
        question,=[op for op in peer["ops"] if peer["groups"].get(op["id"])=="late"]
        require([question["text"]]==[op["text"] for op in self_["ops"] if self_["groups"].get(op["id"])=="late"],
                "Question changed")
        result={b:{m:[readings[m].get((s,b,p)) for p in VIEWS] for m in MODELS} for b in BRANCHES}
        for b,r in result.items():
            presence=[v is not None for pair in r.values() for v in pair]
            require(all(presence) or not any(presence),"Partial presentation")
            if any(presence):
                for a,c in zip(r["qwen"],r["ministral"],strict=True):
                    require(a["call"]==c["call"] and a["label"]==c["label"],"Reader maps disagree")
            else:
                require(all(s in test["readers"][m]["criteria"]["exact"][b]["missing"] for m in MODELS),
                        "Missing story without a recorded store failure")
        items.append(dict(id=s,topic=peer["family"],person=first["author"],peer=second["author"],
                          reports=[first["text"],second["text"]],question=question["text"],
                          required=[first["facts"][0]["value"],second["facts"][0]["value"]],result=result))
    totals={}
    for m in MODELS:
        totals[m]={}
        for level,scope in test["readers"][m]["criteria"].items():
            group=scope["both_branches"]
            totals[m][level]={k:v for k,v in group.items() if k!="exchanges"}
            totals[m][level]["swaps"]=len(group["exchanges"])
            totals[m][level]["pair"]=[scope["pair"]["comparison"][tag] for tag in ("before","after")]
    require(len(items)==48,"Unexpected figure denominator")
    groups=strict_json((path/"populations.json").read_text("utf-8"))
    complete=groups["complete"]["cases"]
    require(groups["phase"]==phase and set(complete)<=set(names),"Unexpected population")
    def compact(results):
        pooled=results["pooled"]
        matrix=pooled["matrix"]
        pair=results["changes"]["pair"]
        return dict(n=results["n"],returned=pooled["before"],valid_only=pooled["after"],
                    gain=matrix["miss"]["pass"],loss=matrix["pass"]["miss"],
                    retained=matrix["pass"]["pass"],miss=matrix["miss"]["miss"],
                    unknown=pooled["n"]-pooled["scoreable"],swaps=len(results["exchanges"]),
                    pair=[pair["before"],pair["after"]])
    def scope(key):
        return {m:{k:compact(groups[key]["readers"][m][k]) for k in LEVELS} for m in MODELS}
    require(totals==scope("observed"),"Pair totals inconsistent")
    weights=question_mix.build(root,phase)
    require(weights==strict_json((path/"mix.json").read_text("utf-8")),"Different weighted comparison")
    def tie(scope):
        row=weights["groups"][scope]["readers"]
        return {m:{level:row[m][level]["tie"] for level in LEVELS} for m in MODELS}
    return dict(items=items,totals=totals,complete=complete,complete_totals=scope("complete"),
                ties={s:tie(s) for s in ("observed","complete")},
                suite=fingerprint(schedule))


def render(studies):
    payload=canonical(studies)
    payload=payload.replace("&",r"\u0026").replace("<",r"\u003c").replace(">",r"\u003e")
    template=TEMPLATE.read_text("utf-8")
    require(template.count("@@DATA@@")==1, "Invalid template")
    require(json.loads(payload).keys()==studies.keys(),"Wrong embedded studies")
    return safe_payload(template.replace("@@DATA@@",payload))


def html(root,phases):
    require("study" in phases and len(phases)==len(set(phases)), "Need the original study once")
    return render({p:details(root,p) for p in phases})


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    cli.add_argument("--studies",nargs="+",choices=("study","wording"),default=["study"])
    action=cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--out",type=Path)
    action.add_argument("--check",type=Path)
    args=cli.parse_args()
    data=html(args.reports,args.studies)
    if args.check:
        require(args.check.read_bytes()==data,"Different figure or answer data")
    else:
        with args.out.open("xb") as f:
            f.write(data)
    print(len(data),"bytes",", ".join(args.studies))


if __name__=="__main__":
    main()
