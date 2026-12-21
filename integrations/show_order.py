"""Make one offline replay of the roof example using the fresh date and note-order comparison."""
from __future__ import annotations

import argparse
from html import escape
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import crossread
import receipt_order as audit
import reader_audit
from analyze import safe_payload
from membench.runner import strict_json
from reader import context
from receipts import load_records, require

WORDS = {"R1":"slate","R2":"tile"}
WHO = {"R1":"Arin","R2":"Ada"}
MODELS = {"qwen":"Qwen","ministral":"Ministral"}
ORDERS = {"returned":"As found","valid_first":"Current notes first","reverse":"Reversed"}


def frame_data(jobs):
    frames = {}
    for job in jobs:
        for link in job["occurrences"]:
            if link["story"]!="roof":
                continue
            q,t,p = k = link["branch"],link["cutoff"],link["policy"]
            data,ids = context(*job["args"])
            claim, = job["gold"]["claims"]
            source = audit.wanted(q,t)
            days = {r["label"]:"August "+r["received"][8:10] for r in data["reports"]}
            require({r["label"]:r["reporter"] for r in data["reports"]}==WHO and
                    set(days.values())=={"August 15","August 17"} and
                    all(r["received"].startswith("2031-08") for r in data["reports"]) and
                    claim==dict(value=WORDS[source],speaker="",proofs=[[ids[source]]]) and
                    "Thatch Point on August 4" in data["question"] and k not in frames,
                    "Unexpected assignment for roof")
            labels = [n["reports"] for n in data["evidence"]]
            require(sorted(labels)==[["R1"],["R1"],["R2"],["R2"]],"Different roof notes")
            frames[k] = dict(days=days,question=data["question"],evidence=data["evidence"],
                             source=source,ids=ids,token=job["token"],results={})
    require(frames.keys()==set(product(audit.QUESTIONS,audit.DATES,ORDERS)), "Incomplete roof comparison")
    return frames


def reply(result,ids):
    if reader_audit.format_status(result)!="scored":
        return "Ungraded", "Incomplete reply"
    record = result["reply"]
    if record["action"]=="unknown":
        return "I don’t know", "No citation"
    if record["action"]=="clarify":
        return "Please clarify", "No citation"
    claims = record["claims"]
    named = {v:label+" · "+WHO[label] for label,v in ids.items()}
    words = [((c["speaker"]+" reported ") if c["speaker"] else "")+c["value"] for c in claims]
    proofs = [named.get(s,"Unmapped citation") for c in claims for s in c["sources"]]
    return " / ".join(words),", ".join(proofs) or "No citation"


def example(root):
    folder = root/"readers-receipt-study"
    jobs,binary = crossread.plan(root,"receipt-study")
    plan = audit.inventory(jobs,"study")
    data = audit.build(root,"study",jobs,binary,plan)
    require(data==strict_json((folder/"comparison.json").read_text("utf-8")), "Stale comparison")
    frames = frame_data(jobs)
    for name,r in data["readers"].items():
        answers = load_records(folder/name,"answers")
        rows = strict_json((folder/name/"analysis.json").read_text("utf-8"))["rows"]
        for cell in rows:
            if cell["story"]!="roof":
                continue
            q,t,p = cell["branch"],cell["cutoff"],cell["policy"]
            frame = frames[q,t,p]
            ans = answers[cell["call"]-1]
            require(ans["token"]==frame["token"] and name not in frame["results"],"Wrong reader request")
            word,proof = reply(ans["result"],frame["ids"])
            grade = reader_audit.joint_grade([cell])
            exact,cited = (r[metric][q] for metric in ("exact","citation"))
            scores = exact["by_dates"][t]["orders"][p]
            sources = cited["by_dates"][t]["orders"][p]
            require(set(scores["passed"])<=set(sources["passed"]) and
                    scores["unresolved"]==sources["unresolved"] and
                    ("roof" in sources["passed"])==(grade is True),"Check source-only grade in the roof example")
            require(scores["observed"]==48 and ("roof" in scores["passed"])==(grade is True) and
                    ("roof" in scores["unresolved"])==(grade is None), "Different cited grades")
            frame["results"][name] = dict(value=word,proof=proof,correct=grade,call=cell["call"],
                count=len(scores["passed"]),unresolved=len(scores["unresolved"]),source_count=len(sources["passed"]),
                four=len(exact["four"]["passed"]),four_source=len(cited["four"]["passed"]))
    require(all(frame["results"].keys()==MODELS.keys() for frame in frames.values()), "Missing display")
    return frames


def answer(name,item):
    state,mark = {True:("yes","Correct"),False:("no","Miss"),None:("open","Ungraded")}[item["correct"]]
    return (f'<article class="{state}"><h3>{MODELS[name]}</h3><strong>{escape(item["value"])}</strong>'
            f'<p class="source">{escape(item["proof"])}</p><p class="grade">{mark}</p></article>')


def panel(q,t,p,frame):
    src = frame["source"]
    why = ("Its receipt date is later." if q=="any" else
           f'The question asks for {WHO[src]}’s account. The receipt dates do not change it.')
    cards = "".join(answer(m,frame["results"][m]) for m in MODELS)
    notes = "".join(
        f'<li><b>{n["reports"][0]}</b> {escape(n["text"])}</li>' for n in frame["evidence"])
    times = "".join(f'<li><b>{k} · {owner}</b><span>{frame["days"][k]}</span></li>' for k,owner in WHO.items())
    receipt = " · ".join(f'{MODELS[name]} call {frame["results"][name]["call"]}' for name in MODELS)
    return f"""<div data-frame="{q}-{t}-{p}" hidden>
<p class="sub">Source labels and receipt dates</p><ul class="sources">{times}</ul>
<p class="sub">Notes in the order the AI saw them</p><ol class="evidence">{notes}</ol>
<div class="explain">Expected <strong>{WORDS[src]} · {src}</strong>. {why}</div>
<div class="answers">{cards}</div>
<details><summary>Exact question and record numbers</summary><p>{escape(frame['question'])}</p>
<p>{receipt}. The labels R1 and R2 identify the sources throughout.</p></details></div>"""


def numbers(row,yes,no):
    return (f'<span data-grade="citation">{row[yes]}</span>'
            f'<span data-grade="exact" hidden>{row[no]}</span>')


def table(q,t,frames):
    lines = []
    for p,label in ORDERS.items():
        cells = []
        for m in MODELS:
            row = frames[q,t,p]["results"][m]
            left = f' <small>({row["unresolved"]} ungraded)</small>' if row["unresolved"] else ""
            cells.append("<td>"+numbers(row,"source_count","count")+left+"</td>")
        lines.append(f'<tr data-order="{p}"><th scope="row">{label}</th>{"".join(cells)}</tr>')
    joint = "".join("<td>"+numbers(frames[q,t,"returned"]["results"][m],"four_source","four")+"</td>"
                    for m in MODELS)
    return f"""<table data-table="{q}-{t}" hidden><thead><tr>
<th scope="col">Note order</th><th scope="col">Qwen</th><th scope="col">Ministral</th></tr></thead>
<tbody>{"".join(lines)}</tbody><tfoot><tr><th scope="row">All four tests</th>{joint}</tr></tfoot></table>"""


def render(frames):
    template = (HERE/"order-template.html").read_text("utf-8")
    style = (HERE/"chime-template.html").read_text("utf-8").split("<style>",1)[1].split("</style>",1)[0]
    parts = dict(STYLE=style,PANELS="\n".join(panel(*k,frames[k]) for k in sorted(frames)),
                 TABLES="\n".join(table(q,t,frames) for q,t in product(audit.QUESTIONS,audit.DATES)))
    for name,value in parts.items():
        token = "@@"+name+"@@"
        require(template.count(token)==1,"Wrong order template")
        template = template.replace(token,value)
    return safe_payload(template)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out",type=Path)
    mode.add_argument("--check",type=Path)
    args = cli.parse_args()
    output = render(example(args.reports))
    if args.check:
        require(output==args.check.read_bytes(),"Different roof replay")
    else:
        with args.out.open("xb") as f:
            f.write(output)
    print("Verified 18 roof displays, 36 recorded replies and the 48-situation summaries")


if __name__=="__main__":
    main()
