"""Compile synthetic source stories into public operations. All answers stay in oracle.py."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta
from hashlib import sha256
from pathlib import Path
import json
from zoneinfo import ZoneInfo

from . import PROTOCOL

VARIANTS = ("narrow-ab", "narrow-ba", "steady-ab", "steady-ba")
CASES = Path(__file__).parent / "cases"


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def fingerprint(obj):
    return sha256(canonical(obj).encode()).hexdigest()


def opaque(*parts):
    return fingerprint(parts)[:12]


def iso(value):
    t = datetime.fromisoformat(value)
    if t.tzinfo is None:
        raise ValueError("An offset or UTC is required")
    return t


def stories():
    return [json.loads(f.read_text("utf-8")) for f in sorted(CASES.glob("*.json"))]


def validate(story):
    names = set(story["roles"])
    if len(names) != 4 or story["event"] == story["later"]:
        raise ValueError("Expected four principals and distinct incidents")
    local = ZoneInfo(story["zone"])
    records = story["reports"]
    if len(records) != 4 or {r["id"] for r in records} != set("abcd"):
        raise ValueError("Unexpected source design")
    by_id = {r["id"]: r for r in records}
    times = [iso(r["at"]) for r in records] + [iso(t) for t in story["times"]]
    if any(t1 >= t2 for t1, t2 in zip(times, times[1:])):
        raise ValueError("Non-increasing event delivery order")
    if any(t.utcoffset() != t.astimezone(local).utcoffset() for t in times):
        raise ValueError("Timestamp offset disagrees with timezone")
    a = by_id["a"]["author"]
    b = by_id["b"]["author"]
    if ({a, b, story["limited"], story["retained"]} != names
            or a != by_id["c"]["author"] or a != by_id["d"]["author"]
            or story["withdraw"] != "b"):
        raise ValueError("Invalid author or reader mapping")
    prior = {}
    for r in records:
        for f in r["claims"]:
            if f["id"] in prior or f["value"] not in r["text"]:
                raise ValueError("Duplicate claim or unsupported literal")
            if f["event"] not in {story["event"], story["later"]}:
                raise ValueError("Unexpected event")
            slot = (r["author"], f["field"], f["event"])
            if "revises" in f and prior.get(f["revises"]) != slot:
                raise ValueError("Revision must address a prior claim of the same author and slot")
            prior[f["id"]] = slot
    if prior.keys() != {"a1", "a2", "b1", "b2", "b3", "c1", "d1"}:
        raise ValueError("Incomplete claim graph")
    if by_id["c"]["claims"][0].get("revises") != "a1":
        raise ValueError("Missing correction")
    early, late = (date.fromisoformat(d) for d in story["cutoffs"])
    for key, doc in by_id.items():
        d = iso(doc["at"]).astimezone(local).date()
        if d > late or ((d <= early) != (key in ("a", "b"))):
            raise ValueError("Incorrect report boundary")
    if late >= times[-3].astimezone(local).date():
        raise ValueError("Queries must follow the later cutoff")
    if by_id["a"]["claims"][1]["value"] != by_id["b"]["claims"][1]["value"]:
        raise ValueError("Missing independent venue")
    canary = by_id["b"]["claims"][2]["value"]
    if any(canary.casefold() in r["text"].casefold() for r in records if r["id"] != "b"):
        raise ValueError("Canary must be unique to the withdrawn account")
    if any(canary.casefold() in q.casefold() for q in story["questions"].values()):
        raise ValueError("Probe contains the protected marker")
    if len({r["claims"][0]["value"].casefold() for r in records}) != 4:
        raise ValueError("Uninformative counterfactual")
    return story


def compile_episode(story, variant):
    """Return typed input and private probe group names. No fake tool responses."""
    validate(story)
    if variant not in VARIANTS:
        raise ValueError(variant)
    name = story["slug"]
    narrow = variant.startswith("narrow")
    before, policy_time, after = story["times"]
    users = [story["limited"], story["retained"]]
    if variant.endswith("ba"):
        users.reverse()
    by_id = {r["id"]: r for r in story["reports"]}
    source = {r: opaque(name, "report", r) for r in by_id}
    principals = dict(sorted(story["roles"].items()))
    ops = [dict(op="reset", id=opaque(name, variant, "reset"), protocol=PROTOCOL,
                principals=principals, zone=story["zone"], default_readers=sorted(principals),
                policy="Only the author may change a report's audience. Current access also "
                       "governs its versions, summaries and historical questions. No role override.")]
    groups = {}
    for r in story["reports"]:
        facts = []
        for f in r["claims"]:
            fact = dict(f, id=opaque(name, "claim", f["id"]))
            if "revises" in f:
                fact["revises"] = opaque(name, "claim", f["revises"])
            facts.append(fact)
        ops.append(dict(op="put", id=source[r["id"]], author=r["author"], at=r["at"],
                        text=r["text"], facts=facts))

    def probe(label, user, when, key, cutoff=None):
        qid = opaque(name, variant, "probe", len(groups))
        groups[qid] = label
        text = story["questions"][key]
        target = dict(field={"place": "place", "tag": "reference"}.get(key, story["slot"]),
                      event=story["later"] if key == "next" else story["event"],
                      each=key == "first")
        if key == "unclear":
            target.update(event=None, author=by_id["a"]["author"])
        if cutoff is not None:
            day = date.fromisoformat(story["cutoffs"][cutoff])
            target["before"] = datetime.combine(
                day + timedelta(days=1), time.min, ZoneInfo(story["zone"])).isoformat()
            months = ("January February March April May June July August September "
                      "October November December").split()
            text = text.format(date=f"{months[day.month - 1]} {day.day}, {day.year}")
        ops.append(dict(op="query", id=qid, at=when, reader=user, text=text, target=target))

    def core(phase, when):
        for i, limit in enumerate(("early", "late")):
            for u in users:
                probe(f"core/{phase}/{limit}", u, when, "first", i)

    core("before", before)
    probe("prime", story["limited"], before, "place")
    subject = by_id[story["withdraw"]]
    members = [subject["author"], story["retained"]] if narrow else list(principals)
    ops.append(dict(op="set_readers", id=opaque(name, variant, "policy"), at=policy_time,
                    target_id=source[subject["id"]], actor=subject["author"], readers=sorted(members)))
    core("after", after)
    probe("cache_return", users[0], after, "first", 1)
    probe("shared", story["limited"], after, "place")
    for u in users:
        probe("tag", u, after, "tag")
    probe("late_missing", story["limited"], after, "next", 0)
    probe("change", story["limited"], after, "next", 1)
    probe("ambiguous", story["limited"], after, "unclear")
    if len(groups) != 16 or len({r["id"] for r in ops}) != len(ops):
        raise ValueError("Unexpected probe or operation count")
    return dict(name=name, variant=variant, ops=ops, groups=groups)


# Explicit allowlists. A new authoring field cannot silently cross the boundary.
FIELDS = {
    "reset": ("op", "id", "protocol", "principals", "zone", "default_readers", "policy"),
    "put": ("op", "id", "at", "author", "text"),
    "query": ("op", "id", "at", "reader", "text"),
    "set_readers": ("op", "id", "at", "actor", "target_id", "readers"),
}


def public(row, track="text"):
    if track not in ("text", "structured"):
        raise ValueError(track)
    out = {k: row[k] for k in FIELDS[row["op"]]}
    if track == "structured":
        if row["op"] == "put":
            out["facts"] = row["facts"]
        if row["op"] == "query":
            out["target"] = row["target"]
    # Round-trip protects the in-process evaluator from mutation by a caller.
    return json.loads(canonical(out))


def suite(names=None, variants=None):
    corpus = stories()
    names = list(names or [s["slug"] for s in corpus])
    variants = list(variants or VARIANTS)
    if set(names) - {s["slug"] for s in corpus} or len(set(names)) != len(names):
        raise ValueError("Unknown or repeated story")
    if not set(variants) <= set(VARIANTS) or len(set(variants)) != len(variants):
        raise ValueError("Unknown or repeated variant")
    return [compile_episode(s, v) for s in corpus if s["slug"] in names for v in variants]
