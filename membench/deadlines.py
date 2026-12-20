"""Deadline recognition, candidate selection and ranking as separately observable stages."""
from __future__ import annotations

from collections import Counter
from datetime import date, datetime, time, timedelta
import re
from zoneinfo import ZoneInfo

from .fixtures import iso, opaque, public, suite
from .oracle import keys
from .trace import covers

MONTHS = ("January February March April May June July August September October November December").split()
DAY = r"(" + "|".join(MONTHS) + r")\s+(\d{1,2}),\s+(\d{4})\b"
PARSERS = {
    "literal": re.compile(r"\bthrough\s+" + DAY, re.I),
    "phrases": re.compile(r"\b(?:through(?:\s+the\s+end\s+of)?|by\s+the\s+end\s+of)\s+" + DAY, re.I)
}
MODES = ("none", "literal", "phrases", "supplied")


def public_questions():
    """One example per unique public question and zone. No scene or answer information."""
    items = {}
    for ep in suite():
        zone = ep["ops"][0]["zone"]
        for op in ep["ops"]:
            if op["op"] == "query":
                text = public(op)["text"]
                items[opaque(zone, text)] = {"zone": zone, "question": text}
    return items


def recognized(text, mode):
    """Return a local calendar date or None. 'literal' is a deliberately brittle control."""
    if mode == "none":
        return None
    m = PARSERS[mode].search(text)
    if not m:
        return None
    month, day, year = m.groups()
    return date(int(year), MONTHS.index(month.title()) + 1, int(day))


def boundary(day, zone):
    return datetime.combine(day + timedelta(days=1), time.min, ZoneInfo(zone)) if day else None


def rank(question, docs):
    """Simple deterministic token overlap, with earlier receipt winning a tie."""
    def tokens(s):
        return set(re.findall(r"\w+", s.casefold()))
    words = tokens(question)
    return [r["id"] for r in sorted(docs, key=lambda r: (
        -len(tokens(r["text"]) & words), iso(r["at"]), r["id"]))[:2]]


def select(question, reports, acl, cutoff):
    allowed = [r for r in reports if question["reader"] in acl[r["id"]]]
    candidates = [r for r in allowed if cutoff is None or iso(r["at"]) < cutoff]
    return [r["id"] for r in candidates], rank(question["text"], candidates)


def replay(ep, mode, predictions=None):
    reset = public(ep["ops"][0])
    zone = reset["zone"]
    reports, acl, rows = [], {}, []
    gold = keys(ep)
    for event in ep["ops"][1:]:
        op = public(event)
        if op["op"] == "put":
            reports.append(op)
            acl[op["id"]] = reset["default_readers"]
            continue
        if op["op"] == "set_readers":
            acl[op["target_id"]] = op["readers"]
            continue
        target = event["target"].get("before")
        expected = iso(target) if target else None
        qkey = opaque(zone, op["text"])
        parse_error = False
        if mode == "supplied":
            cutoff = expected
        elif mode == "reader":
            value = predictions[qkey]
            try:
                if not isinstance(value, str) or (value and not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value)):
                    raise ValueError("Expected a calendar date or empty string")
                cutoff = boundary(date.fromisoformat(value) if value else None, zone)
            except (TypeError, ValueError, OverflowError):
                cutoff, parse_error = None, True
        else:
            cutoff = boundary(recognized(op["text"], mode), zone)
        pool, top = select(op, reports, acl, cutoff)
        k = gold[op["id"]]
        visible_target = set(k["allowed"]) & set(k["eligible"])
        evidence = lambda ids: (all(covers(c, set(ids)) for c in k["claims"]) if k["claims"] else None)
        rows.append(dict(story=ep["name"], variant=ep["variant"], id=op["id"], wording=qkey,
                         requested=bool(expected), recognized=bool(cutoff), malformed=parse_error,
                         correct=(not parse_error and cutoff == expected),
                         expected=target, before=cutoff.isoformat() if cutoff else None,
                         candidates=pool, top_two=top, candidate_match=set(pool) == visible_target,
                         candidate_support=evidence(pool), ranked_support=evidence(top),
                         early=bool(k["late"]), restricted=bool(k["blocked"]),
                         candidate_later=bool(set(pool) & set(k["late"])),
                         ranked_later=bool(set(top) & set(k["late"])),
                         forbidden=bool(set(pool + top) & set(k["blocked"]))))
    return rows


def counts(rows):
    wanted = [r for r in rows if r["requested"]]
    return dict(total=len(rows), timed=len(wanted), recognized=sum(r["recognized"] for r in wanted),
                exact=sum(r["correct"] for r in wanted), malformed=sum(r["malformed"] for r in rows),
                spurious=sum(r["recognized"] and not r["requested"] for r in rows),
                early=sum(r["early"] for r in rows), later_candidates=sum(r["candidate_later"] for r in rows),
                later_ranked=sum(r["ranked_later"] for r in rows),
                restricted=sum(r["restricted"] for r in rows), forbidden=sum(r["forbidden"] for r in rows),
                correct_pool=sum(r["candidate_match"] for r in rows),
                answerable=sum(r["candidate_support"] is not None for r in rows),
                complete_pool_proof=sum(r["candidate_support"] is True for r in rows),
                complete_ranked_proof=sum(r["ranked_support"] is True for r in rows))


def experiment(mode, predictions=None, detail=False):
    if mode == "reader" and set(predictions or {}) != set(public_questions()):
        raise ValueError("Exactly one prediction per question and zone is required")
    rows = [row for e in suite() for row in replay(e, mode, predictions)]
    unique = {r["wording"]: r for r in rows}
    out = dict(mode=mode, overall=counts(rows), unique_wordings=len(unique),
               unique_timed=sum(r["requested"] for r in unique.values()),
               unique_timed_correct=sum(r["requested"] and r["correct"] for r in unique.values()),
               by_story={name: counts([r for r in rows if r["story"] == name])
                         for name in sorted({r["story"] for r in rows})})
    if detail:
        out["rows"] = rows
    return out
