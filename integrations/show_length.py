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
    print("Verified 16 disagreements, two independent searches each, three policies and ten limits")


if __name__=="__main__":
    main()
