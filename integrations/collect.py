"""Collect frozen store schedules with independent receipts for completed and failed writes."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from pathlib import Path
import re
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze as journal
import attempts
import harness
import host
import study
import transfer
import crowded
import writer_check as writer
import wording
import version_cues
from membench.fixtures import canonical, fingerprint
from membench.runner import strict_json
from receipts import load_records, require
from stitch import write_jsonl

PHASES = ("main", "repeat", "alternate", "wording", "transfer", "crowded", "cues")
WITH_ANSWERS = {"main": study, "wording": wording, "transfer": transfer, "crowded": crowded}
# The opening-sentence control uses the writer-only collector with its own interleaved schedule.
SCHEDULES = {**WITH_ANSWERS, "cues": version_cues}


def write(path, obj):
    with path.open("xb") as f:
        f.write(journal.safe_payload(canonical(obj) + "\n"))


def read(path):
    return strict_json(path.read_text("utf-8"))


def cases(phase):
    return SCHEDULES[phase].corpus() if phase in SCHEDULES else writer.schedule(phase)


def expected(phase, reference):
    design = SCHEDULES[phase].design(cases(phase)) if phase in SCHEDULES else writer.design(phase)
    for key in ("layers", "worker_sha256", "engines"):
        if key == "engines" and phase in WITH_ANSWERS:
            continue
        if key == "worker_sha256":
            for item in ("host.py", "store.py", "harness.py", "reader.py"):
                require(design[key][item] == reference[key][item], "Changed worker " + item)
        else:
            require(design[key] == reference[key], "Changed worker profile")
    if phase != "alternate":
        require(design["model"] == reference["model"], "Changed primary writer")
    return dict(design, runtime_sha256=reference["runtime_sha256"])


def unit(root, i):
    return root / "episodes" / f"{i+1:03d}"


def record(ep, index, folder, error, session, main, engine="graphiti"):
    rows = load_records(folder,engine)
    calls = load_records(folder,"calls")
    if error is not None:
        attempts.check_failure(ep, rows, calls, error, engine)
    elif main:
        _, links = attempts.replay_engine(engine, rows, [ep], calls)
        require(sorted(links) == list(range(1, len(calls)+1)), "Unassigned primary call")
    else:
        writer.replay([ep], rows, calls)
    stamp = dict(index=index, episode=[ep["name"],ep["variant"]], session=session,
                 failure=error, data_sha256=fingerprint([rows,calls]))
    write(folder / "receipt.json", stamp)


def retrieve(ep, index, folder, engine="graphiti"):
    stamp = read(folder / "receipt.json")
    rows = load_records(folder,engine)
    calls = load_records(folder,"calls")
    require(stamp["index"] == index and stamp["episode"] == [ep["name"],ep["variant"]]
            and stamp["data_sha256"] == fingerprint([rows,calls]), "Changed individual receipt")
    return rows, calls, stamp["failure"], stamp["session"]


def adopt(source, root, spec, episodes, reason):
    """Accept an existing serial prefix and preserve the failed write and internal retries."""
    require(read(source / "run.json") == spec, "Different first session configuration")
    require(not (source / "finished").exists(), "Do not import a finished run as interrupted")
    rows = load_records(source, "graphiti")
    calls = load_records(source, "calls")
    pieces = attempts.split_initial(episodes, rows, calls, reason)
    last = episodes[len(pieces)-1]
    log = source / last["family"] / "graphiti.log"
    require(reason in log.read_text(errors="replace"), "Missing worker error confirmation")
    for i, (episode, (ops, trace, failure)) in enumerate(zip(episodes, pieces)):
        home = unit(root, i)
        home.mkdir(mode=0o700)
        write_jsonl(home, "graphiti", ops)
        write_jsonl(home, "calls", trace)
        record(episode, i, home, failure, session=1, main=True)
    restored, ledger = [], []
    for i in range(len(pieces)-1):
        ops, trace, _, _ = retrieve(episodes[i], i, unit(root, i))
        attempts.append(restored, ledger, trace, ops)
    require(restored == rows[:len(restored)] and ledger == calls[:len(ledger)], "Prefix changed")
    print("Preserved", len(pieces)-1, "complete graphs and one failed write with",
          len(calls)-len(ledger), "calls", flush=True)


def prefix(root, episodes, engine="graphiti"):
    count = session = 0
    for i,ep in enumerate(episodes):
        path = unit(root, i)
        if path.exists():
            require(count == i, "Noncontiguous completed episodes")
            _, _, _, session = retrieve(ep, i, path, engine)
            count += 1
    return count, session


@contextmanager
def main_service(runtime, root):
    host.check_assets(runtime)
    with tempfile.TemporaryDirectory(prefix="mb-study-") as td:
        client = host.Qwen(runtime, Path(td), root)
        with client.running() as config:
            yield client, config


def collect(args, phase, root, spec, episodes, start, session):
    """Never redo an accepted prefix. Start a new store worker after a write error."""
    require(host.digest(args.runtime / "assets/llama-b13360/llama-server") ==
            spec["runtime_sha256"], "Incompatible model runtime")
    engine, = spec["engines"]
    logs = root / f"session-{session}"
    logs.mkdir(mode=0o700)
    service = main_service(args.runtime, logs) if phase in WITH_ANSWERS else (
        writer.launch(args.runtime, args.alt_dir, logs, spec["model"]))
    pos = start
    with service as (model, config):
        require(config["model"] == spec["model"], "Wrong writer")
        while pos < len(episodes):
            family = episodes[pos]["family"]
            work = logs / f"{family}-{pos+1:03d}"
            work.mkdir(mode=0o700)
            launch = argparse.Namespace(runtime=args.runtime, out=work)
            pending = False
            try:
                with harness.worker(launch, engine, config) as exchange:
                    while pos < len(episodes) and episodes[pos]["family"] == family:
                        ep = episodes[pos]
                        folder = unit(root, pos)
                        folder.mkdir(mode=0o700)
                        model.calls, model.out = [], folder
                        pending = True
                        if phase in WITH_ANSWERS:
                            harness.walk(argparse.Namespace(out=folder, smoke=False), engine, ep, model, exchange)
                        else:
                            writer.collect(ep, exchange, model, folder)
                        pending = False
                        record(ep, pos, folder, None, session, phase in WITH_ANSWERS, engine)
                        pos += 1
                        print(phase, pos, "of", len(episodes), ep["name"], ep["variant"], "complete", flush=True)
            except RuntimeError as exc:
                m = re.match(r"Worker failed \((\w+)\)", str(exc))
                if not (pending and m and m.group(1) in attempts.WRITES):
                    raise
                record(ep, pos, folder, m.group(1), session, phase in WITH_ANSWERS, engine)
                pos += 1
                print(phase, pos, "of", len(episodes), ep["name"], ep["variant"],
                      "failed write retained", m.group(1), flush=True)
    print(phase, "model stopped", flush=True)


def export(root, target, phase, episodes, spec, primary):
    engine, = spec["engines"]
    items = [retrieve(ep,i,unit(root,i),engine) for i,ep in enumerate(episodes)]
    rows, calls, ledger = attempts.consolidate(episodes,items,engine)
    combined = root / "accepted"
    header = dict(spec,collection=ledger)
    if combined.exists():
        # A complete collection can outlive a failed report computation. Never replace it.
        require((combined/"finished").is_file() and
                (combined/"finished").read_text("utf-8")==str(len(calls))+"\n" and
                canonical(read(combined/"run.json"))==canonical(header) and
                canonical(load_records(combined,"calls"))==canonical(calls) and
                canonical(load_records(combined,engine))==canonical(rows),
                "Saved collection differs from the individual receipts")
    else:
        combined.mkdir(mode=0o700)
        write(combined/"run.json",header)
        write_jsonl(combined,"calls",calls)
        write_jsonl(combined,engine,rows)
        (combined/"finished").write_text(str(len(calls))+"\n",encoding="utf-8")
    replay = SCHEDULES.get(phase,writer).analyze
    report, _, _ = replay(combined)
    journal.bundle(combined, target, report, replay=replay)
    journal.verify(target, report)
    if phase not in SCHEDULES:
        comparison = writer.compare(primary,report["rows"],episodes)
        write(target / "comparison.json", comparison)
    print(phase, "planned", len(episodes), "completed", ledger["completed"],
          "failed", len(ledger["failures"]), "all calls", ledger["original_calls"], flush=True)


def execute(args, phase):
    root = args.out / phase
    base = args.reports
    if phase in WITH_ANSWERS:
        reference = read(base / "trial/run.json")
        primary = None
        destination = args.bundle / ("study" if phase == "main" else phase)
    else:
        report, packets, _ = study.analyze(base / "study")
        journal.verify(base / "study", report)
        reference = report["inputs"]
        if phase=="cues":
            primary = None
            destination = args.bundle / phase
        else:
            primary = [writer.diagnostics(e,r) for e,r in packets]
            destination = args.bundle / "writers" / phase
    require(not destination.exists(), "Use a fresh bundle location")
    spec = expected(phase,reference)
    episodes = cases(phase)
    if root.exists():
        require(args.resume and not args.adopt and read(root/"run.json") == spec, "Specify a fresh run or --resume")
    else:
        (root / "episodes").mkdir(mode=0o700, parents=True)
        write(root / "run.json", spec)
        if args.adopt:
            adopt(args.adopt,root,spec,episodes,args.reason)
    start, last = prefix(root,episodes,spec["engines"][0])
    print(phase,"preserved attempts",start,"next schedule index",start+1,flush=True)
    if args.prepare:
        return
    if start < len(episodes):
        require(args.runtime, "Provide --runtime to continue the schedule")
        collect(args,phase,root,spec,episodes,start,last+1)
    export(root,destination,phase,episodes,spec,primary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=HERE.parent/"reports")
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--alt-dir", type=Path)
    parser.add_argument("--phases", choices=PHASES, nargs="+", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--adopt", type=Path)
    parser.add_argument("--reason", choices=sorted(attempts.WRITES), default="JSONDecodeError")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--prepare", action="store_true", help="only verify original input or existing receipts")
    parser.add_argument("--stop-at")
    args = parser.parse_args()
    if args.adopt and (args.phases != ["main"] or args.resume):
        parser.error("Adoption is only for a stopped initial study, once, into a fresh folder")
    if args.runtime:
        args.runtime = args.runtime.resolve(strict=True)
        if args.alt_dir:
            args.alt_dir = args.alt_dir.resolve(strict=True)
        if "alternate" in args.phases and not args.alt_dir:
            parser.error("Specify --alt-dir for Ministral")
        study.stop_at(args.stop_at)
        sys.addaudithook(host.loopback_only)
    for phase in args.phases:
        execute(args,phase)


if __name__ == "__main__":
    main()
