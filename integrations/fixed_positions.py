"""Keep each evidence position and citation label while masking selected text in recorded searches."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze
import crossread
import evidence_path
import reader_audit
import study
from clock_pairs import PLACEHOLDER
from membench.fixtures import canonical, fingerprint
from membench.runner import strict_json
from membench.trace import contains
from reader import context
from reader_matrix import group_pass
from receipts import load_records, require
from transfer_compare import changes

CORE = ("disagree", "correction")
BASELINE = ("returned", "valid_only")
ARMS = (*BASELINE, "masked")


def mask(raw, retained, opposite=False):
    """Mask by the selected edge IDs alone. Do not pass reference labels or values."""
    hits = raw[-1]
    keep = {h["unit"] for h in retained[-1]}
    require([h for h in hits if h["unit"] in keep] == retained[-1] and raw[0] == "derived"
            and raw[:-1] == retained[:-1] and len({h["unit"] for h in hits}) == len(hits),
            "Expected a stable subset of distinct returned edges")
    if opposite:
        require(len(hits) == 2 and len(keep) == 1, "Opposite mask needs exactly one hit of two")
    hidden = [(h["unit"] not in keep) != opposite for h in hits]
    selected = [dict(h, text=PLACEHOLDER) if flag else h for h, flag in zip(hits, hidden, strict=True)]
    args = (*raw[:-1], selected)
    payload, links = context(*raw)
    expected = [dict(slot, text=PLACEHOLDER) if flag else slot
                for slot, flag in zip(payload["evidence"], hidden, strict=True)]
    require(context(*args) == (dict(payload, evidence=expected), links),
            "Changed a source header, its mapping, a position or unmasked text")
    return args


def populate(bank, root, phase):
    schedule, record, packets, _ = evidence_path.load(root, phase)
    planned = {(ep["name"], ep["variant"]) for ep in schedule if ep["variant"] in CORE}
    observed = set()
    for ep, records in packets:
        story, branch = ep["name"], ep["variant"]
        if branch not in CORE:
            continue
        require((story, branch) in planned - observed, "Unscheduled or repeated comparison")
        observed.add((story, branch))
        q, _, docs, gold, views = next(r for r in study.evidence(ep, records)
                                     if ep["groups"][r[0]["id"]] == "late")
        for op in ep["ops"][1:3]:
            require(not contains(PLACEHOLDER, op["facts"][0]["value"]), "Placeholder leaks an answer")
        raw, kept = (views[p] for p in BASELINE)
        tests = dict(returned=raw, valid_only=kept, masked=mask(raw, kept))
        if len(raw[-1]) == 2 and len(kept[-1]) == 1:
            tests["opposite"] = mask(raw, kept, True)
        for policy, args in tests.items():
            bank.add(args, docs, gold, "positions", story, branch, "late", q["id"], policy)
    failed = {(r["story"], r["branch"]) for r in record["failed"] if r["branch"] in CORE}
    require(len(planned) == 96 and planned - observed == failed, "Missing graph not accounted for")
    return record["inputs"]["runtime_sha256"]


def key(link):
    return link["story"], link["branch"], link["policy"]


def inventory(jobs, phase):
    planned = {e["name"] for e in crossread.planned_episodes(phase)}
    entries = []
    for i, job in enumerate(jobs, 1):
        payload, labels = context(*job["args"])
        claim, = job["gold"]["claims"]
        (proof,), = claim["proofs"]
        value = claim["value"]
        label = next((k for k, v in labels.items() if v == proof), None)
        blocks = payload["evidence"]
        phrase = [label in b["reports"] for b in blocks if contains(b["text"], value)]
        for link in job["occurrences"]:
            entries.append(dict(story=link["story"], branch=link["branch"], policy=link["policy"],
                                query=link["id"], call=i, token=job["token"], depth=len(blocks),
                                label=label, direct=any(phrase), literal=bool(phrase),
                                masks=[j for j, hit in enumerate(blocks, 1) if hit["text"] == PLACEHOLDER]))
    table = {key(r): r for r in entries}
    observed = {b: sorted({r["story"] for r in entries if r["branch"] == b}) for b in CORE}
    missing = {b: sorted(planned - set(observed[b])) for b in CORE}
    paired = sorted(set.intersection(*(set(observed[b]) for b in CORE)))
    opposite = {b: [] for b in CORE}
    same = []
    require(len(table) == len(entries) and len(planned) == 48, "Wrong inventory size")
    for branch, stories in observed.items():
        for s in stories:
            a, b, c = (table[s, branch, arm] for arm in ARMS)
            require(a["depth"] == c["depth"] and a["label"] == c["label"] and
                    not a["masks"] and not b["masks"] and len(c["masks"]) == a["depth"] - b["depth"] and
                    (a["token"] == c["token"]) == (not c["masks"]) and
                    b["literal"] == c["literal"] and b["direct"] == c["direct"],
                    "Different masking and removal content")
            if not c["masks"]:
                require(b["token"] == a["token"], "Unchanged view altered control")
                same.append(a["query"])
            if (s, branch, "opposite") in table:
                rev = table[s, branch, "opposite"]
                require(a["depth"] == rev["depth"] == 2 and b["depth"] == 1 and
                        rev["label"] == a["label"] and sorted(rev["masks"] + c["masks"]) == [1, 2],
                        "Masks are not complementary")
                opposite[branch].append(s)
            else:
                require((a["depth"], b["depth"]) != (2, 1), "Missing reverse condition")
    require(len(table) == sum(len(x) for x in observed.values()) * 3 + sum(map(len, opposite.values())),
            "Unexpected conditions")
    return dict(scheduled=sorted(planned), observed=observed, missing=missing, paired=paired,
                opposite=opposite, identical=sorted(same), calls=len(jobs), occurrences=len(table), rows=entries)


def controls(root, phase, model):
    folder = root / ("readers-" + phase) / model
    answers = load_records(folder, "answers")
    calls = load_records(folder, "calls")
    historical = strict_json((folder / "analysis.json").read_text("utf-8"))
    result = {}
    for row in historical["rows"]:
        if row["branch"] in CORE and row["cutoff"] == "late" and row["policy"] in BASELINE:
            i = row["call"] - 1
            result[key(row)] = (calls[i], answers[i]["result"], row)
    return result


def grade(root, phase, model, jobs, executable, plan):
    folder = root / ("readers-positions-" + phase) / model
    analysis = crossread.analyze(jobs, crossread.MODELS[model], folder, executable)
    crossread.policies.verify(folder, analysis)
    answers, calls = (load_records(folder, name) for name in ("answers", "calls"))
    reference = controls(root, phase, model)
    inventory = {key(r): r for r in plan["rows"]}
    rows = []
    checked, drift, grades = [], [], []
    for row in analysis["rows"]:
        k, i = key(row), row["call"] - 1
        entry = inventory[k]
        require(entry["call"] == row["call"] and entry["query"] == row["id"], "Mismatched grade")
        result = answers[i]["result"]
        if row["policy"] in BASELINE:
            old_call, old, old_row = reference[k]
            require(old_call["input_sha256"] == calls[i]["input_sha256"] and
                    old["shown"] == result["shown"] and old_row["id"] == row["id"],
                    "Reissued request or label mapping differs from original")
            checked.append(k)
            if crossread.response_digest(old) != row["response"]:
                drift.append(list(k))
            if any(row[field] != old_row[field] for field in ("visible", "proof")):
                grades.append(list(k))
        action = result.get("reply", {}).get("action", "unparseable")
        rows.append(dict(story=k[0], branch=k[1], policy=k[2], call=i+1, action=action,
                         status=reader_audit.format_status(result), visible=row["visible"],
                         proof=row["proof"], cited=reader_audit.joint_grade([row])))
    require(set(checked) == reference.keys() and len({key(r) for r in rows}) == len(rows) == len(inventory),
            "Incomplete comparison")
    usage = {k: analysis[k] for k in ("calls", "distinct_inputs", "seconds", "occurrences",
                                      "prompt_tokens", "completion_tokens")}
    return dict(usage=usage, controls=dict(n=len(checked), replies=drift, grades=grades),
                rows=rows, **compare(plan, rows))

def compare(plan, rows):
    inventory = {key(r): r for r in plan["rows"]}
    cells = {key(row): row for row in rows}
    paired = plan["paired"]
    transitions = {}
    for name, start, end in (("hide", "returned", "masked"), ("remove", "returned", "valid_only"),
                             ("delete_after_mask", "masked", "valid_only")):
        scores = []
        for policy in (start, end):
            per_branch = {b: {s: cells[s, b, policy]["cited"] for s in plan["observed"][b]} for b in CORE}
            pair = {s: group_pass([cells[s, b, policy] for b in CORE]) for s in paired}
            pool = {s + "/" + b: per_branch[b][s] for s in paired for b in CORE}
            scores.append(dict(per_branch, pair=pair, pooled=pool))
        delta = {k: changes(scores[0][k], scores[1][k]) for k in scores[0]}
        delta["swaps"] = sorted(set(delta["disagree"]["losses"]) & set(delta["correction"]["gains"]))
        transitions[name] = delta
    overlap = {}
    opposite = {}
    removed = {}
    for b in CORE:
        overlap[b] = {k: sorted(set(transitions["hide"][b][k]) & set(transitions["remove"][b][k]))
                      for k in ("losses", "gains")}
        selected = plan["opposite"][b]
        two = ("opposite", "masked")
        exposed = {p: sum(inventory[s, b, p]["direct"] for s in selected) for p in two}
        opposite[b] = dict(literal=exposed, **changes(*[{s: cells[s, b, p]["cited"] for s in selected}
                                                       for p in two]))
        blocked = [s for s in plan["observed"][b] if inventory[s, b, "returned"]["direct"] and
                   inventory[s, b, "valid_only"]["label"] is None]
        original = [s for s in blocked if cells[s, b, "returned"]["cited"] is True]
        def describe(stories):
            masked = [cells[s, b, "masked"] for s in stories]
            require(all(cells[s, b, "valid_only"]["cited"] is not True for s in stories),
                    "Impossible direct citation")
            return dict(cases=stories, n=len(stories), passed=sum(r["cited"] is True for r in masked),
                        open=sum(r["cited"] is None for r in masked),
                        literal=sum(inventory[s, b, "masked"]["literal"] for s in stories),
                        actions=dict(Counter(r["action"] for r in masked)))
        removed[b] = dict(all=describe(blocked), initially_passed=describe(original))
    return dict(changes=transitions, opposite=opposite, overlap=overlap, removed=removed)


def build(root, phase, planning=False):
    experiment = "positions-" + phase
    jobs, binary = crossread.plan(root, experiment)
    plan = inventory(jobs, phase)
    readers = {} if planning else {m: grade(root, phase, m, jobs, binary, plan) for m in crossread.MODELS}
    return dict(experiment=experiment, plan=plan, readers=readers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    parser.add_argument("--experiment", choices=tuple(crossread.STUDIES), required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--out", type=Path)
    args = parser.parse_args()
    data = build(args.reports, args.experiment, args.plan)
    if args.check:
        path = args.reports / ("readers-" + data["experiment"]) / "comparison.json"
        require(strict_json(path.read_text("utf-8")) == data, "Changed fixed-position comparison")
    if args.out:
        with args.out.open("xb") as f:
            f.write(analyze.safe_payload(canonical(data) + "\n"))
    plan = data["plan"]
    print(data["experiment"], plan["calls"], "calls", plan["occurrences"], "presentations", fingerprint(plan))
    print(len(plan["paired"]), "paired", len(plan["identical"]), "unchanged",
          [len(plan["opposite"][b]) for b in CORE], "opposite masks")
    for name, reader in data["readers"].items():
        print(name, "controls", reader["controls"]["n"], "drift", len(reader["controls"]["replies"]))
        for condition, groups in reader["changes"].items():
            print(condition, [(groups[k]["before"], groups[k]["after"]) for k in (*CORE, "pair", "pooled")],
                  "swaps", len(groups["swaps"]))


if __name__ == "__main__":
    main()
