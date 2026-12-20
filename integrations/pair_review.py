"""Assemble a read-only, offline view of the paired evidence and direct citations."""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import crossread
import evidence_path
import reader_matrix
import study
from attribution import POLICIES
from membench.fixtures import canonical, iso, public
from membench.trace import contains
from reader import SYSTEM, context
from receipts import load_records, require
from recheck import transition

TITLES = {"pilot": "Pilot · explicit corrections", "study": "Matched study", "wording": "Reworded second report"}
TEMPLATE = HERE / "pair-template.html"


def short_hit(h):
    return {f:h[f] for f in ("unit", "kind", "text", "sources", "unmapped", "valid_at", "invalid_at")}


def detail(ep, records, calls, answers, jobs, library):
    """The two readers received the same policy inputs, including label maps."""
    screens = transition(ep, records)
    a = dict(initial=[short_hit(h) for h in records[1]["snapshot"]],
             final=[short_hit(h) for h in records[2]["snapshot"]], transition=screens)
    qs = {}
    for q, record, docs, expected, layers in study.evidence(ep, records):
        time = ep["groups"][q["id"]]
        goal, = expected["claims"]
        source, = goal["proofs"][0]
        ports = {}
        for policy, presentation in layers.items():
            coord = ep["name"],ep["variant"],time,policy
            common = {table[coord]["call"] for table in calls.values()}
            require(len(common) == 1, "Unmatched reader requests")
            n, = common
            job = jobs[n-1]
            payload, mapping = context(*presentation)
            require((payload,mapping) == context(*job["args"]) and job["gold"] == expected,
                    "Displayed context or answer key changed")
            views = {}
            for model, table in calls.items():
                observed = table[coord]
                result = answers[model][n-1]["result"]
                require(observed["prompt"] == job["token"] and result["shown"] == list(mapping.values()),
                        "Presentation differs from logged prompt")
                views[model] = {k:observed[k] for k in ("rendered","visible","proof","cited","format")}
                views[model]["response"] = {k:v for k,v in result.items() if k not in ("shown","call")}
            prompt = dict(payload=payload, labels=mapping, replies=views)
            require(library.setdefault(str(n),prompt) == prompt, "Conflicting reused call")
            picked = [h["unit"] for h in presentation[-1]] if presentation[0] == "derived" else None
            screen = study.support(presentation, expected, docs)
            ports[policy] = dict(call=n, order=picked, literal=screen["direct"])
        hits = [dict(short_hit(h), valid=evidence_path.as_of(h, iso(q["target"]["before"])),
                     support=source in h["sources"] and contains(h["text"],goal["value"])) for h in record["hits"]]
        qs[time] = dict(id=q["id"], goal=goal["value"], source=source, before=q["target"]["before"],
                        hits=hits, policies=ports)
    return dict(a, questions=qs)


def writer_panels(root):
    comparison = {}
    for phase in ("repeat","alternate"):
        planned, report, _, _ = evidence_path.load(root,phase)
        table = {}
        for row in report["rows"]:
            late = row["queries"]["late"]
            table[row["story"], row["branch"]] = dict(
                returned=late["support"]["returned"]["direct"],
                valid=late["support"]["valid_only"]["direct"], strict=row["transition"]["strict"])
        for missing in report["failed"]:
            table[missing["story"],missing["branch"]] = dict(error=missing["reason"])
        require(len(table) == len(planned), "Writer schedule changed")
        comparison[phase] = table
    return comparison


def phase_data(root, phase, writers=None):
    plan, stats, packets, _ = evidence_path.load(root,phase)
    jobs, binary = crossread.plan(root,phase)
    index = {(e["name"], e["variant"]): records for e,records in packets}
    missing = {(f["story"],f["branch"]):f for f in stats.get("failed",[])}
    require(len(index) + len(missing) == len(plan), "Wrong store coverage")
    readings, answers, library = {}, {}, {}
    for model in crossread.MODELS:
        readings[model] = reader_matrix.read(root,phase,model,plan,jobs,binary)[0]
        answers[model] = load_records(root / ("readers-" + phase) / model, "answers")
    items = {}
    for ep in plan:
        s, b = ep["name"],ep["variant"]
        _, a, second, *queries = ep["ops"]
        shared = dict(name=s, topic=ep.get("family","pilot"), first=public(a),
                      questions={ep["groups"][q["id"]]:q["text"] for q in queries})
        story = items.setdefault(s, dict(**shared, variants={}))
        require(all(story[k] == v for k,v in shared.items()), "Mismatched first report or question")
        row = dict(second=public(second))
        if (s,b) in missing:
            row["failure"] = missing[s,b]
        else:
            row.update(detail(ep, index[s,b], readings, answers, jobs, library))
        if writers:
            row["writers"] = {k:w[s,b] for k,w in writers.items() if (s,b) in w}
        story["variants"][b] = row
    require(len(library) == len({r["call"] for r in readings["qwen"].values()}), "Missing reader call")
    return dict(title=TITLES[phase], digest=stats["inputs"]["episode_sha256"], items=list(items.values()),
                planned=len(plan), completed=len(packets), library=library)


def dataset(root, phases, writers=False):
    require(len(set(phases)) == len(phases) and phases, "Supply unique studies")
    require(not writers or "study" in phases, "Writer controls require the matched study")
    checks = writer_panels(root) if writers else None
    return dict(system=SYSTEM, policies=list(POLICIES),
                phases={k:phase_data(root,k,checks if k == "study" else None) for k in phases},
                order=list(phases))


def render(data):
    content = canonical(data).replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    template = TEMPLATE.read_text("utf-8")
    require(template.count("@@DATA@@") == 1, "Wrong template")
    return template.replace("@@DATA@@", content).encode("utf-8")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    cli.add_argument("--studies", nargs="+", choices=tuple(TITLES), required=True)
    cli.add_argument("--writers", action="store_true")
    file = cli.add_mutually_exclusive_group(required=True)
    file.add_argument("--out", type=Path)
    file.add_argument("--check", type=Path)
    args = cli.parse_args()
    data = dataset(args.reports, args.studies, args.writers)
    raw = render(data)
    if args.out:
        with args.out.open("xb") as f:
            f.write(raw)
    else:
        require(args.check.read_bytes() == raw, "Paired explorer differs from verified evidence")
    print(len(raw), "bytes, SHA-256", sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
