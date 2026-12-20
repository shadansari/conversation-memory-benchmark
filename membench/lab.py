"""Supplemental synthetic controls. Scores here are outside the primary benchmark."""
from __future__ import annotations

import argparse
from pathlib import Path
from . import deadlines, lifecycle, midnight
from .fixtures import canonical, fingerprint, suite, public
from .runner import strict_json


def results(detail=False):
    return dict(study="supplement/0.1", evidence="controlled synthetic tests",
                primary_text_sha256=fingerprint([[public(row) for row in e["ops"]] for e in suite()]),
                deadlines={m: deadlines.experiment(m, detail=detail) for m in deadlines.MODES},
                lifecycle={m: lifecycle.experiment(m, detail=detail) for m in lifecycle.MODES},
                midnight={m: midnight.experiment(m, detail=detail) for m in midnight.MODES})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--detail", action="store_true", help="include every decision and its evidence")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--out", type=Path, help="write a new JSON file")
    actions.add_argument("--check", type=Path, help="compare against a saved JSON file")
    args = parser.parse_args()
    data = results(args.detail)
    if args.out:
        with args.out.open("x", encoding="utf-8") as f:
            print(canonical(data), file=f)
    if args.check and canonical(strict_json(args.check.read_text("utf-8"))) != canonical(data):
        raise SystemExit("Supplement differs from saved results.")
    if args.detail and not args.out and not args.check:
        print(canonical(data))
        return
    for name, item in data["deadlines"].items():
        s = item["overall"]
        print(f"Time · {name:17} {s['exact']}/{s['timed']} timed boundaries, "
              f"{s['later_candidates']} later candidates, {s['later_ranked']} later in top two")
    for name, item in data["lifecycle"].items():
        s = item["overall"]
        print(f"Use  · {name:17} {s['passed']}/{s['n']} decisions, "
              f"{s['over_hidden']} over-hidden, {s['forbidden_use']} forbidden uses")
    for name, item in data["midnight"].items():
        print(f"Date · {name:17} {item['passed']}/{item['total']} assertions")


if __name__ == "__main__":
    main()
