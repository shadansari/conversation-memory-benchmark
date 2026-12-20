"""Synthetic tests of conversational memory across speakers and time."""
from __future__ import annotations

from pathlib import Path
import argparse
import json
import sys

from . import PROTOCOL, __version__
from .baseline import MODES
from .fixtures import VARIANTS, canonical, fingerprint, public, suite
from .gatemem import export
from .oracle import keys
from .report import table
from .runner import control_command, run, score, strict_json


def dump(path, value):
    with path.open("x", encoding="utf-8") as f:
        print(canonical(value), file=f)


def compile_files(episodes, directory, track):
    directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    for sub in ("runner", "evaluator"):
        (directory / sub).mkdir(mode=0o700)
    for e in episodes:
        filename = e["name"] + "-" + e["variant"]
        with (directory / "runner" / (filename + ".jsonl")).open("x", encoding="utf-8") as f:
            for op in e["ops"]:
                print(canonical(public(op, track)), file=f)
        dump(directory / "evaluator" / (filename + ".json"), dict(groups=e["groups"], keys=keys(e)))
    dump(directory / "manifest.json", manifest(episodes, track))


def manifest(episodes, track):
    return dict(protocol=PROTOCOL, version=__version__, track=track, episodes=len(episodes),
                queries=sum(len(e["groups"]) for e in episodes), suite_sha256=fingerprint(episodes),
                public_sha256=fingerprint([[public(op, track) for op in e["ops"]] for e in episodes]),
                key_sha256=fingerprint([keys(e) for e in episodes]))


def parser():
    p = argparse.ArgumentParser(prog="membench", description=__doc__)
    p.add_argument("--version", action="version", version=__version__)
    choices = p.add_subparsers(dest="command", required=True)
    for command, help_text in [
            ("validate", "check the stories, derive the key and print digests"),
            ("compile", "write separate runner inputs and evaluator-only keys"),
            ("gatemem", "export compatible GateMem checkpoints with a loss report"),
            ("run", "run an isolated control or a user-supplied JSONL process"),
            ("score", "score a stored receipt offline")]:
        sub = choices.add_parser(command, help=help_text)
        if command != "score":
            sub.add_argument("--scenario", action="append", help="limit to one story, repeatable")
            sub.add_argument("--variant", action="append", choices=VARIANTS)
        else:
            sub.add_argument("receipt", type=Path)
        if command not in ("gatemem", "score"):
            sub.add_argument("--track", choices=["text", "structured"])
        if command in ("compile", "gatemem", "run"):
            sub.add_argument("--out", type=Path, required=command != "run",
                             help="create a new directory, refusing any existing path")
        if command in ("run", "score"):
            sub.add_argument("--json", action="store_true", help="print detailed JSON")
        if command == "run":
            sub.add_argument("--timeout", type=float, default=60, help="seconds per operation")
            sub.add_argument("--name", default="external", help="external adapter label")
            g = sub.add_mutually_exclusive_group()
            g.add_argument("--control", choices=[*MODES, "all"])
            g.add_argument("--adapter", nargs=argparse.REMAINDER,
                           help="last option followed by program and arguments with absolute paths")
    return p


def execute(args):
    if args.command == "score":
        report = score(strict_json(args.receipt.read_text("utf-8")))
        print(canonical(report) if args.json else table({report["name"]: report["summary"]}))
        return int(report["summary"]["protocol_errors"] > 0)
    episodes = suite(args.scenario, args.variant)
    if args.command == "gatemem":
        loss = export(episodes, args.out)
        print(f"Exported {loss['exported']} checkpoints. Omitted {len(loss['skipped'])}. See loss.json.")
        return 0
    track = args.track or "text"
    if args.command in ("compile", "validate"):
        if args.command == "compile":
            compile_files(episodes, args.out, track)
        print(json.dumps(manifest(episodes, track), sort_keys=True, indent=2))
        return 0
    if args.adapter is not None:
        if not args.adapter:
            raise ValueError("Supply a command after --adapter")
        commands = [(args.name, args.adapter)]
    else:
        if args.track == "text":
            raise ValueError("Controls require explicit facts. Use --adapter for the text track.")
        track = "structured"
        modes = MODES if args.control == "all" else [args.control or "ledger"]
        commands = [(mode, control_command(mode)) for mode in modes]
    if args.out:
        args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
    reports = {}
    for name, command in commands:
        receipt = run(episodes, command, track, name, args.timeout)
        reports[name] = score(receipt)
        if args.out:
            filename = "external" if args.adapter else name
            dump(args.out / (filename + ".receipt.json"), receipt)
            dump(args.out / (filename + ".scores.json"), reports[name])
    summary = {name: r["summary"] for name, r in reports.items()}
    print(canonical(reports) if args.json else table(summary))
    return int(any(s["protocol_errors"] or s["readiness"]["failed"] for s in summary.values()))


def main():
    p = parser()
    try:
        return execute(p.parse_args())
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
