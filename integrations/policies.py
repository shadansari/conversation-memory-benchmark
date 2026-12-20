"""Counterbalanced read-policy comparisons on the same two-report search results."""
from __future__ import annotations

from collections import Counter
from copy import copy
import json

from analyze import safe_payload
from clock_pairs import by_report, input_hash, portable as pack_files, verify as verify_files
from contrasts import as_of
from reader import answer, context
from receipts import load_records, require
from membench.fixtures import canonical, fingerprint, iso, public
from membench.oracle import keys
from membench.scoring import assess
from membench.trace import contains, covers

ARMS = ("returned", "valid_first", "valid_only", "received")


def treatments(hits, allowed, before):
    yes = [h for h in hits if as_of(h, before)]
    no = [h for h in hits if not as_of(h, before)]
    return dict(returned=hits, valid_first=yes + no, valid_only=yes, received=by_report(hits, allowed, before))


def plan(packets, original_calls):
    result = []
    for ep, rows in packets:
        docs = {d["id"]: public(d) for d in ep["ops"] if d["op"] == "put"}
        key = keys(ep)
        for q, record in zip(ep["ops"], rows, strict=True):
            if q["op"] != "query":
                continue
            gold = key[q["id"]]
            require(list(docs) == record["scope"] == gold["allowed"], "Unexpected scope")
            by_arm = treatments(record["hits"], docs, iso(q["target"]["before"]))
            args = {k: ("derived", public(q), public(ep["ops"][0]), docs, v) for k, v in by_arm.items()}
            hashes = {k: input_hash(v) for k, v in args.items()}
            old = record["answers"]["derived"]
            require(hashes["returned"] == original_calls[old["call"] - 1]["input_sha256"],
                    "Different unfiltered prompt")
            # Counterbalance presentation independently within each condition and cutoff.
            n = sum(j["arm"] == ep["variant"] and j["cutoff"] == ep["groups"][q["id"]] for j in result)
            offset = (n + int(ep["groups"][q["id"]] == "late")) % len(ARMS)
            result.append(dict(id=q["id"], story=ep["name"], arm=ep["variant"], cutoff=ep["groups"][q["id"]],
                               key=gold, docs=docs, args=args, inputs=hashes, old=old,
                               order=list(ARMS[offset:] + ARMS[:offset])))
    return result


def generate(model, jobs, folder):
    folder.mkdir(mode=0o700, exist_ok=False)
    reader = copy(model)
    reader.calls, reader.out = [], folder
    with (folder / "answers.jsonl").open("x", encoding="utf-8") as f:
        for i, job in enumerate(jobs, 1):
            answers = {}
            for arm in job["order"]:
                reader.phase = "policy/" + job["id"] + "/" + arm
                answers[arm] = answer(reader, *job["args"][arm])
            print(canonical(dict(id=job["id"], answers=answers)), file=f, flush=True)
            if i % 8 == 0:
                print(i, "of", len(jobs), "policy comparisons", flush=True)
    (folder / "finished").write_text(str(len(reader.calls)) + "\n", encoding="utf-8")


def summarize(rows):
    results = {}
    for arm in ARMS:
        counts = Counter()
        for r in rows:
            old, curr = r["scores"]["returned"], r["scores"][arm]
            left, right = old["visible"], curr["visible"]
            counts["scheduled"] += 1
            counts["passes"] += int(right is True)
            counts["proofs"] += int(curr["citations"] is True)
            counts["top_one_support"] += int(curr["first_literal"])
            counts["any_support"] += int(curr["any_literal"])
            counts["same_input"] += int(curr["same_input"])
            counts["same_input_drift"] += int(curr["same_input"] and left != right)
            counts["gain"] += int(left is False and right is True)
            counts["loss"] += int(left is True and right is False)
            counts["unknown_pairs"] += int(left is None or right is None)
        results[arm] = dict(counts)
    return results


def analyze(jobs, folder):
    calls = load_records(folder, "calls")
    answers = load_records(folder, "answers")
    require(int((folder / "finished").read_text()) == len(calls) == len(jobs) * len(ARMS),
            "Incorrect read-policy call count")
    rows, index = [], 0
    for j, raw in zip(jobs, answers, strict=True):
        require(j["id"] == raw["id"] and set(raw["answers"]) == set(ARMS), "Wrong policy assignment")
        claim, = j["key"]["claims"]
        scores = {}
        for arm in j["order"]:
            call, output = calls[index], raw["answers"][arm]
            index += 1
            require(call["id"] == output["call"] == index, "Incorrect policy receipt")
            require(call["phase"] == "policy/" + j["id"] + "/" + arm, "Wrong policy order")
            require(call["input_sha256"] == j["inputs"][arm], "Changed policy input")
            require(output["shown"] == list(context(*j["args"][arm])[1].values()), "Unexpected sources")
            require(("error" in output) != ("reply" in output), "Ambiguous policy answer")
            require("error" in output or call["finish"] == "stop", "Incomplete answer")
            result = assess(output.get("reply", {"error": "unparseable"}), j["key"], j["docs"])
            hits = j["args"][arm][-1]
            support = [covers(claim, set(h["sources"])) and contains(h["text"], claim["value"]) for h in hits]
            scores[arm] = dict(visible=result["visible"], text=result["text"], citations=result["citations"],
                               hits=len(hits), first_literal=any(support[:1]), any_literal=any(support),
                               same_input=j["inputs"][arm] == j["inputs"]["returned"])
        before = assess(j["old"].get("reply", {"error": "unparseable"}), j["key"], j["docs"])
        rows.append(dict(id=j["id"], story=j["story"], condition=j["arm"], cutoff=j["cutoff"],
                         reference=claim["value"], scores=scores,
                         baseline_drift=before["visible"] != scores["returned"]["visible"]))
    by_condition = {}
    for arm in sorted({r["condition"] for r in rows}):
        by_condition[arm] = {c: summarize([r for r in rows if r["condition"] == arm and r["cutoff"] == c])
                             for c in ("early", "late")}
    return dict(rows=rows, conditions=by_condition, overall=summarize(rows), calls=len(calls),
                baseline_drift=sum(r["baseline_drift"] for r in rows),
                input_digest=fingerprint([j["inputs"] for j in jobs]),
                prompt_tokens=sum(c["usage"]["prompt_tokens"] for c in calls),
                completion_tokens=sum(c["usage"]["completion_tokens"] for c in calls),
                seconds=round(sum(c["seconds"] for c in calls), 4))


def portable(folder, target, results):
    pack_files(folder, target)
    (target / "analysis.json").write_bytes(safe_payload(canonical(results) + "\n"))


def verify(folder, results):
    verify_files(folder)
    require(json.loads((folder / "analysis.json").read_text("utf-8")) == results, "Policy results changed")
