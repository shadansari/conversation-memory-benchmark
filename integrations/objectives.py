"""Ask which testimony to cite, changing only the contributor phrase on fixed disagreement evidence."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import analyze as journal
import check_stalebench as bridge
import citation_limit
import crossread
import evidence_path
import reader_audit
import study
from membench.fixtures import canonical, fingerprint, iso, opaque, public
from membench.oracle import keys
from membench.runner import strict_json
from membench.trace import contains
from reader import context
from receipts import load_records, require

TARGETS = ("first", "any", "peer")
VIEWS = (*bridge.ARMS, "full")
TESTS = {k:(k,) for k in TARGETS} | {"pair":("first","any"),"all":TARGETS}
PREFIX = "From reports received through August 18, 2031, "
TASK = ("Consider reports received through August 18, 2031. Among reports from {}, "
        "select the one received last about the incident in the question. "
        "Answer from that one report. ")


def questions(ep):
    """Resolve the single latest eligible report under each constraint, separately from the oracle."""
    reset, a, b, _, q = ep["ops"]
    t = q["target"]
    require(ep["variant"] == "disagree" and ep["groups"][q["id"]] == "late"
            and q["text"].startswith(PREFIX) and t["before"] == "2031-08-19T00:00:00Z"
            and reset["zone"] == "UTC" and q["reader"] in reset["default_readers"]
            and a["author"] == t["author"] != b["author"]
            and iso(a["at"]) < iso(b["at"]) < iso(t["before"]) < iso(q["at"]),
            "Unexpected query, contributors, receipts or deadline")
    require(all(len(r["facts"]) == 1 and "revises" not in r["facts"][0] and
                all(r["facts"][0][k] == t[k] for k in ("field","event")) for r in (a,b))
            and a["facts"][0]["value"] != b["facts"][0]["value"], "Not an independent disagreement")
    stem, count = re.subn(r"\b"+re.escape(a["author"])+r"\b", "the selected contributor",
                          q["text"][len(PREFIX):])
    require(count == 1 and not any(contains(stem,r["author"]) for r in (a,b)), "Uncontrolled stem")
    stem = stem[:1].upper() + stem[1:]
    out = {}
    for arm, name in zip(TARGETS,(a["author"],None,b["author"]),strict=True):
        eligible = [r for r in (a,b) if name in (None,r["author"]) and iso(r["at"]) < iso(t["before"])]
        last = max(eligible, key=lambda r: iso(r["at"]))
        text = TASK.format(name or "any contributor") + stem
        require(not any(contains(text,r["facts"][0]["value"]) for r in (a,b)), "Value in question")
        # In this two-source design the last report from anyone must be the peer's only report.
        prescribed = a if arm == "first" else b
        op = dict(q, id=opaque("goals",q["id"],arm), text=text,
                  target=dict(t,author=prescribed["author"]))
        gold = keys({"ops":[reset,a,b,op]})[op["id"]]
        require(last == prescribed and gold["action"] == "answer" and
                gold["claims"] == [dict(value=last["facts"][0]["value"],speaker="",proofs=[[last["id"]]])]
                and gold["allowed"] == [a["id"],b["id"]], "Wrong eligible submission or citation")
        out[arm] = public(op), gold
    require(out["any"][1] == out["peer"][1] and out["first"][1] == keys(ep)[q["id"]],
            "Goal control changed the reference")
    return out


def presentations(ep, records):
    """Only change the question in a fixed presentation. Never ask the store to search again."""
    late, = [z for z in study.evidence(ep, records) if ep["groups"][z[0]["id"]] == "late"]
    _, row, docs, _, original = late
    ops = questions(ep)
    lists = bridge.selectors(row["hits"])
    views = {name:("derived",lists[key][:5]) for name, key in bridge.ARMS.items()}
    views["full"] = ("full",[])
    for policy, (path,hits) in views.items():
        # Check even when list truncation happens to make two conditions identical.
        old = original[policy]
        reference = context(*old[:-1],hits)
        for arm,(op, gold) in ops.items():
            args = path, op, public(ep["ops"][0]), docs, hits
            payload, links = context(*args)
            require(payload == dict(reference[0],question=op["text"]) and links == reference[1]
                    and "target" not in op and len(payload["evidence"]) <= 5,
                    "Different reader evidence, label order or budget")
            yield args, docs, gold, arm, policy


def populate(bank, root, phase):
    schedule, data, packets, _ = evidence_path.load(root,phase)
    planned = {ep["name"] for ep in schedule if ep["variant"] == "disagree"}
    observed = set()
    for ep, records in packets:
        if ep["variant"] != "disagree":
            continue
        s = ep["name"]
        require(s in planned and s not in observed,"Unscheduled disagreement")
        observed.add(s)
        for args, docs, gold, arm, policy in presentations(ep,records):
            bank.add(args,docs,gold,"goals",s,arm,"late",args[1]["id"],policy)
    missing = {f["story"] for f in data["failed"] if f["branch"] == "disagree"}
    require(len(planned) == 48 and planned - observed == missing, "Unaccounted search")
    return data["inputs"]["runtime_sha256"]


def inventory(jobs, phase):
    schedule = crossread.planned_episodes(phase)
    planned = {e["name"]:e["family"] for e in schedule if e["variant"] == "disagree"}
    targets = citation_limit.index(jobs,"goals")
    observed = sorted({s for s,_,_,_ in targets})
    expected = {(s,k,"late",p) for s in observed for k in TARGETS for p in VIEWS}
    require(set(observed) <= set(planned) and expected == targets.keys() and len(planned) == 48,
            "Incomplete presentation set")
    rows = []
    for job in jobs:
        payload, labels = context(*job["args"])
        for link in job["occurrences"]:
            arm, s, policy = link["branch"],link["story"],link["policy"]
            key = targets[s,arm,"late",policy]
            label, value = key["label"],key["value"]
            literal = any(label in h["reports"] and contains(h["text"],value) for h in payload["evidence"])
            rows.append(dict(story=s,topic=planned[s],target=arm,policy=policy,query=link["id"],
                task=payload["question"],source_label=label,required=value,literal=literal,depth=len(payload["evidence"]),
                presentation=fingerprint([{k:v for k,v in payload.items() if k!="question"},labels]),
                token=job["token"]))
    table = {(r["story"],r["policy"],r["target"]):r for r in rows}
    for s in observed:
        for p in VIEWS:
            items = [table[s,p,k] for k in TARGETS]
            require(len({r["presentation"] for r in items}) == 1 and
                    len({r["task"] for r in items}) == 3 and
                    all(items[1][k] == items[2][k] for k in ("required","source_label","literal")) and
                    items[0]["required"] != items[1]["required"], "Eligibility test mismatch")
    for s in observed:
        for k in TARGETS:
            require(len({table[s,p,k]["task"] for p in VIEWS}) == 1 and
                    table[s,"full",k]["literal"], "Question or original changed across presentations")
    return dict(scheduled=sorted(planned),observed=observed,missing=sorted(set(planned)-set(observed)),
                calls=len(jobs),occurrences=len(rows),questions=len({r["query"] for r in rows}),
                revision=bridge.REVISION, rows=rows)


def grades(data, jobs, replies, plan):
    prompts = {(r["story"],r["target"],r["policy"]):r for r in plan["rows"]}
    cells = {}
    for r in data["rows"]:
        k = r["story"], r["branch"], r["policy"]
        require(k not in cells and k in prompts and r["section"] == "goals" and r["cutoff"] == "late",
                "Unexpected goal comparison cell")
        j = jobs[r["call"]-1]
        result = replies[r["call"]-1]["result"]
        status = reader_audit.format_status(result)
        require((status == "scored") == (r["visible"] is not None) and j["token"] == prompts[k]["token"]
                and r["id"] == prompts[k]["query"] and r["answerable"], "Unexpected grade or request")
        cited = reader_audit.joint_grade([r])
        label = prompts[k]["source_label"]
        require(cited is not True or label is not None, "Accepted an unissued label")
        cells[k] = dict(visible=r["visible"],proof=r["proof"],cited=cited,call=r["call"],
                        available=label is not None,literal=prompts[k]["literal"],format=status,
                        token=j["token"],response=r["response"])
    require(prompts.keys() == cells.keys(), "Missing grades")
    return cells


def evaluate(cells, observed):
    scores, views = {}, {}
    def group(s, p, arms):
        tests = [cells[s,k,p] for k in arms]
        flags = [r["visible"] for r in tests]
        visible = False if False in flags else None if None in flags else True
        return dict(visible=visible, cited=reader_audit.joint_grade(tests), available=all(r["available"] for r in tests),
                    literal=all(r["literal"] for r in tests))

    def comparisons(earlier,later):
        out = reader_audit.paired((earlier[s]["cited"],later[s]["cited"]) for s in observed)
        for label, value in (("gains",(False, True)),("losses",(True, False))):
            out[label] = [s for s in observed if (earlier[s]["cited"],later[s]["cited"]) == value]
        out["label_blocked_losses"] = [s for s in out["losses"] if not later[s]["available"]]
        out["label_present_losses"] = [s for s in out["losses"] if later[s]["available"]]
        out["unknown"] = [s for s in observed if None in (earlier[s]["cited"], later[s]["cited"])]
        require(out["matrix"]["miss"]["pass"] == len(out["gains"]) and
                out["matrix"]["pass"]["miss"] == len(out["losses"]) and
                out["n"] == out["scoreable"] + len(out["unknown"]), "Unbalanced matched comparison")
        return out

    for p in VIEWS:
        scores[p] = {k:{s:group(s,p,arms) for s in observed} for k, arms in TESTS.items()}
        block = {}
        for k, samples in scores[p].items():
            info = {status:sorted(s for s,v in samples.items() if reader_audit.outcome(v["cited"]) == status)
                    for status in reader_audit.OUTCOMES}
            info.update(n=len(samples), visible=sum(row["visible"] is True for row in samples.values()),
                        available=sum(row["available"] for row in samples.values()),
                        literal=sum(row["literal"] for row in samples.values()),
                        label_blocked_misses=[s for s in info["miss"] if not samples[s]["available"]],
                        possible_misses=[s for s in info["miss"] if samples[s]["available"]])
            require(len(info["pass"]) <= info["available"] and
                    sum(len(info[label]) for label in reader_audit.OUTCOMES) == len(observed),
                    "Coverage or denominator mismatch")
            block[k] = info
        same = comparisons(scores[p]["any"],scores[p]["peer"])
        same["different_reply"] = [s for s in observed
                                   if cells[s,"any",p]["response"] != cells[s,"peer",p]["response"]]
        views[p] = dict(groups=block, any_to_peer=same)
    changes = {}
    for p in VIEWS[1:]:
        contrast = {k:comparisons(scores["returned"][k],scores[p][k]) for k in TESTS}
        a, b = contrast["first"],contrast["any"]
        swaps = dict(newer_only=sorted(set(a["losses"]) & set(b["gains"])),
                     first_only=sorted(set(a["gains"]) & set(b["losses"])),
                     both_improve=sorted(set(a["gains"]) & set(b["gains"])),
                     both_regress=sorted(set(a["losses"]) & set(b["losses"])),
                     unknown=sorted(set(a["unknown"]) | set(b["unknown"])))
        matches = {}
        for target in TARGETS:
            shared = [s for s in observed if cells[s,target,"returned"]["token"] == cells[s,target,p]["token"]]
            require(all(cells[s,target,"returned"] == cells[s,target,p] for s in shared),
                    "Identical jobs have different grades")
            matches[target] = shared
        changes[p] = dict(groups=contrast, switches=swaps, identical=matches)
    return dict(views=views, vs_returned=changes,
                grades=[dict(story=s,target=g,policy=p,**r) for (s,g,p),r in sorted(cells.items())])


def build(root, phase, planning=False):
    experiment = "goal-" + phase
    jobs, binary = crossread.plan(root,experiment)
    plan = inventory(jobs,phase)
    require(plan["questions"] == 3*len(plan["observed"]), "Query ID collision")
    readers = {}
    if not planning:
        for name, model in crossread.MODELS.items():
            folder = root / ("readers-" + experiment) / name
            data = crossread.analyze(jobs,model,folder,binary)
            crossread.policies.verify(folder,data)
            answers = load_records(folder,"answers")
            cells = grades(data,jobs,answers,plan)
            usage = {k:data[k] for k in ("model","sha256","runtime_sha256","calls","distinct_inputs",
                                         "occurrences","seconds","prompt_tokens","completion_tokens")}
            usage["format"] = dict(Counter(reader_audit.format_status(a["result"]) for a in answers))
            readers[name] = dict(usage=usage,**evaluate(cells,plan["observed"]))
    return dict(experiment=experiment,plan=plan,readers=readers)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    cli.add_argument("--experiment",choices=tuple(crossread.STUDIES),required=True)
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--check",action="store_true")
    action.add_argument("--out",type=Path)
    action.add_argument("--plan",action="store_true")
    args = cli.parse_args()
    result = build(args.reports,args.experiment,args.plan)
    if args.check:
        path = args.reports / ("readers-" + result["experiment"]) / "comparison.json"
        require(strict_json(path.read_text("utf-8")) == result, "Different eligibility comparison")
    if args.out:
        with args.out.open("xb") as stream:
            stream.write(journal.safe_payload(canonical(result) + "\n"))
    plan = result["plan"]
    print(result["experiment"],len(plan["scheduled"]),"planned",len(plan["observed"]),"observed",
          plan["questions"],"questions",plan["calls"],"calls per model",plan["occurrences"],"presentations",
          fingerprint(plan))
    for model, data in result["readers"].items():
        print(model,"counts",list(TESTS))
        for p, view in data["views"].items():
            print(p,[len(view["groups"][k]["pass"]) for k in TESTS])
        print("Valid only",data["vs_returned"]["valid_only"]["switches"])


if __name__ == "__main__":
    main()
