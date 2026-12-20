"""Verify or bundle a synthetic local trial. Requires only Python 3.11 or later."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import argparse
import gzip
import json
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]

from diagnostics import breakdown, calendar_audit, discordant, expiry_audit, resources
from receipts import PATHS, audit, load_records, require, to_scores
from membench.fixtures import canonical, fingerprint
from membench.oracle import keys
from membench.report import table
from membench.runner import strict_json


def analyze(folder, partial=False):
    run, calls, engines = audit(folder, HERE, partial)
    paths, cost, dates = {}, {}, {}
    for engine, packets in engines.items():
        for path in PATHS[engine]:
            name = engine if path == "full" else engine + "/" + path
            paths[name] = to_scores(packets, path)
        cost[engine] = resources(engine, packets, calls)
        if engine != "full":
            dates[engine] = calendar_audit(packets)
    evidence = []
    if "graphiti" in engines:
        for (ep, rows), score in zip(engines["graphiti"], paths["graphiti/derived"]):
            evidence.append(expiry_audit(ep, rows, score))
    matched = {}
    for engine in engines:
        if engine == "full":
            continue
        first, second = paths[engine + "/derived"], paths[engine + "/originals"]
        matched[engine + ": derived vs linked originals"] = discordant(first, second)
        if "full" in paths:
            matched[engine + ": linked originals vs all allowed"] = discordant(second, paths["full"])
    report = dict(partial=partial, inputs=run, calls=len(calls),
                  reader_calls=sum(c["phase"].split("/")[-1] in {"derived", "originals", "full"}
                                   for c in calls),
                  paths={k: breakdown(v) for k, v in paths.items()}, comparisons=matched,
                  graphiti_transitions=evidence, exploratory_calendar=dates, resources=cost)
    return report, engines, paths


def safe_payload(data):
    # Only material from the designated JSON journals belongs in the offline bundle.
    if re.search(r"(/Users/|/private/|/home/|://|Bearer\s|api[_ -]?key|password|"
                 r"localhost|127\.0\.0\.1|BEGIN [A-Z ]+KEY)", data, re.I):
        raise ValueError("Unexpected environment detail in export. Inspect it before sharing.")
    return data.encode("utf-8")


def bundle(folder, destination, report, replay=analyze):
    require(not report["partial"], "Partial trials cannot be packaged as complete")
    destination.mkdir(mode=0o700, exist_ok=False, parents=True)
    manifest = {}
    for name in ("run.json", "finished"):
        payload = safe_payload((folder / name).read_text(encoding="utf-8"))
        (destination / name).write_bytes(payload)
        manifest[name] = sha256(payload).hexdigest()
    for name in ["calls"] + report["inputs"]["engines"]:
        records = load_records(folder, name)
        payload = safe_payload("".join(canonical(r) + "\n" for r in records))
        packed = gzip.compress(payload, compresslevel=9, mtime=0)
        filename = name + ".jsonl.gz"
        (destination / filename).write_bytes(packed)
        manifest[filename] = sha256(packed).hexdigest()
    replayed, _, _ = replay(destination)
    require(fingerprint(replayed) == fingerprint(report), "Compressed replay differs")
    analysis = safe_payload(canonical(report) + "\n")
    (destination / "analysis.json").write_bytes(analysis)
    manifest["analysis.json"] = sha256(analysis).hexdigest()
    (destination / "checksums.json").write_text(canonical(manifest) + "\n", encoding="utf-8")


def verify(folder, report):
    hashes = strict_json((folder / "checksums.json").read_text("utf-8"))
    names = ["calls"] + report["inputs"]["engines"]
    require(set(hashes) == {"analysis.json", "run.json", "finished",
                           *(n + ".jsonl.gz" for n in names)}, "Unexpected bundle manifest")
    for name, expected in hashes.items():
        require(sha256((folder / name).read_bytes()).hexdigest() == expected, "Digest mismatch " + name)
    require(strict_json((folder / "analysis.json").read_text("utf-8")) ==
            json.loads(canonical(report)), "Computed scores disagree with recorded analysis")


def inspect(qid, engines, scores):
    detail = {}
    for engine, packets in engines.items():
        for e, records in packets:
            if qid not in e["groups"]:
                continue
            detail.update(name=e["name"], variant=e["variant"], question=next(
                q for q in e["ops"] if q["id"] == qid), expected=keys(e)[qid],
                reports=[d for d in e["ops"] if d["op"] == "put"])
            detail[engine] = next((r for r in records if r["id"] == qid), None)
    require(bool(detail), "Unknown probe")
    detail["scores"] = {p: next(r for s in rows for r in s["rows"] if r["id"] == qid)
                        for p, rows in scores.items()}
    return detail


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=HERE.parent / "reports/trial")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--partial", action="store_true", help="show pending probes as unknown")
    group.add_argument("--bundle", type=Path, help="create a synthetic-only replay directory")
    group.add_argument("--verify", action="store_true", help="verify a finished offline bundle")
    parser.add_argument("--probe", help="show raw retrieved evidence and verdicts for one question ID")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report, engines, scores = analyze(args.folder, args.partial)
    if args.bundle:
        bundle(args.folder, args.bundle, report)
    if args.verify:
        verify(args.folder, report)
    if args.probe:
        print(json.dumps(inspect(args.probe, engines, scores), ensure_ascii=False, indent=2))
    elif args.json:
        print(canonical(report))
    else:
        if report["partial"]:
            print("Partial trial. Pending probes remain in the denominator.")
        print(table({k: v["overall"] for k, v in report["paths"].items()}))
        print(f"{report['reader_calls']} reader calls and {report['calls']} total model calls.")
        hits = [qid for e in report["graphiti_transitions"] for qid in e["visible_with_independent_expiry"]]
        print(f"{len(hits)} correct answers associated with a candidate independent account expiry.")
        if hits:
            print(f"Inspect one with --probe {hits[0]}")


if __name__ == "__main__":
    main()
