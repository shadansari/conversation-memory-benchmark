"""Matched speaker and event study. Run fresh graphs or verify offline receipts."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import json
import signal
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from analyze import bundle, verify
import attempts
from attribution import BRANCHES, corpus, choices, POLICIES
from diagnostics import resources
from harness import walk, worker
from host import Qwen, check_assets, digest, loopback_only, MODEL
from receipts import require, replay_engine, load_records, to_scores
from recheck import transition
from reader import context
from membench.fixtures import canonical, fingerprint, public, iso
from membench.oracle import keys
from membench.runner import strict_json
from membench.trace import contains, covers


def stop_at(value):
    """A one-process time limit. Always close the temporary services on interruption."""
    if not value:
        return
    seconds = (iso(value) - datetime.now(timezone.utc)).total_seconds()
    if seconds <= 60:
        raise SystemExit("The local compute window has ended")
    def interrupt(signum, frame):
        raise KeyboardInterrupt("End of the local compute window")
    signal.signal(signal.SIGALRM, interrupt)
    signal.setitimer(signal.ITIMER_REAL, seconds)


def design(episodes):
    files = ["host.py", "harness.py", "reader.py", "store.py", "attribution.py",
             "two_reports.py", "attribution_cases.json"]
    return dict(experiment="attribution-48", engines=["graphiti"], model=MODEL, layers="all",
                episode_sha256=fingerprint(episodes),
                worker_sha256={name: digest(HERE / name) for name in files},
                episodes=[[e["name"], e["variant"]] for e in episodes])


def run(args):
    check_assets(args.runtime)
    episodes = corpus()
    spec = design(episodes)
    baseline = strict_json((args.primary / "run.json").read_text("utf-8"))
    for k in ("model", "layers"):
        require(spec[k] == baseline[k], "Changed inference settings")
    for name in ("harness.py", "host.py", "reader.py", "store.py"):
        require(spec["worker_sha256"][name] == baseline["worker_sha256"][name], "Changed worker")
    spec["runtime_sha256"] = digest(args.runtime / "assets/llama-b13360/llama-server")
    require(spec["runtime_sha256"] == baseline["runtime_sha256"], "Unexpected server")
    args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
    (args.out / "run.json").write_text(canonical(spec) + "\n", encoding="utf-8")
    args.smoke = False
    sys.addaudithook(loopback_only)
    with tempfile.TemporaryDirectory(prefix="mb-study-") as td:
        model = Qwen(args.runtime, Path(td), args.out, spec["layers"])
        with model.running() as config:
            for family in dict.fromkeys(e["family"] for e in episodes):
                destination = args.out / family
                destination.mkdir(mode=0o700)
                worker_args = argparse.Namespace(runtime=args.runtime, out=destination)
                with worker(worker_args, "graphiti", config) as exchange:
                    for e in episodes:
                        if e["family"] != family:
                            continue
                        walk(args, "graphiti", e, model, exchange)
                        print("Finished", e["name"], e["variant"], len(model.calls), "calls", flush=True)
                print("Closed", family, flush=True)
    (args.out / "finished").write_text(str(len(model.calls)) + "\n", encoding="utf-8")
    print("Model stopped", flush=True)


def evidence(ep, records):
    docs = {q["id"]: public(q) for q in ep["ops"] if q["op"] == "put"}
    gold = keys(ep)
    for q, record in zip(ep["ops"], records, strict=True):
        if q["op"] != "query":
            continue
        require(record["scope"] == list(docs), "Expected both original reports throughout")
        cutoff = iso(q["target"]["before"])
        layers = choices(public(q), public(ep["ops"][0]), docs, record["hits"], cutoff)
        yield q, record, docs, gold[q["id"]], layers


def support(args, gold, docs):
    """A direct literal, a directly attributed literal and a more permissive name-or-source test."""
    claim, = gold["claims"]
    proof, = claim["proofs"]
    speaker = docs[proof[0]]["author"]
    payload, mapping = context(*args)
    direct = named = weaker = False
    for item in payload["evidence"]:
        if not contains(item["text"], claim["value"]):
            continue
        linked = covers(claim, {mapping[r] for r in item["reports"]})
        explicit = contains(item["text"], speaker)
        direct |= linked
        named |= linked and explicit
        weaker |= linked or explicit
    return dict(direct=direct, attributed=named, either=weaker)


def inspect(ep, records, d, o):
    tr = transition(ep, records)
    details = {}
    for (q, r, docs, g, layers), a, b in zip(evidence(ep, records), d["rows"], o["rows"], strict=True):
        require(q["id"] == a["id"] == b["id"], "Unpaired grade")
        hits = {k: support(args, g, docs) for k, args in layers.items()}
        lost = {k: v and not hits["valid_only"][k] for k, v in hits["returned"].items()}
        first = ep["ops"][1]
        returned = [h for h in r["hits"] if h["unit"] in tr["explicit_closed"]
                    and first["id"] in h["sources"] and contains(h["text"], first["facts"][0]["value"])]
        details[ep["groups"][q["id"]]] = dict(id=q["id"], hit_count=len(r["hits"]),
            old_closed_returned=bool(returned), support=hits, lost=lost,
            derived=a["visible"], originals=b["visible"], proof=a["citations"],
            correct_lost=bool(lost["direct"] and a["visible"] is True))
    return dict(story=ep["name"], branch=ep["variant"], topic=ep["family"], transition=tr, queries=details)


def summarize(rows):
    out = {"n": len(rows)}
    for k in ("mapped", "initially_valid", "explicit", "closed", "explicit_closed", "disappeared",
              "equivalents", "broad", "strict"):
        out[k] = sum(bool(r["transition"][k]) for r in rows)
    for cutoff in ("early", "late"):
        group = [r["queries"][cutoff] for r in rows]
        totals = {k: sum(q[k] is True for q in group) for k in
                  ("old_closed_returned", "derived", "proof", "originals", "correct_lost")}
        totals["support"] = {p: sum(q["support"][p]["direct"] for q in group) for p in POLICIES}
        for metric in ("direct", "attributed", "either"):
            totals[metric] = dict(before=sum(q["support"]["returned"][metric] for q in group),
                                  lost=sum(q["lost"][metric] for q in group))
        totals["unresolved"] = {k: sum(q[k] is None for q in group) for k in ("derived", "originals")}
        out[cutoff] = totals
    return out


def summarize_pairs(rows, episodes=None):
    by_story = defaultdict(dict)
    for r in rows:
        require(r["branch"] not in by_story[r["story"]], "Duplicate episode")
        by_story[r["story"]][r["branch"]] = r
    planned = {e["name"] for e in episodes} if episodes is not None else set(by_story)
    complete = {k: v for k,v in by_story.items() if set(v) == set(BRANCHES)}
    core = {k: v for k,v in by_story.items() if {"disagree","correction"} <= set(v)}
    result = dict(stories=len(planned), complete=len(complete), paired=len(core),
                  incomplete=sorted(planned - complete.keys()), missing_pair=sorted(planned - core.keys()),
                  identical_first=sum(len({r["transition"]["first_state"] for r in v.values()}) == 1
                                      for v in complete.values()))
    for metric in ("broad", "strict"):
        counts, all_five = Counter(), Counter()
        for story, group in core.items():
            x, y = [group[k]["transition"][metric] for k in ("disagree", "correction")]
            label = "both" if x and y else "disagree_only" if x else "correction_only" if y else "neither"
            counts[label] += 1
            if story in complete:
                all_five[label] += 1
        result[metric] = dict(counts)
        result[metric + "_complete"] = dict(all_five)
    return result


def analyze(folder):
    ep = corpus()
    return replay(folder, ep, design(ep))


def replay(folder, ep, expected):
    """Check each archive against the exact expected design selected by its caller."""
    spec = strict_json((folder / "run.json").read_text("utf-8"))
    require(set(spec) - {"collection"} == set(expected) | {"runtime_sha256"}, "Unexpected study header")
    require(all(spec[k] == v for k, v in expected.items()), "Attribution design changed")
    calls = load_records(folder, "calls")
    require([c["id"] for c in calls] == list(range(1, len(calls) + 1)), "Broken call sequence")
    require(int((folder / "finished").read_text()) == len(calls), "Missing completion marker")
    kept = attempts.observed(spec, ep, calls)
    packets, used = replay_engine("graphiti", load_records(folder, "graphiti"), kept, calls)
    require(Counter(used) == Counter(c["id"] for c in calls), "Unaccounted calls")
    facts, orig = to_scores(packets, "derived"), to_scores(packets, "originals")
    rows = [inspect(e, rs, d, o) for (e, rs), d, o in zip(packets, facts, orig, strict=True)]
    result = dict(inputs=spec, partial=False, calls=len(calls),
                  reader_calls=sum(c["phase"].endswith(("/derived", "/originals")) for c in calls),
                  resources=resources("graphiti", packets, calls), rows=rows, pairs=summarize_pairs(rows,ep),
                  planned=len(ep), completed=len(rows), failed=attempts.missing(spec),
                  branches={k: summarize([r for r in rows if r["branch"] == k]) for k in BRANCHES},
                  topics={name: summarize([r for r in rows if r["topic"] == name and r["branch"] == "disagree"])
                          for name in sorted({r["family"] for r in ep})})
    for k, summary in result["branches"].items():
        planned = sum(e["variant"] == k for e in ep)
        summary["planned"] = planned
        summary["unavailable"] = planned - summary["n"]
        for cutoff in ("early","late"):
            lost = summary[cutoff]["direct"]["lost"]
            summary[cutoff]["loss_bounds"] = [lost, lost + summary["unavailable"]]
    return result, packets, calls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--primary", type=Path, default=HERE.parent / "reports/trial")
    parser.add_argument("--bundle", type=Path)
    parser.add_argument("--stop-at", help="end of an optional compute window with UTC offset")
    parser.add_argument("--plan", action="store_true")
    args = parser.parse_args()
    if args.plan:
        episodes = corpus()
        print(len(episodes), "episodes", len({e["name"] for e in episodes}), "situations", fingerprint(episodes))
        return
    if args.runtime:
        if not args.out:
            parser.error("Supply a new output directory with --out")
        stop_at(args.stop_at)
        args.runtime = args.runtime.resolve(strict=True)
        args.out = args.out.resolve()
        run(args)
    folder = args.out or HERE.parent / "reports/study"
    result, _, _ = analyze(folder)
    if args.bundle:
        bundle(folder, args.bundle, result, replay=analyze)
    if (folder / "checksums.json").exists():
        verify(folder, result)
    print("Paired transitions", result["pairs"])
    for k, v in result["branches"].items():
        print(k, "late support", v["late"]["direct"], "correct before loss", v["late"]["correct_lost"])


if __name__ == "__main__":
    main()
