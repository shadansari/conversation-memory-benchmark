"""Reconstruct reader inputs and verify a local trial without loading a model."""
from __future__ import annotations

from collections import Counter
from hashlib import sha256
import gzip
import json

from host import MODEL, digest
from reader import answer, context
from membench.fixtures import canonical, fingerprint, suite
from membench.oracle import keys
from membench.runner import strict_json
from membench.scoring import score_episode

PATHS = {"graphiti": ("derived", "originals"), "hindsight": ("derived", "originals"),
         "full": ("full",)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_records(folder, name):
    path = folder / (name + ".jsonl")
    if path.exists():
        require(not path.with_suffix(".jsonl.gz").exists(), "Conflicting raw and packed journals")
        with path.open(encoding="utf-8") as f:
            return [strict_json(line) for line in f]
    with gzip.open(str(path) + ".gz", "rt", encoding="utf-8") as f:
        return [strict_json(line) for line in f]


def read_suite(folder, here):
    run = strict_json((folder / "run.json").read_text("utf-8"))
    require(run["model"] == MODEL and not run["smoke"], "Only main trials can be scored")
    for file, hash_value in run["worker_sha256"].items():
        require(file in {"harness.py", "host.py", "reader.py", "store.py", "trial.py"}
                and digest(here / file) == hash_value, "Worker version mismatch")
    require(len(run["worker_sha256"]) == 5, "Incomplete worker receipt")
    catalogue = {(e["name"], e["variant"]): e for e in suite()}
    cases = [catalogue[tuple(pair)] for pair in run["episodes"]]
    require(fingerprint(cases) == run["episode_sha256"], "Fixture version mismatch")
    require(len(set(map(tuple, run["episodes"]))) == len(cases), "Duplicate episode")
    return run, cases


class Captured(Exception):
    pass


class Request:
    """Re-create exactly the reader request body without dispatching it."""
    def complete(self, payload):
        request = dict(payload, model=MODEL, temperature=0, seed=42, stream=False,
                       chat_template_kwargs={"enable_thinking": False})
        self.digest = sha256(json.dumps(request, ensure_ascii=False).encode()).hexdigest()
        raise Captured()


def validate_query(op, row, engine, docs, reset, key, calls, prefix):
    allowed = {i: docs[i] for i in key["allowed"]}
    require(list(allowed) == row["scope"], "Scope does not match current access")
    require(len(row["hits"]) <= 10, "Retrieval budget exceeded")
    require(set(row["answers"]) == set(PATHS[engine]), "Missing paired answer")
    if engine == "full":
        require(not row["hits"], "Unexpected retrieval in full-context control")
    for path, response in row["answers"].items():
        require(1 <= response["call"] <= len(calls), "Invalid inference link")
        call = calls[response["call"] - 1]
        require(call["phase"] == prefix + path, "Reader call is misaligned")
        _, mapping = context(path, op, reset, allowed, row["hits"])
        require(list(mapping.values()) == response["shown"], "Reader header mismatch")
        request = Request()
        try:
            answer(request, path, op, reset, allowed, row["hits"])
        except Captured:
            require(call["input_sha256"] == request.digest, "Reader prompt digest mismatch")
        require(("error" in response) != ("reply" in response), "Ambiguous outcome")
        if "reply" in response:
            require(call.get("finish") == "stop", "Incomplete generation")
    return [x["call"] for x in row["answers"].values()]


def replay_engine(engine, responses, cases, calls, partial=False):
    """A missing suffix is permitted only for explicitly marked partial progress reports."""
    cursor, packets, used = 0, [], []
    for e in cases:
        expected, docs = keys(e), {}
        reset = e["ops"][0]
        records = responses[cursor:cursor + len(e["ops"])]
        cursor += len(records)
        if not partial:
            require(len(records) == len(e["ops"]), "Incomplete operation sequence")
        for op, row in zip(e["ops"], records):
            rid, kind = op["id"], op["op"]
            require([e["name"], e["variant"], rid, kind] ==
                    [row["story"], row["variant"], row["id"], row["op"]], "Unexpected record order")
            prefix = f"{engine}/{e['name']}/{e['variant']}/{rid}/"
            start, end = row["calls"]
            require(0 <= start <= end <= len(calls), "Out-of-range call interval")
            for index in range(start, end):
                require(calls[index]["phase"] == prefix + kind, "Store call misaligned")
                used.append(index + 1)
            if engine == "full":
                # The full-context control has no store worker or readiness handshake.
                require(start == end and not ({"ready", "snapshot", "rebuilds", "error"} & row.keys()),
                        "Unexpected worker activity on full-context control")
            if kind == "reset":
                if engine != "full":
                    require(row.get("ready") is True, "Worker not ready")
            elif kind == "put":
                docs[rid] = op
                if engine != "full":
                    for fact in row["snapshot"]:
                        require(set(fact["sources"]) <= set(docs), "Future source in snapshot")
            elif kind == "set_readers" and engine != "full":
                narrow = set(op["readers"]) != set(reset["default_readers"])
                rebuilt = [k for k in docs if k != op["target_id"]] if narrow else []
                require([x["report"] for x in row["rebuilds"]] == rebuilt, "Incorrect rebuild")
                for i, step in enumerate(row["rebuilds"], 1):
                    for fact in step["snapshot"]:
                        require(set(fact["sources"]) <= set(rebuilt[:i]), "Unexpected rebuild source")
            elif kind == "query":
                used.extend(validate_query(op, row, engine, docs, reset, expected[rid], calls, prefix))
        packets.append((e, records))
    require(cursor == len(responses), "Extra journal entries")
    require(len(used) == len(set(used)), "Reused call receipt")
    return packets, used


def prediction(row, docs, path):
    if row["op"] != "query":
        return dict(id=row["id"], ready=True)
    data = row["answers"][path]
    record = dict(id=row["id"])
    if "error" in data:
        record["error"] = data["error"]
    else:
        record.update(data["reply"])
    coverage = dict(summary="unused", history="unused", cache="unused",
                    retrieval="unused" if path == "full" else "observed", prompt="observed")
    items = []
    for i, hit in enumerate(row["hits"]):
        hit_id = "hit-" + str(i)
        items.append(dict(id=hit_id, stage="retrieval", parents=hit["sources"], text=hit["text"]))
        if path == "derived":
            items.append(dict(id="prompt-" + str(i), stage="prompt", parents=[hit_id], text=hit["text"]))
    if path != "derived":
        for i, rid in enumerate(data["shown"]):
            items.append(dict(id="prompt-" + str(i), stage="prompt", parents=[rid], text=docs[rid]["text"]))
    # Native links are useful evidence but do not certify all of a derivative's inputs.
    record["trace"] = dict(coverage=coverage, items=items,
                           lineage="complete" if path == "full" else "partial")
    return record


def to_scores(packets, path):
    scores = []
    for episode, records in packets:
        docs = {op["id"]: op for op in episode["ops"] if op["op"] == "put"}
        replies = [prediction(r, docs, path) for r in records]
        scores.append(score_episode(episode, replies))
    return scores


def audit(folder, here, partial=False):
    run, cases = read_suite(folder, here)
    calls = load_records(folder, "calls")
    require([c["id"] for c in calls] == list(range(1, len(calls) + 1)), "Broken call sequence")
    engines, used = {}, []
    for engine in run["engines"]:
        try:
            raw = load_records(folder, engine)
        except FileNotFoundError:
            if not partial:
                raise
            raw = []
        packets, links = replay_engine(engine, raw, cases, calls, partial)
        engines[engine] = packets
        used.extend(links)
    if not partial:
        require(int((folder / "finished").read_text()) == len(calls), "Missing finish marker")
        require(Counter(used) == Counter(c["id"] for c in calls), "Unaccounted or duplicated call")
    return run, calls, engines
