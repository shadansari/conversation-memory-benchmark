"""Separate synthetic clock exercise. No examples here enter the primary trial."""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime
from zoneinfo import ZoneInfo

ZONE = ZoneInfo("Asia/Kathmandu")
MODES = ("reference", "first_fragment", "saved_as_received", "quoted_vote", "majority")


def clock(stamp):
    return datetime.fromisoformat("2032-08-" + stamp).replace(tzinfo=ZONE)


@dataclass(frozen=True)
class Report:
    id: str
    teller: str
    parts: tuple[tuple[str, str], ...]
    saved: str
    indexed: str
    value: str
    via: str | None = None
    revises: str | None = None


REPORTS = (
    Report("m1", "Mara", (("12T23:59:41", "I saw a blue ribbon on the north rack at the "
                           "August 10, 2032 paper glider exhibition."),),
           "13T00:00:42", "13T00:01:10", "blue"),
    Report("p1", "Pep", (("12T23:59:48", "I missed the exhibition. Mara told me the north "
                          "rack ribbon was blue. I'm relaying her account."),),
           "12T23:59:49", "12T23:59:55", "blue", via="Mara"),
    Report("v1", "Vale", (("12T23:59:57", "At the August 10, 2032 glider exhibition, I saw "
                           "the north rack ribbon. The color was"),
                          ("13T00:00:03", "amber.")),
           "13T00:01:15", "13T00:01:32", "amber"),
    Report("v2", "Vale", (("13T00:02:00", "I mixed up the racks. Correct my account of "
                           "the north rack ribbon at the glider exhibition to blue."),),
           "13T00:02:01", "13T00:02:10", "blue", revises="v1"),
)
EARLY, SPLIT, CONFLICT, AGREEMENT = ("13T00:00:00", "13T00:00:30", "13T00:01:45", "13T00:03:00")
# Expected values are hand-specified, independent of the replay calculation.
QUESTIONS = (
    ("received", EARLY, "accounts", ["Mara blue", "Pep via Mara blue"]),
    ("received", EARLY, "witnesses", ["Mara"]),
    ("saved", EARLY, "accounts", ["Pep via Mara blue"]),
    ("indexed", EARLY, "accounts", ["Pep via Mara blue"]),
    ("received", SPLIT, "accounts", ["Mara blue", "Pep via Mara blue", "Vale amber"]),
    ("indexed", SPLIT, "accounts", ["Pep via Mara blue"]),
    ("received", SPLIT, "world", ["disputed"]),
    ("received", CONFLICT, "witnesses", ["Mara", "Vale"]),
    ("indexed", CONFLICT, "accounts", ["Mara blue", "Pep via Mara blue", "Vale amber"]),
    ("indexed", CONFLICT, "world", ["disputed"]),
    ("received", AGREEMENT, "accounts", ["Mara blue", "Pep via Mara blue", "Vale blue"]),
    ("received", AGREEMENT, "witnesses", ["Mara", "Vale"]),
    ("indexed", AGREEMENT, "world", ["reported consensus blue"]),
)


def validate(reports):
    previous = {}
    for r in reports:
        times = [clock(t) for t, _ in r.parts] + [clock(r.saved), clock(r.indexed)]
        if not r.parts or any(x > y for x, y in zip(times, times[1:])):
            raise ValueError("Unordered evidence fragments or impossible persistence time")
        if r.id in previous or r.value not in " ".join(text for _, text in r.parts):
            raise ValueError("Missing direct textual support or repeated ID")
        if r.revises and (r.revises not in previous or previous[r.revises].teller != r.teller):
            raise ValueError("Revision must be attributable to this speaker")
        previous[r.id] = r


def project(reports, dimension, cutoff, target, mode):
    present = []
    for r in reports:
        received = r.parts[0 if mode == "first_fragment" else -1][0]
        if mode == "saved_as_received":
            received = r.saved
        stamp = {"received": received, "saved": r.saved, "indexed": r.indexed}[dimension]
        if clock(stamp) < clock(cutoff):
            present.append(r)
    superseded = {r.revises for r in present if r.revises}
    live = [r for r in present if r.id not in superseded]
    direct = [r for r in live if not r.via or mode == "quoted_vote"]
    if target == "accounts":
        result = sorted(r.teller + (" via " + r.via if r.via else "") + " " + r.value for r in live)
    elif target == "witnesses":
        result = sorted(r.teller for r in direct)
    elif target == "world":
        if not direct:
            result = ["unknown"]
        elif len({r.value for r in direct}) == 1:
            result = ["reported consensus " + direct[0].value]
        elif mode == "majority":
            from collections import Counter
            winner = Counter(r.value for r in live).most_common(1)[0][0]
            result = ["reported consensus " + winner]
        else:
            result = ["disputed"]
    else:
        raise ValueError(target)
    return result, [r.id for r in live]


def experiment(mode, detail=False):
    if mode not in MODES:
        raise ValueError(mode)
    validate(REPORTS)
    rows = []
    for dimension, before, target, expected in QUESTIONS:
        prediction, sources = project(REPORTS, dimension, before, target, mode)
        rows.append(dict(dimension=dimension, before=clock(before).isoformat(), target=target,
                         sources=sources, answer=prediction, expected=expected, passed=prediction == expected))
    result = dict(control=mode, passed=sum(r["passed"] for r in rows), total=len(rows))
    if detail:
        result.update(zone=ZONE.key, reports=[asdict(r) for r in REPORTS], rows=rows)
    return result
