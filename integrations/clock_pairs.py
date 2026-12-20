"""Exploratory comparison of report-time evidence and graph validity on unique inputs."""
from __future__ import annotations

from collections import Counter
from copy import copy
import gzip
from hashlib import sha256
import json

from analyze import safe_payload
from diagnostics import expiry_audit
from reader import answer, context
from receipts import Captured, Request, load_records, require
from membench.fixtures import canonical, fingerprint, iso
from membench.oracle import keys
from membench.scoring import assess
from membench.trace import contains

PLACEHOLDER = "The reporter submitted an account."


def high_confidence(episode, records):
    # Withhold all response verdicts. Candidate edges are selected from writes alone.
    hidden = {"rows": [{"id": r["id"], "visible": None} for r in records if r["op"] == "query"]}
    observations = expiry_audit(episode, records, hidden)
    return [a for a in observations["candidate_edges"]
            if a["cause_candidate"] == "different_reporter" and a["explicitly_attributed"]
            and not a["alternatives"] and not a["final_alternatives"] and a["still_inactive"]
            and a["expiry_matches_arrival"]]


def by_report(hits, authorized, cutoff):
    """Only consider mapped contributors known to have reported before the boundary."""
    return [h for h in hits if h["sources"] and not h["unmapped"] and
            all(s in authorized and iso(authorized[s]["at"]) < cutoff for s in h["sources"])]


def restore(hits, valid, alerts, gold, cutoff):
    """Intervention with privileged source knowledge. This is unsuitable as a retrieval policy."""
    eligible = {a["unit"]: a for a in alerts if iso(a["invalid_at"]) < cutoff and
                any(c["speaker"] == a["speaker"] and c["value"] == a["value"]
                    and [a["affected"]] in c["proofs"] for c in gold["claims"])}
    masked, restored, changed = [], [], []
    kept = {h["unit"] for h in valid}
    for h in hits:
        if h["unit"] in kept:
            masked.append(h)
            restored.append(h)
            continue
        a = eligible.get(h["unit"])
        if (a and h["invalid_at"] and iso(h["invalid_at"]) < cutoff
                and a["affected"] in h["sources"] and contains(h["text"], a["value"])):
            masked.append(dict(h, text=PLACEHOLDER))
            restored.append(h)
            changed.append(h["unit"])
    return masked, restored, changed


def input_hash(inputs):
    capture = Request()
    try:
        answer(capture, *inputs)
    except Captured:
        return capture.digest
    raise ValueError("No encoded request")


def plan(jobs, graph):
    alerts = {(ep["name"], ep["variant"]): high_confidence(ep, rows) for ep, rows in graph}
    distinct = {}
    for j in jobs:
        if j["kind"] != "validity":
            continue
        e, op = j["episode"], j["op"]
        qid = op["id"]
        key = keys(e)[qid]
        cutoff = iso(next(q["target"]["before"] for q in e["ops"] if q["id"] == qid))
        allowed, hits = j["arms"]["control"]
        valid = j["arms"]["filtered"][1]
        conditions = [("clock", valid, by_report(hits, allowed, cutoff), [])]
        # Edge IDs are local to one graph. Never join them to a restricted rebuilt graph.
        if set(allowed) == set(j["docs"]):
            candidates = alerts[(e["name"], e["variant"])]
            masked, restored, units = restore(hits, valid, candidates, key, cutoff)
            if units:
                conditions.append(("restore", masked, restored, units))
        for kind, a, b, units in conditions:
            args = [("derived", op, j["reset"], allowed, layer) for layer in (a, b)]
            hashes = [input_hash(x) for x in args]
            headers = [list(context(*x)[1].values()) for x in args]
            if kind == "restore":
                require(headers[0] == headers[1] and hashes[0] != hashes[1], "Invalid masking contrast")
            pair = fingerprint([kind, hashes])
            if pair not in distinct:
                order = [0, 1] if len(distinct) % 2 == 0 else [1, 0]
                distinct[pair] = dict(pair=pair, kind=kind, args=args, hashes=hashes, key=key,
                                      story=e["name"], group=j["group"].split("/")[-1],
                                      headers=headers, order=order, docs=j["docs"], instances=[])
            target = distinct[pair]
            require((headers, key, e["name"]) == (target["headers"], target["key"], target["story"]),
                    "Identical prompts have different labels or reference answers")
            target["instances"].append(dict(id=qid, units=units))
    return list(distinct.values())


def generate(model, pairs, folder):
    folder.mkdir(mode=0o700, exist_ok=False)
    reader = copy(model)
    reader.calls, reader.out = [], folder
    with (folder / "answers.jsonl").open("x", encoding="utf-8") as f:
        for item in pairs:
            answers = [None, None]
            for arm in item["order"]:
                reader.phase = f"{item['kind']}/{item['pair']}/{arm}"
                answers[arm] = answer(reader, *item["args"][arm])
            print(canonical(dict(pair=item["pair"], answers=answers)), file=f, flush=True)
    (folder / "finished").write_text(str(len(reader.calls)) + "\n", encoding="utf-8")
    print(len(pairs), "distinct diagnostic pairs", flush=True)


def evaluate(pairs, folder):
    calls = load_records(folder, "calls")
    answers = load_records(folder, "answers")
    require(len(calls) == int((folder / "finished").read_text()) == 2 * len(pairs), "Short diagnostic run")
    results, index = [], 0
    for j, raw in zip(pairs, answers, strict=True):
        require(j["pair"] == raw["pair"] and len(raw["answers"]) == 2, "Wrong diagnostic pair")
        outcomes = [None, None]
        for arm in j["order"]:
            reply, call = raw["answers"][arm], calls[index]
            index += 1
            require(call["id"] == index == reply["call"] and call["input_sha256"] == j["hashes"][arm],
                    "Wrong diagnostic request")
            require(call["phase"] == f"{j['kind']}/{j['pair']}/{arm}" and reply["shown"] == j["headers"][arm],
                    "Wrong diagnostic arm")
            require(("reply" in reply) != ("error" in reply), "Ambiguous diagnostic result")
            require("error" in reply or call["finish"] == "stop", "Incomplete generation")
            grade = assess(reply.get("reply", {"error": "unparseable"}), j["key"], j["docs"])
            outcomes[arm] = {k: grade[k] for k in ("visible", "citations", "text")}
        left, right = [x["visible"] for x in outcomes]
        verdict = ("unresolved" if None in (left, right) else
                   "both" if left and right else "left" if left else "right" if right else "neither")
        results.append(dict(pair=j["pair"], kind=j["kind"], story=j["story"], group=j["group"],
                            instances=j["instances"], verdict=verdict, outcomes=outcomes,
                            same_input=j["hashes"][0] == j["hashes"][1]))

    def tally(rows):
        counts = Counter(r["verdict"] for r in rows)
        return dict(pairs=len(rows), occurrences=sum(len(r["instances"]) for r in rows),
                    **{k: counts[k] for k in ("both", "left", "right", "neither", "unresolved")},
                    same_input=sum(r["same_input"] for r in rows),
                    same_input_drift=sum(r["same_input"] and r["verdict"] in ("left", "right") for r in rows),
                    visible=[sum(r["outcomes"][i]["visible"] is True for r in rows) for i in range(2)],
                    citations=[sum(r["outcomes"][i]["citations"] is True for r in rows) for i in range(2)])

    summary = {}
    for kind in ["clock", "restore"]:
        group = [r for r in results if r["kind"] == kind]
        summary[kind] = dict(overall=tally(group), by_story={
            name: tally([r for r in group if r["story"] == name])
            for name in sorted({r["story"] for r in group})})
    return dict(groups=summary, rows=results, seconds=round(sum(c["seconds"] for c in calls), 4),
                prompt_tokens=sum(c["usage"]["prompt_tokens"] for c in calls),
                completion_tokens=sum(c["usage"]["completion_tokens"] for c in calls))


def portable(folder, destination):
    destination.mkdir(mode=0o700, exist_ok=False)
    digests = {}
    for name in ("finished", "calls.jsonl", "answers.jsonl"):
        data = safe_payload((folder / name).read_text("utf-8"))
        if name.endswith(".jsonl"):
            data = gzip.compress(data, mtime=0)
            name += ".gz"
        (destination / name).write_bytes(data)
        digests[name] = sha256(data).hexdigest()
    (destination / "checksums.json").write_text(canonical(digests) + "\n", encoding="utf-8")


def verify(folder):
    hashes = json.loads((folder / "checksums.json").read_text())
    require(set(hashes) == {"finished", "calls.jsonl.gz", "answers.jsonl.gz"}, "Unexpected clock manifest")
    for name, expected in hashes.items():
        require(sha256((folder / name).read_bytes()).hexdigest() == expected, "Diagnostic receipt changed")
