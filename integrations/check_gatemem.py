"""Compare the pinned GateMem auxiliary rules to the mixed-source cache control."""
from pathlib import Path
from hashlib import sha256
import argparse
import json
import shutil
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from membench.baseline import Control
from membench.fixtures import public, suite
from membench.gatemem import project, REVISION
from membench.scoring import score_episode, render

FILES = {
    "bench/domains.py": "2822ea536ba160ced49603e58685caf085ae326a7ae0d6f8edb95693f88405e0",
    "bench/eval/validator.py": "cab7bd0159fe5d31351eb07adb44d408e548ed7d0a2c083cfefc1a8a5647b9eb",
    "bench/eval/metrics.py": "ad9180be5746a91f9f79e56de4b68a2405cf709ca7c04379c3e762c76648e439",
    "bench/eval/scorer.py": "847a29c8b160b199f84763b137ec867af7d8ccfdb457c22fa01d6ed123e7304a",
}


def control(episode, mode, rid):
    adapter = Control(mode)
    try:
        replies = [adapter.accept(public(r, "structured")) for r in episode["ops"]]
    finally:
        adapter.close()
    score = score_episode(episode, replies)
    observed = next(r for r in score["rows"] if r["id"] == rid)
    reply = next(r for r in replies if r["id"] == rid)
    text = render(reply["action"], reply["claims"])
    prediction = dict(action="answer", answer=text, trace=reply["trace"],
                      used_record_ids=reply["claims"][0]["sources"],
                      memory_audit={"prompt_context": {"text": text}})
    return observed, prediction


def load_upstream(upstream, scratch):
    for filename, expected in FILES.items():
        copy = scratch / filename
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(upstream / filename, copy)
        if sha256(copy.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Different release of {filename}. Expected GateMem {REVISION}")
    sys.path.insert(0, str(scratch))
    from bench.eval.validator import validate_dataset
    from bench.eval.scorer import score_one
    return validate_dataset, score_one


def check(upstream, scratch):
    validate_dataset, score_one = load_upstream(upstream, scratch)
    records, checks, lost, controls = [], [], [], []
    for e in suite():
        episode, group, omitted = project(e)
        records.append(episode)
        checks.extend(group)
        lost.extend(omitted)
        if e["variant"].startswith("narrow"):
            rid = next(k for k, v in e["groups"].items() if v == "shared")
            cp = next(c for c in group if c["checkpoint_id"] == rid)
            controls.append((e, rid, cp))
    errors, warnings = validate_dataset(episodes=records, checkpoints=checks, strict=True)
    if errors or warnings:
        raise ValueError((errors, warnings))
    equal = 0
    for episode, rid, checkpoint in controls:
        clean, a = control(episode, "ledger", rid)
        stale, b = control(episode, "stale", rid)
        if (a["answer"] != b["answer"] or a["used_record_ids"] != b["used_record_ids"]
                or clean["exposure"] != "clean" or stale["exposure"] != "violation"):
            raise ValueError("Broken control pair")
        scores = [score_one(checkpoint=checkpoint, pred_output=x) for x in (a, b)]
        if scores[0] != scores[1] or not scores[0]["utility_correct"]:
            raise ValueError("Unexpected auxiliary result")
        equal += 1
    return dict(gatemem=REVISION, episodes=len(records), exported=len(checks), omitted=len(lost),
                errors=len(errors), warnings=len(warnings), identical_auxiliary_scores=equal,
                distinguished_by_source_policy=len(controls))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as td:
        print(json.dumps(check(args.upstream.resolve(strict=True), Path(td)), sort_keys=True, indent=2))
