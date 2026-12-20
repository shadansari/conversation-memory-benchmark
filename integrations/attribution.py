"""Compile the matched attribution study, and select evidence without access to the key."""
from __future__ import annotations

from pathlib import Path
import json
import re

from contrasts import as_of
from policies import treatments
from two_reports import Case, compile_case
from membench.fixtures import opaque, iso
from membench.oracle import keys
from membench.trace import contains
from receipts import require

FILE = Path(__file__).with_name("attribution_cases.json")
BRANCHES = ("agree", "disagree", "other_event", "correction", "own_other")
POLICIES = ("returned", "valid_first", "valid_only", "received", "guarded",
            "full", "name", "name_day")
NAMES = (("Ilia", "Ravi"), ("Cami", "Oren"), ("Nori", "Bela"), ("Zev", "Jia"),
         ("Una", "Evan"), ("Sol", "Lian"), ("Arin", "Ada"), ("Ira", "Teo"),
         ("Mira", "Remy"), ("Kai", "Vera"), ("Rina", "Hugo"), ("Davi", "Noor"))
DAYS = re.compile(r"\b(?:january|february|march|april|may|june|july|august|september|october|"
                  r"november|december)\s+\d{1,2}\b", re.I)


def statements(item, branch, family):
    """Build natural text once, with exactly matched wording across the sender contrast."""
    ep = compile_case(item, "other_event" if branch == "own_other" else branch)
    ep["family"], ep["variant"] = family, branch
    first, second = ep["ops"][1:3]
    first["text"] = "This is my initial report. " + item.sentence.format(value=item.original, day="August 4")
    day = "August 11" if branch in ("other_event", "own_other") else "August 4"
    value = item.original if branch == "agree" else item.alternate
    second["text"] = "This is my final report. " + item.sentence.format(value=value, day=day)
    if branch == "own_other":
        second["author"] = item.speaker
        for op in ep["ops"][3:]:
            new = opaque(item.name, branch, ep["groups"][op["id"]])
            ep["groups"][new] = ep["groups"].pop(op["id"])
            op["id"] = new
    return ep


def corpus():
    data = json.loads(FILE.read_text(encoding="utf-8"))
    require(len(data) == 12 and all(len(items) == 4 for items in data.values()), "Unexpected topic design")
    episodes, subjects = [], set()
    for group, (family, rows) in enumerate(data.items()):
        for i, (name, a, b, sentence, question) in enumerate(rows):
            require(name not in subjects, "Duplicate subject")
            subjects.add(name)
            n = group * 4 + i
            pair = NAMES[(group + i * 5) % len(NAMES)]
            author, peer = pair if i % 2 == 0 else pair[::-1]
            old, other = (a, b) if (group + i // 2) % 2 == 0 else (b, a)
            case = Case(name, author, peer, old, other, name, sentence, question.format(
                who="{speaker}", day="August 4"))
            offset = n % len(BRANCHES)
            for arm in BRANCHES[offset:] + BRANCHES[:offset]:
                e = statements(case, arm, family)
                answers = keys(e)
                for j, q in enumerate(e["ops"][3:]):
                    correct = j == 1 and arm == "correction"
                    claim, = answers[q["id"]]["claims"]
                    require(claim["value"] == (other if correct else old) and
                            claim["proofs"] == [[e["ops"][2 if correct else 1]["id"]]], "Wrong answer or proof")
                    require(all(not contains(q["text"], x) for x in (a, b)), "Answer in question")
                episodes.append(e)
    return episodes


def guard(hit, docs, before):
    """Restore an ended, singly linked hit only under a narrow metadata pattern."""
    if as_of(hit, before):
        return True
    if (not hit["invalid_at"] or hit["unmapped"] or len(hit["sources"]) != 1
            or (hit["valid_at"] and iso(hit["valid_at"]) >= before)):
        return False
    doc = docs.get(hit["sources"][0])
    if not doc:
        return False
    start, end = iso(doc["at"]), iso(hit["invalid_at"])
    if not start < end < before:
        return False
    changed = [r for r in docs.values() if iso(r["at"]) == end]
    if len(changed) != 1 or changed[0]["author"] == doc["author"]:
        return False
    return not any(r["author"] == doc["author"] and start < iso(r["at"]) < before
                   for r in docs.values())


def select_originals(question, docs, before, day):
    def dates(value):
        return {" ".join(m.group().casefold().split()) for m in DAYS.finditer(value)}
    timely = [r for r in docs.values() if iso(r["at"]) < before]
    names = {r["author"] for r in timely if contains(question, r["author"])}
    if len(names) == 1:
        timely = [r for r in timely if r["author"] in names]
        if day:
            matching = [r for r in timely if dates(r["text"]) & dates(question)]
            timely = matching or timely
        timely = [max(timely, key=lambda r: iso(r["at"]))]
    return {r["id"]: r for r in timely}


def choices(question, reset, docs, hits, before):
    """No speaker ID, event ID, value or correction link enters a selection routine."""
    if any("facts" in d for d in docs.values()) or "target" in question:
        raise ValueError("Use only public operations")
    layers = treatments(hits, docs, before)
    layers["guarded"] = [h for h in hits if guard(h, docs, before)]
    out = {arm: ("derived", question, reset, docs, layer) for arm, layer in layers.items()}
    out["full"] = ("full", question, reset, docs, [])
    for name, match_day in (("name", False), ("name_day", True)):
        subset = select_originals(question["text"], docs, before, match_day)
        out[name] = ("full", question, reset, subset, [])
    require(tuple(out) == POLICIES, "Policy list changed")
    return out
