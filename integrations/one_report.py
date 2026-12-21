"""Request a single cited answer after searching, without changing evidence or reference."""
from __future__ import annotations

from collections import Counter
from itertools import product
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze
import answer_sets
import crossread
import export_displays
from membench.fixtures import canonical, fingerprint
from membench.runner import strict_json
from membench.trace import contains
from reader import context
from receipts import require

SENTENCE = "Give a single answer and cite a single report."
VIEWS = ("returned","valid_first","ten","full")
VERSIONS = ("original","single")
GOALS = ("named","any")


def vocabulary():
    raw = strict_json((HERE/"crowded_cases.json").read_text("utf-8"))
    return {s["name"]:s["values"] for group in raw.values() for s in group}


def check_words(words,sentence):
    require(not any(contains(sentence,v) for vs in words.values() for v in vs),
            "A possible answer appears in the instruction")


def populate(bank,root):
    words = vocabulary()
    check_words(words,SENTENCE)
    original,binary = crossread.plan(root,"crowded")
    for job in original:
        for row in job["occurrences"]:
            if row["branch"]!="disagree" or row["policy"] not in VIEWS:
                continue
            path,q,reset,docs,hits = job["args"]
            require(not any(contains(SENTENCE,d["author"]) for d in docs.values()) and
                    "target" not in q and SENTENCE not in q["text"],"Unexpected name or key")
            revised = dict(q,text=q["text"]+" "+SENTENCE)
            for condition,op in zip(VERSIONS,(q,revised),strict=True):
                bank.add((path,op,reset,docs,hits),job["docs"],job["gold"],"single",
                         row["story"],row["cutoff"],condition,q["id"],row["policy"])
    return binary


def index(jobs,prior):
    cells = {}
    for job in jobs:
        for x in job["occurrences"]:
            if prior and (x["branch"]!="disagree" or x["policy"] not in VIEWS):
                continue
            if prior:
                key = x["story"],x["cutoff"],"original",x["policy"]
            else:
                key = x["story"],x["branch"],x["cutoff"],x["policy"]
            require(key not in cells,"Duplicate condition")
            cells[key] = job
    return cells


def inventory(root,jobs):
    old,_ = crossread.plan(root,"crowded")
    base = index(old,True)
    new = index(jobs,False)
    words = vocabulary()
    require(new.keys()==set(product(words,GOALS,VERSIONS,VIEWS)) and len(new)==256 and
            len(base)==128 and len({j["digest"] for j in jobs})==len(jobs),
            "Incomplete schedule or same prompt with different labels")
    for key,ref in base.items():
        story,goal,_,policy = key
        a,b = new[key],new[story,goal,"single",policy]
        display,labels = context(*ref["args"])
        changed,mapping = context(*b["args"])
        claim, = ref["gold"]["claims"]
        (source,), = claim["proofs"]
        # The word pair need not always be in the same order. Check against the original messages.
        docs = ref["docs"]
        pair = [(v["at"],k,v) for k,v in docs.items()
                if any(contains(v["text"],w) for w in words[story][:2])]
        earlier,later = sorted(pair)
        expected = earlier if goal=="named" else later
        require(a["token"]==ref["token"]!=b["token"] and
                a["gold"]==b["gold"]==ref["gold"] and expected[1]==source and
                contains(expected[2]["text"],claim["value"]) and
                earlier[2]["author"]!=later[2]["author"] and
                changed==dict(display,question=display["question"]+" "+SENTENCE) and
                mapping==labels and a["headers"]==b["headers"]==list(labels.values()),
                "Question, key or source layout differs beyond the instruction")
    return dict(stories=sorted(words),occurrences=len(new),calls=len(jobs),
                sha256=fingerprint([(j["token"],j["occurrences"]) for j in jobs]))


def summarize(cells,stories):
    per_view,reordered = {},{}
    for view in VIEWS:
        subset = {(s,g,v):cells[s,g,v,view] for s,g,v in product(stories,GOALS,VERSIONS)}
        counts = {}
        for v in VERSIONS:
            counts[v] = {}
            for g in GOALS:
                groups = {s:subset[s,g,v] for s in stories}
                counts[v][g] = {k:sorted(s for s,r in groups.items() if r[k] is True)
                                for k in (*answer_sets.TESTS,"multiple")}
                counts[v][g]["ungraded"] = sorted(s for s,r in groups.items() if r["cited"] is None)
        per_view[view] = dict(counts=counts,changes=answer_sets.compare(subset,stories,*VERSIONS))
    for v in VERSIONS:
        subset = {(s,g,p):cells[s,g,v,p] for s,g,p in product(stories,GOALS,VIEWS)}
        reordered[v]=answer_sets.compare(subset,stories,"returned","valid_first")
    return dict(views=per_view,reordered=reordered)


def read(records,rows,jobs,stories,name,earlier,old_rows):
    controls = {(r["story"],r["cutoff"],r["policy"]):r for r in old_rows if
                r["reader"]==name and r["branch"]=="disagree" and r["policy"] in VIEWS}
    repeats = dict(n=0,response=[],grade=[])
    cells = {}
    for r in rows:
        if r["reader"]!=name:
            continue
        s,g,v,p = key = tuple(r[k] for k in export_displays.KEY)
        n = r["call"]
        this = records[n]["readers"][name]["result"]
        grade = answer_sets.grade(r,this,jobs[n-1])
        require(key not in cells and (r["label"] is not None or not grade["cited"]),
                "Duplicate or unsupported answer")
        cells[key] = grade
        if v=="original":
            previous = controls.pop((s,g,p))
            old = earlier[previous["call"]]["readers"][name]
            require(old["input_sha256"]==records[n]["readers"][name]["input_sha256"] and
                    this["shown"]==old["result"]["shown"],"Changed repeat control")
            repeats["n"] += 1
            if crossread.response_digest(old["result"])!=crossread.response_digest(this):
                repeats["response"].append([s,g,p])
            if any(previous[k]!=r[k] for k in ("cited","visible","citation_only")):
                repeats["grade"].append([s,g,p])
    require(not controls and repeats["n"]==128 and len(cells)==256,"Missing question")
    return dict(**summarize(cells,stories),repeats=repeats,formats=dict(Counter(x["status"] for x in cells.values())))


def build(root,jobs,plan):
    data,rows = export_displays.capture(root,"single")
    earlier,old_rows = export_displays.capture(root,"crowded")
    readers = {}
    for name in crossread.MODELS:
        readers[name] = read(data,rows,jobs,plan["stories"],name,earlier,old_rows)
        stats = strict_json((root/"readers-single"/name/"analysis.json").read_text("utf-8"))
        readers[name]["usage"] = {k:stats[k] for k in ("calls","occurrences","seconds","model",
                                              "prompt_tokens","completion_tokens")}
    return dict(plan=plan,readers=readers)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--plan",action="store_true")
    action.add_argument("--out",type=Path)
    action.add_argument("--check",action="store_true")
    args = cli.parse_args()
    jobs,_ = crossread.plan(args.reports,"single")
    plan = inventory(args.reports,jobs)
    if args.plan:
        print(canonical(plan))
        sys.exit()
    result = build(args.reports,jobs,plan)
    if args.check:
        path = args.reports/"readers-single"/"comparison.json"
        require(strict_json(path.read_text("utf-8"))==result,"Different response or claim")
    else:
        with args.out.open("xb") as f:
            f.write(analyze.safe_payload(canonical(result)+"\n"))
    for name,r in result["readers"].items():
        print(name,r["formats"],r["repeats"])
        for v,c in r["views"].items():
            print(v,[(k,c["changes"]["cited"][k]["before"],c["changes"]["cited"][k]["after"])
                     for k in ("named","any","both")])
