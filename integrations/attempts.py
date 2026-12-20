"""Account for exhausted graph writes without inventing searches or retrying scored cases."""
from __future__ import annotations

from collections import Counter
from copy import deepcopy

from receipts import replay_engine, require
from stitch import append, bounds
from membench.fixtures import fingerprint

WRITES = {"JSONDecodeError", "ValidationError", "JSONSchemaError", "LengthFinishReasonError"}


def check_failure(ep, rows, calls, error, engine="graphiti"):
    """An incomplete, before-query attempt ending in a documented worker response error."""
    require(engine in ("graphiti","hindsight"), "Unknown store")
    require(error in WRITES, "Unrecognized extraction failure")
    require(1 <= len(rows) < len(ep["ops"]) and ep["ops"][len(rows)]["op"] == "put"
            and rows[0]["op"] == "reset" and all(r["op"] == "put" for r in rows[1:]),
            "Expected failure at write")
    require([c["id"] for c in calls] == list(range(1, len(calls)+1)), "Bad partial sequence")
    _, used = replay_engine(engine, rows, [ep], calls, partial=True)
    idx = len(used)
    require(used == list(range(1, idx+1)) and idx < len(calls), "Missing failing call")
    last = ep["ops"][len(rows)]
    expected = f"{engine}/{ep['name']}/{ep['variant']}/{last['id']}/put"
    tail = calls[idx:]
    require(all(c["phase"] == expected and "error" not in c and "finish" in c for c in tail),
            "Failure outside the recorded model write")
    return dict(write=len(rows), calls=len(calls), unfinished_write_calls=len(tail),
                finishes=dict(Counter(c["finish"] for c in tail)),
                distinct_inputs=len({c["input_sha256"] for c in tail}),
                distinct_outputs=len({c["output_sha256"] for c in tail}))


def split_initial(episodes, rows, calls, reason):
    """Convert a stopped, serial run to per-episode call numbers. No answered question may be dropped."""
    require([c["id"] for c in calls] == list(range(1, len(calls)+1)), "Bad original sequence")
    i = cursor = 0
    units = []
    for ep in episodes:
        part = rows[i:i+len(ep["ops"])]
        if not part:
            break
        require(part[0]["calls"][0] == cursor, "Gap in the first journal")
        if len(part) < len(ep["ops"]):
            local = deepcopy(part)
            for r in local:
                require("answers" not in r, "Partial attempt has answers")
                r["calls"] = [x - cursor for x in r["calls"]]
            receipt = [dict(c,id=c["id"] - cursor) for c in calls[cursor:]]
            check_failure(ep, local, receipt, reason)
            units.append((local,receipt,reason))
            cursor = len(calls)
        else:
            local, receipt = [], []
            append(local, receipt, calls, part)
            _, used = replay_engine("graphiti", local, [ep], receipt)
            require(sorted(used) == list(range(1, len(receipt)+1)), "Missing original operation")
            units.append((local, receipt, None))
            cursor += len(receipt)
        i += len(part)
    require(i == len(rows) and cursor == len(calls) and units and units[-1][2] == reason,
            "Unexpected first session boundary")
    return units


def consolidate(episodes, attempts, engine="graphiti"):
    """Separate failed writes from complete journals. Original indices are recoverable from offsets."""
    rows, calls, failed, accepted, sessions = [], [], [], [], []
    for i, (ep, unit) in enumerate(zip(episodes, attempts, strict=True)):
        records, trace, failure, session = unit
        require(type(session) is int and session >= 1 and (not sessions or session >= sessions[-1]),
                "Out of sequence service session")
        sessions.append(session)
        require([c["id"] for c in trace] == list(range(1, len(trace)+1)), "Corrupt local call IDs")
        if failure:
            detail = check_failure(ep, records, trace, failure, engine)
            failed.append(dict(index=i, story=ep["name"], branch=ep["variant"], reason=failure,
                               details=detail, prefix=records, calls=trace))
        else:
            require(len(records) == len(ep["ops"]) and bounds(records) == (0,len(trace)),
                    "Incomplete scheduled episode")
            accepted.append([ep["name"],ep["variant"]])
            append(rows,calls,trace,records)
    attempts_log = dict(version=1, planned=len(episodes), accepted=fingerprint(accepted),
                        sessions=sessions, failures=failed, completed=len(accepted),
                        original_calls=len(calls)+sum(len(f["calls"]) for f in failed))
    return rows, calls, attempts_log


def observed(spec, episodes, calls):
    """Validate coverage of the frozen schedule including every absent record."""
    ledger = spec.get("collection")
    if ledger is None:
        return episodes
    require(ledger["version"] == 1 and ledger["planned"] == len(episodes), "Wrong schedule")
    require(len(ledger["sessions"]) == len(episodes) and sorted(ledger["sessions"]) == ledger["sessions"]
            and all(type(x) is int and x >= 1 for x in ledger["sessions"]), "Bad session history")
    omitted = set()
    total = len(calls)
    for failed in ledger["failures"]:
        i = failed["index"]
        require(0 <= i < len(episodes) and i not in omitted, "Repeated failed graph")
        ep = episodes[i]
        require((ep["name"], ep["variant"]) == (failed["story"], failed["branch"]),
                "Wrong failed graph")
        omitted.add(i)
        detail = check_failure(ep, failed["prefix"], failed["calls"], failed["reason"], spec["engines"][0])
        require(failed["details"] == detail, "Inconsistent failure summary")
        total += len(failed["calls"])
    kept = [e for i,e in enumerate(episodes) if i not in omitted]
    require(len(kept) == ledger["completed"] and ledger["original_calls"] == total, "Unaccounted attempts")
    require(fingerprint([[e["name"], e["variant"]] for e in kept]) == ledger["accepted"],
            "Different successful schedule")
    return kept


def missing(spec):
    return [{k:r[k] for k in ("index","story","branch","reason","details")}
            for r in spec.get("collection",{}).get("failures",[])]
