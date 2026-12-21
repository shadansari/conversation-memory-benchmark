"""Compare the same two notes under both citation numberings in an offline page."""
from __future__ import annotations

import argparse
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze
import export_displays
from membench.fixtures import canonical
from receipts import require

MODELS = ("qwen","ministral")
DATES = ("2031-08-15T14:00:00Z","2031-08-17T14:00:00Z")


def story(calls,rows):
    # Index by person so that exchanging dates leaves positions *and* labels fixed.
    needed = {}
    for r in rows:
        who = 0 if r["cutoff"]=="swapped" else 1
        display = calls[r["call"]]["display"]
        header, = (h for h in display["reports"] if h["label"]==r["label"])
        note, = (h for h in display["evidence"] if h["reports"]==[r["label"]])
        person = dict(name=header["reporter"],word=r["answer_key"],note=note["text"])
        require(needed.setdefault(who,person)==person and header["received"]==DATES[1],
                "Target, note or later date changed")
    people = [needed[0],needed[1]]
    require(people[0]["name"]!=people[1]["name"],"Indistinguishable speakers")
    frames = {}
    questions = {}
    for r in rows:
        c = calls[r["call"]]
        headers = c["display"]["reports"]
        given = c["display"]["evidence"]
        labels = [next(h["label"] for h in headers if h["reporter"]==p["name"]) for p in people]
        later = labels.index(r["label"])
        first_note = labels.index(given[0]["reports"][0])
        first_header = labels.index(headers[0]["label"])
        one = labels.index("R1")
        expected_headers = [dict(label=labels[i],reporter=people[i]["name"],received=DATES[int(i==later)])
                            for i in (first_header,1-first_header)]
        expected_notes = [dict(text=people[i]["note"],reports=[labels[i]])
                          for i in (first_note,1-first_note)]
        question = r["branch"]+str(later)
        text = c["display"]["question"]
        require(questions.setdefault(question,text)==text and sorted(labels)==["R1","R2"] and
                headers==expected_headers and given==expected_notes,"Mismatch in reconstructed display")
        key = question+str(first_note)+str(first_header)+str(one)
        record = frames.setdefault(key,dict(call=r["call"],replies={}))
        require(record["call"]==r["call"] and r["reader"] not in record["replies"] and
                r["response"] in ("answer","clarify") and r["status"]=="scored",
                "Duplicate or incomplete reply")
        reply = dict(value=r.get("value"),speaker=r.get("speaker"),label=r.get("chosen"),
                     source=r["citation_only"],exact=r["cited"])
        if reply["label"]=="?":
            claim, = c["readers"][r["reader"]]["result"]["reply"]["claims"]
            raw, = claim["sources"]
            require(raw.startswith("unmapped:"),"Unexpected citation mapping")
            reply["invalid"] = raw.removeprefix("unmapped:")
        record["replies"][r["reader"]] = reply
    keys = {q+"".join(bits) for q in ("any","named") for bits in product("01",repeat=4)}
    require(set(frames)==keys and all(set(f["replies"])==set(MODELS) for f in frames.values()),
            "Incomplete set of displays")
    return dict(people=people,questions=questions,frames=frames)


def data(root):
    calls,rows = export_displays.capture(root,"layout")
    grouped = {}
    for r in rows:
        grouped.setdefault(r["story"],[]).append(r)
    require(len(grouped)==34 and len(calls)==1088,"Different study population")
    return dict(cases={s:story(calls,group) for s,group in grouped.items()},
                dates=DATES,system=export_displays.template()["messages"][0]["content"])


def render(root):
    template = (HERE/"numbers-template.html").read_text("utf-8")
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
        require(output==args.check.read_bytes(),"Number comparison changed")
    else:
        with args.out.open("xb") as f:
            f.write(output)
    print("Checked 34 stories, 1,088 displays and 2,176 answers")
