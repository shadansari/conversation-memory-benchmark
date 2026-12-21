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
LABELS["messages"] = {"required_source": (*(f"M{i}" for i in range(1,9)), "multiple", "none", "uncertain"),
                      "wording": LABELS["key"]["wording"]}
LABELS["support"] = LABELS["evidence"]
FIELDS["messages"] = ["transcript","question","asked_at","zone"]
FIELDS["support"] = ["question","first_message","statements"]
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


def history_questions():
    """All named peer/self questions and the paired peer question about the latest submission."""
    import crowded
    items = {}
    for ep in crowded.corpus():
        if ep["variant"] not in ("correction","disagree"):
            continue
        ops = ep["ops"]
        docs = ops[1:9]
        sources = {d["id"]:"M"+str(i) for i,d in enumerate(docs,1)}
        require(len(sources)==8 and [d["at"] for d in docs]==sorted(d["at"] for d in docs),
                "Unexpected message count or order")
        transcript = "\n".join(message(d) for d in docs)
        gold = keys(ep)
        for q in ops[9:]:
            goal = ep["groups"][q["id"]]
            if goal=="any" and ep["variant"]=="correction":
                continue
            content = dict(transcript=transcript,question=q["text"],asked_at=q["at"],zone=ops[0]["zone"])
            reference, = gold[q["id"]]["claims"]
            (source,), = reference["proofs"]
            insert(items,content,dict(story=ep["name"],branch=ep["variant"],goal=goal,query=q["id"],
                                      expected=sources[source],value=reference["value"]))
    require(len(items)==48 and all(len(row["links"])==1 for row in items.values()),"Changed question set")
    return items


def history_evidence(root):
    """Blind the two five-note sets. The reference report need not have arrived first."""
    import crowded
    stats,packets,_ = crowded.analyze(root/"crowded")
    analyze.verify(root/"crowded",stats)
    items = {}
    for ep,journal in packets:
        if ep["variant"]!="disagree":
            continue
        for q,_,docs,gold,views in crowded.evidence(ep,journal):
            if ep["groups"][q["id"]]!="named":
                continue
            claim, = gold["claims"]
            (source,), = claim["proofs"]
            require(ep["ops"][ep["earlier"]]["id"]==source,"Changed reference")
            labels = {k:("reference" if k==source else "M"+str(i))+" / "+doc["author"]
                      for i,(k,doc) in enumerate(docs.items(),1)}
            for p in ("returned","valid_first"):
                hits = views[p][-1]
                require(len(hits)==5,"Missing evidence")
                facts = sorted((describe(h,labels),h["unit"]) for h in hits)
                text = "\n".join(f"{i}. {line}" for i,(line,_) in enumerate(facts,1))
                content = dict(question=q["text"],first_message=message(docs[source]),statements=text)
                insert(items,content,dict(story=ep["name"],branch="disagree",view=p,
                    units=[u for _,u in facts],
                    original_literal=any(source in h["sources"] and contains(h["text"],claim["value"])
                                         for h in hits)))
    require(sum(len(v["links"]) for v in items.values())==32,"Missing evidence pair")
    return items


def assignment_task(scope,task):
    if scope!="crowded":
        return task
    require(task in ("key","evidence"),"The eight-report audit covers questions and evidence")
    return {"key":"messages","evidence":"support"}[task]


def material(root, task, scope):
    if scope=="crowded":
        task = assignment_task(scope,task)
        return history_questions() if task=="messages" else history_evidence(root)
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
        if task in ("key","messages"):
            targets = {v["expected"] for v in originals[code]["links"]}
            require(len(targets) == 1, "Different keys for identical public inputs")
            agrees = response["required_source"] in targets
            counts["matches" if agrees else "other"] += 1
            if not agrees or response["wording"] != "clear":
                pending.append(code)
        elif task in ("evidence","support") and response["meaning"] == "absent" and response["first_source"] == "yes":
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
            if task=="messages":
                tag = link["branch"]+"_"+link["goal"]
            else:
                tag = link["branch"] if task == "key" else link["view"]
            require(tag not in group,"Repeated condition for a situation")
            group[tag] = code,ratings[code],link
    if task in ("key","messages"):
        expected = ({"disagree","correction"} if task=="key" else
                    {"disagree_named","disagree_any","correction_named"})
        require(all(set(v)==expected for v in sets.values()),"Missing question")
        matched = [s for s,v in sets.items() if all(r["required_source"] == m["expected"]
                                                   for _,r,m in v.values())]
        clear = [s for s in matched if all(r["wording"]=="clear" for _,r,_ in sets[s].values())]
        if task=="messages":
            return dict(observed=len(sets),three_match=sorted(matched),three_match_and_clear=sorted(clear),
                        review=sorted(set(sets)-set(clear)))
        return dict(observed=len(sets),both_match=sorted(matched),both_match_and_clear=sorted(clear),
                    review=sorted(set(sets)-set(clear)))
    bins = {a:{b:[] for b in LABELS[task]["first_source"]} for a in LABELS[task]["first_source"]}
    agreement = {k:[] for k in ("both_loss","reviewer_only_loss","literal_only_loss","neither_loss","unresolved")}
    reuse = 0
    for s,v in sorted(sets.items()):
        after = "valid_first" if task=="support" else "valid_only"
        require(set(v) == {"returned",after},"Missing second evidence set")
        (i,a,x),(j,b,y) = v["returned"],v[after]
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
    cli.add_argument("--task", choices=("key","evidence","reply"), required=True)
    cli.add_argument("--scope", choices=(*SOURCES,"crowded"), required=True)
    cli.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    actions = cli.add_mutually_exclusive_group(required=True)
    actions.add_argument("--out", type=Path)
    actions.add_argument("--compare", nargs=2, type=Path, metavar=("FORM_A", "FORM_B"))
    args = cli.parse_args()
    originals = material(args.reports, args.task, args.scope)
    task = assignment_task(args.scope,args.task)
    if args.out:
        export(args.out, task, originals)
    else:
        print(json.dumps(compare(task, args.compare, originals, focus=args.scope in ("focus","crowded")), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
