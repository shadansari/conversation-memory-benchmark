"""Check each cue-study reply from the raw hits, public source text and actual display."""
import argparse
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from verify_cues import active, messages
from verify_displays import MODELS, check, exported, grade


def recount(rows,public,folder):
    public = list(public)
    schedule = messages(public)
    messages_by_text = {}
    for row in public:
        first,second,q = [row[k] for k in ("first","second","query")]
        key = first["id"],second["id"],q["id"]
        authors = {r["id"]:(r["author"],r["at"]) for r in (first,second)}
        info = authors,q["text"]
        check(messages_by_text.setdefault(key,info)==info,"Same IDs but different author or question")
    output = {m:[] for m in MODELS}
    seen = set()
    with gzip.open(folder/"graphiti.jsonl.gz") as f:
        records = map(json.loads,f)
        for _,first,second,_,late in zip(*([records]*5),strict=True):
            s,v = late["story"].split(".")
            if v not in ("both","plain"):
                continue
            branch = late["variant"]
            a,b,q,target,word,_ = schedule[s,v,branch]
            check((first["id"],second["id"],late["id"])==(a,b,q),"Different raw history")
            owners,question = messages_by_text[a,b,q]
            for policy in ("returned","valid_only"):
                key = s,branch,v,policy
                check(key not in seen,"Duplicate trial")
                seen.add(key)
                item = rows[key]
                show = item["display"]
                hits = [h for h in late["hits"] if policy=="returned" or active(h)]
                retained = [x for x in (a,b) if any(x in h["sources"] for h in hits)]
                numbers = {x:"R"+str(i) for i,x in enumerate(retained,1)}
                headers = [dict(label=numbers[x],reporter=owners[x][0],received=owners[x][1]) for x in retained]
                evidence = [dict(text=h["text"],reports=[numbers[x] for x in h["sources"]]) for h in hits]
                check(item["labels"]=={l:x for x,l in numbers.items()} and show["question"]==question and
                      show["reports"]==headers and show["evidence"]==evidence,"Different evidence or link")
                for m in MODELS:
                    result = item["readers"][m]["result"]
                    scores = grade(result,(target,word,owners[target][0]))
                    passed = None if "ungraded" in scores else "cited" in scores
                    output[m].append([*key,item["call"],passed])
    check(seen==set(rows),"Different number of displayed searches")
    return {m:sorted(r) for m,r in output.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("displays",type=Path)
    parser.add_argument("public",type=Path)
    parser.add_argument("--folder",type=Path,default=HERE.parent/"reports/cues")
    args = parser.parse_args()
    name,rows = exported(args.displays)
    check(name=="cues","Different set of displays")
    with args.public.open(encoding="utf-8") as f:
        print(json.dumps(recount(rows,map(json.loads,f),args.folder),sort_keys=True))


if __name__=="__main__":
    main()
