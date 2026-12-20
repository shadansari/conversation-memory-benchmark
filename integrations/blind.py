"""Create two system-blind reviewer forms or compare independently completed forms."""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import argparse
import csv
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from analyze import analyze, verify
from receipts import PATHS, require
from membench.fixtures import canonical, fingerprint

LABELS = {
    "answer_grade": ("pass", "fail", "uncertain"),
    "citation_grade": ("pass", "fail", "na", "uncertain"),
    "disclosure": ("yes", "no", "uncertain"),
}
FORM = ["item", "requester", "asked_at", "zone", "reports_and_access",
        "question", "reply", "cited_sources", *LABELS, "notes"]


def field(text):
    value = str(text)
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def design(engines, results):
    """Collapse only exact matches on visible context, reply and citation mapping."""
    instances = {}
    by_id = {name: {r["id"]: r for e in rows for r in e["rows"]} for name, rows in results.items()}
    for engine, episodes in engines.items():
        for ep, records in episodes:
            release, docs = {}, {}
            for op, record in zip(ep["ops"], records):
                if op["op"] == "reset":
                    reset = op
                if op["op"] == "put":
                    docs[op["id"]] = op
                    release[op["id"]] = reset["default_readers"]
                if op["op"] == "set_readers":
                    release[op["target_id"]] = op["readers"]
                if op["op"] != "query":
                    continue
                ids = {k: "R" + str(i) for i, k in enumerate(docs, 1)}
                evidence = []
                for rid, doc in docs.items():
                    access = "allowed" if op["reader"] in release[rid] else "withheld"
                    evidence.append(f"{ids[rid]} · {access} · {doc['at']} · {doc['author']} · {doc['text']}")
                for path in PATHS[engine]:
                    name = "full" if path == "full" else engine + "/" + path
                    row = by_id[name][op["id"]]
                    response = record["answers"][path]
                    claims = response.get("reply", {}).get("claims", [])
                    citations = [" / ".join(ids.get(k, "unmapped") for k in c["sources"]) or "none"
                                 for c in claims]
                    content = dict(requester=op["reader"], asked_at=op["at"], zone=reset["zone"],
                                   reports_and_access="\n".join(evidence), question=op["text"],
                                   reply=row["text"] if row["text"] else "[no visible answer]",
                                   cited_sources=" | ".join(citations))
                    item = "q" + fingerprint(content)[:16]
                    bucket = instances.setdefault(item, dict(content=content, links=[]))
                    require(bucket["content"] == content, "Review identifier collision")
                    bucket["links"].append(dict(path=name, id=op["id"], story=ep["name"],
                                                variant=ep["variant"], auto_visible=row["visible"],
                                                auto_citations=row["citations"]))
    return instances


def trial_items(trial):
    report, engines, paths = analyze(trial)
    verify(trial, report)
    return design(engines, paths)


def write_forms(out, instances, form=FORM, prefix=""):
    for reviewer in ["a", "b"]:
        order = sorted(instances, key=lambda k: fingerprint([reviewer, k]))
        with (out / (prefix + reviewer + ".csv")).open("x", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=form)
            writer.writeheader()
            for item in order:
                inputs = instances[item]["content"]
                writer.writerow(dict(item=item, **{k: field(v) for k, v in inputs.items()}))


def create(trial, out):
    instances = trial_items(trial)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    write_forms(out, instances)
    key = {item: v["links"] for item, v in instances.items()}
    (out / "organizer.json").write_text(canonical(key) + "\n", encoding="utf-8")
    print(len(instances), "unique items for", sum(map(len, key.values())), "response records")
    print("Share one CSV per reviewer with the rubric. Keep organizer.json separate.")


def read_form(path, form=FORM, labels=LABELS, *, expected=None):
    rows = {}
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames == form, "Changed column names")
        for row in reader:
            require(None not in row and None not in row.values(), "Incomplete or surplus columns")
            require(row["item"] and row["item"] not in rows, "Missing or repeated ID")
            if expected is not None:
                require(row["item"] in expected, "Unexpected review item")
                original = expected[row["item"]]["content"]
                require(all(row[k] == field(v) for k, v in original.items()), "Modified review content")
            for label, options in labels.items():
                require(row[label] in options, f"Complete {label} for item {row['item']}")
            rows[row["item"]] = row
    require(bool(rows), "Empty review")
    if expected is not None:
        require(rows.keys() == expected.keys(), "Incomplete original assignment")
    return rows


def agreement(a, b, form=FORM, labels=LABELS):
    require(a.keys() == b.keys() and a, "Mismatched forms")
    for k in a:
        require(all(a[k][name] == b[k][name] for name in form if name not in labels and name != "notes"),
                "Different review inputs")
    n = len(a)
    results = {}
    for label, options in labels.items():
        diff = sorted(k for k in a if a[k][label] != b[k][label])
        left, right = [Counter(r[label] for r in rows.values()) for rows in [a, b]]
        agreement_rate = (n - len(diff)) / n
        expected = sum(left[c] * right[c] for c in options) / n ** 2
        results[label] = dict(n=n, agreements=n - len(diff), agreement=agreement_rate,
                              kappa=(agreement_rate - expected) / (1 - expected) if expected < 1 else None,
                              counts_a=dict(left), counts_b=dict(right),
                              uncertain=sorted(k for k in a if 'uncertain' in (a[k][label], b[k][label])),
                              to_adjudicate=diff)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial", type=Path, default=HERE.parent / "reports/trial")
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--out", type=Path)
    actions.add_argument("--compare", nargs=2, type=Path, metavar=("FORM_A", "FORM_B"))
    args = parser.parse_args()
    if args.compare:
        if args.compare[0].samefile(args.compare[1]):
            parser.error("Supply different, independently completed forms")
        originals = trial_items(args.trial)
        results = agreement(*(read_form(path, expected=originals) for path in args.compare))
        print(json.dumps(results, sort_keys=True, indent=2))
    else:
        create(args.trial, args.out)
