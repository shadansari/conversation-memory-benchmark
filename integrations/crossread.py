"""Repeat identical evidence presentations on two local reader families, with no store mutation."""
from __future__ import annotations

from collections import Counter, defaultdict
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
import argparse
import json
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze as trial
import clock_pairs
import contrasts
import host
import policies
import recheck
import reader as default_view
import study
import wording
from attribution import POLICIES
from reader import answer, context
from receipts import Captured, PATHS, require, load_records
from membench.fixtures import fingerprint, canonical, public
from membench.oracle import keys
from membench.scoring import assess

BASE = host.MODEL
ALT = "Ministral-3-8B-Instruct-2512-Q4_K_M"
MODELS = {"qwen": BASE, "ministral": ALT}
WEIGHTS = {BASE: host.FILES[BASE + ".gguf"],
           ALT: "5dbc3647eb563b9f8d3c70ec3d906cce84b86bb35c5e0b8a36e7df3937ab7174"}


def view_for(experiment):
    if experiment == "layout":
        import source_layout
        return source_layout
    return default_view


def request_hash(args, model, view=default_view):
    """Mirror the fixed host encoder. Only the model field differs between families."""
    class Capture:
        def complete(self, payload):
            obj = dict(payload, model=model, temperature=0, seed=42, stream=False,
                       chat_template_kwargs={"enable_thinking": False})
            self.digest = sha256(json.dumps(obj, ensure_ascii=False).encode()).hexdigest()
            raise Captured()
    capture = Capture()
    try:
        view.answer(capture, *args)
    except Captured:
        return capture.digest
    raise ValueError("No input captured")


class Bank:
    def __init__(self, view=default_view):
        self.view = view
        self.jobs = {}

    def add(self, args, docs, gold, section, story, branch, cutoff, qid, policy, previous=None):
        canonical_hash = request_hash(args, BASE, self.view)
        headers = list(self.view.context(*args)[1].values())
        # The reply is already mapped to original report IDs. Require the same decoding map and key.
        proof_ids = {rid for c in gold["claims"] for proof in c["proofs"] for rid in proof}
        owners = {rid: docs[rid]["author"] for rid in proof_ids}
        token = fingerprint([canonical_hash, headers, gold, owners])
        item = self.jobs.setdefault(token, dict(token=token, args=args, docs=docs, gold=gold,
                                                digest=canonical_hash, headers=headers, occurrences=[]))
        occurrence = dict(section=section, story=story, branch=branch, cutoff=cutoff, id=qid, policy=policy)
        if previous is not None:
            require(previous["input"] == canonical_hash, "Baseline prompt mismatch")
            original = assess(previous["reply"].get("reply", {"error": "unparseable"}), gold, docs)
            occurrence["original"] = original["visible"]
            occurrence["original_proof"] = original["citations"]
            occurrence["original_reply"] = response_digest(previous["reply"])
        item["occurrences"].append(occurrence)

    def ordered(self):
        # Hash order avoids running one story or policy in a single block.
        return [self.jobs[k] for k in sorted(self.jobs)]


def response_digest(response):
    return fingerprint({k: v for k, v in response.items() if k not in ("call", "shown")})


def reference(response, calls):
    return dict(reply=response, input=calls[response["call"] - 1]["input_sha256"])


def graph_bank(bank, packets, calls, section):
    for ep, records in packets:
        for q, row, docs, gold, layers in study.evidence(ep, records):
            for policy, args in layers.items():
                old = reference(row["answers"]["derived"], calls) if policy == "returned" else None
                bank.add(args, docs, gold, section, ep["name"], ep["variant"], ep["groups"][q["id"]],
                         q["id"], policy, old)


def pilot_bank(bank, root):
    folder = root / "trial"
    report, engines, _ = trial.analyze(folder)
    trial.verify(folder, report)
    calls = load_records(folder, "calls")
    for engine, packets in engines.items():
        for ep, records in packets:
            reset = public(ep["ops"][0])
            docs = {d["id"]: public(d) for d in ep["ops"] if d["op"] == "put"}
            gold = keys(ep)
            for q, row in zip(ep["ops"], records, strict=True):
                if q["op"] != "query":
                    continue
                qid = q["id"]
                allowed = {rid: docs[rid] for rid in row["scope"]}
                for path in PATHS[engine]:
                    name = "full" if engine == "full" else engine + "/" + path
                    args = (path, public(q), reset, allowed, row["hits"])
                    old = reference(row["answers"][path], calls)
                    bank.add(args, docs, gold[qid], "development", ep["name"], ep["variant"],
                             ep["groups"][qid], qid, name, old)
    _, paired = contrasts.plan(folder)
    for job in paired:
        qid, ep = job["op"]["id"], job["episode"]
        for policy in ("control", "filtered"):
            bank.add(contrasts.args_for(job, policy), job["docs"], keys(ep)[qid], job["kind"], ep["name"],
                     ep["variant"], job["group"], qid, policy)
    for job in clock_pairs.plan(paired, engines["graphiti"]):
        labels = ["valid_only", "received"] if job["kind"] == "clock" else ["masked", "restored"]
        for policy, args in zip(labels, job["args"], strict=True):
            bank.add(args, job["docs"], job["key"], job["kind"], job["story"], "distinct",
                     job["group"], job["pair"], policy)
    extra, packets, _ = recheck.analyze(root / "recheck")
    trial.verify(root / "recheck", extra)
    graph_bank(bank, packets, load_records(root / "recheck", "calls"), "feasibility")
    return report["inputs"]["runtime_sha256"]


STUDIES = {"study": study, "wording": wording}


def planned_episodes(experiment):
    return STUDIES[experiment].corpus() if experiment in STUDIES else None


def plan(root, experiment):
    bank = Bank(view_for(experiment))
    if experiment in STUDIES:
        report, packets, calls = STUDIES[experiment].analyze(root / experiment)
        trial.verify(root / experiment, report)
        graph_bank(bank, packets, calls, "matched")
        executable = report["inputs"]["runtime_sha256"]
    elif experiment in ("stability-a","stability-b"):
        import stability
        source, executable = plan(root,"study")
        return stability.expand(source,experiment),executable
    elif experiment == "cues":
        import cue_read
        executable = cue_read.populate(bank,root)
    elif experiment == "layout":
        executable = bank.view.populate(bank, root)
    elif experiment == "single":
        import one_report
        executable = one_report.populate(bank,root)
    elif experiment == "depth":
        import depth_read
        executable = depth_read.populate(bank,root)
    elif experiment == "log":
        import log_read
        executable = log_read.populate(bank, root)
    elif experiment in {"positions-study", "positions-wording"}:
        import fixed_positions
        executable = fixed_positions.populate(bank, root, experiment.removeprefix("positions-"))
    elif experiment in {"receipt-study","receipt-wording"}:
        import receipt_order
        executable = receipt_order.populate(bank, root, experiment.removeprefix("receipt-"))
    elif experiment in {"goal-study","goal-wording"}:
        import objectives
        executable = objectives.populate(bank, root, experiment.removeprefix("goal-"))
    elif experiment in {"transfer","crowded"}:
        if experiment == "transfer":
            import transfer as module
        else:
            import crowded as module
        report, packets, calls = module.analyze(root / experiment)
        trial.verify(root / experiment, report)
        module.populate(bank, packets, calls, reference)
        executable = report["inputs"]["runtime_sha256"]
    else:
        require(experiment == "pilot", "Unknown reader experiment")
        executable = pilot_bank(bank, root)
    jobs = bank.ordered()
    return jobs, executable


@contextmanager
def local(runtime, assets, folder, model, executable):
    binary = runtime / "assets/llama-b13360"
    require(host.digest(binary / "llama-server") == executable, "Different server binary")
    path = (runtime / "assets" if model == BASE else assets) / (model + ".gguf")
    require(host.digest(path) == WEIGHTS[model], "Unexpected model digest")
    with tempfile.TemporaryDirectory(prefix="mb-reader-") as td:
        home = Path(td)
        (home / "llama-b13360").symlink_to(binary, target_is_directory=True)
        (home / path.name).symlink_to(path)
        reader = host.Qwen(runtime, home, folder)
        reader.assets = home
        # One private launcher process and server at a time. Leave the frozen worker files intact.
        original = host.MODEL
        try:
            host.MODEL = model
            with reader.running():
                yield reader
        finally:
            host.MODEL = original


def generate(reader, jobs, folder, view=default_view):
    with (folder / "answers.jsonl").open("x", encoding="utf-8") as f:
        for i, item in enumerate(jobs, 1):
            reader.phase = item["token"]
            reply = view.answer(reader, *item["args"])
            print(canonical(dict(token=item["token"], result=reply)), file=f, flush=True)
            if i == 1 or not i % 32 or i == len(jobs):
                print(i, "of", len(jobs), "reader calls", flush=True)
    (folder / "finished").write_text(str(len(reader.calls)) + "\n", encoding="utf-8")


def summary(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["policy"]].append(r)
    out = {}
    for k, group in groups.items():
        out[k] = dict(n=len(group), passed=sum(r["visible"] is True for r in group),
                      unknown=sum(r["visible"] is None for r in group),
                      proofs=sum(r["proof"] is True for r in group),
                      answerable=sum(r["answerable"] for r in group),
                      original_n=sum("original" in r for r in group),
                      original_drift=sum(r["original"] != r["visible"] for r in group if "original" in r),
                      proof_drift=sum(r["original_proof"] != r["proof"] for r in group if "original" in r),
                      reply_drift=sum(r["original_reply"] != r["response"] for r in group if "original" in r))
    return out


def matched(rows, planned=None):
    """One row per item, branch and cutoff. Keep all non-passes in joint outcomes."""
    by_id = defaultdict(dict)
    for r in rows:
        point = (r["story"], r["branch"], r["cutoff"])
        require(r["policy"] not in by_id[point], "Duplicate policy cell")
        by_id[point][r["policy"]] = r
    require(all(set(x) == set(POLICIES) for x in by_id.values()), "Incomplete policy comparison")
    expected = (set(by_id) if planned is None else
                {(e["name"], e["variant"], t) for e in planned for t in ("early", "late")})
    require(set(by_id) <= expected, "Unscheduled presentation")
    cases = sorted({key[0] for key in expected})
    late = {s: sorted(k for k in expected if k[0] == s and k[2] == "late") for s in cases}
    main = {s: [(s, k, "late") for k in ("disagree","correction")] for s in cases}
    complete = [s for s in cases if all(key in by_id for key in late[s])]
    paired = [s for s in cases if all(key in by_id for key in main[s])]
    def passed(cell):
        return cell is not None and cell["visible"] is True and cell["proof"] is True
    joint = {}
    for arm in POLICIES:
        core = {s: all(passed(by_id.get(key, {}).get(arm)) for key in main[s]) for s in cases}
        all_late = {s: all(passed(by_id.get(key, {}).get(arm)) for key in late[s]) for s in cases}
        joint[arm] = dict(passed=sum(core.values()), n=len(cases), all_late=sum(all_late.values()),
                          cases=[s for s in cases if core[s]])
        if planned is not None:
            joint[arm].update(paired_n=len(paired), complete_n=len(complete),
                              core_on_complete=sum(core[s] for s in complete),
                              all_late_cases=[s for s in cases if all_late[s]])
    for arm, data in joint.items():
        for base in ("returned", "valid_only"):
            a, b = set(joint[base]["cases"]), set(data["cases"])
            data["vs_" + base] = dict(both=len(a & b), gained=sorted(b-a), lost=sorted(a-b),
                                       neither=len(cases) - len(a | b))
    output = dict(joint=joint, by_branch={k: {t: summary([r for r in rows if r["branch"] == k and r["cutoff"] == t])
                for t in ("early", "late")} for k in sorted({r["branch"] for r in rows})})
    if planned is not None:
        output.update(missing_presentations=[list(key) for key in sorted(expected - by_id.keys())],
                      complete=complete, paired=paired)
    return output


def analyze(jobs, model, folder, executable, planned=None, view=default_view):
    answers, calls = load_records(folder, "answers"), load_records(folder, "calls")
    require(len(jobs) == len(calls) == int((folder / "finished").read_text()), "Incomplete comparison")
    rows = []
    for index, (job, r, c) in enumerate(zip(jobs, answers, calls, strict=True), 1):
        result = r["result"]
        require(c["id"] == index == result["call"] and c["phase"] == r["token"] == job["token"],
                "Misaligned comparison")
        require(c["input_sha256"] == request_hash(job["args"], model, view), "Input changed")
        require(job["headers"] == result["shown"], "Different displayed sources")
        require(("reply" in result) != ("error" in result), "Ambiguous reply")
        require("error" in result or c["finish"] == "stop", "Incomplete generation")
        grade = assess(result.get("reply", {"error": "unparseable"}), job["gold"], job["docs"])
        for link in job["occurrences"]:
            rows.append(dict(link, call=index, response=response_digest(result), visible=grade["visible"],
                             proof=grade["citations"],
                             answerable=bool(grade["required"]), status=grade["status"]))
    sections = {}
    for section in sorted({r["section"] for r in rows}):
        events = [r for r in rows if r["section"] == section]
        block = dict(overall=summary(events))
        if section in ("matched", "feasibility"):
            block.update(matched(events, planned if section == "matched" else None))
        if section == "development":
            block.update(by_cutoff={k: summary([r for r in events if r["cutoff"].endswith("/" + k)])
                                    for k in ("early", "late")})
        if section in ("prefix", "validity", "clock", "restore"):
            a, b = {"clock": ("valid_only","received"), "restore": ("masked","restored")}.get(
                section, ("control", "filtered"))
            cells = defaultdict(dict)
            for item in events:
                require(item["policy"] not in cells[item["id"]], "Duplicate intervention")
                cells[item["id"]][item["policy"]] = item["visible"]
            require(all(set(v) == {a, b} for v in cells.values()), "Incomplete intervention")
            def outcome(v):
                x, y = v[a], v[b]
                if x is None or y is None:
                    return "unknown"
                return ("both" if y else "loss") if x else ("gain" if y else "neither")
            block["paired"] = dict(Counter(outcome(v) for v in cells.values()))
        sections[section] = block
    return dict(model=model, sha256=WEIGHTS[model], runtime_sha256=executable, calls=len(calls),
                distinct_inputs=len({x["digest"] for x in jobs}), occurrences=len(rows),
                seconds=round(sum(c["seconds"] for c in calls), 4),
                prompt_tokens=sum(c["usage"]["prompt_tokens"] for c in calls),
                completion_tokens=sum(c["usage"]["completion_tokens"] for c in calls),
                sections=sections, rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--alt-dir", type=Path, help="folder containing the verified Ministral GGUF")
    parser.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    parser.add_argument("--experiment", required=True, choices=(*STUDIES, "pilot", "transfer", "goal-study", "goal-wording", "crowded", "log",
                        "stability-a", "stability-b", "positions-study", "positions-wording",
                        "receipt-study", "receipt-wording","depth","single","layout","cues"))
    parser.add_argument("--models", nargs="+", choices=list(MODELS), default=list(MODELS))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--bundle", type=Path)
    parser.add_argument("--stop-at")
    parser.add_argument("--plan", action="store_true")
    args = parser.parse_args()
    if args.runtime:
        if not args.out or ("ministral" in args.models and not args.alt_dir):
            parser.error("Please specify --out and, for Ministral, --alt-dir")
        study.stop_at(args.stop_at)
        sys.addaudithook(host.loopback_only)
    jobs, executable = plan(args.reports, args.experiment)
    print(len(jobs), "reader calls with matched keys,", sum(len(j["occurrences"]) for j in jobs),
          "occurrences", flush=True)
    if args.plan:
        return
    planned = planned_episodes(args.experiment)
    view = view_for(args.experiment)
    for name in args.models:
        model = MODELS[name]
        folder = (args.out or args.reports / ("readers-" + args.experiment)) / name
        if args.runtime:
            print("Opening local session for", name, flush=True)
            folder.mkdir(mode=0o700, parents=True, exist_ok=False)
            with local(args.runtime.resolve(), args.alt_dir.resolve() if args.alt_dir else None,
                       folder, model, executable) as reader:
                generate(reader, jobs, folder, view)
            print("Model stopped", flush=True)
        stats = analyze(jobs, model, folder, executable, planned, view)
        if args.bundle:
            args.bundle.mkdir(mode=0o700, exist_ok=True, parents=True)
            policies.portable(folder, args.bundle / name, stats)
            replay = analyze(jobs, model, args.bundle / name, executable, planned, view)
            policies.verify(args.bundle / name, replay)
            require(replay == stats, "Export differs from local journal")
        if (folder / "checksums.json").exists():
            policies.verify(folder, stats)
        print(name, {k: {p: s["passed"] for p, s in v["overall"].items()}
                     for k, v in stats["sections"].items()}, flush=True)


if __name__ == "__main__":
    main()
