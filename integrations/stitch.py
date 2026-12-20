"""Combine compatible serial trial sessions, preserving incomplete attempts separately."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]

from receipts import PATHS, audit, require
from membench.fixtures import canonical, fingerprint, suite

SETTINGS = ("model", "layers", "runtime_sha256", "worker_sha256")


def bounds(rows):
    """The record holds a half-open range of zero-based engine calls and one-based answer links."""
    start, end = rows[0]["calls"][0], rows[-1]["calls"][1]
    links = []
    for row in rows:
        a, b = row["calls"]
        links.extend(range(a + 1, b + 1))
        for answer in row.get("answers", {}).values():
            links.append(answer["call"])
            end = max(end, answer["call"])
    require(sorted(links) == list(range(start + 1, end + 1)), "Non-contiguous call journal")
    return start, end


def append(payload, journal, calls, rows):
    """Change only the call numbers and their links when combining journals."""
    start, end = bounds(rows)
    offset = len(journal) - start
    for call in calls[start:end]:
        journal.append(dict(call, id=call["id"] + offset))
    for source in rows:
        row = deepcopy(source)
        row["calls"] = [n + offset for n in row["calls"]]
        for answer in row.get("answers", {}).values():
            answer["call"] += offset
        payload.append(row)


def write_jsonl(folder, name, rows):
    with (folder / (name + ".jsonl")).open("x", encoding="utf-8") as f:
        for row in rows:
            print(canonical(row), file=f)


def combine(sessions, destination):
    """Require a full schedule. Completed episodes can never be silently replaced."""
    config, accepted, provenance, interrupted = None, {}, [], []
    cases = suite()
    for index, (folder, stopped) in enumerate(sessions, 1):
        run, calls, engines = audit(folder, HERE, partial=stopped)
        settings = {k: run[k] for k in SETTINGS}
        if config is None:
            config = settings
        require(settings == config, "Different model, hardware setting or worker version")
        completed, pending = [], []
        counted = set()
        for engine, packets in engines.items():
            for e, rows in packets:
                key = (engine, e["name"], e["variant"])
                if not rows:
                    continue
                if len(rows) != len(e["ops"]):
                    require(stopped, "Unfinished session without explicit interruption")
                    require(not any(r["op"] == "query" for r in rows),
                            "This merger only accepts an interruption before any scored probe")
                    pending.append(dict(episode=key, receipts=rows))
                    continue
                require(key not in accepted, "Two completed runs of the same episode")
                accepted[key] = (calls, rows)
                completed.append(key)
                a, b = bounds(rows)
                counted.update(range(a + 1, b + 1))
        unused = [call for call in calls if call["id"] not in counted]
        if stopped:
            require(sorted(counted) == list(range(1, len(counted) + 1)), "Gap in completed prefix")
            require(len(pending) <= 1, "Too many incomplete prefixes")
            interrupted.append(dict(session=index, incomplete=pending, unscored_calls=unused))
        else:
            require(not unused, "Unhandled model call")
        provenance.append(dict(session=index, completed=completed, interrupted=stopped,
                               recorded_calls=len(calls), configuration_sha256=fingerprint(run)))
    expected = {(engine, e["name"], e["variant"]) for engine in PATHS for e in cases}
    require(set(accepted) == expected, f"Missing or unexpected episodes: {expected ^ set(accepted)}")
    journal, data = [], {}
    for engine in PATHS:
        payload = []
        for e in cases:
            calls, rows = accepted[(engine, e["name"], e["variant"])]
            append(payload, journal, calls, rows)
        data[engine] = payload
    manifest = dict(**config, smoke=False, engines=list(PATHS), episode_sha256=fingerprint(cases),
                    episodes=[[e["name"], e["variant"]] for e in cases],
                    sessions=provenance, interruptions=interrupted)
    destination.mkdir(mode=0o700, exist_ok=False, parents=True)
    (destination / "run.json").write_text(canonical(manifest) + "\n", encoding="utf-8")
    write_jsonl(destination, "calls", journal)
    for engine, payload in data.items():
        write_jsonl(destination, engine, payload)
    (destination / "finished").write_text(str(len(journal)) + "\n", encoding="utf-8")
    audit(destination, HERE)
    print(len(accepted), "completed engine episodes,", len(journal), "scored-session calls,",
          sum(len(x["unscored_calls"]) for x in interrupted), "interrupted calls retained separately")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interrupted", type=Path, action="append", default=[])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("sessions", type=Path, nargs="+")
    args = parser.parse_args()
    combine([(p, True) for p in args.interrupted] + [(p, False) for p in args.sessions], args.out)
