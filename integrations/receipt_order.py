"""Cross receipt dates with the display order of two speakers' conflicting accounts."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import crossread
import goal_values
import objectives
import reader_audit
import verify_primary
from membench.fixtures import canonical, fingerprint, iso
from membench.runner import strict_json
from membench.trace import contains
from reader import context
from receipts import load_records, require
from transfer_compare import by_item, changes

DATES = ("recorded","swapped")
ORDERS = ("returned","reverse","valid_first")
QUESTIONS = objectives.TARGETS
FOUR = tuple(product(ORDERS[:2],DATES))
LABELS = ("R1","R2")
METRICS = ("citation","exact")


def base_inputs(root, phase):
    """Obtain earlier inputs alone. Neither the prior replies nor any new grades inform selection."""
    jobs, binary = crossread.plan(root,"goal-"+phase)
    inputs = {}
    for job in jobs:
        for x in job["occurrences"]:
            if x["policy"] in ("returned","valid_first"):
                key = x["story"],x["branch"],x["policy"]
                require(key not in inputs and x["section"]=="goals", "Duplicate input")
                inputs[key] = job
    require(inputs.keys()==set(product(verify_primary.design(),QUESTIONS,("returned","valid_first"))),
            "Expected all 48 disagreements")
    return inputs,binary


def populate(bank, root, phase):
    prior,binary = base_inputs(root,phase)
    for s,q,p in product(sorted(verify_primary.design()),QUESTIONS,ORDERS):
        base = prior[s,q,"returned" if p=="reverse" else p]
        path,op,reset,docs,hits = base["args"]
        a,b = docs.keys()
        require(path=="derived" and iso(docs[a]["at"]) < iso(docs[b]["at"]) <
                iso("2031-08-19T00:00:00Z") and base["headers"]==[a,b], "Unexpected evidence")
        swapped = {a:dict(docs[a],at=docs[b]["at"]),b:dict(docs[b],at=docs[a]["at"])}
        for dates,shown in zip(DATES,(docs,swapped),strict=True):
            args = path,op,reset,shown,hits[::-1] if p=="reverse" else hits
            # Both authors have exactly one eligible message. For "any", use the later author's key.
            author = ("first" if dates=="swapped" else "peer") if q=="any" else q
            gold = prior[s,author,"returned"]["gold"]
            require(dates!="recorded" or gold==base["gold"],"Earlier reference changed")
            bank.add(args,shown,gold,"receipt",s,q,dates,op["id"],p)
    return binary


def wanted(q,dates):
    if q=="any":
        return "R2" if dates=="recorded" else "R1"
    return "R1" if q=="first" else "R2"


def check_header(job, s, q, dates, expected):
    """Check what a reader would see, using an independent list of owners and answer words."""
    payload,labels = context(*job["args"])
    first,one,two = expected[s]
    r1,r2 = payload["reports"]
    require(list(labels)==list(LABELS) and list(labels.values())==job["headers"] and
            r1["reporter"]==first!=r2["reporter"] and
            tuple(r["label"] for r in (r1,r2))==LABELS, "Reporter or source ID changed")
    eligible = [r for r in (r1,r2) if contains(payload["question"],r["reporter"]) or
                "from any contributor," in payload["question"]]
    require(len(eligible)==(2 if q=="any" else 1) and
            all(iso(r["received"]) < iso("2031-08-19T00:00:00Z") for r in eligible), "Wrong eligibility")
    source = max(eligible,key=lambda r:iso(r["received"]))["label"]
    word = one if source=="R1" else two
    require(source==wanted(q,dates) and job["gold"]["action"]=="answer" and
            job["gold"]["claims"]==[dict(value=word,speaker="",proofs=[[labels[source]]])],
            "Reference differs from public dates or independently reconstructed values")
    return payload,labels


def clean_pair(entries, values):
    # A direct one-to-one literal screen, with no claim of human interpretation.
    if len(entries)!=2 or any(len(x["reports"])!=1 for x in entries):
        return None
    labels = [x["reports"][0] for x in entries]
    if sorted(labels)!=list(LABELS):
        return None
    words = dict(zip(LABELS,values,strict=True))
    if all(contains(e["text"],words[e["reports"][0]]) for e in entries):
        return labels


def inventory(jobs,phase):
    expected = verify_primary.design()
    inputs = {}
    for job in jobs:
        for r in job["occurrences"]:
            s,q,t,p = k = r["story"],r["branch"],r["cutoff"],r["policy"]
            require(k not in inputs and r["section"]=="receipt", "Duplicate presentation")
            inputs[k] = check_header(job,s,q,t,expected)
    require(inputs.keys()==set(product(expected,QUESTIONS,DATES,ORDERS)) and
            len({j["digest"] for j in jobs})==len(jobs),"Missing cell or conflicting keys")
    clean,modified = {},[]
    for s in sorted(expected):
        base,labels = inputs[s,"any","recorded","returned"]
        plain = base["evidence"]
        selected = inputs[s,"any","recorded","valid_first"][0]["evidence"]
        clean_order = clean_pair(plain,expected[s][1:])
        if clean_order:
            clean[s] = clean_order
        if selected!=plain:
            modified.append(s)
        require(2<=len(plain)<=5 and sorted(map(canonical,plain))==sorted(map(canonical,selected)),
                "The ranking must keep all notes and links")
        normal = base["reports"]
        times = [r["received"] for r in normal]
        swapped = [dict(r,received=t) for r,t in zip(normal,reversed(times),strict=True)]
        require(iso(times[0])<iso(times[1]),"Earlier receipt must appear first in the control")
        for q,t,p in product(QUESTIONS,DATES,ORDERS):
            text = inputs[s,q,"recorded","returned"][0]["question"]
            notes = {"returned":plain,"reverse":plain[::-1],"valid_first":selected}[p]
            payload,identity = inputs[s,q,t,p]
            require(identity==labels and payload==dict(base,question=text,evidence=notes,
                    reports=normal if t=="recorded" else swapped), "Uncontrolled reader change")
    plan = [(j["token"],j["occurrences"]) for j in jobs]
    return dict(phase=phase,scheduled=sorted(expected),calls=len(jobs),presentations=len(inputs),
                changed_order=modified,two_notes=clean,sha256=fingerprint(plan))


def choice(result, headers, exact):
    reply = result.get("reply",{})
    if exact is None:
        return "?"
    if reply["action"]!="answer" or len(reply["claims"])!=1:
        return "-"
    sources = reply["claims"][0]["sources"]
    if len(sources)!=1 or sources[0] not in headers:
        return "-"
    return str(1 + headers.index(sources[0]))


def classify(code):
    require(len(code)==4 and set(code)<=set("12-?"), "Unexpected source sequence")
    if "?" in code or "-" in code:
        return "incomplete"
    return {"2121":"later","1212":"earlier","1111":"always_R1","2222":"always_R2",
            "1122":"order_only","2211":"order_only"}.get(code,"other")


def responses(jobs, data, answers, previous):
    baseline = {(r["story"],r["target"],r["policy"]):r for r in previous
                if r["policy"] in ("returned","valid_first")}
    checks = dict(n=0,distinct=0,answer=[],grade=[])
    distinct = set()
    cells = {}
    for r in data["rows"]:
        s,q,t,p = k = r["story"],r["branch"],r["cutoff"],r["policy"]
        idx = r["call"]-1
        job = jobs[idx]
        item = answers[idx]["result"]
        require(k not in cells and r["section"]=="receipt" and r["answerable"] and
                job["headers"]==item["shown"], "Missing or duplicate response")
        exact = reader_audit.joint_grade([r])
        status = reader_audit.format_status(item)
        require((exact is None)==(status!="scored"), "Unknown reply format")
        label = choice(item,job["headers"],exact)
        source = job["gold"]["claims"][0]["proofs"][0][0]
        cited = goal_values.citation_only(dict(cited=exact),item,source)
        require((cited is True)==(label==wanted(q,t)[-1]) and (exact is not True or cited),
                "Mismatched label or source")
        if t=="recorded" and p!="reverse":
            prior = baseline.pop((s,q,p))
            require(prior["token"]==job["token"],"Changed prompt, key or mapping in fresh control")
            checks["n"] += 1
            distinct.add(job["token"])
            if r["response"]!=prior["response"]:
                checks["answer"].append([s,q,p])
            if exact!=prior["cited"]:
                checks["grade"].append([s,q,p])
        cells[k] = dict(call=r["call"],choice=label,format=status,citation=cited,exact=exact)
    require(not baseline and checks["n"]==288 and len(cells)==864,"Missing presentation or control")
    checks["distinct"] = len(distinct)
    return cells,checks


def joint(flags):
    values = list(flags)
    require(bool(values),"Empty comparison")
    return False if False in values else (None if None in values else True)


def patterns(cells,plan):
    population = plan["scheduled"]
    pairs = plan["two_notes"]
    output = {}
    for q in QUESTIONS:
        choices = {s:"".join(cells[s,q,t,p]["choice"] for p,t in FOUR) for s in population}
        row = {k:[] for k in ("later","earlier","always_R1","always_R2","order_only","incomplete","other")}
        sub = {k:[] for k in ("first_displayed","last_displayed","later","earlier","other")}
        for s,code in choices.items():
            group = classify(code)
            row[group].append(s)
            if s in pairs:
                if group=="order_only":
                    group = "first_displayed" if code[0]==pairs[s][0][-1] else "last_displayed"
                elif group not in ("later","earlier"):
                    group = "other"
                sub[group].append(s)
        output[q] = dict(choices=choices,groups=row,two_notes=sub)
    return output


def counts(cells,plan,metric):
    population = set(plan["scheduled"])
    tests = {q:(q,) for q in QUESTIONS} | {"names":("first","peer"),"all":QUESTIONS}
    groups = {}
    for name,targets in tests.items():
        def grade(s,options):
            return joint(cells[s,q,t,p][metric] for p,t in options for q in targets)
        all_four = {s:grade(s,FOUR) for s in population}
        by_dates = {}
        for t in DATES:
            raw = {p:{s:grade(s,[(p,t)]) for s in population} for p in ORDERS}
            stats = {p:by_item(v,population) for p,v in raw.items()}
            diff = {p:changes(raw["returned"],raw[p]) for p in ORDERS[1:]}
            by_dates[t] = dict(orders=stats,vs_returned=diff)
        both_dates = {p:by_item({s:grade(s,[(p,t) for t in DATES]) for s in population},population)
                      for p in ORDERS}
        subset = set(plan["two_notes"])
        groups[name] = dict(four=by_item(all_four,population),by_dates=by_dates,both_dates=both_dates,
                            two_notes=by_item({s:all_four[s] for s in subset},subset))
    return groups


def build(root,phase,jobs,binary,plan):
    folder = root/("readers-receipt-"+phase)
    earlier = strict_json((root/("readers-goal-"+phase)/"comparison.json").read_text("utf-8"))
    out = {}
    for name,model in crossread.MODELS.items():
        stats = crossread.analyze(jobs,model,folder/name,binary)
        crossread.policies.verify(folder/name,stats)
        answers = load_records(folder/name,"answers")
        cells,checks = responses(jobs,stats,answers,earlier["readers"][name]["grades"])
        choices = patterns(cells,plan)
        scores = {m:counts(cells,plan,m) for m in METRICS}
        for q in QUESTIONS:
            expected = {"any":"later","first":"always_R1","peer":"always_R2"}[q]
            require(choices[q]["groups"][expected]==scores["citation"][q]["four"]["passed"] and
                    set(scores["exact"][q]["four"]["passed"])<=set(scores["citation"][q]["four"]["passed"]),
                    "Citation patterns and scores differ")
        usage = {key:stats[key] for key in ("model","sha256","runtime_sha256","calls","occurrences",
                                            "prompt_tokens","completion_tokens","seconds")}
        usage["format"] = dict(Counter(reader_audit.format_status(a["result"]) for a in answers))
        out[name] = dict(usage=usage,repeats=checks,patterns=choices,**scores)
    return dict(plan=plan,readers=out)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    cli.add_argument("--experiment",choices=("study","wording"),required=True)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan",action="store_true")
    mode.add_argument("--check",action="store_true")
    mode.add_argument("--out",type=Path)
    args = cli.parse_args()
    phase = args.experiment
    jobs,binary = crossread.plan(args.reports,"receipt-"+phase)
    plan = inventory(jobs,phase)
    if args.plan:
        print(canonical(plan))
        return
    data = build(args.reports,phase,jobs,binary,plan)
    if args.check:
        file = args.reports/("readers-receipt-"+phase)/"comparison.json"
        require(strict_json(file.read_text("utf-8"))==data,"Different receipt-order comparison")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(data)+"\n"))
    for name,row in data["readers"].items():
        print(name,"latest, names, all on all four displays")
        for metric in METRICS:
            print(metric,*[len(row[metric][q]["four"]["passed"]) for q in ("any","names","all")])
        print("sources", {k:len(v) for k,v in row["patterns"]["any"]["groups"].items()})


if __name__ == "__main__":
    main()
