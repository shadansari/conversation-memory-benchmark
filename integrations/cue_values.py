"""Exploratory regrading of the report-opening study using the earlier answer rules."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import crossread
import cue_read
import value_sensitivity as screen
import version_cues
from analyze import safe_payload
from membench.fixtures import canonical
from membench.runner import strict_json
from receipts import load_records,require


def build(base):
    jobs,_ = crossread.plan(base,"cues")
    data = strict_json((base/"readers-cues/comparison.json").read_text("utf-8"))
    cases = data["plan"]["common"]
    require(len(cases)==48,"This follow-up uses the 48 complete situations")
    alternative = {(e["name"].split(".")[0],e["variant"]):e["ops"][
        2 if e["variant"]=="disagree" else 1]["facts"][0]["value"] for e in version_cues.corpus()}
    controls = strict_json((base/"readers-study/values.json").read_text("utf-8"))["readers"]
    output = {}
    for m,reader in data["readers"].items():
        records = load_records(base/"readers-cues"/m,"answers")
        scores,extra = {},[]
        for s,b,v,p,call,cited in reader["rows"]:
            obj = jobs[call-1]
            key = s,b,v,p
            require(key not in scores and any(
                (u["story"],u["branch"],u["cutoff"],u["policy"])==key for u in obj["occurrences"]),
                "Unexpected opening trial")
            grade,added = screen.grade(dict(call=call,cited=cited),records[call-1]["result"],
                                       obj,alternative[s,b])
            scores[key] = grade
            if added:
                extra.append(dict(added,story=s,branch=b,openings=v,policy=p))
        require(len(scores)==data["plan"]["presentations"],"Missing opening reply")
        criteria = {}
        for level in screen.LEVELS:
            rates = cue_read.scores({key:g[level] for key,g in scores.items()},cases)
            if level=="exact":
                require(rates==reader["scheduled"],"Exact grading changed")
            previous = controls[m]["criteria"][level]
            for k,old in (("disagree","disagree"),("correction","correction"),("paired","pair")):
                require(previous[old]["comparison"]==rates["both"][k]["change"],"Different control scores")
            criteria[level] = rates
        output[m] = dict(added=extra,criteria=criteria)
    require(set(output)==set(crossread.MODELS),"Different readers")
    return dict(readers=output,study="cues")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out",type=Path)
    mode.add_argument("--check",action="store_true")
    args = cli.parse_args()
    data = build(args.reports)
    body = safe_payload(canonical(data)+"\n")
    if args.check:
        require(body==(args.reports/"readers-cues/values.json").read_bytes(),"Different wording scores")
    else:
        with args.out.open("xb") as f:
            f.write(body)
    print("Verified alternative answer rules against both readers’ controls and exact grades")


if __name__=="__main__":
    main()
