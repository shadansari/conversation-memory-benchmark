"""Analyze matched answers, proofs, wording and early invariance on fixed evidence."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze as journal
import crossread
import evidence_path
import reader_audit
import writer_check
from attribution import POLICIES
from membench.fixtures import canonical, fingerprint
from membench.runner import strict_json
from membench.scoring import assess, norm
from receipts import load_records, require

CORE = ("disagree", "correction")
TIMES = ("early", "late")
EXPERIMENTS = ("pilot", "study", "wording")


def record(ep, r, result, prompt):
    """Recover scores from exactly the reply used, retaining explicit naming separately."""
    first, second = ep["ops"][1:3]
    query = next(q for q in ep["ops"] if q["id"] == r["id"])
    require(query["op"] == "query" and ep["groups"][r["id"]] == r["cutoff"], "Mismatched question")
    key, docs = prompt["gold"], prompt["docs"]
    response = result.get("reply", {"error":"unparseable"})
    grade = assess(response, key, docs)
    require((grade["visible"], grade["citations"]) == (r["visible"], r["proof"]), "Different verdict")
    claims = response.get("claims", []) if grade["status"] == "scored" else []
    values = {norm(c["value"]) for c in claims}
    a, b = [norm(op["facts"][0]["value"]) for op in (first,second)]
    cited = reader_audit.joint_grade([r])
    named = bool(cited and len(claims) == 1 and norm(claims[0]["speaker"]) == norm(first["author"]))
    return dict(call=r["call"], prompt=prompt["token"], visible=r["visible"], proof=r["proof"],
                rendered=grade["text"], cited=cited, named=named, format=reader_audit.format_status(result),
                old=a in values, new=b in values, both=a != b and {a,b} <= values,
                missing_source=grade["visible"] is True and grade["citations"] is not True)


def read(root, phase, model, plan, jobs, binary):
    folder = root / ("readers-" + phase) / model
    planned = None if phase == "pilot" else plan
    stats = crossread.analyze(jobs, crossread.MODELS[model], folder, binary, planned)
    crossread.policies.verify(folder, stats)
    answers = load_records(folder, "answers")
    episodes = {(e["name"],e["variant"]):e for e in plan}
    section = "feasibility" if phase == "pilot" else "matched"
    cells = {}
    for r in stats["rows"]:
        if r["section"] == section:
            k = r["story"], r["branch"], r["cutoff"], r["policy"]
            require(k not in cells, "Repeated question")
            n = r["call"] - 1
            cells[k] = record(episodes[k[:2]], r, answers[n]["result"], jobs[n])
    require(len(cells) == stats["sections"][section]["overall"]["returned"]["n"] * len(POLICIES),
            "Different reader coverage")
    return cells, stats["sections"][section]


def group_pass(items, field="cited"):
    if any(r[field] is False for r in items):
        return False
    return True if all(r[field] is True for r in items) else None


def rollup(cells, keys_, policy, field="cited"):
    rows = {}
    for s, tests in keys_.items():
        if all((s, b, t, policy) in cells for b,t in tests):
            rows[s] = group_pass([cells[s,b,t,policy] for b,t in tests], field)
    return rows


def groups(planned):
    assignments = defaultdict(list)
    for ep in planned:
        assignments[ep["name"]].append(ep["variant"])
    return {tag:{s:[(b,t) for b in (CORE if tag == "pair" else branches)
                    for t in (TIMES if tag == "all" else ["early" if tag == "early" else "late"])]
                 for s,branches in assignments.items()} for tag in ("pair", "early", "late", "all")}


def count_group(scores, same_first):
    return dict(observed=len(scores), passed=sorted(k for k,v in scores.items() if v is True),
                open=sorted(k for k,v in scores.items() if v is None),
                same_first_pass=sum(v is True and k in same_first for k,v in scores.items()))


def treatment(group):
    return dict(n=len(group), visible=sum(c["visible"] is True for c in group),
                cited=sum(c["cited"] is True for c in group), named=sum(c["named"] for c in group),
                ungraded=sum(c["visible"] is None for c in group),
                visible_without_proof=sum(c["missing_source"] for c in group),
                mentions_first=sum(c["old"] for c in group), mentions_second=sum(c["new"] for c in group),
                both_values=sum(c["both"] for c in group))


def early_variation(cells, policy, complete, same_first, layout):
    out = defaultdict(list)
    for s in sorted(complete):
        rows = [cells[s,b,t,policy] for b,t in layout[s]]
        changed = len({r["prompt"] for r in rows}) > 1
        if changed:
            out["presentation_changed"].append(s)
        values = [r["rendered"] for r in rows]
        if None in values:
            out["unresolved"].append(s)
        elif len(set(values)) > 1:
            require(changed, "Replies varied with identical cached inputs")
            out["reply_changed"].append(s)
            if s in same_first:
                out["reply_changed_same_first"].append(s)
        if {True,False} <= {r["cited"] for r in rows}:
            out["cited_and_failed"].append(s)
    return {k:out[k] for k in ("presentation_changed", "unresolved", "reply_changed",
                               "reply_changed_same_first", "cited_and_failed")}


def changes(cells, stories, branch, deadline, a, b):
    data = {}
    for s in stories:
        if (s,branch,deadline,a) in cells:
            x,y = (cells[s,branch,deadline,p] for p in (a,b))
            data[s] = (x,y)
    paired = {grade:reader_audit.paired((x[grade],y[grade]) for x,y in data.values())
              for grade in ("visible","cited")}
    paired["same_input"] = sum(x["prompt"] == y["prompt"] for x,y in data.values())
    return paired


def summarize(cells, stats, plan, paths):
    layout = groups(plan)
    complete = set(paths["early"]["complete"])
    same = set(paths["early"]["same_first"])
    rows = paths["rows"]
    branches = sorted(paths["branches"])
    stories = set(layout["pair"])
    expected = {(r["story"],r["branch"],t,p) for r in rows for t in TIMES for p in POLICIES}
    require(set(cells) == expected, "Reader observations do not match the recorded store attempts")
    out = {}
    for p in POLICIES:
        measures = {k:rollup(cells,t,p) for k,t in layout.items()}
        results = {k:count_group(v,same) for k,v in measures.items()}
        named = rollup(cells,layout["pair"],p,"named")
        visible = rollup(cells,layout["pair"],p,"visible")
        pairs = measures["pair"]
        detail = stats["joint"][p]
        require(results["pair"]["passed"] == sorted(detail["cases"]) and
                len(results["late"]["passed"]) == detail["all_late"], "Joint table mismatch")
        by_branch = {b:{t:treatment([cells[s,b,t,p] for s in sorted(stories) if (s,b,t,p) in cells])
                        for t in TIMES} for b in branches}
        variation = early_variation(cells,p,complete,same,layout["early"])
        require(variation["presentation_changed"] == paths["early"]["policies"][p]["changes"],
                "Early presentation hashes and reader inputs differ")
        out[p] = dict(groups=results, branches=by_branch, early_variation=variation,
                      pair_explicit=sorted(s for s,v in named.items() if v is True),
                      pair_visible=sorted(s for s,v in visible.items() if v is True),
                      pair_on_complete=sorted(s for s in complete if pairs[s] is True),
                      pair_breakdown=reader_audit.paired(
                          (cells[s,CORE[0],"late",p]["cited"],cells[s,CORE[1],"late",p]["cited"]) for s in pairs))
    # Compare presentations of each observed branch. Never impute a missing search.
    comparisons = {}
    for b in CORE:
        loss = {r["story"] for r in rows if r["branch"] == b and r["late"]["lost"]}
        comparisons[b] = {k:changes(cells,part,b,"late","returned","valid_only")
                          for k,part in [("observed",stories), ("loss",loss), ("other",stories-loss)]}
        comparisons[b]["guard_vs_valid"] = changes(cells,stories,b,"late","valid_only","guarded")
    return dict(policies=out, comparisons=comparisons, planned=len(stories),
                complete=sorted(complete), same_first=sorted(same))


def get(root, phase):
    graph = evidence_path.build(root,phase)
    jobs, binary = crossread.plan(root,phase)
    plan = evidence_path.LOADERS[phase][2]()
    readings, tables = {}, {}
    for name in crossread.MODELS:
        cells, info = read(root,phase,name,plan,jobs,binary)
        readings[name] = cells
        tables[name] = summarize(cells, info, plan, graph)
    x,y = readings.values()
    require(x.keys() == y.keys() and all(x[k]["prompt"] == y[k]["prompt"] for k in x), "Unpaired prompts")
    return dict(phase=phase, inputs_sha256=fingerprint(graph), readers=tables), readings


def compare_wording(root):
    """Cross the same situation under the two wordings over actually paired contexts."""
    source = {}
    by_graph = {}
    for phase in ("study","wording"):
        plan, _, packets, _ = evidence_path.load(root, phase)
        source[phase], _ = get(root,phase)
        by_graph[phase] = [writer_check.diagnostics(e,r) for e,r in packets]
    graph = writer_check.compare(by_graph["study"],by_graph["wording"],plan)
    state = {k:{r["story"] for r in rows if r["branch"] == "disagree"} &
               {r["story"] for r in rows if r["branch"] == "correction"} for k,rows in by_graph.items()}
    paired = set.intersection(*state.values())
    complete = set.intersection(*(set(v["readers"]["qwen"]["complete"]) for v in source.values()))
    readers = {}
    for reader in crossread.MODELS:
        table = {}
        for p in POLICIES:
            x,y = (s["readers"][reader]["policies"][p]["groups"] for s in source.values())
            def joint(test, population):
                def status(s, block):
                    group = block[test]
                    return None if s in group["open"] else s in group["passed"]
                return reader_audit.paired((status(s,x), status(s,y)) for s in population)
            table[p] = dict(pair=joint("pair",paired), pair_complete=joint("pair",complete),
                            all_late=joint("late",complete), all_ten=joint("all",complete))
        readers[reader] = table
    return dict(graph=graph, readers=readers, paired=sorted(paired), complete=sorted(complete))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--experiment", choices=(*EXPERIMENTS, "compare"), required=True)
    cli.add_argument("--reports", type=Path, default=HERE.parent / "reports")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--out", type=Path)
    args = cli.parse_args()
    compare = args.experiment == "compare"
    data = compare_wording(args.reports) if compare else get(args.reports, args.experiment)[0]
    if args.check:
        file = (args.reports / "wording" / "comparison.json" if compare else
                args.reports / ("readers-" + args.experiment) / "matrix.json")
        require(data == strict_json(file.read_text("utf-8")), "Different comparison results")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(data) + "\n"))
    if compare:
        print("Common observed pairs", len(data["paired"]), "complete", len(data["complete"]))
    else:
        for name, t in data["readers"].items():
            print(name, "both late successes", {k:len(v["groups"]["pair"]["passed"])
                                                for k,v in t["policies"].items()})


if __name__ == "__main__":
    main()
