"""Inspect one reader presentation or export every verified call and its uses."""
from __future__ import annotations

from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import crossread
import export_results
import reader
import reader_audit
from goal_values import citation_only
from membench.trace import contains
from receipts import load_records,require

PHASES = ("study","wording","transfer","positions-study","positions-wording",
          "goal-study","goal-wording","crowded","log","depth","receipt-study","receipt-wording","single","layout","cues")
KEY = ("story","branch","cutoff","policy")
COLUMNS = ["experiment",*KEY,"question_id","call","reader","label","first_link","first_linked_word",
           "answer_key","required_source","response","speaker","value","chosen","status",
           "visible","citation_only","cited"]


def template():
    # Keep the original insertion order for reproducing the exact request bytes.
    return dict(messages=[dict(role="system",content=reader.SYSTEM),dict(role="user",content=None)],
                response_format=dict(type="json_schema",json_schema=dict(
                    name="Response",schema=reader.SCHEMA,strict=True)),max_tokens=384,
                model=None,temperature=0,seed=42,stream=False,chat_template_kwargs=dict(enable_thinking=False))


def verify_request(pattern,record):
    """Verify the two wire requests without using a key or mapping to construct either one."""
    for item in record["readers"].values():
        request = dict(pattern,model=item["model"])
        system,user = pattern["messages"]
        content = json.dumps(record["display"],ensure_ascii=False)
        request["messages"] = [system,dict(user,content=content)]
        raw = json.dumps(request,ensure_ascii=False).encode()
        require(sha256(raw).hexdigest()==item["input_sha256"],"Exported prompt differs from recorded request")


def request(job,view=reader):
    """Rebuild only what the reader saw, keeping the decoding table and answer key separate."""
    display,labels = view.context(*job["args"])
    claim, = job["gold"]["claims"]
    (source,), = claim["proofs"]
    require(job["gold"]["action"]=="answer" and list(labels.values())==job["headers"] and
            source in job["docs"],"Expected one authorized source")
    label = next((k for k,v in labels.items() if v==source),None)
    matches = [(i,h["text"]) for i,h in enumerate(display["evidence"],1) if label in h["reports"]]
    first = next((i for i,text in matches if contains(text,claim["value"])),None)
    target = dict(required_source=source,answer_key=claim["value"],label=label,
                  first_link=matches[0][0] if matches else None,first_linked_word=first)
    return dict(display=display,labels=labels,target=target)


def response(row,item,entry):
    status = reader_audit.format_status(item)
    exact = reader_audit.joint_grade([row])
    source = entry["target"]["required_source"]
    citation = citation_only(dict(cited=exact),item,source)
    require((exact is None)==(status!="scored") and
            (citation is not True or entry["target"]["label"] is not None) and
            (exact is not True or citation is True),"Contradictory reader grade")
    data = dict(status=status,visible=row["visible"],citation_only=citation,cited=exact)
    if status=="scored":
        reply = item["reply"]
        data["response"] = reply["action"]
        if len(reply["claims"])==1:
            c, = reply["claims"]
            codes = {v:k for k,v in entry["labels"].items()}
            data.update(value=c["value"],speaker=c["speaker"],
                        chosen="|".join(codes.get(k,"?") for k in c["sources"]))
    return data


def capture(root,phase):
    require(phase in PHASES,"Unsupported reader comparison")
    jobs,binary = crossread.plan(root,phase)
    schedule = crossread.planned_episodes(phase)
    view = crossread.view_for(phase)
    records = {}
    for idx,job in enumerate(jobs,1):
        requests = [{key:r[key] for key in (*KEY,"id")} for r in job["occurrences"]]
        records[idx] = dict(experiment=phase,call=idx,uses=requests,**request(job,view),readers={})
    rows = []
    for name,model in crossread.MODELS.items():
        folder = root/("readers-"+phase)/name
        stats = crossread.analyze(jobs,model,folder,binary,schedule,view)
        crossread.policies.verify(folder,stats)
        answers = load_records(folder,"answers")
        calls = load_records(folder,"calls")
        for c,r in zip(calls,answers,strict=True):
            rec = records[c["id"]]
            item = r["result"]
            rec["readers"][name] = dict(model=model,input_sha256=c["input_sha256"],result=item)
        for row in stats["rows"]:
            n = row["call"]
            entry = records[n]
            data = response(row,answers[n-1]["result"],entry)
            rows.append(dict(experiment=phase,call=n,reader=name,question_id=row["id"],
                             **{k:row[k] for k in KEY},**entry["target"],**data))
    ids = {tuple(row[k] for k in KEY) for row in rows}
    uses = Counter((row["reader"],row["call"]) for row in rows)
    require(len(rows)==len(ids)*len(crossread.MODELS) and all(
        uses[name,n]==len(item["uses"]) for n,item in records.items() for name in crossread.MODELS),
        "Missing or duplicate presentation")
    pattern = template()
    for item in records.values():
        verify_request(pattern,item)
    return records,rows


def inspect(records,rows,selection):
    chosen = [r for r in rows if tuple(r[k] for k in KEY)==tuple(selection)]
    require(len(chosen)==len(crossread.MODELS) and len({r["call"] for r in chosen})==1,
            "No unique presentation for this story, branch, cutoff and policy")
    return dict(request_template=template(),**records[chosen[0]["call"]],scores=chosen)


def export(out,records,rows):
    out.mkdir(parents=True,mode=0o700,exist_ok=False)
    table = export_results.write(out,"presentations.csv",COLUMNS,rows)
    path = out/"calls.jsonl"
    with path.open("x",encoding="utf-8") as f:
        for item in records.values():
            f.write(json.dumps(item,ensure_ascii=False)+"\n")
    data = dict(experiment=rows[0]["experiment"],request_template=template(),
                files={"presentations.csv":table,
                       "calls.jsonl":dict(rows=len(records),sha256=sha256(path.read_bytes()).hexdigest())})
    with (out/"manifest.json").open("x",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
        f.write("\n")
    return data["files"]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--experiment",required=True,choices=PHASES)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--out",type=Path)
    action.add_argument("--example",nargs=4,metavar=("STORY","BRANCH","CUTOFF","POLICY"))
    options = cli.parse_args()
    records,rows = capture(options.reports,options.experiment)
    if options.example:
        result = inspect(records,rows,options.example)
    else:
        result = export(options.out,records,rows)
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
