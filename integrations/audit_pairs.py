"""Post hoc analyses of repeated presentations, evidence budgets and simple source rules."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze
import attribution
import contrasts
import clock_pairs
import policies
import recheck
from reader import context
from receipts import require, load_records
from membench.fixtures import canonical, fingerprint, iso, public
from membench.oracle import keys
from membench.runner import strict_json
from membench.trace import contains, covers

DEPTHS = (1, 2, 3, 5, 10)
OUTCOMES = ("both_pass", "both_fail", "gain", "loss", "unknown")


def pairs_table(rows):
    """Keep unresolved scheduled items and changes in both directions."""
    counts = Counter(row["verdict"] for row in rows)
    require(set(counts) <= set(OUTCOMES), "Unrecognized outcome")
    bad = [r for r in rows if r["lost_direct_literals"]]
    return dict(n=len(rows), passed=sum(r["control"] is True for r in rows),
                filtered=sum(r["filtered"] is True for r in rows), **{k: counts[k] for k in OUTCOMES},
                lost_literal=len(bad), lost_and_regressed=sum(r["verdict"] == "loss" for r in bad),
                lost_and_still_incorrect=sum(r["verdict"] == "both_fail" for r in bad))


def distinct(jobs, observations):
    """Hash the ordered pair of request bytes, ordered label mappings and the full key."""
    buckets = defaultdict(list)
    for job, row in zip(jobs, observations, strict=True):
        qid = job["op"]["id"]
        require((job["kind"], qid) == (row["kind"], row["id"]), "Unmatched rows")
        proof = keys(job["episode"])[qid]
        arm = [(contrasts.request_hash(job, k), list(context(*contrasts.args_for(job, k))[1].values()))
               for k in ("control","filtered")]
        digest = fingerprint([arm, proof])
        buckets[digest].append(row)
    out = {}
    for group in sorted({(r["kind"], r["group"].split("/")[-1]) for r in observations}):
        def relevant(r):
            return (r["kind"], r["group"].split("/")[-1]) == group
        scheduled = [r for r in observations if relevant(r)]
        groups = [v for v in buckets.values() if relevant(v[0])]
        require(sum(map(len, groups)) == len(scheduled), "Ambiguous schedule group")
        for v in groups:
            require(len({(r["story"], r["control"], r["filtered"], r["verdict"],
                          canonical(r["lost_direct_literals"])) for r in v}) == 1,
                    "A repeated input has conflicting outcomes. Report distribution before deduplication.")
        unique = [g[0] for g in groups]
        stories = sorted({r["story"] for r in scheduled})
        out["/".join(group)] = dict(scheduled=pairs_table(scheduled), distinct=pairs_table(unique),
            by_story={s: pairs_table([r for r in unique if r["story"] == s]) for s in stories},
            excluding_story={s: pairs_table([r for r in unique if r["story"] != s]) for s in stories},
            request_groups=[[r["id"] for r in g] for g in groups])
    return out


def covered(claims, hits):
    """A value must appear in the same hit as a complete source proof for that claim."""
    require(bool(claims), "This calculation requires answerable questions")
    return all(any(covers(c, set(h["sources"])) and contains(h["text"], c["value"]) for h in hits)
               for c in claims)


def depth_profile(packets, graph, phase):
    rows = []
    for episode, records in packets:
        docs = {d["id"]: public(d) for d in episode["ops"] if d["op"] == "put"}
        truth = keys(episode)
        for q, r in zip(episode["ops"], records, strict=True):
            if q["op"] != "query":
                continue
            group = episode["groups"][q["id"]]
            if phase == "development" and not group.startswith("core/"):
                continue
            when = iso(q["target"]["before"])
            claims = truth[q["id"]]["claims"]
            layers = {"returned": r["hits"]}
            if graph:
                layers = policies.treatments(r["hits"], {k: docs[k] for k in r["scope"]}, when)
            for method, hits in layers.items():
                first = next((k for k in range(1, len(hits)+1) if covered(claims, hits[:k])), None)
                rows.append(dict(story=episode["name"], branch=episode["variant"], arm=method,
                                 cutoff=group.split("/")[-1], id=q["id"], rank=first, hits=len(hits)))
    def aggregate(records):
        return dict(n=len(records), coverage={str(k): sum(r["rank"] is not None and r["rank"] <= k
                                                         for r in records) for k in DEPTHS},
                    fewer_than_k={str(k): sum(r["hits"] < k for r in records) for k in DEPTHS},
                    empty=sum(r["hits"] == 0 for r in records))
    stats = {}
    for arm in sorted({r["arm"] for r in rows}):
        stats[arm] = {t: aggregate([r for r in rows if r["arm"] == arm and r["cutoff"] == t])
                      for t in ("early","late")}
    return dict(by_arm=stats, rows=rows)


def choose(question, reports, boundary):
    timely = [d for d in reports.values() if iso(d["at"]) < boundary]
    out = {"first": [min(timely, key=lambda r: iso(r["at"]))["id"]],
           "last": [max(timely, key=lambda r: iso(r["at"]))["id"]]}
    for name, day in (("name", False), ("name_day", True)):
        out[name] = list(attribution.select_originals(question["text"], reports, boundary, day))
    return out


def identifiability(episodes):
    """A self-correction and a peer report can give identical input to a sender-blind system."""
    outcomes = defaultdict(list)
    situated = defaultdict(dict)
    for ep in episodes:
        truth = keys(ep)
        reset, a, b, early, late = ep["ops"]
        docs = {d["id"]: public(d) for d in (a,b)}
        for query in (early,late):
            q = public(query)
            key = truth[q["id"]]
            claim, = key["claims"]
            proof, = claim["proofs"]
            target = iso(query["target"]["before"])
            proposed = choose(q, docs, target)
            cutoff = ep["groups"][q["id"]]
            for policy, selected in proposed.items():
                outcomes[policy].append(dict(story=ep["name"], branch=ep["variant"], cutoff=cutoff,
                    correct_link=selected == proof, right_literal=any(
                        contains(docs[s]["text"], claim["value"]) for s in selected)))
            if cutoff == "late":
                payload, _ = context("full", q, public(reset), docs, [])
                if ep["variant"] == "disagree":
                    # Change only the second sender to the first in a *copy* of the displayed payload.
                    payload["reports"][1]["reporter"] = payload["reports"][0]["reporter"]
                elif ep["variant"] == "own_other":
                    field = payload["evidence"][1]
                    require(field["text"].count("August 11") == 1, "Inexact event contrast")
                    field["text"] = field["text"].replace("August 11", "August 4")
                situated[ep["name"]][ep["variant"]] = (canonical(payload), claim["value"], proof)
    for branches in situated.values():
        for k in ("disagree", "own_other"):
            a, b = branches[k], branches["correction"]
            require(a[0] == b[0] and a[1] != b[1] and a[2] != b[2], "Uncontrolled fork")
    table = {}
    for policy, examples in outcomes.items():
        rows = [x for x in examples if x["cutoff"] == "late"]
        def count(group):
            return dict(n=len(group), link=sum(x["correct_link"] for x in group),
                        value=sum(x["right_literal"] for x in group))
        both = [r for r in rows if r["branch"] in ("disagree", "correction")]
        table[policy] = dict(by_branch={k: count([r for r in rows if r["branch"] == k])
                                        for k in attribution.BRANCHES},
                             early=count([r for r in examples if r["cutoff"] == "early"]),
                             late=count(rows),
                             paired=sum(all(x["correct_link"] for x in both if x["story"] == s)
                                        for s in situated),
                             all_late=sum(all(x["correct_link"] for x in rows if x["story"] == s)
                                          for s in situated))
    return dict(items=len(situated), sender_only=len(situated), day_only=len(situated), rules=table)


def feasibility(packets, stats):
    """Count the exact correction wording, paired decisions and correct proof on the late probes."""
    details = []
    by_id = {r["id"]:r for r in stats["rows"]}
    for e, records in packets:
        q = e["ops"][-1]
        policy = by_id[q["id"]]["scores"]
        a, b = e["ops"][1:3]
        old, new = a["facts"][0]["value"], b["facts"][0]["value"]
        snippet = "I need to correct my previous report"
        row = dict(story=e["name"], branch=e["variant"], id=q["id"],
                   correction_phrase_in_original=contains(b["text"], snippet),
                   correction_phrase_in_hits=any(contains(h["text"], snippet) for h in records[-1]["hits"]),
                   old_and_new=old != new and all(contains(policy["returned"]["text"] or "", x) for x in (old,new)),
                   both_sources_in_search=({k for h in records[-1]["hits"] for k in h["sources"]} ==
                                           {a["id"], b["id"]}),
                   success={k: s["visible"] is True and s["citations"] is True for k,s in policy.items()})
        details.append(row)
    stories = sorted({r["story"] for r in details})
    joint = {}
    for p in policies.ARMS:
        by_arm = {branch: {r["story"] for r in details if r["branch"] == branch and r["success"][p]}
                  for branch in ("disagree","correction")}
        first, second = by_arm.values()
        joint[p] = dict(disagreement_only=sorted(first-second), correction_only=sorted(second-first),
                        both=sorted(first & second), neither=sorted(set(stories) - (first | second)))
    return dict(joint=joint, late=details)


def compute(root):
    baseline, engines, _ = analyze.analyze(root / "trial")
    analyze.verify(root / "trial", baseline)
    spec, jobs = contrasts.plan(root / "trial")
    audit = contrasts.evaluate(spec, jobs, root / "contrasts")
    clock_jobs = clock_pairs.plan(jobs, engines["graphiti"])
    audit["clocks"] = clock_pairs.evaluate(clock_jobs, root / "contrasts/clocks")
    contrasts.verify(root / "contrasts", audit)
    extra, packets, _ = recheck.analyze(root / "recheck")
    analyze.verify(root / "recheck", extra)
    pol = root / "recheck/policies"
    policy = policies.analyze(policies.plan(packets, load_records(root / "recheck", "calls")), pol)
    policies.verify(pol, policy)
    return dict(pairs=distinct(jobs, audit["rows"]), rules=identifiability(attribution.corpus()),
                feasibility=feasibility(packets, policy),
                rank={engine: depth_profile(engines[engine], engine == "graphiti", "development")
                      for engine in ("graphiti", "hindsight")} |
                      {"feasibility": depth_profile(packets, True, "feasibility")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE.parent / "reports")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--out", type=Path)
    action.add_argument("--check", type=Path)
    args = parser.parse_args()
    actual = compute(args.root)
    if args.check:
        require(strict_json(args.check.read_text("utf-8")) == actual, "Exploratory analysis changed")
    else:
        with args.out.open("xb") as f:
            f.write(analyze.safe_payload(canonical(actual) + "\n"))
    for k, v in actual["pairs"].items():
        print(k, "distinct", v["distinct"])
    for k, v in actual["rules"]["rules"].items():
        print(k, "late", v["late"], "paired", v["paired"], "all", v["all_late"])


if __name__ == "__main__":
    main()
