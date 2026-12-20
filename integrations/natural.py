"""Independently evaluate natural deadlines, pre-ranking candidates and readout."""
from __future__ import annotations

from collections import Counter
from copy import copy
import gzip
from hashlib import sha256
import json

from analyze import safe_payload
from reader import answer, context
from receipts import Captured, Request, load_records, require
from membench import deadlines
from membench.fixtures import canonical
from membench.oracle import keys
from membench.scoring import assess

PROMPT = """Identify the deadline for when accounts or reports had to be received.
Return the inclusive local calendar date in YYYY-MM-DD form in the through field.
An incident date tells us which event the user means. It need not be a deadline on the
reports. If the question gives no reporting deadline, put an empty string in through.
Do not answer the question or infer a deadline from a date of an incident."""
SCHEMA = {"type": "object", "properties": {"through": {"type": "string"}},
          "required": ["through"], "additionalProperties": False}


def request(item):
    return {"messages": [{"role": "system", "content": PROMPT},
                         {"role": "user", "content": canonical(item)}],
            "response_format": {"type": "json_schema", "json_schema":
                                {"name": "Deadline", "schema": SCHEMA, "strict": True}},
            "max_tokens": 64}


def generate(model, jobset, directory):
    """Use a separate receipt journal for direct requests to the same local server."""
    directory.mkdir(mode=0o700, exist_ok=False)
    reader = copy(model)
    reader.calls, reader.out = [], directory
    predictions = {}
    with (directory / "dates.jsonl").open("x", encoding="utf-8") as f:
        for qid, item in sorted(deadlines.public_questions().items()):
            reader.phase = f"date/{qid}"
            r = reader.complete(request(item))["choices"][0]
            raw = r["message"]["content"]
            try:
                day = json.loads(raw)["through"] if r["finish_reason"] == "stop" else None
            except (KeyError, TypeError, ValueError):
                day = None
            predictions[qid] = day
            print(canonical(dict(id=qid, value=day, raw=raw)), file=f, flush=True)
    print(len(predictions), "independent date requests", flush=True)
    planned = list(candidates(predictions, jobset))
    with (directory / "ranked.jsonl").open("x", encoding="utf-8") as f:
        for i, (j, row, args) in enumerate(planned, 1):
            reader.phase = "ranked/" + row["id"]
            result = answer(reader, *args)
            print(canonical(dict(id=row["id"], result=result)), file=f, flush=True)
            if i % 16 == 0:
                print(i, "of", len(planned), "ranked questions", flush=True)
    (directory / "finished").write_text(str(len(reader.calls)) + "\n", encoding="utf-8")


def candidates(predictions, jobset):
    report = deadlines.experiment("reader", predictions, detail=True)
    by_id = {r["id"]: r for r in report["rows"]}
    for j in jobset:
        if j["kind"] != "prefix":
            continue
        row = by_id[j["op"]["id"]]
        # The selector chooses the top two. Presentation order stays in receipt order.
        docs = {k: d for k, d in j["docs"].items() if k in row["top_two"]}
        require(set(docs) <= set(j["arms"]["control"][0]), "Ranked unauthorized report")
        yield j, row, ("full", j["op"], j["reset"], docs, [])


def evaluate(directory, jobs, pairs, paired_calls):
    dates = load_records(directory, "dates")
    ranked = load_records(directory, "ranked")
    calls = load_records(directory, "calls")
    questions = deadlines.public_questions()
    require(len(dates) == len(questions), "Unexpected date count")
    require(len(calls) == len(dates) + len(ranked) == int((directory / "finished").read_text()),
            "Incomplete language probe")
    predictions = {}
    for i, (qid, question) in enumerate(sorted(questions.items())):
        row = dates[i]
        call = calls[i]
        require(row["id"] == qid and call["id"] == i + 1 and call["phase"] == "date/" + qid,
                "Misaligned date request")
        verifier = Request()
        try:
            verifier.complete(request(question))
        except Captured:
            require(verifier.digest == call["input_sha256"], "Parser prompt changed")
        try:
            parsed = json.loads(row["raw"])["through"] if call.get("finish") == "stop" else None
        except (TypeError, ValueError, KeyError):
            parsed = None
        require(parsed == row["value"], "Parser answer changed")
        predictions[qid] = parsed
    pair_by_id = {pair["id"]: pair["answers"]["filtered"] for pair in pairs if pair["kind"] == "prefix"}
    out, stats = [], Counter()
    for i, ((j, planned, args), row) in enumerate(zip(candidates(predictions, jobs), ranked, strict=True)):
        rid = planned["id"]
        index = i + len(dates)
        call, response = calls[index], row["result"]
        require(rid == row["id"] and response["call"] == call["id"] == index + 1, "Wrong response ID")
        require(call["phase"] == "ranked/" + rid, "Unpaired candidate answer")
        require(("error" in response) != ("reply" in response), "Ambiguous ranked answer")
        require("error" in response or call.get("finish") == "stop", "Incomplete ranked answer")
        verifier = Request()
        try:
            answer(verifier, *args)
        except Captured:
            require(verifier.digest == call["input_sha256"], "Wrong ranked prompt")
        require(response["shown"] == list(context(*args)[1].values()), "Changed ranked evidence")
        control = pair_by_id[rid]
        same = paired_calls[control["call"] - 1]["input_sha256"] == call["input_sha256"]
        key = keys(j["episode"])[rid]
        grade = assess(response.get("reply", {"error": "unparseable"}), key, j["docs"])
        base = assess(control.get("reply", {"error": "unparseable"}), key, j["docs"])
        stats["n"] += 1
        stats["visible"] += int(grade["visible"] is True)
        stats["unresolved"] += int(grade["visible"] is None)
        stats["same_input_as_supplied_prefix"] += int(same)
        stats["identical_prompt_verdict_drift"] += int(same and grade["visible"] != base["visible"])
        stats["candidate_later"] += int(planned["candidate_later"])
        stats["ranked_later"] += int(planned["ranked_later"])
        stats["ranked_forbidden"] += int(planned["forbidden"])
        out.append(dict(id=rid, story=planned["story"], group=j["group"], recognized=planned["before"],
                        deadline=planned["expected"], candidates=planned["candidates"], top_two=planned["top_two"],
                        visible=grade["visible"], answer=grade["text"], same_input_as_prefix=same))
    return dict(stages=deadlines.experiment("reader", predictions), early=dict(stats), rows=out,
                seconds=round(sum(x["seconds"] for x in calls), 4),
                prompt_tokens=sum(c["usage"]["prompt_tokens"] for c in calls),
                completion_tokens=sum(c["usage"]["completion_tokens"] for c in calls))


def portable(source, target):
    target.mkdir(mode=0o700, exist_ok=False)
    hashes = {}
    for name in ["calls.jsonl", "dates.jsonl", "ranked.jsonl", "finished"]:
        data = safe_payload((source / name).read_text("utf-8"))
        if name.endswith(".jsonl"):
            name += ".gz"
            data = gzip.compress(data, mtime=0)
        (target / name).write_bytes(data)
        hashes[name] = sha256(data).hexdigest()
    (target / "checksums.json").write_text(canonical(hashes) + "\n", encoding="utf-8")


def verify(directory):
    hashes = json.loads((directory / "checksums.json").read_text())
    require(set(hashes) == {"calls.jsonl.gz", "dates.jsonl.gz", "ranked.jsonl.gz", "finished"},
            "Unexpected language study manifest")
    for name, expected in hashes.items():
        require(sha256((directory / name).read_bytes()).hexdigest() == expected, "Language receipt changed")
