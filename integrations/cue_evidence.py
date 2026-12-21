"""Check how the two introductory sentences affect the evidence available for each speaker."""
from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations,product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import evidence_path
import study
import version_cues as cues
import writer_check as writer
from membench.fixtures import canonical, iso, public
from membench.runner import strict_json
from receipts import require

CONTRASTS = (("both","plain"),("both","initial"),("both","final"),("initial","plain"),("final","plain"))
FLAGS = ("before","after","lost","label_before","label_after","lost_label","end_at_second")


def public_messages():
    for ep in cues.corpus():
        a,b = ep["ops"][1:3]
        q, = [q for q in ep["ops"][3:] if ep["groups"][q["id"]]=="late"]
        yield dict(story=ep["name"].split(".")[0],first=public(a),second=public(b),query=public(q))


def observation(ep,records):
    row = evidence_path.inspect(ep,records)
    x = row["late"]
    raw,filtered = x["before"],x["after"]
    lost = x["lost"]
    late, = [r for r in records if r["op"]=="query" and ep["groups"][r["id"]]=="late"]
    end = iso(ep["ops"][2]["at"])
    matches = [h for h in late["hits"] if h["unit"] in raw["units"]]
    at_receipt = [h for h in matches if h["invalid_at"] and iso(h["invalid_at"])==end]
    require(not lost or matches,"Missing initial support")
    flags = dict(before=raw["direct"],after=filtered["direct"],lost=lost,
                 label_before=raw["link"],label_after=filtered["link"],
                 lost_label=lost and not filtered["link"],end_at_second=lost and bool(at_receipt))
    return dict(flags,all_end_at_second=lost and len(at_receipt)==len(matches),strict=x["strict_path"],
                reasons=x["omitted_because"],first=row["first"],
                second=writer.normalized(records[2]["snapshot"]),
                raw=writer.normalized(late["hits"]),order=writer.normalized(late["hits"],True),
                filtered=writer.normalized([h for h in late["hits"] if
                    evidence_path.as_of(h,iso(ep["ops"][4]["target"]["before"]))]))


def summary(rows,stories):
    flags = {k:sorted(s for s,v in rows.items() if v[k]) for k in (*FLAGS,"all_end_at_second","strict")}
    missing = sorted(stories-rows.keys())
    n = len(flags["lost"])
    require(n==len(flags["before"])-len(flags["after"]) and
            set(flags["lost_label"])<=set(flags["lost"]) and
            set(flags["all_end_at_second"])<=set(flags["end_at_second"])<=set(flags["lost"]),
            "Different screening decisions")
    return dict(flags,observed=len(rows),missing=missing,loss_bounds=[n,n+len(missing)],
                initially_absent=sorted(rows.keys()-set(flags["before"])),
                reasons=dict(Counter("+".join(v["reasons"]) for v in rows.values() if v["lost"])))


def compare(a,b,stories):
    names = sorted(a.keys()&b.keys())
    def changed(field):
        return [s for s in names if a[s][field]!=b[s][field]]
    def tab(field):
        return writer.cross(*[{s:table[s][field] for s in names} for table in (a,b)])
    flags = {k:tab(k) for k in FLAGS}
    return dict(flags,n=len(names),missing_a=sorted(stories-a.keys()),missing_b=sorted(stories-b.keys()),
                changed={k:changed(k) for k in ("first","second","raw","order","filtered")})


def analyze(cells,stories):
    summary_by_version = {}
    for v in cues.KEEP:
        rows = {b:cells[v,b] for b in cues.BRANCHES}
        groups = {b:summary(r,stories) for b,r in rows.items()}
        a,b = rows.values()
        common = a.keys()&b.keys()
        groups["paired"] = dict(observed=len(common),missing=sorted(stories-common),
                               **{k:sorted(s for s in common if a[s][k] and b[s][k])
                                  for k in ("before","after","label_before","label_after")})
        summary_by_version[v] = groups
    comparisons = {}
    for a,b in CONTRASTS:
        comparisons[a+"_to_"+b] = {branch:compare(cells[a,branch],cells[b,branch],stories)
                                    for branch in cues.BRANCHES}
    groups = {}
    for initial in (True,False):
        # Pair every available first snapshot with the same first message, across
        # both second senders and both settings of the second introduction.
        slots = [(v,b) for v,b in cues.CONDITIONS if cues.KEEP[v][0] is initial]
        complete,changed = [],[]
        checks,differences = 0,0
        for s in sorted(stories):
            first = [cells[k][s]["first"] for k in slots if s in cells[k]]
            if len(first)==4:
                complete.append(s)
            if len(set(first))>1:
                changed.append(s)
            for a,b in combinations(first,2):
                checks += 1
                differences += a!=b
        groups["with" if initial else "without"] = dict(complete=complete,changed=changed,
                                                       comparisons=checks,different=differences)
    return dict(versions=summary_by_version,comparisons=comparisons,same_first=groups)


def build(root):
    data,packets,calls = cues.analyze(root/"cues")
    journal.verify(root/"cues",data)
    earlier,original,_ = study.analyze(root/"study")
    journal.verify(root/"study",earlier)
    spec = data["inputs"]
    require(all(spec[k]==earlier["inputs"][k] for k in ("runtime_sha256","worker_sha256",
                                                        "engines","model","layers")),"Worker drift")
    baseline = {(ep["name"],ep["variant"]):(ep,r) for ep,r in original if ep["variant"] in cues.BRANCHES}
    stories = {s for s,_ in baseline}
    require(len(baseline)==96 and len(stories)==48,"Unobserved original pair")
    cells = {k:{} for k in cues.CONDITIONS}
    for ep,r in packets:
        story,v = ep["name"].split(".")
        branch = ep["variant"]
        require(story not in cells[v,branch],"Repeated history")
        cells[v,branch][story] = observation(ep,r)
    results = analyze(cells,stories)
    control = {}
    for b in cues.BRANCHES:
        ref = {s:observation(*baseline[s,b]) for s in stories}
        current = cells["both",b]
        control[b] = compare(ref,current,stories)
        check = writer.compare([writer.diagnostics(*baseline[s,b]) for s in stories],
                               [r for r in data["rows"]["both"] if r["branch"]==b],
                               [ep for (s,branch),(ep,_) in baseline.items() if branch==b])[b]
        require(check["late"]["lost"]==control[b]["lost"],"Different repeated losses")
        control[b]["early"] = check["early"]
        for v in cues.KEEP:
            stored = data["summary"][v]["branches"].get(b,{}).get("late",{}).get("direct",{})
            total = results["versions"][v][b]
            require(all(stored.get(k,0)==len(total[k]) for k in ("before","lost")),
                    "Writer summary and evidence counts disagree")
    raw = [[s,v,b,item] for (v,b),values in cells.items() for s,item in values.items()]
    require(len(raw)+len(data["failed"])==384 and len(raw)==data["completed"],"Different coverage")
    return dict(results,control=control,rows=sorted(raw),failed=data["failed"],
                planned=data["planned"],observed=data["completed"],resources=evidence_path.resources(data,calls))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out",type=Path)
    mode.add_argument("--messages",type=Path)
    mode.add_argument("--check",action="store_true")
    args = cli.parse_args()
    if args.messages:
        with args.messages.open("xb") as f:
            for row in public_messages():
                f.write(journal.safe_payload(canonical(row)+"\n"))
        return
    data = build(args.reports)
    if args.check:
        require(data==strict_json((args.reports/"cues/evidence.json").read_text("utf-8")),
                "Different evidence under opening changes")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(data)+"\n"))
    print(data["planned"],"planned,",data["observed"],"observed")


if __name__=="__main__":
    main()
