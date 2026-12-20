"""Run a JSON Lines adapter on the matched testimony or eight-message situations."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import argparse
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from analyze import safe_payload
from adapters import template_difference
import crowded_cases
from attribution import BRANCHES, corpus
from membench import PROTOCOL
from membench.fixtures import canonical, fingerprint, public, opaque
from membench.oracle import keys
from membench.runner import control_command, protocol_issues, run, strict_json
from membench.scoring import score_episode
from receipts import require, load_records

TASK = "reported-account/1"
FOCUS = ("disagree", "correction")
TIMES = ("early", "late")
TRACKS = ("text", "structured")
CROWDED = "reported-account-depth/1"
SUITES = {"paired": TASK, "crowded": CROWDED}


def dimensions(task):
    if task == CROWDED:
        return crowded_cases.BRANCHES, crowded_cases.GOALS, ("text",)
    require(task == TASK, "Unknown adapter task")
    return BRANCHES, TIMES, TRACKS


def schedule(item=None, task=TASK):
    """Keep the exact case text. Make transport query IDs invariant to the branch."""
    branches, _, _ = dimensions(task)
    generate = crowded_cases.corpus if task == CROWDED else corpus
    episodes = [e for e in generate() if item is None or e["name"] == item]
    require(bool(episodes), "Unknown situation")
    visible = defaultdict(dict)
    for ep in episodes:
        for op in ep["ops"]:
            if op["op"] == "query":
                group = ep["groups"].pop(op["id"])
                op["id"] = opaque(task, ep["name"], group)
                ep["groups"][op["id"]] = group
        require(len({r["id"] for r in ep["ops"]}) == len(ep["ops"]), "ID collision within episode")
        if task == CROWDED:
            crowded_cases.validate(ep)
        visible[ep["name"]][ep["variant"]] = [public(r) for r in ep["ops"]]
    for group in visible.values():
        require(set(group) == set(branches), "Missing branch")
        if task == CROWDED:
            # The compiler checks every message contrast. Check both complete queries here.
            require(len({canonical(ops[9:]) for ops in group.values()}) == 1, "Branch-specific query")
            continue
        a, b = (group[k] for k in FOCUS)
        require(a[2]["author"] != b[2]["author"] and
                [*a[:2], dict(a[2], author=b[2]["author"]), *a[3:]] == b, "Text contrast changed")
    return episodes


def wire(episodes, track):
    return [[public(r, track) for r in ep["ops"]] for ep in episodes]


def describe(episodes, task=TASK):
    branches, goals, tracks = dimensions(task)
    return dict(task=task, situations=len(episodes) // len(branches), stores=len(episodes),
                questions=len(episodes) * len(goals), suite_sha256=fingerprint(episodes),
                wire_sha256={t: fingerprint(wire(episodes, t)) for t in tracks})


def export(episodes, track, folder, task=TASK):
    require(track in dimensions(task)[2], "Incompatible track")
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    packets, private = folder / "runner", folder / "evaluator"
    packets.mkdir(mode=0o700)
    private.mkdir(mode=0o700)
    index = {}
    for n, (ep, rows) in enumerate(zip(episodes, wire(episodes, track), strict=True), 1):
        label = f"{n:03d}.jsonl"
        (packets / label).write_text("".join(canonical(r) + "\n" for r in rows), encoding="utf-8")
        index[label] = dict(story=ep["name"], variant=ep["variant"], groups=ep["groups"], keys=keys(ep))
    save(private / "index.json", dict(track=track, design=describe(episodes,task), episodes=index))


def save(path, data):
    with path.open("x", encoding="utf-8") as f:
        f.write(canonical(data) + "\n")


def read(path):
    return strict_json(path.read_text("utf-8"))


def validate_receipt(receipt):
    task = receipt["task"]
    require(receipt["protocol"] == PROTOCOL and receipt["track"] in dimensions(task)[2],
            "Incompatible protocol, task or track")
    planned = schedule(receipt["item"],task)
    require(receipt["schedule"] == [[e["name"], e["variant"]] for e in planned] and
            fingerprint(planned) == receipt["suite_sha256"] and
            fingerprint(wire(planned, receipt["track"])) == receipt["wire_sha256"],
            "Incomplete or changed planned schedule")
    seen = {(e["name"], e["variant"]): e for e in receipt["episodes"]}
    require(len(seen) == len(receipt["episodes"]) and set(seen) <= set(map(tuple, receipt["schedule"])),
            "Unexpected or duplicated episode")
    return planned, seen


def tallies(rows):
    return dict(n=len(rows), visible=sum(r["visible"] is True for r in rows),
                unresolved=sum(r["visible"] is None for r in rows),
                cited=sum(r["cited"] is True for r in rows),
                proof_ungraded=sum(r["citations"] is None for r in rows))


def joint(rows):
    if any(r["visible"] is False or r["citations"] is False for r in rows):
        return False
    return True if all(r["cited"] for r in rows) else None


def table(stories, task=TASK):
    tests = {"pair": [(k, "late") for k in FOCUS],
             "all_late": [(k, "late") for k in BRANCHES],
             "all_ten": [(k, t) for k in BRANCHES for t in TIMES]}
    if task == CROWDED:
        branches, goals, _ = dimensions(task)
        tests = {"named_pair": [(b,"named") for b in FOCUS],
                 "disagreement_both": [("disagree",g) for g in goals],
                 "named_four": [(b,"named") for b in branches],
                 "any_four": [(b,"any") for b in branches],
                 "all_eight": [(b,g) for b in branches for g in goals]}
    totals = {}
    for label, cells in tests.items():
        outcomes = {name: joint([v[k] for k in cells]) for name, v in stories.items()}
        totals[label] = dict(n=len(outcomes), passed=sorted(k for k, x in outcomes.items() if x is True),
                             unresolved=sorted(k for k, x in outcomes.items() if x is None),
                             failed=sorted(k for k, x in outcomes.items() if x is False))
    return totals


def evaluate(receipt):
    planned, seen = validate_receipt(receipt)
    stories, episodes, issues = defaultdict(dict), [], []
    for ep in planned:
        key = ep["name"], ep["variant"]
        record = seen.get(key, dict(issues=["episode_missing"], replies=[]))
        replies = record["replies"]
        report = score_episode(ep, replies)
        problems = set(record.get("issues", [])) | set(report["failures"]) | set(protocol_issues(ep, replies))
        for row in report["rows"]:
            if row["invalid_trace"]:
                problems.add("invalid_trace_" + row["id"])
            row["cited"] = row["visible"] is True and row["citations"] is True
            stories[key[0]][key[1], row["group"]] = row
        report["failures"] = sorted(problems)
        if problems:
            issues.append(dict(story=key[0], branch=key[1], issues=sorted(problems)))
        episodes.append(report)
    task = receipt["task"]
    labels, goals, _ = dimensions(task)
    branches = {k: {t: tallies([v[k,t] for v in stories.values()]) for t in goals} for k in labels}
    stats = tallies([r for st in stories.values() for r in st.values()])
    totals = table(stories, task)
    summary = dict(task=task, name=receipt["name"], track=receipt["track"], item=receipt["item"],
                   suite_sha256=receipt["suite_sha256"], wire_sha256=receipt["wire_sha256"],
                   planned=len(planned), logged=len(seen), issues=issues, overall=stats,
                   branches=branches, joint=totals)
    return dict(summary=summary, episodes=episodes)


def compare(first, second):
    a, b = (evaluate(r)["summary"] for r in (first, second))
    require((a["suite_sha256"], a["track"]) == (b["suite_sha256"], b["track"]), "Different tests or tracks")
    result = dict(first=a["name"], second=b["name"], track=a["track"], suite_sha256=a["suite_sha256"],
                  episodes_with_issues=[len(s["issues"]) for s in (a,b)], outcomes={})
    for label in a["joint"]:
        x, y = a["joint"][label], b["joint"][label]
        one, two = set(x["passed"]), set(y["passed"])
        bad1, bad2 = set(x["failed"]), set(y["failed"])
        unknown = set(x["unresolved"]) | set(y["unresolved"])
        result["outcomes"][label] = dict(n=x["n"], both=sorted(one & two), gained=sorted(two & bad1),
            lost=sorted(one & bad2), neither=sorted(bad1 & bad2), ungraded=sorted(unknown),
            unresolved_first=x["unresolved"], unresolved_second=y["unresolved"])
    return result


def control_summary(runs):
    require([r["name"] for r in runs] == ["ledger", "current"] and
            all(r["item"] is None and r["track"] == "structured" for r in runs), "Need two full controls")
    results = {}
    for r in runs:
        summary = evaluate(r)["summary"]
        require(not summary["issues"] and summary["logged"] == 240, "Control execution incomplete")
        results[r["name"]] = dict(overall=summary["overall"], branches=summary["branches"],
                                  joint={k:len(v["passed"]) for k,v in summary["joint"].items()})
    return dict(design=describe(schedule()), controls=results, receipts_sha256=fingerprint(runs))


def template_summary(runs):
    require([r["name"] for r in runs] == ["difference-" + m for m in template_difference.MODES] and
            all(r["item"] is None and r["track"] == "text" for r in runs), "Need four complete text controls")
    results = {}
    episodes = schedule()
    for r, mode in zip(runs, template_difference.MODES, strict=True):
        scored = evaluate(r)
        summary = scored["summary"]
        require(not summary["issues"] and summary["logged"] == 240, "Text control execution incomplete")
        # Independently regenerate every query from its public text and compare answer and trace.
        for ep, logged in zip(episodes, r["episodes"], strict=True):
            _, a, b, *queries = [public(op) for op in ep["ops"]]
            for op, actual in zip(queries, logged["replies"][3:], strict=True):
                fresh = dict(id=op["id"], **template_difference.query([a,b], op["text"], mode))
                require(actual == fresh, "Diagnostic adapter reply differs from receipt")
        rows = [row for ep in scored["episodes"] for row in ep["rows"]]
        require(all(row["exposure"] == "clean" for row in rows), "Inspect diagnostic trace")
        results[mode] = dict(overall=summary["overall"], branches=summary["branches"],
                             joint={k:len(v["passed"]) for k,v in summary["joint"].items()},
                             late_context=sum(row["retrieval_late"] for row in rows),
                             cited_with_late=sum(row["retrieval_late"] and row["cited"] for row in rows),
                             timely_citations=sum(row["cited"] and not row["late_citation"] for row in rows))
    return dict(design=describe(episodes), templates=results, receipts_sha256=fingerprint(runs))


def pack_controls(paths, folder):
    runs = list(map(read, paths))
    result = control_summary(runs) if len(runs) == 2 else template_summary(runs)
    body = safe_payload("".join(canonical(r) + "\n" for r in runs))
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    with (folder / "controls.jsonl.gz").open("xb") as f:
        f.write(gzip.compress(body, mtime=0))
    save(folder / "summary.json", result)
    return verify_controls(folder)


def verify_controls(folder):
    runs = load_records(folder, "controls")
    result = control_summary(runs) if len(runs) == 2 else template_summary(runs)
    require(result == read(folder / "summary.json"), "Changed control receipts")
    return result


def execute(args):
    task = SUITES[args.suite]
    episodes = schedule(args.item,task)
    if args.control:
        cmd, track, name = control_command(args.control), "structured", args.control
    else:
        require(args.adapter and args.name, "Use --name and put --adapter COMMAND last")
        cmd, track, name = args.adapter, args.track or "text", args.name
    require(track in dimensions(task)[2], "The eight-report task accepts text adapters only")
    args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
    raw = run(episodes, cmd, track, name, args.timeout)
    raw.update(task=task, item=args.item, wire_sha256=fingerprint(wire(episodes, track)))
    save(args.out / "receipt.json", raw)
    result = evaluate(raw)
    save(args.out / "scores.json", result)
    return result["summary"]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_subparsers(dest="mode", required=True)
    for name in ("plan", "compile", "run"):
        p = action.add_parser(name)
        p.add_argument("--suite", choices=tuple(SUITES), default="paired")
        p.add_argument("--item", help="one complete situation for debugging")
        if name != "plan":
            p.add_argument("--out", type=Path, required=True)
            p.add_argument("--track", choices=TRACKS)
        if name == "run":
            p.add_argument("--name")
            p.add_argument("--timeout", type=float, default=60)
            where = p.add_mutually_exclusive_group(required=True)
            where.add_argument("--control", choices=("ledger", "current", "blanket"))
            where.add_argument("--adapter", nargs=argparse.REMAINDER)
    action.add_parser("score").add_argument("receipt", type=Path)
    action.add_parser("compare").add_argument("receipts", type=Path, nargs=2)
    packed = action.add_parser("pack-controls")
    packed.add_argument("receipts", type=Path, nargs="+", metavar="RECEIPT")
    packed.add_argument("--out", type=Path, required=True)
    action.add_parser("verify-controls").add_argument("folder", type=Path)
    args = cli.parse_args()
    try:
        if args.mode == "run":
            if args.control and (args.name or args.track == "text"):
                cli.error("Controls have fixed names and require structured inputs")
            result = execute(args)
        elif args.mode == "score":
            result = evaluate(read(args.receipt))["summary"]
        elif args.mode == "pack-controls":
            result = pack_controls(args.receipts, args.out)
        elif args.mode == "verify-controls":
            result = verify_controls(args.folder)
        elif args.mode == "compare":
            result = compare(*map(read, args.receipts))
        else:
            task = SUITES[args.suite]
            schedule_ = schedule(args.item,task)
            result = describe(schedule_,task)
            if args.mode == "compile":
                export(schedule_, args.track or "text", args.out,task)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
