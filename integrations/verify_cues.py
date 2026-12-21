"""Standalone recount of the opening-sentence study using public messages and raw searches."""
import argparse
from datetime import datetime
import gzip
from itertools import product
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BOUNDARY = datetime.fromisoformat("2031-08-19T00:00:00Z")
CUES = ("both","initial","final","plain")
BRANCHES = ("disagree","correction")


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def contains(text,word):
    return re.search(r"\b"+re.escape(word)+r"\b",text,re.I) is not None


def active(item):
    start,end = item["valid_at"],item["invalid_at"]
    return ((start is None or datetime.fromisoformat(start)<BOUNDARY) and
            (end is None or datetime.fromisoformat(end)>=BOUNDARY))


def messages(rows):
    groups = json.loads((HERE/"attribution_cases.json").read_bytes())
    vocabulary = {r[0]:r[1:3] for family in groups.values() for r in family}
    seen,without_cues = {},{}
    for row in rows:
        s = row["story"]
        a,b,q = row["first"],row["second"],row["query"]
        check(set(a)==set(b)=={"op","author","text","id","at"} and a["op"]==b["op"]=="put"
              and set(q)=={"at","op","id","text","reader"} and q["op"]=="query", "Not public input")
        check(datetime.fromisoformat(a["at"])<datetime.fromisoformat(b["at"])<BOUNDARY
              and contains(q["text"],a["author"]) and "through August 18, 2031" in q["text"],
              "Unexpected question or time")
        first,second = "This is my initial report. ","This is my final report. "
        initial,final = a["text"].startswith(first),b["text"].startswith(second)
        v = ("both" if final else "initial") if initial else ("final" if final else "plain")
        branch = "correction" if b["author"]==a["author"] else "disagree"
        k = s,v,branch
        body = (dict(a,text=a["text"].removeprefix(first)),dict(b,text=b["text"].removeprefix(second)),q)
        check(k not in seen and body==without_cues.setdefault((s,branch),body),
              "Duplicate case or change beyond the openings")
        words = [[word for word in vocabulary[s] if contains(r["text"],word)] for r in (a,b)]
        check(all(len(w)==1 for w in words) and words[0]!=words[1],"Expected two distinct words")
        target = int(branch=="correction")
        seen[k] = (a["id"],b["id"],q["id"],(a,b)[target]["id"],words[target][0],b["at"])
    check(set(seen)==set(product(vocabulary,CUES,BRANCHES)) and len(seen)==384,"Missing message")
    for s in vocabulary:
        a,b,q = without_cues[s,"disagree"]
        c,d,r = without_cues[s,"correction"]
        check(a==c and dict(b,author=a["author"])==d and q["text"]==r["text"],
              "A change beyond the second author")
    return seen


def assess(hits,source,word,second):
    def found(items):
        return [h for h in items if source in h["sources"] and contains(h["text"],word)]
    kept = [h for h in hits if active(h)]
    def linked(items):
        return any(source in h["sources"] for h in items)
    pool = found(hits)
    lost = bool(pool and not found(kept))
    timed = any(h["invalid_at"] and datetime.fromisoformat(h["invalid_at"])==datetime.fromisoformat(second)
                for h in pool)
    return dict(before=bool(pool),after=bool(found(kept)),lost=lost,
                label_before=linked(hits),label_after=linked(kept),
                lost_label=lost and not linked(kept),end_at_second=lost and timed)


def recount(folder,public):
    scheduled = messages(public)
    actual = {}
    ledger = json.loads((folder/"run.json").read_bytes())["collection"]
    missing = {(*f["story"].split("."),f["branch"]) for f in ledger["failures"]}
    check(len(missing)==len(ledger["failures"]) and missing <= scheduled.keys(),"Duplicate or unknown failure")
    with gzip.open(folder/"graphiti.jsonl.gz") as f:
        records = map(json.loads,f)
        for group in zip(*([records]*5),strict=True):
            reset,a,b,early,late = group
            key = (*late["story"].split("."),late["variant"])
            check(key not in actual and all(r["story"]==late["story"] and r["variant"]==late["variant"]
                                           for r in group) and [r["op"] for r in group]==
                  ["reset","put","put","query","query"],"Different episode")
            u,v,q,source,word,second = scheduled[key]
            check((a["id"],b["id"],late["id"])==(u,v,q) and late["scope"]==[u,v],
                  "Message ID or scope changed")
            actual[key] = assess(late["hits"],source,word,second)
    check(set(actual)==set(scheduled)-missing,"Wrong coverage")
    return [[*k,record] for k,record in sorted(actual.items())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public",type=Path)
    parser.add_argument("--folder",type=Path,default=HERE.parent/"reports/cues")
    args = parser.parse_args()
    with args.public.open(encoding="utf-8") as f:
        print(json.dumps(recount(args.folder,map(json.loads,f)),sort_keys=True))


if __name__=="__main__":
    main()
