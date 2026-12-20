"""Replay Hindsight on the fixed two-report schedule without inferring graph validity."""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze as journal
import attempts
import study
from attribution import BRANCHES, corpus
from clock_pairs import by_report
from diagnostics import resources
from membench.fixtures import fingerprint, public, iso
from membench.oracle import keys
from membench.runner import strict_json
from membench.scoring import assess
from reader import context
from receipts import load_records, replay_engine, require

ARMS = ("returned", "received", "linked")
ENGINE = "hindsight"


def design(episodes):
    return dict(study.design(episodes), engines=[ENGINE], experiment="attribution-transfer-48",
                presentations=list(ARMS))


def evidence(ep, records):
    docs = {d["id"]:public(d) for d in ep["ops"] if d["op"] == "put"}
    reset = public(ep["ops"][0])
    gold = keys(ep)
    for op, record in zip(ep["ops"], records, strict=True):
        if op["op"] != "query":
            continue
        hits = record["hits"]
        before = iso(op["target"]["before"])
        require(record["scope"] == list(docs), "Unexpected report scope")
        args = (public(op), reset, docs)
        views = dict(returned=("derived", *args, hits),
                     received=("derived", *args, by_report(hits,docs,before)),
                     linked=("originals", *args, hits))
        require(tuple(views) == ARMS, "Different presentations")
        yield op, record, docs, gold[op["id"]], views


def inspect(ep, records):
    result = dict(story=ep["name"], branch=ep["variant"], topic=ep["family"])
    for record in records:
        for fact in record.get("snapshot", record.get("hits", [])):
            require(set(fact) == {"kind","text","sources","unmapped"} and isinstance(fact["text"],str)
                    and type(fact["unmapped"]) is int and fact["unmapped"] >= 0,
                    "Unexpected raw fact. Verify the store schema")
    for position in (1,2):
        items = sorted(fingerprint(hit) for hit in records[position]["snapshot"])
        result["snapshot" + str(position)] = dict(n=len(items), content=fingerprint(items))
    for q, row, docs, gold, views in evidence(ep,records):
        t = ep["groups"][q["id"]]
        claim, = gold["claims"]
        source, = claim["proofs"][0]
        screens = {}
        for policy, args in views.items():
            payload, mapping = context(*args)
            screen = study.support(args,gold,docs)
            require(not screen["direct"] or source in mapping.values(), "Literal screen without source")
            screens[policy] = dict(**screen, label=source in mapping.values(), n=len(payload["evidence"]),
                                   second=ep["ops"][2]["id"] in mapping.values())
        ordinary = {}
        for key,record in row["answers"].items():
            grade = assess(record.get("reply",{"error":"unparseable"}),gold,docs)
            ordinary[key] = dict(visible=grade["visible"], proof=grade["citations"], call=record["call"])
        linked = context(*views["linked"])
        full = context("full",public(q),public(ep["ops"][0]),docs,[])
        result[t] = dict(id=q["id"], views=screens, ordinary=ordinary, linked_full=linked == full)
    return result


def counts(rows):
    result = dict(n=len(rows))
    for t in ("early","late"):
        screens = [r[t] for r in rows]
        arms = {p:{k:sum(r["views"][p][k] for r in screens)
                   for k in ("direct","label","attributed","either","second")} for p in ARMS}
        ordinary = {a:dict(visible=sum(r["ordinary"][a]["visible"] is True for r in screens),
                           cited=sum(r["ordinary"][a]["visible"] is True and r["ordinary"][a]["proof"] is True
                                     for r in screens),
                           open=sum(r["ordinary"][a]["visible"] is None for r in screens))
                    for a in ("derived","originals")}
        result[t] = dict(arms=arms, linked_full=sum(r["linked_full"] for r in screens), ordinary=ordinary)
    return result


def analyze(folder):
    plan = corpus()
    spec = strict_json((folder/"run.json").read_text("utf-8"))
    expected = design(plan)
    require(set(spec) - {"collection","runtime_sha256"} == expected.keys() and spec.get("runtime_sha256") and
            all(spec[k] == v for k,v in expected.items()), "Different transfer setup")
    calls = load_records(folder,"calls")
    require([c["id"] for c in calls] == list(range(1,len(calls)+1))
            and int((folder/"finished").read_text()) == len(calls), "Incomplete model call journal")
    retained = attempts.observed(spec, plan, calls)
    packets, used = replay_engine(ENGINE,load_records(folder,ENGINE),retained,calls)
    require(Counter(used) == Counter(c["id"] for c in calls), "Unassigned calls")
    rows = [inspect(e,r) for e,r in packets]
    topics = sorted({e["family"] for e in plan})
    branches = {b:counts([r for r in rows if r["branch"] == b]) for b in BRANCHES}
    by_topic = {t:{b:counts([r for r in rows if r["topic"] == t and r["branch"] == b])
                   for b in BRANCHES} for t in topics}
    stats = dict(inputs=spec, partial=False, planned=len(plan), completed=len(rows), calls=len(calls),
                 failed=attempts.missing(spec), resources=resources(ENGINE,packets,calls),
                 reader_calls=sum(c["phase"].endswith(("/derived","/originals")) for c in calls),
                 rows=rows, overall=counts(rows), branches=branches, topics=by_topic)
    return stats, packets, calls


def populate(bank, packets, calls, reference):
    for ep, rows in packets:
        for q, row, docs, gold, views in evidence(ep,rows):
            for p, args in views.items():
                key = {"returned":"derived", "linked":"originals"}.get(p)
                baseline = reference(row["answers"][key], calls) if key else None
                bank.add(args,docs,gold,"transfer",ep["name"],ep["variant"],ep["groups"][q["id"]],
                         q["id"],p,baseline)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=HERE.parent / "reports/transfer")
    cli.add_argument("--plan", action="store_true")
    args = cli.parse_args()
    if args.plan:
        spec = design(corpus())
        print(len(spec["episodes"]), "episodes", spec["episode_sha256"], spec["presentations"])
        return
    stats, _, _ = analyze(args.out)
    journal.verify(args.out,stats)
    print(stats["completed"], "of", stats["planned"], "banks,", stats["calls"], "completed calls")
    for k in ("early","late"):
        print(k,stats["overall"][k])


if __name__ == "__main__":
    main()
