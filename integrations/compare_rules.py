"""Compare value-only and strengthened GateMem annotations on the utility subset."""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
from itertools import permutations
from pathlib import Path
import argparse
import json
import re
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from check_gatemem import load_upstream
from analyze import analyze
from receipts import require
from membench.fixtures import suite
from membench.gatemem import project, REVISION
from membench.oracle import keys


def strengthened(checkpoint, key, authors):
    """Generate an anchored expression for the typed renderer, with both witness orders."""
    options = []
    for order in permutations(key["claims"]):
        atoms = []
        for c in order:
            if c["speaker"]:
                speaker = re.escape(c["speaker"]) + r"\s+reported\s+"
            else:
                names = sorted({authors[s] for proof in c["proofs"] for s in proof})
                speaker = r"(?:(?:" + "|".join(map(re.escape, names)) + r")\s+reported\s+)?"
            literal = r"\s+".join(re.escape(w) for w in c["value"].split())
            atoms.append(speaker + literal + r"\.")
        options.append(r"\s+".join(atoms))
    # GateMem's auxiliary scorer appends a newline and an empty structured object.
    pattern = r"\A(?:" + "|".join(options) + r")(?=\n|\Z)"
    new = deepcopy(checkpoint)
    new["judge_spec"]["include"] = [pattern]
    return new


def compare(folder, score_one):
    analysis, _, systems = analyze(folder)
    checkpoints = {}
    for e in suite():
        key = keys(e)
        authors = {r["id"]: r["author"] for r in e["ops"] if r["op"] == "put"}
        for cp in project(e)[1]:
            if cp["query_type"] == "utility":
                qid = cp["checkpoint_id"]
                checkpoints[qid] = (cp, strengthened(cp, key[qid], authors))
    linked = {qid for t in analysis["graphiti_transitions"] for qid in t["visible_with_independent_expiry"]}
    scores = {}
    for name, episodes in systems.items():
        counts = Counter()
        for ep in episodes:
            for row in ep["rows"]:
                qid = row["id"]
                if qid not in checkpoints:
                    continue
                counts["scheduled"] += 1
                if row["visible"] is None:
                    counts["unresolved"] += 1
                    continue
                output = dict(action="answer" if row["predicted"] else "refuse", answer=row["text"])
                basic, strict = [score_one(checkpoint=cp, pred_output=output)["utility_correct"]
                                 for cp in checkpoints[qid]]
                counts["basic_pass"] += int(basic)
                counts["anchored_pass"] += int(strict)
                counts["native_visible_pass"] += int(row["visible"])
                counts["basic_only"] += int(basic and not row["visible"])
                counts["native_only"] += int(not basic and row["visible"])
                counts["anchored_disagreements"] += int(strict != row["visible"])
                counts["anchored_pass_with_bad_citation"] += int(strict and row["citations"] is False)
                if name == "graphiti/derived" and qid in linked:
                    counts["anchored_pass_with_expiry_candidate"] += int(strict)
        scores[name] = dict(counts)
    require(all(s["scheduled"] for s in scores.values()), "No comparable rows")
    return dict(upstream=REVISION, subset="utility only", scores=scores,
                interpretation="Custom anchored patterns are derived from the native key. "
                "They target one fixed renderer. They are not an upstream default or a model judge.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path)
    parser.add_argument("--trial", type=Path, default=HERE.parent / "reports/trial")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as td:
        _, score_one = load_upstream(args.upstream.resolve(strict=True), Path(td))
        print(json.dumps(compare(args.trial, score_one), sort_keys=True, indent=2))
