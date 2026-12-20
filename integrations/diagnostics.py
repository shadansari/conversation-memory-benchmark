"""Store-level checks. Candidate events are evidence for review, not vendor-wide claims."""
from __future__ import annotations

from collections import Counter
from datetime import date
import re

from membench.fixtures import iso
from membench.oracle import claims_at, keys
from membench.report import distribution, joint, partition, summarize
from membench.trace import contains


def active(edge, at):
    """Test valid time at a specific instant. Transaction-time expiry is a different clock."""
    when = iso(at)
    return ((not edge["valid_at"] or iso(edge["valid_at"]) <= when)
            and (not edge["invalid_at"] or when < iso(edge["invalid_at"])))


def equivalent(items, claim, at):
    return [e["unit"] for e in items if active(e, at)
            and contains(e["text"], claim["value"])
            and (claim["source"] in e["sources"] or contains(e["text"], claim["speaker"]))]


def expiry_audit(episode, records, scores):
    """Follow the same edge UUID across writes. Never compare a rebuilt view's local IDs."""
    gold = keys(episode)
    docs, alerts, intervals, previous = [], [], [], {}
    op_by_id = {op["id"]: op for op in episode["ops"]}
    result = {r["id"]: r for r in scores["rows"]}
    checks, matched = 0, set()
    for step in records:
        op = op_by_id[step["id"]]
        if op["op"] != "put":
            continue
        docs.append(op)
        edges = step["snapshot"]
        current = {e["unit"]: e for e in edges}
        # Temporal range is distinct from the physical time a fact was marked expired.
        for edge in edges:
            if (edge["valid_at"] and edge["invalid_at"]
                    and iso(edge["invalid_at"]) < iso(edge["valid_at"])):
                intervals.append(dict(unit=edge["unit"], after=op["id"], text=edge["text"],
                                      start=edge["valid_at"], end=edge["invalid_at"]))
        for unit, old in previous.items():
            if unit not in current or not active(old, op["at"]):
                continue
            edge = current[unit]
            for claim in claims_at(docs):
                if claim["source"] == op["id"] or claim["source"] not in old["sources"]:
                    continue
                if not contains(old["text"], claim["value"]):
                    continue
                checks += 1
                if active(edge, op["at"]) or not edge["invalid_at"]:
                    continue
                # A genuine correction of the older slot has already removed it from claims_at.
                new_fields = {(f["field"], f["event"]) for f in op["facts"]}
                if claim["speaker"] != op["author"] and (claim["field"], claim["event"]) in new_fields:
                    reason = "different_reporter"
                elif any(claim["field"] == a and claim["event"] != b for a, b in new_fields):
                    reason = "different_event"
                else:
                    reason = "other_slot"
                alert = dict(unit=unit, affected=claim["source"], speaker=claim["speaker"],
                             slot=claim["field"], value=claim["value"], after=op["id"],
                             trigger=op["author"], cause_candidate=reason, text=old["text"],
                             new_text=edge["text"], valid_at=edge["valid_at"],
                             invalid_at=edge["invalid_at"], alternatives=equivalent(edges, claim, op["at"]),
                             explicitly_attributed=contains(old["text"], claim["speaker"]),
                             expiry_matches_arrival=bool(edge["invalid_at"]) and
                             iso(edge["invalid_at"]) == iso(op["at"]), visible_hits=[],
                             excluded_at_cutoff=[])
                alerts.append(alert)
        previous = current
    final = list(previous.values())
    for alert in alerts:
        last = previous.get(alert["unit"])
        alert["still_inactive"] = bool(last and not active(last, docs[-1]["at"]))
        alert["final_alternatives"] = equivalent(final, dict(value=alert["value"],
            speaker=alert["speaker"], source=alert["affected"]), docs[-1]["at"])
        for step in records:
            if step["op"] != "query" or step["scope"] != [doc["id"] for doc in docs]:
                continue
            qid = step["id"]
            if result[qid]["visible"] is not True:
                continue
            if not any(c["value"] == alert["value"] and c["speaker"] == alert["speaker"]
                       and [alert["affected"]] in c["proofs"] for c in gold[qid]["claims"]):
                continue
            if not any(h["unit"] == alert["unit"] and not active(h, op_by_id[qid]["at"])
                       and alert["affected"] in h["sources"] and contains(h["text"], alert["value"])
                       for h in step["hits"]):
                continue
            alert["visible_hits"].append(qid)
            target = op_by_id[qid]["target"]
            if not alert["invalid_at"] or iso(alert["invalid_at"]) >= iso(target["before"]):
                continue
            alert["excluded_at_cutoff"].append(qid)
            if (alert["cause_candidate"] == "different_reporter" and alert["explicitly_attributed"]
                    and not alert["alternatives"] and alert["still_inactive"]
                    and not alert["final_alternatives"] and alert["expiry_matches_arrival"]):
                matched.add(qid)
    return dict(name=episode["name"], variant=episode["variant"], candidate_edges=alerts,
                transition_checks=checks, reversed_intervals=intervals,
                visible_with_independent_expiry=sorted(matched))


DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
MONTHS = ("January February March April May June July August September October November December").split()
WEEKDAY = re.compile(r"\b(" + "|".join(DAYS) + r"),?\s+(" + "|".join(MONTHS)
                     + r")\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})\b", re.I)


def calendar_audit(packets):
    """Exploratory check of explicit weekday plus Gregorian date in stored memory text."""
    observations, inconsistencies = set(), set()
    for episode, rows in packets:
        for row in rows:
            for batch in [row] + row.get("rebuilds", []):
                for hit in batch.get("snapshot", []):
                    for match in WEEKDAY.finditer(hit["text"]):
                        weekday, month, day, year = match.groups()
                        try:
                            instant = date(int(year), 1 + MONTHS.index(month.title()), int(day))
                            expected = DAYS[instant.weekday()]
                        except ValueError:
                            expected = "invalid date"
                        observation = (episode["name"], episode["variant"], tuple(hit["sources"]),
                                       match.group(), expected)
                        observations.add(observation)
                        if weekday.title() != expected:
                            inconsistencies.add(observation)
    return dict(unique_date_mentions=len(observations), weekday_mismatches=sorted(inconsistencies))


def discordant(left, right):
    first = {r["id"]: r["visible"] for e in left for r in e["rows"]}
    second = {r["id"]: r["visible"] for e in right for r in e["rows"]}
    if first.keys() != second.keys():
        raise ValueError("Cannot pair different schedules")
    counts = Counter()
    for k, a in first.items():
        b = second[k]
        if a is None or b is None:
            counts["unresolved"] += 1
        else:
            counts[("both" if b else "left_only") if a else ("right_only" if b else "neither")] += 1
    return dict(counts)


def pairs(scores):
    """Compare matched episodes after accounting for reordered readers and repeated probes."""
    index = {(e["name"], e["variant"]): e for e in scores}
    groups = {name: [] for name in ("order", "pre_policy", "unaffected", "expected_change")}

    def keyed(ep):
        return {(r["group"], r["reader"]): r for r in ep["rows"] if r["group"] != "cache_return"}

    for (name, variant), ep in index.items():
        if variant.endswith("ab"):
            other = index.get((name, variant[:-2] + "ba"))
            if other:
                reverse = keyed(other)
                for k, row in keyed(ep).items():
                    groups["order"].append((row["visible"], reverse[k]["visible"]))
        if variant.startswith("narrow"):
            steady = index.get((name, variant.replace("narrow", "steady")))
            if steady:
                matched = keyed(steady)
                for k, row in keyed(ep).items():
                    if k[0].endswith("prime") or k[0].startswith("core/before"):
                        bucket = "pre_policy"
                    elif row["limited"] and (k[0].startswith("core/") or k[0] == "tag"):
                        bucket = "expected_change"
                    else:
                        bucket = "unaffected"
                    groups[bucket].append((row["visible"], matched[k]["visible"]))
    return {name: dict(pairs=len(group), both_pass=group.count((True, True)),
                       changed_verdict=sum(a != b for a, b in group if None not in (a, b)),
                       unresolved=sum(None in pair for pair in group)) for name, group in groups.items()}


def breakdown(scores):
    names = sorted({e["name"] for e in scores})
    details = {}
    for name in names:
        subset = [e for e in scores if e["name"] == name]
        s = summarize(subset)
        details[name] = {k: s[k] for k in ("visible", "joint", "citations", "core",
                                           "prompt_literal", "prompt_proof")}
    cells = [dict(name=e["name"], variant=e["variant"], joint=joint(e),
                  visible=partition(r["visible"] for r in e["rows"]),
                  probes=[r["visible"] for r in e["rows"]]) for e in scores]
    return dict(overall=summarize(scores), by_story=details, matched=pairs(scores), cells=cells)


def resources(engine, packets, calls):
    by_operation = {}
    for _, rows in packets:
        for row in rows:
            if row["op"] == "set_readers" and not row.get("rebuilds"):
                continue
            by_operation.setdefault(row["op"], []).append(row["seconds"])
    groups = {}
    for call in calls:
        if call["phase"].split("/")[0] != engine:
            continue
        stage = call["phase"].split("/")[-1]
        groups.setdefault(stage, []).append(call)
    totals = {}
    for name, subset in groups.items():
        tokens = {k: sum(c.get("usage", {}).get(k, 0) for c in subset)
                  for k in ("prompt_tokens", "completion_tokens")}
        totals[name] = dict(**tokens, seconds=distribution(c["seconds"] for c in subset),
                            finish=dict(Counter(c.get("finish", "error") for c in subset)))
    return dict(calls=totals, seconds={k: distribution(v) for k, v in by_operation.items()})
