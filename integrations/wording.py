"""Exploratory robustness check using a rephrased second message on the same 48 situations."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze as journal
import attribution
import study
from adapters.template_difference import changed_word
from host import digest
from membench.fixtures import canonical, fingerprint, public
from membench.oracle import keys
from membench.runner import strict_json
from membench.trace import contains
from receipts import require

FILE = HERE / "wording_cases.json"


def corpus():
    phrasing = strict_json(FILE.read_text("utf-8"))
    episodes = attribution.corpus()
    require({e["name"] for e in episodes} == phrasing.keys(), "Wrong wording inventory")
    arms = defaultdict(dict)
    for e in episodes:
        a, b = e["ops"][1:3]
        template = phrasing[e["name"]]
        require(template.count("{day}") == template.count("{value}") == 1, "Unbound substitution")
        claim, = b["facts"]
        value = claim["value"]
        day = "August 4" if claim["event"] == "2031-08-04" else "August 11"
        text = "This is my final report. " + template.format(day=day, value=value)
        require(text != b["text"] and contains(text, day) and contains(text, value), "Incorrect rendering")
        b["text"] = text
        arms[e["name"]][e["variant"]] = public(b)
    for group in arms.values():
        x, y = group["disagree"], group["correction"]
        require(dict(x, author=y["author"]) == y and x["author"] != y["author"], "Sender contrast changed")
        require(dict(x, text=x["text"].replace("August 4", "August 11")) == group["other_event"],
                "Event contrast changed")
        require(dict(y, text=y["text"].replace("August 4", "August 11")) == group["own_other"],
                "Same-author incident changed")
    return episodes


def plan():
    episodes, ordinary = corpus(), attribution.corpus()
    summary = Counter()
    for ep, old in zip(episodes, ordinary, strict=True):
        a, b = ep["ops"][1:3]
        old_b = old["ops"][2]
        require(keys(ep) == keys(old), "Different answer key")
        old_b["text"] = b["text"]
        require(canonical(ep) == canonical(old), "Change beyond second message")
        summary["second_text_changed"] += 1
        summary["word_difference_returns_value"] += changed_word([a,b], b) is not None
    return dict(summary, cases=len(episodes), episode_sha256=fingerprint(episodes), text_sha256=digest(FILE))


def design(episodes):
    return dict(study.design(episodes), experiment="attribution-wording-48", wording_sha256=digest(FILE))


def analyze(folder):
    episodes = corpus()
    return study.replay(folder, episodes, design(episodes))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--plan", action="store_true")
    cli.add_argument("--out", type=Path, default=HERE.parent / "reports/wording")
    args = cli.parse_args()
    if args.plan:
        print(canonical(plan()))
    else:
        report, _, _ = analyze(args.out)
        journal.verify(args.out, report)
        print("Wording study", report["planned"], "planned", report["completed"], "completed")
        print("Late disagreement", report["branches"]["disagree"]["late"]["direct"])
