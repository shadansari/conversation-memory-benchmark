"""Joint sender and incident controls on the original source, irrespective of the late answer."""
from __future__ import annotations

import argparse
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze as journal
import crossread
import evidence_path
import reader_matrix
import recheck
import study
from writer_check import normalized
from attribution import BRANCHES, POLICIES
from membench.fixtures import canonical, fingerprint
from membench.runner import strict_json
from membench.scoring import norm
from reader import context
from receipts import load_records, require

ORDER = ("other_event","disagree","own_other","correction")
SCREENS = ("strict","broad","literal_lost","label_lost")
PHASES = ("study","alternate","wording")


def inspect(ep, records):
    _, first, second = ep["ops"][:3]
    a, b = first["facts"][0], second["facts"][0]
    change = recheck.transition(ep,records)
    (q, _, _, gold, views), = [z for z in study.evidence(ep,records) if ep["groups"][z[0]["id"]] == "late"]
    claim, = gold["claims"]
    (source,), = claim["proofs"]
    same_author = first["author"] == second["author"]
    same_incident = a["event"] == b["event"]
    updated = source == second["id"]
    require(updated == (same_author and same_incident) == (ep["variant"] == "correction")
            and (source == first["id"]) == (not updated)
            and claim["value"] == (b if updated else a)["value"], "Unexpected attribution rule")
    if ep["variant"] != "agree":
        require(a["value"] != b["value"] and ORDER[2*int(same_author)+int(same_incident)] == ep["variant"],
                "Wrong sender-day design")
    initial, kept = [evidence_path.availability(views[k][-1],first["id"],a["value"],first["author"])
                     for k in ("returned","valid_only")]
    require(all(not kept[k] or initial[k] for k in ("direct","link")), "Filter created evidence")
    def describe(args):
        payload, mapping = context(*args)
        label = next((k for k,v in mapping.items() if v == source),None)
        intervals = [[h["valid_at"],h["invalid_at"]] for h in args[-1]]
        return dict(request=crossread.request_hash(args,crossread.BASE), payload=payload, label=label,
                    selected=normalized(args[-1],ranked=True), intervals=intervals)
    entry = dict(query=q["id"],value=norm(claim["value"]),first=change["first_state"],
                 second=normalized(records[2]["snapshot"]),ranked=normalized(views["returned"][-1],ranked=True),
                 updated=updated,mapped=bool(change["mapped"]),ready=bool(change["initially_valid"]),
                 explicit=bool(change["explicit"]),broad=change["broad"],strict=change["strict"],
                 initial_literal=initial["direct"], initial_label=initial["link"],
                 literal_lost=initial["direct"] and not kept["direct"],
                 label_lost=initial["link"] and not kept["link"])
    return entry, {p:describe(views[p]) for p in POLICIES}


def encode(branches, screen):
    return "".join(str(int(branches[k][screen])) for k in ORDER)


def table(items):
    """Keep zero-frequency rows and explicitly separate ineligible starting states."""
    cases = sorted(items)
    tables, overlaps = {}, {}
    for field in SCREENS:
        bins = {f"{i:04b}":[] for i in range(16)}
        split = {k:[] for k in ("both","day_only","sender_only","neither")}
        for s in cases:
            pattern = encode(items[s],field)
            bins[pattern].append(s)
            d, a = map(int,pattern[1:3])
            split["both" if d and a else "day_only" if d else "sender_only" if a else "neither"].append(s)
        require(sum(map(len,bins.values())) == len(cases) == sum(map(len,split.values())), "Missing patterns")
        tables[field] = bins
        overlaps[field] = split
    absent = {field:[s for s in cases if not all(items[s][b][field] for b in ORDER)]
              for field in ("mapped","ready","explicit","initial_literal","initial_label")}
    uniform = [s for s in cases if len({items[s][b]["first"] for b in ORDER}) == 1]
    eligible = {}
    for indicator, field in (("explicit","strict"),("ready","broad"),("initial_literal","literal_lost"),
                             ("initial_label","label_lost")):
        pool = set(cases)-set(absent[indicator])
        eligible[field] = dict(n=len(pool), patterns={k:len(pool & set(v)) for k,v in tables[field].items()})
    return dict(n=len(cases),cases=cases,patterns=tables,overlap=overlaps,missing_start=absent,
                eligible=eligible,identical_first=uniform)


def responses(root, phase, schedule):
    jobs, binary = crossread.plan(root,phase)
    observed = {}
    for name in crossread.MODELS:
        data, _ = reader_matrix.read(root,phase,name,schedule,jobs,binary)
        answers = load_records(root/("readers-"+phase)/name,"answers")
        calls = load_records(root/("readers-"+phase)/name,"calls")
        def observed_cell(r):
            i = r["call"]-1
            return dict(call=i+1,request=calls[i]["input_sha256"],
                        response=crossread.response_digest(answers[i]["result"]),
                        visible=r["visible"],cited=r["cited"])
        observed[name] = {k:observed_cell(v) for k,v in data.items() if k[2] == "late"}
    return observed


def collisions(cases, presentations, readers):
    """Late questions with incompatible requirements. Compare request bodies without their hidden keys."""
    result = []
    for s in sorted(cases):
        entries = cases[s]
        for a,b in combinations((k for k in BRANCHES if k in entries),2):
            if entries[a]["value"] == entries[b]["value"]:
                continue
            x,y = presentations[s,a],presentations[s,b]
            for p in POLICIES:
                if x[p]["request"] != y[p]["request"]:
                    continue
                require(x[p]["payload"] == y[p]["payload"], "Different input for a shared request")
                record = dict(story=s,policy=p,branches=[a,b],queries=[entries[k]["query"] for k in (a,b)],
                    values=[entries[k]["value"] for k in (a,b)],labels=[x[p]["label"],y[p]["label"]],
                    request=x[p]["request"],payload=x[p]["payload"],
                    originals_distinct=x["full"]["request"] != y["full"]["request"],
                    snapshots_differ=entries[a]["second"] != entries[b]["second"],
                    ranked_differ=entries[a]["ranked"] != entries[b]["ranked"],
                    selected_differ=x[p]["selected"] != y[p]["selected"],
                    selected_intervals=[x[p]["intervals"],y[p]["intervals"]],
                    second_texts=[z["full"]["payload"]["evidence"][1]["text"] for z in (x,y)],
                    readers={})
                for name, data in readers.items():
                    left, right = [data[s,k,"late",p] for k in (a,b)]
                    require(left["request"] == right["request"],"Model had distinguishable input")
                    require(left["call"] != right["call"],"Incorrect reuse across different keys")
                    both = all(r["visible"] is True for r in (left,right))
                    require(not both or left["response"] != right["response"], "Conflicting answers passed")
                    record["readers"][name] = dict(calls=[left,right],
                        different_reply=left["response"] != right["response"],both_visible=both,
                        both_cited=all(r["cited"] is True for r in (left,right)))
                result.append(record)
    return result


def build(root, phase, with_readers=False):
    require(not with_readers or phase in crossread.STUDIES,"Writer-only schedule has no matched readers")
    schedule, source, packets, _ = evidence_path.load(root,phase)
    topics = {e["name"]:e["family"] for e in schedule}
    cases = {s:{} for s in topics}
    requests = {}
    for ep, records in packets:
        s, b = ep["name"],ep["variant"]
        require(b not in cases[s] and ep["family"] == topics[s],"Duplicate branch or inconsistent family")
        cases[s][b], requests[s,b] = inspect(ep,records)
    absent = sorted((s,b) for s,row in cases.items() for b in BRANCHES if b not in row)
    require(absent == sorted((f["story"],f["branch"]) for f in source["failed"]), "Unaccounted branch")
    subsets = {}
    for name, keys in (("four",ORDER),("complete",BRANCHES)):
        entries = {s:v for s,v in cases.items() if set(keys) <= set(v)}
        require(all(encode(v,"updated") == "0001" for v in entries.values()), "Answer pattern changed")
        subsets[name] = table(entries)
    records = responses(root,phase,schedule) if with_readers else {}
    conflicts = collisions(cases,requests,records)
    return dict(experiment=phase,schedule=fingerprint(schedule),order=list(ORDER),
                missing=[list(k) for k in absent],studied_readers=sorted(records),
                subsets=subsets,collisions=conflicts,
                rows=[dict(story=s,topic=topics[s],branches=value) for s,value in sorted(cases.items())])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    cli.add_argument("--experiment",choices=PHASES,required=True)
    cli.add_argument("--with-readers",action="store_true")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--check",action="store_true")
    action.add_argument("--out",type=Path)
    args = cli.parse_args()
    result = build(args.reports,args.experiment,args.with_readers)
    if args.check:
        path = args.reports / evidence_path.LOADERS[args.experiment][0] / "patterns.json"
        require(strict_json(path.read_text("utf-8")) == result, "Branch counts differ from replay")
    else:
        with args.out.open("xb") as stream:
            stream.write(journal.safe_payload(canonical(result)+"\n"))
    for key,item in result["subsets"].items():
        print(key,item["n"],len(item["identical_first"]),"same first")
        for what,bins in item["patterns"].items():
            print(what,{k:len(v) for k,v in bins.items() if v})
    print("Returned collisions", [(x["story"],x["branches"]) for x in result["collisions"]
                                  if x["policy"] == "returned"])


if __name__ == "__main__":
    main()
