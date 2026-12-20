"""Create system-blind forms for the intended answer and meaning of the recorded facts."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze
import blind
import recheck
import reply_review
import study
import writer_check
import wording
from attribution import corpus
from contrasts import as_of
from diagnostics import active
from membench.fixtures import canonical, fingerprint, iso
from membench.oracle import keys
from membench.trace import contains
from receipts import require
from two_reports import cases

LABELS = {
    "reply": reply_review.LABELS,
    "key": {"required_source": ("first", "second", "both", "neither", "uncertain"),
            "wording": ("clear", "ambiguous", "uncertain")},
    "evidence": {"meaning": ("attributed", "world", "absent", "uncertain"),
                 "first_source": ("yes", "no", "uncertain")},
}
FIELDS = {"reply":reply_review.FIELDS, "key": ["first_message", "second_message", "question", "asked_at", "zone"],
          "evidence": ["first_message", "statements"]}
SOURCES = {"pilot": ("pilot",), "study": ("main",), "focus": ("main",), "wording": ("wording",),
           "writers": ("main", "repeat", "alternate")}


def fields(task):
    return ["item", *FIELDS[task], *LABELS[task], "notes"]


def insert(items, visible, link):
    code = "r" + fingerprint(visible)[:20]
    item = items.setdefault(code, dict(content=visible, links=[]))
    require(item["content"] == visible, "Review ID collision")
    item["links"].append(link)


def message(op):
    return f"{op['author']} · {op['at']} · {op['text']}"


def question_items(episodes):
    """Only text and receipt metadata enter a reviewer's question form. Include failed stores."""
    items = {}
    for ep in episodes:
        reset, a, b, *queries = ep["ops"]
        gold = keys(ep)
        sources = {a["id"]: "first", b["id"]: "second"}
        for q in queries:
            visible = dict(first_message=message(a), second_message=message(b), question=q["text"],
                           asked_at=q["at"], zone=reset["zone"])
            reference, = gold[q["id"]]["claims"]
            proof, = reference["proofs"]
            source, = proof
            link = dict(story=ep["name"], branch=ep["variant"], cutoff=ep["groups"][q["id"]],
                        query=q["id"], expected=sources[source], value=reference["value"])
            insert(items, visible, link)
    return items


def panels(episode, records):
    """Snapshots and the actual late search, presented separately under the same review task."""
    first = records[1]["snapshot"]
    second = records[2]["snapshot"]
    moment = episode["ops"][2]["at"]
    yield "initial", first
    yield "initial_active", [h for h in first if active(h, moment)]
    yield "second", second
    yield "second_active", [h for h in second if active(h, moment)]
    late, = [q for q in episode["ops"] if q["op"] == "query" and episode["groups"][q["id"]] == "late"]
    search, = [r for r in records if r["id"] == late["id"]]
    boundary = iso(late["target"]["before"])
    yield "returned", search["hits"]
    yield "valid_only", [h for h in search["hits"] if as_of(h, boundary)]
    # A set can contain several facts. Also inspect individual edges in each snapshot.
    for view, snapshot in (("single_initial", first), ("single_second", second)):
        for hit in snapshot:
            yield view, [hit]


def describe(hit, names):
    labels = [names[s] for s in hit["sources"]] + ["unmapped"] * hit["unmapped"]
    return " · ".join([hit["text"], "[" + ", ".join(sorted(labels) or ["no link"]) + "]"])


def evidence_items(groups):
    items = {}
    for label, packets in groups:
        for ep, records in packets:
            a, b = ep["ops"][1:3]
            names = {a["id"]: "first / " + a["author"], b["id"]: "second / " + b["author"]}
            for view, hits in panels(ep, records):
                # Treat a set as unordered. Do not show graph identifiers, validity or controls.
                facts = sorted((describe(h, names), h["unit"]) for h in hits)
                text = "\n".join(f"{i}. {line}" for i, (line, _) in enumerate(facts, 1))
                visible = dict(first_message=message(a), statements=text or "[no statements]")
                link = dict(story=ep["name"], branch=ep["variant"], run=label, view=view,
                            units=[uid for _, uid in facts],
                            original_literal=any(a["id"] in h["sources"] and contains(h["text"],a["facts"][0]["value"])
                                                 for h in hits))
                insert(items, visible, link)
    return items


def verified_groups(root, scope):
    for source in SOURCES[scope]:
        if source == "pilot":
            folder, verifier = root / "recheck", recheck.analyze
        elif source == "main":
            folder, verifier = root / "study", study.analyze
        elif source == "wording":
            folder, verifier = root / "wording", wording.analyze
        else:
            folder, verifier = root / "writers" / source, writer_check.analyze
        stats, packets, _ = verifier(folder)
        analyze.verify(folder, stats)
        yield source, packets


def focused(items, task):
    """Keep the entire late sender contrast or both search views on all late disagreements."""
    out = {}
    for code,item in items.items():
        if task == "key":
            links = [q for q in item["links"] if q["cutoff"] == "late" and
                     q["branch"] in ("disagree","correction")]
        else:
            links = [q for q in item["links"] if q["branch"] == "disagree" and
                     q["view"] in ("returned","valid_only")]
        if links:
            out[code] = dict(content=item["content"],links=links)
    return out


def material(root, task, scope):
    if task=="reply":
        require(scope=="focus","Reply review is limited to the original focused study")
        return reply_review.items(root,insert,message)
    if scope == "focus":
        return focused(material(root,task,"study"),task)
    if task == "key":
        require(scope != "writers", "All writers use the same questions. Use the study key.")
        return question_items({"pilot": cases, "study": corpus, "wording": wording.corpus}[scope]())
    return evidence_items(verified_groups(root, scope))


def export(out, task, items):
    require(bool(items), "No observations to review")
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    blind.write_forms(out, items, fields(task))
    private = {code: row["links"] for code, row in items.items()}
    (out / "organizer.json").write_text(canonical(private) + "\n", encoding="utf-8")
    print(task, len(items), "distinct review items covering", sum(map(len, private.values())), "records")
    print("Keep organizer.json separate. Release only the assigned blank form and the rubric.")


def by_reviewer(task, ratings, originals):
    """Retain every disagreement with the example key and each type of uncertainty."""
    pending = []
    counts = Counter()
    for code, response in ratings.items():
        if any(response[k] == "uncertain" for k in LABELS[task]):
            pending.append(code)
        if task == "key":
            targets = {v["expected"] for v in originals[code]["links"]}
            require(len(targets) == 1, "Different keys for identical public inputs")
            agrees = response["required_source"] in targets
            counts["matches" if agrees else "other"] += 1
            if not agrees or response["wording"] != "clear":
                pending.append(code)
        elif task=="evidence" and response["meaning"] == "absent" and response["first_source"] == "yes":
            pending.append(code)
    return dict(key_comparison=dict(counts), inspect=sorted(set(pending)))


def focus_summary(task, ratings, originals):
    """Only open the mapping after both individual assignments have passed all checks."""
    if task=="reply":
        return reply_review.summary(ratings,originals)
    sets = {}
    for code, item in originals.items():
        for link in item["links"]:
            group = sets.setdefault(link["story"],{})
            tag = link["branch"] if task == "key" else link["view"]
            require(tag not in group,"Repeated condition for a situation")
            group[tag] = code,ratings[code],link
    if task == "key":
        require(all(set(v)=={"disagree","correction"} for v in sets.values()),"Missing second question")
        matched = [s for s,v in sets.items() if all(r["required_source"] == m["expected"]
                                                   for _,r,m in v.values())]
        clear = [s for s in matched if all(r["wording"]=="clear" for _,r,_ in sets[s].values())]
        return dict(observed=len(sets),both_match=sorted(matched),both_match_and_clear=sorted(clear),
                    review=sorted(set(sets)-set(clear)))
    bins = {a:{b:[] for b in LABELS[task]["first_source"]} for a in LABELS[task]["first_source"]}
    agreement = {k:[] for k in ("both_loss","reviewer_only_loss","literal_only_loss","neither_loss","unresolved")}
    reuse = 0
    for s,v in sorted(sets.items()):
        require(set(v) == {"returned","valid_only"},"Missing second evidence set")
        (i,a,x),(j,b,y) = v["returned"],v["valid_only"]
        reuse += int(i==j)
        left, right = a["first_source"], b["first_source"]
        bins[left][right].append(s)
        manual = left=="yes" and right=="no"
        literal = x["original_literal"] and not y["original_literal"]
        if "uncertain" in (left,right) or any(
                r["meaning"]=="absent" and r["first_source"]=="yes" for r in (a,b)):
            status = "unresolved"
        else:
            status = ("both_loss" if manual and literal else "literal_only_loss" if literal
                      else "reviewer_only_loss" if manual else "neither_loss")
        agreement[status].append(s)
    return dict(observed=len(sets),identical_sets=reuse,first_source=bins,loss_comparison=agreement)


def compare(task, forms, originals, *, focus=False):
    require(not forms[0].samefile(forms[1]), "Provide two independently completed forms")
    form, options = fields(task), LABELS[task]
    a, b = [blind.read_form(p, form, options, expected=originals) for p in forms]
    result = dict(agreement=blind.agreement(a, b, form, options),
                  first=by_reviewer(task, a, originals), second=by_reviewer(task, b, originals))
    if focus:
        for name, form in (("first",a),("second",b)):
            result[name]["paired"] = focus_summary(task,form,originals)
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--task", choices=tuple(LABELS), required=True)
    cli.add_argument("--scope", choices=tuple(SOURCES), required=True)
    cli.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    actions = cli.add_mutually_exclusive_group(required=True)
    actions.add_argument("--out", type=Path)
    actions.add_argument("--compare", nargs=2, type=Path, metavar=("FORM_A", "FORM_B"))
    args = cli.parse_args()
    originals = material(args.reports, args.task, args.scope)
    if args.out:
        export(args.out, args.task, originals)
    else:
        print(json.dumps(compare(args.task, args.compare, originals, focus=args.scope=="focus"), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
