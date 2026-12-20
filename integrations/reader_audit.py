"""Audit scheduled tasks, model calls, paired changes and unresolved answers separately."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import crossread
from attribution import BRANCHES, POLICIES, corpus
from membench.fixtures import canonical
from membench.scoring import norm, typed
from receipts import load_records, require

OUTCOMES = ("pass", "miss", "unresolved")
CORE = ("disagree", "correction")
PAIRS = {"validity": ("control", "filtered"), "prefix": ("control", "filtered"),
         "clock": ("valid_only", "received"), "restore": ("masked", "restored")}


def format_status(result):
    """Assign an exclusive reason for the failure of a structured answer, never repair it."""
    reply = result.get("reply")
    if reply is None:
        return "unparseable"
    if typed(reply):
        return "scored"
    claims = reply.get("claims")
    if isinstance(claims, list):
        action = reply.get("action")
        if action == "answer" and not claims:
            return "empty_answer"
        if action in ("clarify", "unknown") and claims:
            return action + "_with_claims"
        if any(isinstance(c, dict) and isinstance(c.get("value"), str) and
               not norm(c["value"]) for c in claims):
            return "blank_value"
        if any(isinstance(c, dict) and isinstance(c.get("sources"), list) and
               all(isinstance(s, str) for s in c["sources"]) and
               len(set(c["sources"])) < len(c["sources"]) for c in claims):
            return "duplicate_source"
    return "other_malformed"


def outcome(value):
    return "unresolved" if value is None else "pass" if value else "miss"


def paired(pairs):
    """Give the full 3-by-3 table, plus conservative limits for arbitrary unknown grades."""
    pairs = list(pairs)
    cells = Counter((outcome(a), outcome(b)) for a, b in pairs)
    matrix = {a: {b: cells[a, b] for b in OUTCOMES} for a in OUTCOMES}
    before = sum(a is True for a, _ in pairs)
    after = sum(b is True for _, b in pairs)
    ungraded_a = sum(a is None for a, _ in pairs)
    ungraded_b = sum(b is None for _, b in pairs)
    return dict(n=len(pairs), before=before, after=after, matrix=matrix,
                scoreable=sum(a is not None and b is not None for a, b in pairs),
                before_unresolved=ungraded_a, after_unresolved=ungraded_b,
                delta=after - before, delta_range=[after - before - ungraded_a,
                                                    after - before + ungraded_b])


def matched_change(rows, treatments):
    units = defaultdict(dict)
    for r in rows:
        cell = units[r["id"]]
        require(r["policy"] in treatments and r["policy"] not in cell, "Unexpected comparison arm")
        cell[r["policy"]] = r["visible"]
    require(all(set(u) == set(treatments) for u in units.values()), "Absent comparison arm")
    a, b = treatments
    return paired((u[a], u[b]) for u in units.values())


def joint_grade(group):
    """A known error precludes success. Leave a potentially successful unresolved set open."""
    if any(r["visible"] is False or (r["visible"] is True and r["proof"] is False) for r in group):
        return False
    if all(r["visible"] is True and r["proof"] is True for r in group):
        return True
    return None


def aggregate(rows):
    return dict(n=len(rows), visible=sum(r["visible"] is True for r in rows),
                cited=sum(joint_grade([r]) is True for r in rows),
                unresolved=sum(r["visible"] is None for r in rows))


def group_late(rows, stories, branches):
    stories = sorted(stories)
    expected = {(s, b) for s in stories for b in branches}
    require(set(CORE) <= set(branches), "Missing critical conditions")
    cells = defaultdict(dict)
    for r in rows:
        if r["cutoff"] == "late":
            point = (r["story"], r["branch"])
            require(point in expected and r["policy"] not in cells[point], "Unexpected or duplicate late arm")
            cells[point][r["policy"]] = r
    require(all(set(c) == set(POLICIES) for c in cells.values()), "Incomplete presentation set")
    both = [s for s in stories if all((s, b) in cells for b in CORE)]
    complete = [s for s in stories if all((s, b) in cells for b in branches)]
    def per_arm(arm):
        def grade(s, branches):
            return joint_grade([cells[s, b][arm] for b in branches])
        return {s: grade(s, CORE) for s in both}, {s: grade(s, branches) for s in complete}
    grades = {arm: per_arm(arm) for arm in POLICIES}
    records = {}
    for name, (pair, all_late) in grades.items():
        row = {}
        for key, selected, subset in [("core", both, pair), ("core_on_complete", complete, pair),
                                      ("all_late", complete, all_late)]:
            value = dict(pass_count=sum(subset[s] is True for s in selected), n=len(selected),
                         unresolved=[s for s in selected if subset[s] is None])
            for base in ("returned", "valid_only"):
                compare = grades[base][int(key == "all_late")]
                value["vs_" + base] = paired((compare[s], subset[s]) for s in selected)
            row[key] = value
        records[name] = row
    return dict(scheduled=len(stories), paired=both, complete=complete, policies=records)


def summarize(stats, answers, expected):
    reasons = {i: format_status(a["result"]) for i, a in enumerate(answers, 1)}
    rows = stats["rows"]
    require({r["call"] for r in rows} == set(reasons), "Unreferenced reader reply")
    require(all((reasons[r["call"]] == "scored") == (r["visible"] is not None) for r in rows),
            "Review new response contract")
    out = dict(distinct_calls=len(reasons), presentations=len(rows),
               call_format=dict(Counter(reasons.values())),
               occurrence_format=dict(Counter(reasons[r["call"]] for r in rows)), sections={})
    for section, info in stats["sections"].items():
        events = [r for r in rows if r["section"] == section]
        data = dict(outcomes={k: aggregate([r for r in events if r["policy"] == k])
                              for k in info["overall"]})
        if section in PAIRS:
            def compare(group):
                return matched_change(group, PAIRS[section])
            data["paired"] = compare(events)
            deadlines = defaultdict(list)
            for r in events:
                deadlines[r["cutoff"].split("/")[-1]].append(r)
            data["by_deadline"] = {k: compare(v) for k, v in deadlines.items()}
        if section in ("feasibility", "matched"):
            study = section == "matched"
            stories = expected if study else {r["story"] for r in events}
            branches = BRANCHES if study else tuple(b for b in BRANCHES if b != "own_other")
            data["late"] = group_late(events, stories, branches)
            for arm, s in info["joint"].items():
                x = data["late"]["policies"][arm]
                require((x["core"]["pass_count"], x["all_late"]["pass_count"]) ==
                        (s["passed"], s["all_late"]), "Inconsistent joint pass totals")
        original = [r for r in events if "original" in r]
        if original:
            data["vs_ordinary_qwen"] = dict(n=len(original),
                replies_changed=sum(r["original_reply"] != r["response"] for r in original),
                verdicts_changed=sum(r["original"] != r["visible"] for r in original),
                proofs_changed=sum(r["original_proof"] != r["proof"] for r in original))
        data["unresolved"] = {k: dict(Counter(reasons[r["call"]] for r in events
                                            if r["policy"] == k and r["visible"] is None))
                              for k in info["overall"]}
        out["sections"][section] = data
    return out


def build(root, phase):
    jobs, binary = crossread.plan(root, phase)
    planned = corpus() if phase == "study" else None
    expected = {e["name"] for e in planned or []}
    result = {}
    for model, full in crossread.MODELS.items():
        folder = root / ("readers-" + phase) / model
        stats = crossread.analyze(jobs, full, folder, binary, planned)
        crossread.policies.verify(folder, stats)
        result[model] = summarize(stats, load_records(folder, "answers"), expected)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    parser.add_argument("--experiment", choices=("pilot", "study"), required=True)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = build(args.reports, args.experiment)
    text = canonical(result) + "\n"
    if args.check:
        file = args.reports / ("readers-" + args.experiment) / "audit.json"
        require(file.read_text("utf-8") == text, "Reader audit differs from journals")
    else:
        with args.out.open("x", encoding="utf-8") as f:
            f.write(text)
    for model, value in result.items():
        print(model, value["presentations"], "presentations, distinct call outcomes", value["call_format"])


if __name__ == "__main__":
    main()
