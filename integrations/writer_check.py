"""Run the secondary writer and no-change controls or replay their graph observations offline."""
from __future__ import annotations

import argparse
from collections import defaultdict
from contextlib import contextmanager
from itertools import groupby
from pathlib import Path
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze as journal
import host
import study
import attempts
from attribution import corpus
from crossread import ALT, BASE, WEIGHTS
from diagnostics import resources
from harness import save, worker
from membench.fixtures import canonical, fingerprint, iso, public
from membench.runner import strict_json
from membench.trace import contains
from receipts import load_records, require
from recheck import transition

MODES = {"repeat": BASE, "alternate": ALT}
MAIN = ("disagree", "correction")
ARMS = ("returned", "valid_first", "valid_only", "received", "guarded")


def schedule(mode):
    episodes = corpus()
    if mode == "alternate":
        return episodes
    require(mode == "repeat", "Unknown check")
    first = {}
    return [e for e in episodes if first.setdefault(e["family"], e["name"]) == e["name"]
            and e["variant"] in MAIN]


def design(mode):
    episodes = schedule(mode)
    spec = study.design(episodes)
    spec.update(experiment="attribution-writer", mode=mode, model=MODES[mode], reader_calls=0,
                weights_sha256=WEIGHTS[MODES[mode]], controller="writer_check/1")
    return spec


def collect(ep, exchange, model, folder):
    """The worker sees the same public packets as in the ordinary study, without reader calls."""
    for q in ep["ops"]:
        op = public(q)
        prefix = f"graphiti/{ep['name']}/{ep['variant']}/{op['id']}"
        model.phase = prefix + "/" + op["op"]
        first = len(model.calls)
        at = time.monotonic()
        record = exchange(op)
        save(folder / "graphiti.jsonl", dict(story=ep["name"], variant=ep["variant"], op=op["op"],
             seconds=round(time.monotonic() - at, 4), calls=[first, len(model.calls)], **record))


@contextmanager
def launch(runtime, alt, folder, model):
    host.check_assets(runtime)
    root = (runtime / "assets" if model == BASE else alt)
    path = root / (model + ".gguf")
    require(host.digest(path) == WEIGHTS[model], "Unexpected model digest")
    with tempfile.TemporaryDirectory(prefix="mb-write-") as td:
        scratch = Path(td)
        for name in ("llama-b13360", host.E5):
            (scratch / name).symlink_to(runtime / "assets" / name, target_is_directory=True)
        (scratch / path.name).symlink_to(path)
        client = host.Qwen(runtime, scratch, folder)
        client.assets = scratch
        old = host.MODEL
        try:
            host.MODEL = model
            with client.running() as config:
                require(config["model"] == model, "Wrong model alias")
                yield client, config
        finally:
            host.MODEL = old


def run(args, mode, folder, reference):
    spec = design(mode)
    spec["runtime_sha256"] = host.digest(args.runtime / "assets/llama-b13360/llama-server")
    for k in ("layers", "runtime_sha256", "worker_sha256", "engines"):
        require(spec[k] == reference["inputs"][k], "Changed primary configuration " + k)
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    (folder / "run.json").write_text(canonical(spec) + "\n", encoding="utf-8")
    with launch(args.runtime, args.alt_dir, folder, spec["model"]) as (model, config):
        count = 0
        for family, cases in groupby(schedule(mode), key=lambda e: e["family"]):
            logs = folder / family
            logs.mkdir(mode=0o700)
            env = argparse.Namespace(out=logs, runtime=args.runtime)
            with worker(env, "graphiti", config) as exchange:
                for e in cases:
                    collect(e, exchange, model, folder)
                    count += 1
                    print(mode, count, e["name"], e["variant"], len(model.calls), "calls", flush=True)
    (folder / "finished").write_text(str(len(model.calls)) + "\n", encoding="utf-8")
    print(mode, "model stopped", flush=True)


def validate_hits(items, sources):
    for hit in items:
        require(set(hit) == {"unit","text","kind","sources","unmapped","valid_at","invalid_at","expired_at"},
                "Missing or unexpected edge field")
        require(set(hit["sources"]) <= set(sources) and hit["sources"] == sorted(set(hit["sources"])),
                "Unscoped source")
        require(isinstance(hit["unmapped"], int) and hit["unmapped"] >= 0, "Invalid missing reference count")
        for k in ("valid_at", "invalid_at", "expired_at"):
            if hit[k] is not None:
                iso(hit[k])


def replay(episodes, rows, calls):
    require([c["id"] for c in calls] == list(range(1, len(calls) + 1)), "Bad call sequence")
    i = next_call = 0
    packets = []
    for ep in episodes:
        records = rows[i:i + len(ep["ops"])]
        sources = []
        require(len(records) == len(ep["ops"]), "Incomplete episode")
        for q, r in zip(ep["ops"], records, strict=True):
            kind = q["op"]
            require([r["story"], r["variant"], r["op"], r["id"]] ==
                    [ep["name"], ep["variant"], kind, q["id"]], "Operation mismatch")
            require("answers" not in r and "error" not in r, "Unexpected response")
            first, following = r["calls"]
            require(first == next_call and first <= following <= len(calls), "Missing call or overlap")
            next_call = following
            prefix = f"graphiti/{ep['name']}/{ep['variant']}/{q['id']}/{kind}"
            for c in calls[first:following]:
                require(c["phase"] == prefix, "Incorrect write phase")
            if kind == "reset":
                require(r["ready"] is True, "Worker not ready")
            elif kind == "put":
                sources.append(q["id"])
                validate_hits(r["snapshot"], sources)
                require(len({h["unit"] for h in r["snapshot"]}) == len(r["snapshot"]), "Duplicate snapshot unit")
            elif kind == "query":
                require(r["scope"] == sources and len(r["hits"]) <= 10, "Wrong scope or search budget")
                validate_hits(r["hits"], sources)
            else:
                raise ValueError("Unknown operation")
        packets.append((ep, records))
        i += len(records)
    require(i == len(rows) and next_call == len(calls), "Extra record or call")
    return packets


def normalized(items, ranked=False):
    """Compare graph content without UUIDs, transaction timestamps or incidental snapshot order."""
    fields = ("text","kind","sources","unmapped","valid_at","invalid_at")
    parts = [canonical({k: h[k] for k in fields}) for h in items]
    return fingerprint(parts if ranked else sorted(parts))


def diagnostics(ep, records):
    t = transition(ep, records)
    qrows = {}
    for q, r, docs, gold, layers in study.evidence(ep, records):
        position = ep["groups"][q["id"]]
        claim, = gold["claims"]
        source, = claim["proofs"][0]
        value = claim["value"]
        supports = {k: study.support(layers[k], gold, docs) for k in ARMS}
        removed = {k: v and not supports["valid_only"][k] for k, v in supports["returned"].items()}
        extra = {}
        for arm in ("returned", "valid_only"):
            hits = layers[arm][-1]
            extra[arm] = dict(n=len(hits), any_link=any(source in h["sources"] for h in hits),
                              any_value=any(contains(h["text"], value) for h in hits),
                              missing_links=sum(bool(h["unmapped"]) or not h["sources"] for h in hits))
        qrows[position] = dict(id=q["id"], support=supports, lost=removed, pieces=extra,
                               multiset=normalized(r["hits"]), ranked=normalized(r["hits"], True))
    return dict(story=ep["name"], branch=ep["variant"], topic=ep["family"], transition=t, queries=qrows,
                second_state=normalized(records[2]["snapshot"]))


def tabulate(items):
    stats = dict(n=len(items))
    for k in ("mapped", "initially_valid", "explicit", "closed", "explicit_closed", "equivalents",
              "disappeared", "broad", "strict"):
        stats[k] = sum(bool(it["transition"][k]) for it in items)
    for position in ("early", "late"):
        qr = [r["queries"][position] for r in items]
        values = {key: dict(before=sum(r["support"]["returned"][key] for r in qr),
                            lost=sum(r["lost"][key] for r in qr))
                  for key in ("direct", "attributed", "either")}
        values["support"] = {a: sum(q["support"][a]["direct"] for q in qr) for a in ARMS}
        for arm in ("returned", "valid_only"):
            values[arm] = {k: sum(q["pieces"][arm][k] for q in qr)
                           for k in ("any_link", "any_value", "missing_links")}
        stats[position] = values
    return stats


def cross(a, b):
    require(a.keys() == b.keys(), "Unpaired cases")
    labels = ("neither", "second_only", "first_only", "both")
    out = {k: [] for k in labels}
    for key in sorted(a):
        out[labels[int(a[key]) * 2 + int(b[key])]].append(key)
    return out


def summarize(rows):
    by_story = defaultdict(dict)
    for r in rows:
        require(r["branch"] not in by_story[r["story"]], "Repeated branch")
        by_story[r["story"]][r["branch"]] = r
    branches = sorted({r["branch"] for r in rows})
    paired = {story: data for story, data in by_story.items() if set(MAIN) <= set(data)}
    joint = {a: cross(*[{s: v[k]["queries"]["late"]["support"][a]["direct"]
                         for s, v in paired.items()} for k in MAIN]) for a in ARMS}
    transitions = {a: cross(*[{s: v[k]["transition"][a] for s, v in paired.items()} for k in MAIN])
                   for a in ("broad", "strict")}
    topics = sorted({r["topic"] for r in rows})
    return dict(branches={k: tabulate([r for r in rows if r["branch"] == k]) for k in branches},
                joint=joint, transitions=transitions, stories=len(by_story), paired=len(paired),
                identical_first=sum(len({r["transition"]["first_state"] for r in d.values()}) == 1
                                    for d in by_story.values() if set(d) == set(branches)),
                topics={t: tabulate([r for r in rows if r["topic"] == t and r["branch"] == "disagree"])
                        for t in topics})


def analyze(folder):
    spec = strict_json((folder / "run.json").read_text("utf-8"))
    expected = design(spec["mode"])
    require(set(spec) - {"collection"} == set(expected) | {"runtime_sha256"}, "Unexpected configuration")
    require(all(spec[k] == v for k, v in expected.items()), "Writer specification drift")
    calls = load_records(folder, "calls")
    require(int((folder / "finished").read_text()) == len(calls), "Missing calls")
    rows = load_records(folder, "graphiti")
    planned = schedule(spec["mode"])
    retained = attempts.observed(spec, planned, calls)
    packets = replay(retained, rows, calls)
    data = [diagnostics(e, r) for e, r in packets]
    out = dict(inputs=spec, partial=False, calls=len(calls), resources=resources("graphiti", packets, calls),
               errors=sum("error" in c for c in calls), rows=data, summary=summarize(data),
               planned=len(planned), completed=len(retained), failed=attempts.missing(spec))
    return out, packets, calls


def compare(main, other, scheduled=None):
    by_key = {(r["story"], r["branch"]): r for r in main}
    arms = (sorted({e["variant"] for e in scheduled}) if scheduled is not None else
            sorted({r["branch"] for r in other}))
    results = {}
    for branch in arms:
        rows = [r for r in other if r["branch"] == branch]
        pairs = [(by_key[(r["story"], branch)], r) for r in rows if (r["story"],branch) in by_key]
        names = ({e["name"] for e in scheduled if e["variant"] == branch}
                 if scheduled is not None else {r["story"] for r in rows})

        def cells(extract):
            return cross(*[{pair[i]["story"]: extract(pair[i]) for pair in pairs} for i in (0, 1)])

        change = dict(n=len(pairs), scheduled=len(names),
                      missing_primary=sorted(s for s in names if (s,branch) not in by_key),
                      missing_second=sorted(names - {r["story"] for r in rows}),
                      strict=cells(lambda r: r["transition"]["strict"]),
                      broad=cells(lambda r: r["transition"]["broad"]),
                      different_first=[a["story"] for a, b in pairs if
                                       a["transition"]["first_state"] != b["transition"]["first_state"]],
                      different_second=[a["story"] for a, b in pairs if a["second_state"] != b["second_state"]])
        for position in ("early", "late"):
            queries = [(a["queries"][position],b["queries"][position]) for a, b in pairs]
            change[position] = dict(
                lost=cells(lambda r: r["queries"][position]["lost"]["direct"]),
                returned=cells(lambda r: r["queries"][position]["support"]["returned"]["direct"]),
                retained=cells(lambda r: r["queries"][position]["support"]["valid_only"]["direct"]),
                changed_candidates=sum(a["multiset"] != b["multiset"] for a,b in queries),
                changed_order_only=sum(a["multiset"] == b["multiset"] and a["ranked"] != b["ranked"]
                                       for a,b in queries))
        results[branch] = change
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--alt-dir", type=Path)
    parser.add_argument("--study", type=Path, default=HERE.parent / "reports/study")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--bundle", type=Path)
    parser.add_argument("--stop-at")
    parser.add_argument("--modes", nargs="+", choices=tuple(MODES), default=list(MODES))
    parser.add_argument("--plan", action="store_true")
    args = parser.parse_args()
    if args.plan:
        for k in args.modes:
            print(k, len(schedule(k)), design(k)["episode_sha256"])
        return
    if args.runtime:
        if not args.out or ("alternate" in args.modes and not args.alt_dir):
            parser.error("Use fresh --out and --alt-dir for the alternative writer")
        args.runtime = args.runtime.resolve(strict=True)
        if args.alt_dir:
            args.alt_dir = args.alt_dir.resolve(strict=True)
        study.stop_at(args.stop_at)
        sys.addaudithook(host.loopback_only)
    reference, packets, _ = study.analyze(args.study)
    journal.verify(args.study, reference)
    main_rows = [diagnostics(e, r) for e, r in packets]
    for stage in args.modes:
        folder = (args.out or HERE.parent / "reports/writers") / stage
        if args.runtime:
            run(args, stage, folder, reference)
        result, _, _ = analyze(folder)
        require(result["inputs"]["mode"] == stage and result["inputs"]["runtime_sha256"] ==
                reference["inputs"]["runtime_sha256"], "Different runtime or mode")
        comparison = compare(main_rows, result["rows"], schedule(stage))
        if args.bundle:
            destination = args.bundle / stage
            journal.bundle(folder, destination, result, replay=analyze)
            payload = journal.safe_payload(canonical(comparison) + "\n")
            (destination / "comparison.json").write_bytes(payload)
        if (folder / "checksums.json").exists():
            journal.verify(folder, result)
            recorded = strict_json((folder / "comparison.json").read_text("utf-8"))
            require(recorded == comparison, "Different writer comparison")
        print(stage, "calls", result["calls"], "late disagreement",
              result["summary"]["branches"]["disagree"]["late"]["direct"],
              {k: len(v) for k, v in comparison["disagree"]["late"]["lost"].items()}, flush=True)


if __name__ == "__main__":
    main()
