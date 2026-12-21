"""Build an offline explorer of the 32 fresh disagreement searches and their display limits."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze
import crowded
import list_length
import export_displays
from membench.fixtures import canonical
from membench.runner import strict_json
from membench.trace import contains
from receipts import require

TITLES = {
    "lanes":"Which lane won?", "raceflag":"The starter’s flag", "bib":"The winning bib",
    "puzzle":"The puzzle piece","binding":"Notebook binding","inlay":"The stool inlay",
    "glaze":"The cup glaze","weave":"The rug pattern","roost":"The first bird",
    "beacon":"The flashing beacon","strata":"The sample pit","orchid":"The orchid",
    "overture":"The opening solo","projection":"The opening shot","dancer":"The dancer’s prop",
    "mural":"The canal mural",
}


def compact(ep,records,expected):
    ids = {op["id"]:i for i,op in enumerate(ep["ops"][1:9],1)}
    messages = [dict(author=m["author"],date=m["at"][:10],text=m["text"]) for m in ep["ops"][1:9]]
    searches = {}
    for q,row,docs,gold,_ in crowded.evidence(ep,records):
        check = expected[q["id"]]
        goal = ep["groups"][q["id"]]
        claim, = gold["claims"]
        (source,), = claim["proofs"]
        require(check["story"]==ep["name"] and check["goal"]==goal and
                ids[source]==ep["earlier" if goal=="named" else "changed"],"Wrong source for this search")
        notes = []
        for n,hit in enumerate(row["hits"],1):
            linked, = hit["sources"]
            notes.append(dict(n=n,text=hit["text"],message=ids[linked],active=hit["invalid_at"] is None,
                              match=source==linked and contains(hit["text"],claim["value"])))
        live = [v for v in notes if v["active"]]
        orders = dict(returned=notes,valid_first=live+[v for v in notes if not v["active"]],valid_only=live)
        for p,entries in orders.items():
            for limit,x in check["curve"].items():
                chosen = entries[:int(limit)]
                require(x[p]==dict(word=any(z["match"] for z in chosen),
                                   label=any(z["message"]==ids[source] for z in chosen)),
                        "Browser view differs from the recorded source check")
        searches[goal] = dict(question=q["text"],word=claim["value"],message=ids[source],notes=notes,
                              orders={p:[c["n"] for c in v] for p,v in orders.items()})
    first = searches["named"]["question"].split("addresses the question. ",1)[1]
    require(searches["any"]["question"].endswith(first),"Unexpected question pair")
    return dict(name=ep["name"],title=TITLES[ep["name"]],question=first,messages=messages,queries=searches)


# Results were collected at these limits only. Other limits do not inherit grades.
RUNS = {
    "5": ("crowded", {"returned":"returned", "valid_first":"valid_first", "valid_only":"valid_only"}),
    "10": ("depth", {"returned":"returned", "all_first":"valid_first", "all_only":"valid_only"}),
}
MODELS = ("qwen","ministral")


def recorded(root, screens, numbers):
    """Join each reply to its exact note list, with citations translated to original message numbers."""
    totals = {}
    for limit,(phase,mapping) in RUNS.items():
        calls,rows = export_displays.capture(root,phase)
        tests = strict_json((root/("readers-"+phase)/"comparison.json").read_text("utf-8"))["readers"]
        for r in rows:
            p = r["policy"]
            if r["branch"]!="disagree" or p not in mapping:
                continue
            name,goal,m = r["story"], r["cutoff"], r["reader"]
            view = mapping[p]
            item = screens[name]
            q = item["queries"][goal]
            src = numbers[name]
            expect = [q["notes"][i-1] for i in q["orders"][view][:int(limit)]]
            rec = calls[r["call"]]
            display = rec["display"]
            labels = {k:src[s] for k,s in rec["labels"].items()}
            seen = sorted({h["message"] for h in expect})
            require([h["text"] for h in display["evidence"]]==[h["text"] for h in expect] and
                    [[labels[l] for l in h["reports"]] for h in display["evidence"]]==
                    [[h["message"]] for h in expect] and list(labels.values())==seen and
                    [h["reporter"] for h in display["reports"]]==[item["messages"][i-1]["author"] for i in seen]
                    and [h["received"][:10] for h in display["reports"]]==[item["messages"][i-1]["date"] for i in seen]
                    and q["question"]==display["question"] and q["word"]==r["answer_key"] and
                    q["message"]==src[r["required_source"]],"Recorded response does not match the display")
            test = "disagree_"+goal
            scores = tests[m]["views"]
            comparison = scores[p][test] if phase=="crowded" else scores[test][p]
            require(r["status"]=="scored" and r["cited"] is (name in comparison["passed"]) and
                    comparison["observed"]==16 and not comparison["unresolved"],"Unexpected disagreement grade")
            entry = q.setdefault("answers",{}).setdefault(view,{}).setdefault(limit,{})
            require(m not in entry, "Duplicate answer")
            reply = rec["readers"][m]["result"]["reply"]
            claims = [dict(value=c["value"],speaker=c["speaker"],sources=[src.get(s) for s in c["sources"]])
                      for c in reply["claims"]]
            entry[m] = dict(action=reply["action"],claims=claims,cited=r["cited"],call=r["call"],
                            count=len(comparison["passed"]))
            group = totals.setdefault((view,limit,goal,m), [])
            if r["cited"]:
                group.append(name)
    for item in screens.values():
        for goal,q in item["queries"].items():
            require(q["orders"].keys()==q["answers"].keys(),"Missing presentation")
            for view,limits in q["answers"].items():
                require(limits.keys()==RUNS.keys(),"Missing length")
                for limit,answers in limits.items():
                    require(set(answers)==set(MODELS) and
                            all(a["count"]==len(totals[view,limit,goal,m]) for m,a in answers.items()),
                            "Missing reader or different total")
    for goal in ("named","any"):
        q = screens["lanes"]["queries"][goal]
        named = screens["lanes"]["queries"]["named"]["message"]
        for m in MODELS:
            r = q["answers"]["valid_first"]
            require(r["10"][m]["claims"][0]["sources"]==[named] and
                    r["10"][m]["cited"]==(goal=="named") and
                    (r["5"][m]["claims"][0]["sources"]==[q["message"]])==(goal=="any"),
                    "Recheck the relay example against the paper")


def data(root):
    study,packets,_ = crowded.analyze(root/"crowded")
    analyze.verify(root/"crowded",study)
    raw = list_length.build(root)
    require(raw==strict_json((root/"list-length.json").read_text("utf-8")),"Stale curves")
    bank = raw["crowded"]
    index = {r["query"]:r for r in bank["rows"]}
    screens = {ep["name"]:compact(ep,r,index) for ep,r in packets if ep["variant"]=="disagree"}
    require(screens.keys()==TITLES.keys() and all(len(x["queries"])==2 for x in screens.values()),
            "Missing disagreement or search")
    numbers = {ep["name"]:{m["id"]:i for i,m in enumerate(ep["ops"][1:9],1)}
               for ep,_ in packets if ep["variant"]=="disagree"}
    recorded(root,screens,numbers)
    example = screens["lanes"]["queries"]["named"]
    require(example["word"]=="two" and example["notes"][0]["match"] and
            example["orders"]["valid_first"][6]==1 and screens["lanes"]["queries"]["any"]["word"]=="four",
            "Different example in the paper")
    return dict(cases=[screens[s] for s in TITLES],
                curves={k:v["counts"] for k,v in bank["disagree"].items()})


def render(root):
    content = data(root)
    template = (HERE/"length-template.html").read_text("utf-8")
    style = (HERE/"chime-template.html").read_text("utf-8").split("<style>",1)[1].split("</style>",1)[0]
    require(template.count("@@DATA@@")==template.count("@@STYLE@@")==1,"Missing template slots")
    serialized = canonical(content).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    return analyze.safe_payload(template.replace("@@STYLE@@",style).replace("@@DATA@@",serialized))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out",type=Path)
    mode.add_argument("--check",type=Path)
    args = cli.parse_args()
    output = render(args.reports)
    if args.check:
        require(output==args.check.read_bytes(),"Different list explorer")
    else:
        with args.out.open("xb") as f:
            f.write(output)
    print("Verified 16 disagreements, two independent searches each, three policies, ten limits and 384 reader grades")


if __name__=="__main__":
    main()
