"""Recount the eight-message results from public text and raw journals, without benchmark imports."""
from __future__ import annotations

import argparse
from datetime import date, datetime
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
BRANCHES = ("disagree","correction","other_event","own_other")
GOALS = ("named","any")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def normalize(value):
    return " ".join(unicodedata.normalize("NFKC",value).casefold().split())


def contains(text,word):
    return re.search(r"\b"+re.escape(normalize(word))+r"\b",normalize(text)) is not None


def query_id(story,branch,goal):
    # Public transport IDs are deliberately different. Recover the collected ID for the join.
    data = json.dumps(["depth",story,branch,goal],separators=(",",":")).encode()
    return hashlib.sha256(data).hexdigest()[:12]


def recover(records, cases):
    """Use event phrases and the small per-story answer vocabulary, never typed targets."""
    docs,queries = records[1:9],records[9:]
    check([r["op"] for r in records] == ["reset"] + ["put"]*8 + ["query"]*2 and
          len({d["id"] for d in docs}) == len({d["at"] for d in docs}) == 8 and
          all("facts" not in d and "target" not in d for d in records), "Expected public operations")
    reset = records[0]
    members = set(reset["default_readers"])
    check(reset["zone"]=="UTC" and set(reset["principals"])==members and
          all(q["reader"] in members for q in queries) and
          all(d["author"] in members and "readers" not in d and d["at"].endswith("Z") for d in docs),
          "Expected authorized UTC reports")
    docs = sorted(docs,key=lambda d:datetime.fromisoformat(d["at"]))
    (case,incident), = [(c,i) for c in cases for i in c["incidents"]
                        if all(i in q["text"] for q in queries)]
    signals = [(d,v) for d in docs for v in case["values"] if contains(d["text"],v)]
    check(len(signals) == 3 and {v for _,v in signals} == set(case["values"]) and
          len({d["id"] for d,_ in signals}) == 3, "Expected three distinct reports")
    one,two = [d for d,v in signals if v in case["values"][:2]]
    check(incident in one["text"] and all(incident not in d["text"] for d,v in signals
                                        if v==case["values"][2]), "First report or distractor changed")
    same = one["author"] == two["author"]
    focal = incident in two["text"]
    branch = (("other_event","disagree"),("own_other","correction"))[same][focal]
    answers = {}
    for question in queries:
        match = re.match(r"Use reports from (.+?) received through (\w+) (\d+), (\d+)\.",question["text"])
        check(match and match[1] in ("any contributor",one["author"]), "Unexpected author or date")
        months = ("January February March April May June July August September October November December").split()
        day = date(int(match[4]),months.index(match[2])+1,int(match[3]))
        check(datetime.fromisoformat(docs[-1]["at"]).date() <= day <
              datetime.fromisoformat(question["at"]).date(), "Expected all messages before the deadline")
        goal = "named" if match[1] == one["author"] else "any"
        latest = [(d,v) for d,v in signals if incident in d["text"]
                  and (goal=="any" or d["author"] == match[1])]
        message,value = latest[-1]
        answers[goal] = dict(source=message["id"],value=value,author=message["author"],
                             query=query_id(case["name"],branch,goal),text=question["text"])
    check(set(answers) == set(GOALS), "Both questions required")
    return (case["name"],branch), (docs,answers)


def public_schedule(folder):
    data = json.loads((ROOT/"integrations/crowded_cases.json").read_bytes())
    cases = [c for batch in data.values() for c in batch]
    paths = sorted(folder.glob("*.jsonl"))
    schedule = dict(recover([json.loads(x) for x in path.read_bytes().splitlines()],cases) for path in paths)
    check(len(paths) == 64 and set(schedule)=={(c["name"],b) for c in cases for b in BRANCHES},
          "Incomplete or duplicated public schedule")
    return schedule


def bm25(docs,question):
    """An independent expression for the published log baseline, including tie breaks."""
    words = lambda s: re.findall("[a-z0-9]+",s.lower())
    texts = [words(d["author"]+" "+d["text"]) for d in docs]
    terms = set(words(question))
    total = sum(map(len,texts))
    df = {w:sum(w in text for text in texts) for w in terms}
    def score(i):
        text = texts[i]
        weight = 0.3 + 0.9 * len(text) * 8 / total
        return round(math.fsum(
            math.log(9/(df[t]+0.5))*(2.2*text.count(t))/(text.count(t)+weight) for t in terms),12)
    return [docs[i]["id"] for i in sorted(range(8),key=lambda i:(score(i),i),reverse=True)]


def log_inputs(schedule):
    selections, ranks = {}, {}
    for (s,b),(docs,answers) in schedule.items():
        sources = [d["id"] for d in docs]
        for g,key in answers.items():
            ranking = bm25(docs,key["text"])
            ranks[key["query"]] = ranking
            for p,chosen in (("full",sources),("recent",sources[-5:]),("bm25",ranking[:5])):
                selections[s,b,g,p] = [d for d in sources if d in chosen]
    return selections,ranks


def raw(path):
    with gzip.open(path,"rb") as f:
        yield from map(json.loads,f)


def graph_inputs(schedule,folder,*,depth=False):
    selections, coverage, observed = {}, {}, set()
    records=raw(folder/"graphiti.jsonl.gz")
    for batch in zip(*([records]*11),strict=True):
        s,b = k = batch[0]["story"],batch[0]["variant"]
        check(k not in observed and all((x["story"],x["variant"])==k for x in batch),
              "Unexpected history boundary")
        observed.add(k)
        docs,answers = schedule[k]
        ids=[d["id"] for d in docs]
        check(ids == [x["id"] for x in batch[1:9]] and
              set(x["id"] for x in batch[9:]) == {v["query"] for v in answers.values()},
              "Public and collected operations differ")
        for query in batch[9:]:
            g, = [name for name,key in answers.items() if key["query"]==query["id"]]
            key = answers[g]
            hits = query["hits"]
            check(len(hits)<=10 and query["scope"]==ids, "Different depth or scope")
            active = [h for h in hits if h["invalid_at"] is None]
            sorted_hits = sorted(hits,key=lambda h:h["invalid_at"] is not None)
            orders = (("ten",hits),("returned",hits[:5]),("valid_first",sorted_hits[:5]),
                      ("valid_only",active[:5]))
            if depth:
                orders = (("five",sorted_hits[:5]),("all_only",active),
                          ("all_first",sorted_hits),("returned",hits))
            for p,shown in orders:
                links = {label for h in shown for label in h["sources"]}
                check(links<=set(ids), "Unknown source in result")
                selections[s,b,g,p] = [i for i in ids if i in links]
                if b == "disagree" and g == "named":
                    coverage.setdefault(s,{})[p] = any(key["source"] in h["sources"]
                        and contains(h["text"],key["value"]) for h in shown)
            if depth and b == "disagree" and g == "named":
                coverage[s]["original_five"] = any(key["source"] in h["sources"] and
                                                    contains(h["text"],key["value"]) for h in hits[:5])
            if not depth:
                selections[s,b,g,"linked"] = selections[s,b,g,"returned"]
                selections[s,b,g,"full"] = ids
    run=json.loads((folder/"run.json").read_bytes())
    missed={(f["story"],f["branch"]) for f in run["collection"]["failures"]}
    check(observed.isdisjoint(missed) and observed|missed == schedule.keys(),"Missing history unaccounted for")
    if depth:
        missing = sorted(s for s in coverage if schedule[s,"disagree"][1]["named"]["source"]
                         not in selections[s,"disagree","named","five"])
        displaced = sorted(s for s,v in coverage.items() if v["original_five"] and not v["five"])
        return selections,dict(displaced=displaced,missing_label=missing)
    primary = {p:sorted(s for s,v in coverage.items() if v[p]) for p in ("returned","valid_first","valid_only","ten")}
    primary["missing"] = sorted(s for s,b in missed if b=="disagree")
    return selections,primary


def passed(item,key):
    reply=item.get("reply",{})
    if not isinstance(reply,dict) or set(reply) != {"action","claims"} or reply["action"] != "answer":
        return False
    if not isinstance(reply["claims"],list) or len(reply["claims"]) != 1:
        return False
    c, = reply["claims"]
    if not isinstance(c,dict) or set(c)!={"value","speaker","sources"}:
        return False
    return (isinstance(c["speaker"],str) and isinstance(c["value"],str)
            and c["sources"] == [key["source"]] and key["source"] in item["shown"]
            and (not c["speaker"] or normalize(c["speaker"]) == normalize(key["author"]))
            and normalize(c["value"]) == normalize(key["value"]))


def answers(schedule, selections, folder, subsets=None):
    # Use the link to a raw response, never a stored visible, proof, or aggregate score.
    rows = json.loads((folder/"analysis.json").read_bytes())["rows"]
    runs = list(raw(folder/"answers.jsonl.gz"))
    positives, seen, used = set(),set(),set()
    for row in rows:
        key = s,b,g,p = row["story"],row["branch"],row["cutoff"],row["policy"]
        expected = schedule[s,b][1][g]
        check(type(row["call"]) is int and 1<=row["call"]<=len(runs), "Invalid call ID")
        used.add(row["call"])
        item = runs[row["call"]-1]["result"]
        check(key not in seen and row["id"] == expected["query"] and item["call"] == row["call"] and
              item["shown"] == selections[key], "Bad call index or citation labels")
        seen.add(key)
        if passed(item,expected):
            positives.add(key)
    check(seen==selections.keys() and len(used)==len(runs),"Missing response or unused call")
    cases = sorted({s for s,_ in schedule})
    tests = {b+"_"+g:[(b,g)] for b in BRANCHES for g in GOALS}
    tests["pair"] = [("disagree","named"),("correction","named")]
    tests["all_named"] = [(b,"named") for b in BRANCHES]
    tests["all_latest"] = [(b,"any") for b in BRANCHES]
    tests["goals"] = [("disagree",g) for g in GOALS]
    tests["all"] = [(b,g) for b in BRANCHES for g in GOALS]
    result = {p:{test:[s for s in cases if all((s,b,g,p) in positives for b,g in tasks)]
                 for test,tasks in tests.items()} for p in sorted({k[-1] for k in selections})}
    for scores in result.values():
        for name,items in (subsets or {}).items():
            scores[name] = sorted(set(items) & set(scores["disagree_named"]))
    return result


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("runner",type=Path,help="The public runner folder of a compiled crowded suite")
    cli.add_argument("--reports",type=Path,default=ROOT/"reports")
    cli.add_argument("--through",choices=("inputs","search","crowded","log","depth"),default="log")
    args=cli.parse_args()
    schedule=public_schedule(args.runner)
    logs,rankings=log_inputs(schedule)
    expected={v["query"]:v["source"] for _,questions in schedule.values() for v in questions.values()}
    check(len(expected)==128, "Repeated question")
    out=dict(targets=expected,bm25=rankings)
    if args.through != "inputs":
        graph,primary=graph_inputs(schedule,args.reports/"crowded")
        out["primary"]=primary
        for phase,inputs in (("crowded",graph),("log",logs)):
            if args.through=="search" or (phase=="log" and args.through=="crowded"):
                break
            out[phase]={m:answers(schedule,inputs,args.reports/("readers-"+phase)/m)
                        for m in ("qwen","ministral")}
    if args.through=="depth":
        inputs,groups=graph_inputs(schedule,args.reports/"crowded",depth=True)
        out["subsets"]=groups
        out["depth"]={m:answers(schedule,inputs,args.reports/"readers-depth"/m,groups)
                      for m in ("qwen","ministral")}
    print(json.dumps(out,indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
