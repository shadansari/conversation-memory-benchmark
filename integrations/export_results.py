"""Export verified paired results as local CSV files with explicit observational units."""
from __future__ import annotations

from collections import Counter
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import blind
import crossread
import evidence_path
import reader_matrix
import study
from attribution import POLICIES
from membench.fixtures import fingerprint
from membench.oracle import keys
from receipts import require, load_records

KEY = ["study", "situation", "topic", "branch"]
GRAPH_FLAGS = ["strict", "broad", "missing_initial", "unnamed_initial", "vanished", "alternatives"]
GRAPH = [*KEY, "writer", "observed", "failure", "failed_write", "first_state", *GRAPH_FLAGS]
QUESTION = [*KEY, "deadline", "query", "observed", "target", "required_source", "returned", "valid",
            "lost", "loss_kind", "exclusion", "strict_path", "ordinary_visible", "ordinary_cited"]
ANSWER = [*KEY, "deadline", "query", "reader", "policy", "status", "call", "direct_literal",
          "visible", "proof", "cited", "explicit_pass", "mentions_both", "rendered"]
CALL = ["study","reader","call","uses","prompt_tokens","generated_tokens","finish","input_sha256"]


def cell(value):
    # Keep zero distinct from missing. Escape cells that could be read as active expressions.
    if value is None:
        return ""
    if type(value) is bool:
        return int(value)
    if isinstance(value, (int,float)):
        return value
    return blind.field(value)


def write(folder, name, columns, rows):
    path = folder / name
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k:cell(v) for k,v in row.items()})
    return dict(rows=len(rows), sha256=sha256(path.read_bytes()).hexdigest())


def capture(root, phase, include_answers=True):
    planned, store, packets, _ = evidence_path.load(root, phase)
    index = {(e["name"], e["variant"]):rows for e,rows in packets}
    failed = {(e["story"], e["branch"]): e for e in store.get("failed", [])}
    include_answers = include_answers and phase in reader_matrix.EXPERIMENTS
    requests, readers = {}, {}
    if include_answers:
        jobs, binary = crossread.plan(root,phase)
        for name in crossread.MODELS:
            readers[name], _ = reader_matrix.read(root, phase, name, planned, jobs, binary)
            requests[name] = load_records(root / ("readers-" + phase) / name,"calls")
    graphs, queries, responses = [], [], []
    uses = Counter()
    for ep in planned:
        s, branch = ep["name"], ep["variant"]
        info = dict(study=phase, situation=s, topic=ep.get("family","pilot"), branch=branch)
        records, failure = index.get((s,branch)), failed.get((s,branch))
        ready = records is not None
        require(ready != (failure is not None), "Missing or duplicate attempted graph")
        summary = evidence_path.inspect(ep, records) if ready else {}
        graphs.append(dict(info, writer=store["inputs"]["model"], observed=ready,
                           failure=None if ready else failure["reason"],
                           failed_write=None if ready else failure["details"]["write"],
                           first_state=summary.get("first"),
                           **{k:summary.get(k) for k in GRAPH_FLAGS}))
        gold = keys(ep)
        support = {}
        if ready and include_answers:
            for query, _, docs, target, layers in study.evidence(ep,records):
                support[query["id"]] = {p:study.support(args,target,docs)["direct"] for p,args in layers.items()}
        for q in (op for op in ep["ops"] if op["op"] == "query"):
            qid = q["id"]
            t = ep["groups"][qid]
            claim, = gold[qid]["claims"]
            source, = claim["proofs"][0]
            basic = dict(info, deadline=t, query=qid)
            row = dict(basic, target=claim["value"], required_source=source, observed=ready)
            if ready:
                r = summary[t]
                row.update(returned=r["before"]["direct"], valid=r["after"]["direct"],
                           lost=r["lost"], loss_kind=r["kind"], exclusion="|".join(r["omitted_because"]),
                           strict_path=r["strict_path"], ordinary_visible=r.get("visible"),
                           ordinary_cited=r.get("cited") if r.get("visible") is not None else None)
            queries.append(row)
            for name, cells in readers.items():
                for p in POLICIES:
                    record = dict(basic, reader=name, policy=p, status="no_search")
                    if ready:
                        c = cells[s,branch,t,p]
                        uses[name,c["call"]] += 1
                        record.update(call=c["call"], direct_literal=support[qid][p], status=c["format"],
                                      visible=c["visible"], proof=c["proof"], cited=c["cited"],
                                      explicit_pass=c["named"] if c["cited"] is not None else None,
                                      mentions_both=c["both"] if c["format"] == "scored" else None,
                                      rendered=c["rendered"])
                    responses.append(record)
    calls = []
    for (model,n), count in sorted(uses.items()):
        c = requests[model][n-1]
        require(c["id"] == n, "Misnumbered call")
        calls.append(dict(study=phase, reader=model, call=n, uses=count, prompt_tokens=c["usage"]["prompt_tokens"],
                          generated_tokens=c["usage"]["completion_tokens"], finish=c["finish"],
                          input_sha256=c["input_sha256"]))
    require(len(queries) == 2*len(graphs) and
            len(responses) == len(readers) * len(POLICIES) * len(queries) and
            sum(uses.values()) == len(readers) * len(POLICIES) * 2 * len(packets), "Unbalanced export")
    parts = {"graphs.csv": (GRAPH,graphs), "questions.csv": (QUESTION,queries)}
    if include_answers:
        parts.update({"answers.csv":(ANSWER,responses), "reader_calls.csv":(CALL,calls)})
    return parts, fingerprint(planned)


def export(root, phase, out, graph_only=False):
    parts, digest = capture(root,phase,not graph_only)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    counts = {n:write(out,n,columns,rows) for n,(columns,rows) in parts.items()}
    manifest = dict(study=phase, schedule_sha256=digest, files=counts,
                    encoding="UTF-8", boolean={"yes":1,"no":0,"unavailable":""})
    (out / "manifest.json").write_text(json.dumps(manifest, sort_keys=True,indent=2)+"\n",encoding="utf-8")
    return {k:v["rows"] for k,v in counts.items()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    cli.add_argument("--experiment", required=True, choices=tuple(evidence_path.LOADERS))
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--graph-only", action="store_true")
    args = cli.parse_args()
    print(export(args.reports,args.experiment,args.out,args.graph_only))
