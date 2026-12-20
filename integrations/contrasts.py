"""Exploratory, paired reader calls from an immutable primary trial."""
from __future__ import annotations

from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import gzip
import json
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]

from analyze import safe_payload
import natural
import clock_pairs
from host import Qwen, check_assets, digest, loopback_only
from reader import answer, context
from receipts import audit, Captured, Request, load_records, require
from membench.fixtures import canonical, fingerprint, iso, public
from membench.oracle import keys
from membench.scoring import assess
from membench.trace import contains, covers


def as_of(hit, before):
    """State at the instant just before an exclusive cutoff."""
    return ((not hit["valid_at"] or iso(hit["valid_at"]) < before)
            and (not hit["invalid_at"] or iso(hit["invalid_at"]) >= before))


def choose(kind, row, query, docs):
    cutoff = iso(query["target"]["before"])
    permitted = {k: docs[k] for k in row["scope"]}
    if kind == "prefix":
        bounded = {k: d for k, d in permitted.items() if iso(d["at"]) < cutoff}
        return {"control": (permitted, []), "filtered": (bounded, [])}
    hits = row["hits"]
    return {"control": (permitted, hits),
            "filtered": (permitted, [hit for hit in hits if as_of(hit, cutoff)])}


def plan(primary):
    run, calls, engines = audit(primary, HERE)
    require("graphiti" in engines and "full" in engines, "Two primary controls required")
    jobs = []
    for kind, engine, path in [("prefix", "full", "full"), ("validity", "graphiti", "derived")]:
        for i, (episode, records) in enumerate(engines[engine]):
            docs, position = {}, 0
            reset = public(episode["ops"][0])
            for op, row in zip(episode["ops"], records):
                if op["op"] == "put":
                    docs[op["id"]] = public(op)
                if op["op"] != "query" or "before" not in op["target"]:
                    continue
                group = episode["groups"][op["id"]]
                if kind == "validity" and not group.startswith("core/"):
                    continue
                arms = choose(kind, row, op, docs)
                if kind == "prefix" and arms["control"] == arms["filtered"]:
                    continue
                old = row["answers"][path]
                order = ["control", "filtered"]
                if (i + position) % 2:
                    order.reverse()
                position += 1
                jobs.append(dict(kind=kind, path=path, episode=episode, op=public(op), group=group,
                                 reset=reset, docs=docs.copy(), arms=arms, order=order, original=old,
                                 original_input=calls[old["call"] - 1]["input_sha256"]))
    return run, jobs


def args_for(job, arm):
    allowed, hits = job["arms"][arm]
    return job["path"], job["op"], job["reset"], allowed, hits


def request_hash(job, arm):
    request = Request()
    try:
        answer(request, *args_for(job, arm))
    except Captured:
        return request.digest
    raise AssertionError("No payload captured")


def run_local(jobs, primary, runtime, out, clock_jobs):
    check_assets(runtime)
    require(digest(runtime / "assets/llama-b13360/llama-server") == primary["runtime_sha256"],
            "Different server build")
    for j in jobs:
        require(request_hash(j, "control") == j["original_input"], "Control changed")
    out.mkdir(mode=0o700, exist_ok=False, parents=True)
    sys.addaudithook(loopback_only)
    with tempfile.TemporaryDirectory(prefix="mb-compare-") as td:
        model = Qwen(runtime, Path(td), out, primary["layers"])
        with model.running():
            play(model, jobs, out)
            clock_pairs.generate(model, clock_jobs, out / "clocks")
    print("Model stopped", flush=True)


def play(model, jobs, out):
    with (out / "paired.jsonl").open("x", encoding="utf-8") as f:
        for n, j in enumerate(jobs, 1):
            qid = j["op"]["id"]
            row = dict(kind=j["kind"], id=qid, answers={})
            for arm in j["order"]:
                model.phase = f"{j['kind']}/{qid}/{arm}"
                row["answers"][arm] = answer(model, *args_for(j, arm))
            print(canonical(row), file=f, flush=True)
            if n % 8 == 0 or n == len(jobs):
                print(n, "of", len(jobs), "reader pairs", flush=True)
        natural.generate(model, jobs, out / "language")
    (out / "finished").write_text(str(len(model.calls)) + "\n", encoding="utf-8")


def literal(job, arm, claim):
    allowed, hits = job["arms"][arm]
    items = [(set(h["sources"]), h["text"]) for h in hits] if job["path"] == "derived" else [
        ({key}, doc["text"]) for key, doc in allowed.items()]
    return any(covers(claim, links) and contains(body, claim["value"]) for links, body in items)


def evaluate(primary, jobs, folder):
    pairs = load_records(folder, "paired")
    calls = load_records(folder, "calls")
    require(len(pairs) == len(jobs) and len(calls) == 2 * len(jobs), "Unfinished contrasts")
    require(int((folder / "finished").read_text()) == len(calls), "Missing finish marker")
    results, cursor = [], 0
    for job, pair in zip(jobs, pairs):
        qid, kind = job["op"]["id"], job["kind"]
        require(pair["id"] == qid and pair["kind"] == kind, "Unexpected paired order")
        episode = job["episode"]
        gold = keys(episode)[qid]
        outcomes = {}
        hashes = []
        for arm in job["order"]:
            cursor += 1
            receipt = pair["answers"][arm]
            call = calls[cursor - 1]
            require(receipt["call"] == cursor == call["id"], "Unpaired inference")
            require(call["phase"] == f"{kind}/{qid}/{arm}", "Unexpected arm")
            require(("error" in receipt) != ("reply" in receipt), "Ambiguous reader answer")
            require("error" in receipt or call.get("finish") == "stop", "Incomplete reader answer")
            h = request_hash(job, arm)
            hashes.append(h)
            require(call["input_sha256"] == h, "Prompt mismatch")
            if arm == "control":
                require(h == job["original_input"], "Control input drift")
            _, headers = context(*args_for(job, arm))
            require(receipt["shown"] == list(headers.values()), "Different source header")
            reply = receipt.get("reply", {"error": "unparseable"})
            outcomes[arm] = assess(reply, gold, job["docs"])
        a, b = outcomes["control"], outcomes["filtered"]
        old = assess(job["original"].get("reply", {"error": "unparseable"}), gold, job["docs"])
        if a["visible"] is None or b["visible"] is None:
            verdict = "unknown"
        elif a["visible"]:
            verdict = "both_pass" if b["visible"] else "loss"
        else:
            verdict = "gain" if b["visible"] else "both_fail"
        lost = [(c["speaker"], c["value"]) for c in gold["claims"]
                if literal(job, "control", c) and not literal(job, "filtered", c)]
        results.append(dict(id=qid, kind=kind, story=episode["name"], variant=episode["variant"],
                            group=job["group"], verdict=verdict,
                            original=old["visible"], control=a["visible"], filtered=b["visible"],
                            control_text=a["text"], filtered_text=b["text"],
                            identical_prompt=hashes[0] == hashes[1], lost_direct_literals=lost))

    def summary(rows):
        counts = Counter(r["verdict"] for r in rows)
        return dict(pairs=len(rows), control=sum(r["control"] is True for r in rows),
                    filtered=sum(r["filtered"] is True for r in rows),
                    **{k: counts[k] for k in ("both_pass", "both_fail", "gain", "loss", "unknown")},
                    drift=sum(r["original"] != r["control"] for r in rows),
                    identical=sum(r["identical_prompt"] for r in rows),
                    identical_discordance=sum(r["identical_prompt"] and r["control"] != r["filtered"]
                                              for r in rows),
                    lost_literal_rows=sum(bool(r["lost_direct_literals"]) for r in rows))
    groups = {}
    for kind in ("prefix", "validity"):
        rows = [r for r in results if r["kind"] == kind]
        groups[kind] = dict(overall=summary(rows))
        for group in ("story", "group"):
            groups[kind][group] = {v: summary([x for x in rows if x[group] == v])
                                   for v in sorted({r[group] for r in rows})}
    language = natural.evaluate(folder / "language", jobs, pairs, calls)
    return dict(primary_sha256=fingerprint(primary), groups=groups, rows=results, language=language,
                prompt_tokens=sum(c["usage"]["prompt_tokens"] for c in calls),
                completion_tokens=sum(c["usage"]["completion_tokens"] for c in calls),
                seconds=round(sum(c["seconds"] for c in calls), 4))


def portable(folder, target, analysis):
    target.mkdir(parents=True, exist_ok=False)
    natural.portable(folder / "language", target / "language")
    if "clocks" in analysis:
        clock_pairs.portable(folder / "clocks", target / "clocks")
    hashes = {}
    for name in ["calls.jsonl", "paired.jsonl", "finished", "analysis.json"]:
        text = canonical(analysis) + "\n" if name == "analysis.json" else (folder / name).read_text("utf-8")
        data = safe_payload(text)
        if name.endswith(".jsonl"):
            name += ".gz"
            data = gzip.compress(data, mtime=0)
        (target / name).write_bytes(data)
        hashes[name] = sha256(data).hexdigest()
    (target / "checksums.json").write_text(canonical(hashes) + "\n", encoding="utf-8")


def verify(out, analysis):
    natural.verify(out / "language")
    clock_pairs.verify(out / "clocks")
    checks = json.loads((out / "checksums.json").read_text())
    require(set(checks) == {"analysis.json", "calls.jsonl.gz", "paired.jsonl.gz", "finished"},
            "Unexpected contrast checksums")
    for key, h in checks.items():
        require(sha256((out / key).read_bytes()).hexdigest() == h, "Contrast digest mismatch")
    require(canonical(analysis) == (out / "analysis.json").read_text().strip(), "Analysis changed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--primary", type=Path, default=HERE.parent / "reports/trial")
    parser.add_argument("--runtime", type=Path, help="launch local model for a new run")
    parser.add_argument("--out", type=Path, help="new run or existing contrast directory")
    parser.add_argument("--bundle", type=Path)
    parser.add_argument("--plan", action="store_true", help="check the control hashes only")
    args = parser.parse_args()
    primary, jobs = plan(args.primary)
    _, _, engines = audit(args.primary, HERE)
    clock_jobs = clock_pairs.plan(jobs, engines["graphiti"])
    if args.plan:
        for job in jobs:
            require(job["original_input"] == request_hash(job, "control"), "Changed control")
        print(Counter(j["kind"] for j in jobs))
        print("Distinct diagnostics", Counter(j["kind"] for j in clock_jobs))
        return
    if args.runtime and not args.out:
        parser.error("--runtime requires --out")
    out = (args.out or HERE.parent / "reports/contrasts").resolve()
    if args.runtime:
        run_local(jobs, primary, args.runtime.resolve(strict=True), out, clock_jobs)
    analysis = evaluate(primary, jobs, out)
    analysis["clocks"] = clock_pairs.evaluate(clock_jobs, out / "clocks")
    if args.bundle:
        portable(out, args.bundle, analysis)
    if (out / "checksums.json").exists():
        verify(out, analysis)
    print(json.dumps({k: v["overall"] for k, v in analysis["groups"].items()}, indent=2))
    print("Question-only recognition", analysis["language"]["stages"]["overall"])
    print("Early question readout", analysis["language"]["early"])
    for kind, group in analysis["clocks"]["groups"].items():
        print(kind, group["overall"])


if __name__ == "__main__":
    main()
