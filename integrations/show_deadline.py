"""Build an offline view of the Hindsight chime questions and the recorded replies."""
from __future__ import annotations

from html import escape
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import crossread
import reader_matrix
import transfer
import transfer_compare
from analyze import safe_payload
from receipts import load_records, require

STORY = "chime"
BRANCH = "correction"
CUTOFF = {"early":"August 16","late":"August 18"}
LABELS = {"returned":"All notes","received":"Notes received in time","linked":"Both messages"}
SENT = ("August 15","August 17")
WORDS = ("bronze","copper")


def example(root):
    plan = transfer.corpus()
    ep, = (e for e in plan if (e["name"],e["variant"]) == (STORY,BRANCH))
    reports = ep["ops"][1:3]
    require(all(r["author"] == "Ilia" and r["at"].startswith("2031-08-"+stamp[-2:]) and
                word in r["text"] and "August 4" in r["text"]
                for r,stamp,word in zip(reports,SENT,WORDS,strict=True)),
            "Expected the two versions of the same report")
    ids = [r["id"] for r in reports]
    jobs,binary = crossread.plan(root,"transfer")
    frames = {}
    for model in crossread.MODELS:
        cells,_ = transfer_compare.read(root,"transfer",model,plan,jobs,binary)
        answers = load_records(root/"readers-transfer"/model,"answers")
        for t in CUTOFF:
            for p in LABELS:
                key = STORY,BRANCH,t,p
                row = cells[key]
                result = answers[row["call"]-1]["result"]
                job = jobs[row["call"]-1]
                payload,mapping = transfer.context(*job["args"])
                target = int(t == "late")
                key_claim, = job["gold"]["claims"]
                require(key_claim["proofs"] == [[ids[target]]] and key_claim["value"] == WORDS[target]
                        and CUTOFF[t] in payload["question"] and payload["now"].startswith("2031-08-20"),
                        "Check the expected report or deadline")
                shown = ids[:1] if (p,t) == ("received","early") else ids
                require(result["shown"] == shown and list(mapping.values()) == shown,
                        "Unexpected citation labels")
                evidence = []
                for note in payload["evidence"]:
                    label, = note["reports"]
                    evidence.append((SENT[ids.index(mapping[label])],note["text"]))
                require(len(evidence) == (2 if p == "linked" or (t,p) == ("early","received") else 4)
                        and {date for date,_ in evidence} == set(SENT[:len(shown)]),
                        "Displayed notes differ from the guide")
                inputs = dict(evidence=evidence,question=payload["question"],expected=WORDS[target],
                              required=SENT[target])
                frame = frames.setdefault((t,p),dict(inputs=inputs,replies={}))
                require(inputs == frame["inputs"], "Readers saw different evidence")
                reply = result["reply"]
                if reply["action"] == "clarify":
                    value,cited = "Please clarify",None
                    require(not reply["claims"] and row["cited"] is False, "Unexpected clarification")
                else:
                    claim, = reply["claims"]
                    proof, = claim["sources"]
                    idx = ids.index(proof)
                    require(reply["action"] == "answer" and proof in shown and claim["value"] == WORDS[idx]
                            and row["cited"] is (idx == target), "Unexpected value or source")
                    value,cited = claim["value"].capitalize(),SENT[idx]
                sample = {s:cell["cited"] for (s,b,when,policy),cell in cells.items()
                          if (b,when,policy) == (BRANCH,t,p)}
                require(len(sample) == 48 and None not in sample.values(), "Changed comparison denominator")
                frame["replies"][model] = dict(value=value,cited=cited,correct=row["cited"],
                                                count=sum(sample.values()),call=row["call"])
    require(len(frames) == 6 and list(CUTOFF) == list(reader_matrix.TIMES) and
            frames["late","returned"] == frames["late","received"], "Unexpected late difference")
    for (t,p),row in frames.items():
        m,q = row["replies"]["ministral"],row["replies"]["qwen"]
        expected = {("early","returned"):"Please clarify",("early","linked"):"Copper",
                    ("late","linked"):"Copper"}.get((t,p),"Bronze")
        require(q["correct"] and m["value"] == expected, "Review the explanation of this reply")
    return frames


def panel(t,p,frame):
    item = frame["inputs"]
    expected,src = item["expected"],item["required"]
    answers = []
    for model,label in (("qwen","Qwen"),("ministral","Ministral")):
        r = frame["replies"][model]
        status,verdict = ("yes","Correct") if r["correct"] else ("no","Miss")
        support = "Cited "+r["cited"] if r["cited"] else "No citation"
        answers.append(f'<article class="{status}"><h3>{label}</h3><strong>{escape(r["value"])}</strong>'
                       f'<p class="source">{support}</p><div class="grade">{verdict}</div></article>')
    fragments = "".join(f'<li><b>Ilia’s {date} message</b><p>{escape(text)}</p></li>'
                        for date,text in item["evidence"])
    replay = frame["replies"]
    explanation = {
        ("early","returned"):"Ministral asks for clarification even though the first message settles the question.",
        ("early","received"):"Both readers find bronze when the notes about the August 17 correction are out of view.",
        ("early","linked"):"Ministral chooses the correction. That message arrived a day too late.",
        ("late","returned"):"Ministral cites the first report. The correction is now in time.",
        ("late","received"):"Both messages are now in time. Checking the deadline leaves the same notes in view.",
        ("late","linked"):"Both readers choose the correction. This is the same pair of messages as before."
    }[t,p]
    why = ("The second message arrived after the deadline." if t == "early"
           else "Both arrived in time. Ilia’s second report replaced the first.")
    return f"""<section data-panel="{t}-{p}">
<div class="sub">Through {CUTOFF[t]} · {LABELS[p]}</div>
<h2>What did Ilia last report?</h2>
<div class="explain"><strong>{expected.capitalize()} · {src}.</strong> {why}</div>
<div class="answers">{''.join(answers)}</div>
<p class="reveal">{explanation}</p>
<details><summary>Read the question and evidence in order</summary>
<p>{escape(item['question'])}</p><ol>{fragments}</ol>
<p>Source headers show the date each message arrived. Generated notes can misdescribe who sent a report.</p>
<p>Recorded calls &nbsp; Qwen {replay['qwen']['call']} · Ministral {replay['ministral']['call']}</p>
</details></section>"""


def table(t,frames):
    rows = []
    for p,label in LABELS.items():
        sample = frames[t,p]["replies"]
        rows.append(f'<tr data-row="{t}-{p}"><th scope="row">{label}</th>'
                    f'<td>{sample["qwen"]["count"]}</td><td>{sample["ministral"]["count"]}</td></tr>')
    return f"""<div data-count="{t}"><h2>Across all 48 corrections</h2>
<p>How often did each AI give the right word and cite the right message for a deadline of <b>{CUTOFF[t]}</b>?</p>
<table><thead><tr><th scope="col">Evidence</th><th scope="col">Qwen</th><th scope="col">Ministral</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>"""


def render(root):
    data = example(root)
    body = (HERE/"deadline-template.html").read_text("utf-8")
    style = (HERE/"chime-template.html").read_text("utf-8").split("<style>",1)[1].split("</style>",1)[0]
    parts = dict(STYLE=style, PANELS="\n".join(panel(t,p,data[t,p]) for t in CUTOFF for p in LABELS),
                 TABLES="\n".join(table(t,data) for t in CUTOFF))
    for name,value in parts.items():
        token = "@@"+name+"@@"
        require(body.count(token)==1,"Wrong deadline template")
        body = body.replace(token,value)
    return safe_payload(body)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--out",type=Path)
    action.add_argument("--check",type=Path)
    args = cli.parse_args()
    output = render(args.reports)
    if args.check:
        require(output == args.check.read_bytes(), "Deadline demo differs from the recorded replies")
    else:
        with args.out.open("xb") as f:
            f.write(output)
    print("Verified the two deadlines, three evidence views and two readers")


if __name__ == "__main__":
    main()
