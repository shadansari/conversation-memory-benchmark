"""Count cases where the other speaker's report is also visible on the latest question."""
from __future__ import annotations

import argparse
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
from analyze import safe_payload
from export_displays import capture
from membench.fixtures import canonical
from membench.runner import strict_json
from receipts import require

VIEWS = ("recent","bm25")
GROUPS = {(False,False):"neither", (False,True):"added", (True,False):"removed", (True,True):"both"}
TALLY = {(False,False):"miss", (False,True):"gain", (True,False):"loss", (True,True):"pass"}


def status(a,b):
    return TALLY[a,b] if None not in (a,b) else "ungraded"


def check_history(inputs, row):
    """Consult the earlier report ID from the named question and locate it in both other displays."""
    named, latest = row["named"]["source"], row["any"]["source"]
    require(named != latest, "History does not require different answers")
    records = {}
    found = []
    for p in VIEWS:
        call = inputs[p]
        headers = call["display"]["reports"]
        ids = list(call["labels"].values())
        selection = row["any"]["order"][p][:5]
        require([r["label"] for r in headers] == list(call["labels"]) and
                len(ids) == len(set(ids)) == 5 and set(ids) == set(selection)
                and call["target"]["required_source"] == latest and latest in ids,
                "Missing target or different selection")
        require([x["received"] for x in headers] == sorted(x["received"] for x in headers),
                "Expected receipt order")
        records[p] = dict(first=ids.index(named)+1 if named in ids else None, latest=ids.index(latest)+1)
        if named in ids:
            require(records[p]["first"] < records[p]["latest"], "Unordered pair of reports")
        found.append(named in ids)
    return dict(group=GROUPS[tuple(found)], positions=records)


def build(folder):
    calls,rows = capture(folder,"log")
    ranks = strict_json((folder/"log-search.json").read_text())
    histories = {h["story"]:h for h in ranks["rows"] if h["branch"]=="disagree"}
    require(len(histories)==16,"Incomplete disagreement set")
    cases = {}
    members = {k:[] for k in GROUPS.values()}
    for story in sorted(histories):
        records = [r for r in rows if r["branch"]=="disagree" and r["story"]==story and r["policy"] in VIEWS]
        ids = {(r["reader"],r["cutoff"],r["policy"]):r for r in records}
        models = ("qwen","ministral")
        require(len(ids)==len(records) and set(ids)==set(product(models,("named","any"),VIEWS))
                and all(ids["qwen",g,p]["call"]==ids["ministral",g,p]["call"]
                        for g,p in product(("named","any"),VIEWS)), "Missing or unmatched inputs")
        item = check_history({p:calls[ids["qwen","any",p]["call"]] for p in VIEWS},histories[story])
        members[item["group"]].append(story)
        item["readers"] = {}
        for model in models:
            item["readers"][model] = {g:status(*(ids[model,g,p]["cited"] for p in VIEWS)) for g in ("named","any")}
        cases[story] = item
    output = {}
    for group,stories in members.items():
        output[group] = dict(n=len(stories),stories=stories)
        for model in models:
            changes = {s:cases[s]["readers"][model] for s in stories}
            latest = {k:[s for s,v in changes.items() if v["any"]==k] for k in (*TALLY.values(),"ungraded")}
            require(sum(len(v) for v in latest.values())==len(stories), "Uncounted change")
            output[group][model] = dict(latest=latest,
                named_gained_latest_lost=[s for s in latest["loss"] if changes[s]["named"]=="gain"],
                named_lost_latest_gained=[s for s in latest["gain"] if changes[s]["named"]=="loss"])
    return dict(cases=cases,groups=output)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out",type=Path)
    mode.add_argument("--check",action="store_true")
    args = cli.parse_args()
    data = build(args.reports)
    if args.check:
        require(data == strict_json((args.reports/"readers-log"/"overlap.json").read_text()),
                "Mismatched cases or citation changes")
    else:
        with args.out.open("xb") as dst:
            dst.write(safe_payload(canonical(data)+"\n"))
    for g,v in data["groups"].items():
        for m in ("qwen","ministral"):
            print(g,v["n"],m,{k:len(s) for k,s in v[m]["latest"].items()},
                  len(v[m]["named_gained_latest_lost"]),len(v[m]["named_lost_latest_gained"]))
