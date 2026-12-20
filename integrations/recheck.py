"""Fresh two-report controls for the attributed-account observation."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import json
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from analyze import bundle, verify
import policies
from contrasts import as_of
from diagnostics import active, equivalent, resources
from harness import walk, worker
from host import MODEL, Qwen, check_assets, digest, loopback_only
from receipts import load_records, replay_engine, require, to_scores
from two_reports import cases, CONDITIONS
from membench.fixtures import canonical, fingerprint, iso
from membench.oracle import keys
from membench.runner import strict_json
from membench.trace import contains, covers


def design():
    episodes = cases()
    workers = ["host", "store", "reader", "harness", "two_reports"]
    return dict(model=MODEL, layers="all", engines=["graphiti"], experiment="two_reports",
                worker_sha256={k + ".py": digest(HERE / (k + ".py")) for k in workers},
                episodes=[[e["name"], e["variant"]] for e in episodes],
                episode_sha256=fingerprint(episodes))


def run(args):
    check_assets(args.runtime)
    spec = design()
    original = strict_json((args.primary / "run.json").read_text("utf-8"))
    for key in ("model", "layers"):
        require(spec[key] == original[key], "Different inference setting")
    for name in ("host.py", "store.py", "reader.py", "harness.py"):
        require(spec["worker_sha256"][name] == original["worker_sha256"][name], "Changed adapter")
    spec["runtime_sha256"] = digest(args.runtime / "assets/llama-b13360/llama-server")
    require(spec["runtime_sha256"] == original["runtime_sha256"], "Changed inference runtime")
    args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
    (args.out / "run.json").write_text(canonical(spec) + "\n", encoding="utf-8")
    args.smoke = False
    sys.addaudithook(loopback_only)
    with tempfile.TemporaryDirectory(prefix="mb-recheck-") as td:
        model = Qwen(args.runtime, Path(td), args.out, spec["layers"])
        with model.running() as config:
            with worker(args, "graphiti", config) as exchange:
                for i, episode in enumerate(cases(), 1):
                    walk(args, "graphiti", episode, model, exchange)
                    print(i, "of 16", episode["name"], episode["variant"], len(model.calls), flush=True)
            (args.out / "finished").write_text(str(len(model.calls)) + "\n", encoding="utf-8")
            if args.policies:
                _, packets, _ = analyze(args.out)
                jobs = policies.plan(packets, model.calls)
                policies.generate(model, jobs, args.out / "policies")
    print("Model stopped", flush=True)


def transition(episode, rows):
    _, first, second = episode["ops"][:3]
    previous, subsequent = rows[1]["snapshot"], rows[2]["snapshot"]
    after = {h["unit"]: h for h in subsequent}
    value, who = first["facts"][0]["value"], first["author"]
    claim = dict(speaker=who, value=value, source=first["id"])
    moment = second["at"]
    equivalents = equivalent(subsequent, claim, moment)
    mapped = [h for h in previous if first["id"] in h["sources"] and contains(h["text"], value)]
    ready = [h for h in mapped if active(h, moment)]
    overt = [h for h in ready if contains(h["text"], who)]
    closed = []
    for hit in ready:
        new = after.get(hit["unit"])
        if (new and not active(new, moment) and new["invalid_at"] and
                iso(new["invalid_at"]) == iso(moment) and first["id"] in new["sources"] and
                contains(new["text"], value)):
            closed.append(hit["unit"])
    explicit = [h["unit"] for h in overt if h["unit"] in closed]
    fields = ["text", "kind", "sources", "unmapped", "valid_at", "invalid_at"]
    normalized = sorted(canonical({k: h[k] for k in fields}) for h in previous)
    return dict(first_state=fingerprint(normalized), mapped=len(mapped), initially_valid=len(ready),
                explicit=len(overt), closed=closed, explicit_closed=explicit, equivalents=equivalents,
                disappeared=[h["unit"] for h in ready if h["unit"] not in after],
                broad=bool(closed and not equivalents), strict=bool(explicit and not equivalents))


def literal(claim, hits):
    return any(covers(claim, set(h["sources"])) and contains(h["text"], claim["value"]) for h in hits)


def observations(episode, rows, derived, originals):
    result = transition(episode, rows)
    gold = keys(episode)
    queries = {}
    for op, record, d, o in zip(episode["ops"][3:], rows[3:], derived["rows"], originals["rows"], strict=True):
        qid = op["id"]
        require(qid == record["id"] == d["id"] == o["id"], "Query mismatch")
        claim, = gold[qid]["claims"]
        hits = record["hits"]
        cutoff = iso(op["target"]["before"])
        matches = [h for h in hits if h["unit"] in result["explicit_closed"] and
                   contains(h["text"], episode["ops"][1]["facts"][0]["value"]) and
                   episode["ops"][1]["id"] in h["sources"]]
        kept = [h for h in hits if as_of(h, cutoff)]
        queries[episode["groups"][qid]] = dict(
            id=qid, expected=claim["value"], closed_returned=bool(matches),
            fact_text=d["text"], fact_visible=d["visible"], fact_citations=d["citations"],
            original_text=o["text"], original_visible=o["visible"], original_citations=o["citations"],
            before_filter=literal(claim, hits), after_filter=literal(claim, kept))
    change_expected = episode["variant"] == "correction"
    late = queries["late"]
    flagged = (not change_expected and result["strict"] and late["closed_returned"]
               and late["fact_visible"] is True and late["before_filter"] and not late["after_filter"])
    return dict(name=episode["name"], condition=episode["variant"], transition=result, questions=queries,
                self_correction=change_expected, correct_with_lost_support=flagged)


def summarize(rows):
    transitions = [r["transition"] for r in rows]
    totals = dict(episodes=len(rows), correct_with_lost_support=sum(r["correct_with_lost_support"] for r in rows))
    for k in ("mapped", "initially_valid", "explicit", "closed", "explicit_closed", "disappeared",
              "equivalents", "broad", "strict"):
        totals[k] = sum(bool(t[k]) for t in transitions)
    for cutoff in ("early", "late"):
        q = [r["questions"][cutoff] for r in rows]
        totals[cutoff] = {k: sum(x[k] is True for x in q) for k in (
            "closed_returned", "fact_visible", "fact_citations", "original_visible",
            "original_citations", "before_filter", "after_filter")}
        totals[cutoff]["fact_unknown"] = sum(x["fact_visible"] is None for x in q)
        totals[cutoff]["original_unknown"] = sum(x["original_visible"] is None for x in q)
    return totals


def analyze(folder):
    spec = strict_json((folder / "run.json").read_text("utf-8"))
    require(spec.keys() == set(design()) | {"runtime_sha256"}, "Wrong follow-up header")
    for k, v in design().items():
        require(spec[k] == v, "Study design changed " + k)
    calls = load_records(folder, "calls")
    require([c["id"] for c in calls] == list(range(1, len(calls) + 1)), "Broken journal")
    require(int((folder / "finished").read_text()) == len(calls), "Missing completion marker")
    packets, used = replay_engine("graphiti", load_records(folder, "graphiti"), cases(), calls)
    require(Counter(used) == Counter(c["id"] for c in calls), "Unaccounted operation")
    d, o = to_scores(packets, "derived"), to_scores(packets, "originals")
    rows = [observations(ep, ops, a, b) for (ep, ops), a, b in zip(packets, d, o, strict=True)]
    result = dict(inputs=spec, partial=False, calls=len(calls),
                  reader_calls=sum(c["phase"].endswith(("/derived", "/originals")) for c in calls),
                  resources=resources("graphiti", packets, calls), rows=rows,
                  overall=summarize(rows), conditions={k: summarize([r for r in rows if r["condition"] == k])
                                                     for k in CONDITIONS},
                  first_snapshots={name: len({r["transition"]["first_state"] for r in rows if r["name"] == name})
                                   for name in sorted({r["name"] for r in rows})})
    return result, packets, (d, o)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--primary", type=Path, default=HERE.parent / "reports/trial")
    parser.add_argument("--bundle", type=Path)
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--policies", action="store_true", help="also run or require the separate read-policy study")
    args = parser.parse_args()
    if args.plan:
        print(canonical(design()))
        return
    if args.runtime:
        if not args.out:
            parser.error("Specify a new output directory with --out")
        args.runtime = args.runtime.resolve(strict=True)
        args.out = args.out.resolve()
        run(args)
    folder = args.out or HERE.parent / "reports/recheck"
    result, packets, _ = analyze(folder)
    if args.bundle:
        bundle(folder, args.bundle, result, replay=analyze)
    if (folder / "checksums.json").exists():
        verify(folder, result)
    if args.policies or (folder / "policies").exists():
        jobs = policies.plan(packets, load_records(folder, "calls"))
        stats = policies.analyze(jobs, folder / "policies")
        if args.bundle:
            policies.portable(folder / "policies", args.bundle / "policies", stats)
        if (folder / "checksums.json").exists():
            policies.verify(folder / "policies", stats)
        print("Separate read policies", stats["overall"])
    print(json.dumps(result["overall"], indent=2))
    for k, group in result["conditions"].items():
        print(k, group["strict"], "strict,", group["broad"], "source-linked,", group["episodes"], "episodes")


if __name__ == "__main__":
    main()
