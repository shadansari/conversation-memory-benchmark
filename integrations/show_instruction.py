"""Join the single-answer intervention to the displayed questions, reports and cited replies."""
from __future__ import annotations

from itertools import product
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze
import export_displays
import one_report
from membench.fixtures import canonical
from membench.runner import strict_json
from receipts import require
from show_length import MODELS, TITLES


def answer(call,record):
    labels = {v:k for k,v in call["labels"].items()}
    item = call["readers"][record["reader"]]["result"]
    require(record["status"]=="scored" and record["response"] in ("answer","clarify"),"Unexpected grade")
    claims = [dict(value=c["value"],speaker=c["speaker"],labels=[labels[s] for s in c["sources"]])
              for c in item["reply"]["claims"]]
    return dict(action=record["response"],claims=claims,correct=record["cited"],word=record["visible"],
                source=record["citation_only"],call=record["call"])


def view(query,records,calls,comparison,choices,story,goal,policy):
    a,b = (calls[records[v,MODELS[0]]["call"]] for v in one_report.VERSIONS)
    display = a["display"]
    require(b["display"]==dict(display,question=display["question"]+" "+one_report.SENTENCE) and
            a["labels"]==b["labels"] and a["target"]==b["target"] and
            display["question"]==query["question"] and
            a["target"]["required_source"]==query["source"] and
            a["target"]["answer_key"]==query["word"],"Question changed outside the intervention")
    replies = {}
    for m in MODELS:
        group = comparison[m]["views"][policy]
        changes = group["changes"]["cited"][goal]
        result = replies[m] = dict(before=changes["before"],after=changes["after"],
                                   gains=len(changes["gains"]),losses=len(changes["losses"]))
        for v,c in zip(one_report.VERSIONS,(a,b),strict=True):
            row = records[v,m]
            require(c["call"]==row["call"],"Reader display mismatch")
            r = result[v] = answer(c,row)
            require(r["correct"]==(story in group["counts"][v][goal]["cited"]),"Different pass set")
            if goal=="any":
                r["earlier"] = story in choices[m][policy][v]["earlier"]
    labels = a["labels"]
    require([h["label"] for h in display["reports"]]==list(labels),"Header order changed")
    return dict(headers=display["reports"],notes=display["evidence"],expected=a["target"]["label"],
                has_text=a["target"]["first_linked_word"] is not None,replies=replies)


def data(root):
    calls,rows = export_displays.capture(root,"single")
    comparison = strict_json((root/"readers-single/comparison.json").read_text("utf-8"))["readers"]
    choices = strict_json((root/"readers-single/choices.json").read_text("utf-8"))
    index = {}
    for row in rows:
        pair = index.setdefault((row["story"],row["branch"],row["policy"]),{})
        key = row["cutoff"],row["reader"]
        require(key not in pair,"Duplicate recorded reply")
        pair[key] = row
    require(set(index)==set(product(TITLES,one_report.GOALS,one_report.VIEWS)) and
            all(len(group)==4 for group in index.values()),"Incomplete set of answers")
    cases = {}
    for story,title in TITLES.items():
        queries = {}
        for goal in one_report.GOALS:
            original = index[story,goal,"full"]["original",MODELS[0]]
            call = calls[original["call"]]
            displayed = call["display"]
            header, = (h for h in displayed["reports"] if h["label"]==original["label"])
            text, = (n["text"] for n in displayed["evidence"] if n["reports"]==[header["label"]])
            query = dict(question=displayed["question"],word=original["answer_key"],message=text,
                         author=header["reporter"],received=header["received"],source=original["required_source"])
            query["views"] = {p:view(query,index[story,goal,p],calls,comparison,choices,story,goal,p)
                              for p in one_report.VIEWS}
            query.pop("source")
            queries[goal] = query
        short = {q["question"].split("addresses the question. ",1)[1] for q in queries.values()}
        require(len(short)==1 and queries["named"]["received"]<queries["any"]["received"],"Question mismatch")
        cases[story] = dict(title=title,question=short.pop(),queries=queries)
    return dict(cases=cases,sentence=one_report.SENTENCE,system=export_displays.template()["messages"][0]["content"])


def render(root):
    template = (HERE/"instruction-template.html").read_text("utf-8")
    style = (HERE/"chime-template.html").read_text("utf-8").split("<style>",1)[1].split("</style>",1)[0]
    require(template.count("@@DATA@@")==template.count("@@STYLE@@")==1,"Missing template slots")
    payload = canonical(data(root)).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    return analyze.safe_payload(template.replace("@@STYLE@@",style).replace("@@DATA@@",payload))


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out",type=Path)
    mode.add_argument("--check",type=Path)
    args = cli.parse_args()
    output = render(args.reports)
    if args.check:
        require(output==args.check.read_bytes(),"Instruction comparison changed")
    else:
        with args.out.open("xb") as f:
            f.write(output)
    print("Checked 16 stories, two questions, four views, two wordings and 512 grades")
