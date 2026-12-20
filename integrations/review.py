"""Build a standalone, read-only evidence explorer from the verified trial bundle."""
from __future__ import annotations

from pathlib import Path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from analyze import analyze, verify
import contrasts
from precision import proof_detail
from receipts import PATHS, require
from membench.fixtures import stories, fingerprint
from membench.oracle import keys
from membench.scoring import render

LABELS = {"graphiti/derived": "Graphiti · facts", "graphiti/originals": "Graphiti · originals",
          "hindsight/derived": "Hindsight · facts", "hindsight/originals": "Hindsight · originals",
          "full": "All allowed reports"}


def model_data(report, engines, scores):
    paths = list(scores)
    meta = {s["slug"]: s for s in stories()}
    tables, alerts = [], {}
    for layer in report["graphiti_transitions"]:
        for alert in layer["candidate_edges"]:
            linked = (alert["cause_candidate"] == "different_reporter" and alert["explicitly_attributed"]
                      and not alert["alternatives"] and alert["still_inactive"]
                      and not alert["final_alternatives"] and alert["expiry_matches_arrival"])
            for rid in alert["visible_hits"]:
                alerts.setdefault(rid, []).append(dict(
                    text=alert["text"], speaker=alert["speaker"], trigger=alert["trigger"],
                    when=alert["invalid_at"], excluded=rid in alert["excluded_at_cutoff"],
                    high=linked and rid in layer["visible_with_independent_expiry"]))
    for name in paths:
        stats = report["paths"][name]["overall"]
        def by_time(when):
            groups = [v for k, v in stats["by_group"].items() if k.startswith("core/") and k.endswith(when)]
            return {k: sum(g[k] for g in groups) for k in ("passed", "total", "unknown")}
        tables.append(dict(label=LABELS[name], key=name, visible=stats["visible"], joint=stats["joint"],
                           early=by_time("early"), late=by_time("late"), both=stats["cutoff_pairs"],
                           proof=stats["citations"], gap=stats["correct_answer_bad_citation"]))
    by_path = {name: {r["id"]: r for e in results for r in e["rows"]} for name, results in scores.items()}
    raw = {engine: {r["id"]: r for _, rows in packets for r in rows if r["op"] == "query"}
           for engine, packets in engines.items()}
    episodes, catalog = [], {}
    for episode, _ in next(iter(engines.values())):
        story = meta[episode["name"]]
        truth = keys(episode)
        sources = {op["id"]: op for op in episode["ops"] if op["op"] == "put"}
        docs = [dict(id=op["id"], who=op["author"], at=op["at"], text=op["text"])
                for op in episode["ops"] if op["op"] == "put"]
        questions = []
        for q in (x for x in episode["ops"] if x["op"] == "query"):
            rid = q["id"]
            g = truth[rid]
            values, hits = {}, {}
            for engine in engines:
                row = raw[engine][rid]
                get_hits = []
                for h in row["hits"]:
                    data = dict(text=h["text"], sources=h["sources"],
                                start=h.get("valid_at"), end=h.get("invalid_at"))
                    item_id = fingerprint(data)[:16]
                    require(item_id not in catalog or catalog[item_id] == data, "Hit ID conflict")
                    catalog[item_id] = data
                    get_hits.append(item_id)
                if engine != "full":
                    hits[engine] = get_hits
                for path in PATHS[engine]:
                    name = "full" if path == "full" else engine + "/" + path
                    r, a = by_path[name][rid], row["answers"][path]
                    proof = None
                    if r["visible"] and r["citations"] is False:
                        proof = proof_detail(a["reply"], g, sources)
                    values[name] = dict(text=r["text"], ok=r["visible"], cite=r["citations"], status=r["status"],
                                        proof=proof, reply=a.get("reply"), shown=a["shown"])
            questions.append(dict(id=rid, reader=q["reader"], at=q["at"], group=episode["groups"][rid],
                                  text=q["text"], before=q["target"].get("before"), blocked=g["blocked"],
                                  late=g["late"], expected=render(g["action"], g["claims"]),
                                  proofs=g["claims"], responses=values, hits=hits, alerts=alerts.get(rid, [])))
        episodes.append(dict(story=story["slug"], title=story["title"], variant=episode["variant"],
                             zone=story["zone"], docs=docs, restricted=story["limited"],
                             retained=story["retained"], questions=questions))
    return dict(paths=tables, episodes=episodes, catalog=catalog, n=report["reader_calls"],
                digest=report["inputs"]["episode_sha256"][:12])


def add_tests(data, inputs, experiments):
    """Join distinct diagnostic pairs back to their scheduled occurrences for inspection."""
    summary = json.loads((experiments / "analysis.json").read_text(encoding="utf-8"))
    contrasts.verify(experiments, summary)
    require(summary["primary_sha256"] == fingerprint(inputs), "Follow-up uses different primary receipts")
    items = {q["id"]: q for e in data["episodes"] for q in e["questions"]}
    for r in summary["rows"]:
        outcomes = [dict(visible=r[k], text=r[k + "_text"]) for k in ["control", "filtered"]]
        items[r["id"]].setdefault("tests", []).append(
            dict(kind=r["kind"], outcomes=outcomes, equal=r["identical_prompt"], uses=1))
    for r in summary["clocks"]["rows"]:
        for occurrence in r["instances"]:
            items[occurrence["id"]].setdefault("tests", []).append(
                dict(kind=r["kind"], outcomes=r["outcomes"], equal=r["same_input"], uses=len(r["instances"])))
    for r in summary["language"]["rows"]:
        items[r["id"]]["ranked"] = dict(answer=r["answer"], ok=r["visible"], top=r["top_two"],
                                         recognized=r["recognized"], expected=r["deadline"])


def build(directory, target, experiments=None):
    report, engines, paths = analyze(directory)
    verify(directory, report)
    data = model_data(report, engines, paths)
    if experiments:
        add_tests(data, report["inputs"], experiments)
    template = (HERE / "review-template.html").read_text("utf-8")
    require(template.count("%%JSON%%") == 1, "Broken report template")
    safe = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("x", encoding="utf-8") as f:
        f.write(template.replace("%%JSON%%", safe))
    print(len(data["episodes"]), "episodes,", data["n"], "reader responses")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial", type=Path, default=HERE.parent / "reports/trial")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--contrasts", type=Path, help="include paired diagnostics from this bundle")
    args = parser.parse_args()
    build(args.trial, args.out, args.contrasts)
