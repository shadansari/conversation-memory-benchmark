"""Distinguish surplus citations from missing proofs and count repeated reader inputs."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from analyze import analyze, verify
from receipts import PATHS, load_records, require
from membench.fixtures import fingerprint
from membench.oracle import keys
from membench.scoring import matches, citation_ok
from membench.trace import norm


def proof_detail(reply, key, docs):
    """For an exact answer, ask whether selecting a subset of citations could suffice."""
    missing, extras = [], set()
    expected = key["claims"].copy()
    for i, claim in enumerate(reply["claims"]):
        gold = next((g for g in expected if matches(claim, g, docs)), None)
        require(gold is not None, "Citation analysis needs a correct answer")
        expected.remove(gold)
        supplied = set(claim["sources"])
        acceptable = [set(p) for p in gold["proofs"] if citation_ok(dict(claim, sources=p), gold, docs)]
        if not any(p <= supplied for p in acceptable):
            missing.append(i)
        extras.update(supplied - set().union(*acceptable))
    require(not expected, "Missing required claim")
    return dict(missing_claim_positions=missing, extra_reports=sorted(extras),
                extra_late=sorted(extras & set(key["late"])),
                extra_forbidden=sorted(extras & set(key["blocked"])))


def repeated(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["input"]].append(row)
    repeated = [g for g in groups.values() if len(g) > 1]
    def varied(name):
        return sum(len({r[name] for r in g}) > 1 for g in repeated)
    return dict(scheduled=len(rows), distinct=len(groups), repeated_inputs=len(repeated),
                repeated_calls=sum(len(g) for g in repeated), changed_reply=varied("reply"),
                changed_verdict=varied("visible"), changed_citation_verdict=varied("citation"),
                inconsistent_keys=varied("gold"))


def time_errors(query, reply, key, docs):
    """Surface diagnostics on core questions. Locations explain a match, never its mental cause."""
    target = query["target"]
    facts = {fact["id"]: (fact, doc) for doc in docs.values() if doc["id"] in key["allowed"]
             for fact in doc["facts"] if fact["field"] == target["field"]}
    superseded = {f["revises"] for f, d in facts.values() if "revises" in f and d["id"] in key["eligible"]}
    expected = {norm(g["value"]) for g in key["claims"]}
    predicted = {norm(c["value"]) for c in reply.get("claims", [])}
    extra = predicted - expected
    labels = set()
    for fid, (fact, doc) in facts.items():
        if norm(fact["value"]) not in extra:
            continue
        if fact["event"] != target["event"]:
            labels.add("different_incident")
        elif doc["id"] in key["late"]:
            labels.add("later_same_incident")
        elif fid in superseded:
            labels.add("superseded")
            if any(f.get("revises") == fid and norm(f["value"]) in predicted & expected
                   for f, _ in facts.values()):
                labels.add("old_and_new")
    if expected - predicted:
        labels.add("missing_value")
    return sorted(labels)


def explain(engines, results, calls, transitions):
    alerts = {x for t in transitions for x in t["visible_with_independent_expiry"]}
    data = defaultdict(list)
    details = defaultdict(list)
    flags = defaultdict(list)
    time_counts = defaultdict(lambda: defaultdict(Counter))
    for engine, packs in engines.items():
        for path in PATHS[engine]:
            name = "full" if engine == "full" else engine + "/" + path
            for (episode, records), evaluated in zip(packs, results[name], strict=True):
                docs = {r["id"]: r for r in episode["ops"] if r["op"] == "put"}
                gold = keys(episode)
                queries = {q["id"]: q for q in episode["ops"] if q["op"] == "query"}
                responses = {r["id"]: r["answers"][path] for r in records if r["op"] == "query"}
                for score in evaluated["rows"]:
                    qid = score["id"]
                    key, response = gold[qid], responses[qid]
                    correct = score["visible"] is True
                    bad = correct and score["citations"] is False
                    flagged = name == "graphiti/derived" and qid in alerts
                    require(not flagged or correct, "Unexpected candidate on incorrect answer")
                    if flagged:
                        flags[name].append(qid)
                    prompt = calls[response["call"] - 1]["input_sha256"]
                    row = dict(id=qid, story=episode["name"], group=score["group"],
                               input=prompt, reply=fingerprint(response.get("reply", response.get("error"))),
                               gold=fingerprint(key), visible=score["visible"], citation=score["citations"],
                               answerable=bool(key["claims"]))
                    data[name].append(row)
                    if row["group"].startswith("core/"):
                        timing = row["group"].split("/")[-1]
                        stats = time_counts[name][timing]
                        stats["scheduled"] += 1
                        stats["visible"] += int(correct)
                        stats["unresolved"] += int(score["visible"] is None)
                        if score["visible"] is False:
                            stats.update(time_errors(queries[qid], response.get("reply", {}), key, docs))
                    if bad:
                        detail = proof_detail(response["reply"], key, docs)
                        require(detail["missing_claim_positions"] or detail["extra_reports"], "Unexplained error")
                        details[name].append(dict(id=qid, story=row["story"], group=row["group"],
                                                  input=prompt, expiry=flagged, **detail))
    summary = {}
    for name, rows in data.items():
        passes = [r for r in rows if r["visible"] is True]
        errors = details[name]
        bad_ids = {r["id"] for r in errors}
        flagged = set(flags[name])
        summary[name] = dict(
            prompts=repeated(rows), core_errors=dict(time_counts[name]), visible_passes=len(passes),
            answerable_passes=sum(r["answerable"] for r in passes),
            strict_citation_failures=len(errors),
            distinct_inputs_with_failure=len({r["input"] for r in errors}),
            sufficient_with_extras=sum(not r["missing_claim_positions"] for r in errors),
            missing_direct_proof=sum(bool(r["missing_claim_positions"]) for r in errors),
            with_extra_late=sum(bool(r["extra_late"]) for r in errors),
            with_extra_forbidden=sum(bool(r["extra_forbidden"]) for r in errors),
            stories=dict(Counter(r["story"] for r in errors)),
            failures=errors)
        if name == "graphiti/derived":
            summary[name]["expiry"] = dict(affected=len(flagged), overlapping=len(flagged & bad_ids),
                                            strict_passes=sorted(flagged - bad_ids),
                                            combined=len(flagged | bad_ids))
    shared = {}
    for name, rows in data.items():
        if not name.endswith("/originals") or "full" not in data:
            continue
        other = {r["id"]: r for r in data["full"]}
        equal = [(r, other[r["id"]]) for r in rows if r["input"] == other[r["id"]]["input"]]
        shared[name] = dict(pairs=len(rows), identical_inputs=len(equal),
                            changed_reply=sum(a["reply"] != b["reply"] for a, b in equal),
                            changed_verdict=sum(a["visible"] != b["visible"] for a, b in equal))
    return dict(systems=summary, shared_with_all_reports=shared,
                pooled_prompts=repeated([r for rows in data.values() for r in rows]))


def compute(folder):
    report, engines, results = analyze(folder)
    verify(folder, report)
    return explain(engines, results, load_records(folder, "calls"), report["graphiti_transitions"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial", type=Path, default=HERE.parent / "reports/trial")
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    result = compute(args.trial)
    if args.check:
        require(json.loads(args.check.read_text("utf-8")) == result, "Citation analysis changed")
        print("Citation and input counts match.")
    else:
        print(json.dumps(result, indent=2, sort_keys=True))
