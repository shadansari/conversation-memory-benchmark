"""Recount the two central conditions from public text, graph hits and reader journals only."""
import argparse
from collections import defaultdict
from datetime import datetime
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BRANCHES = ("disagree","correction")
VIEWS = ("returned","filtered")
MODELS = ("qwen","ministral")
END = datetime.fromisoformat("2031-08-19T00:00:00Z")  # exclusive end of Aug 18 UTC


def check(condition,why):
    if not condition:
        raise ValueError(why)


def rows(path):
    with gzip.open(path) as f:
        yield from map(json.loads,f)


def parse(ops):
    """This deliberately narrow parser works on the original, single-word templates."""
    start,a,b,early,q = ops
    check([x["op"] for x in ops]==["reset","put","put","query","query"] and start["zone"]=="UTC"
          and q["reader"] in start["default_readers"] and
          datetime.fromisoformat(a["at"])<datetime.fromisoformat(b["at"])<END<=datetime.fromisoformat(q["at"])
          and "through August 18, 2031" in q["text"] and a["author"] in q["text"] and
          "August 4" in q["text"] and "August 4" in a["text"],"Different clock, audience or question")
    first = a["text"].removeprefix("This is my initial report. ")
    second = b["text"].removeprefix("This is my final report. ")
    same = a["author"]==b["author"]
    if "August 11" in second:
        return ("own_other" if same else "other_event"),None
    check("August 4" in second,"Unknown event")
    if first==second:
        check(not same,"Unexpected agreement")
        return "agree",None
    old,new = (re.findall(r"\w+",s) for s in (first,second))
    diff, = [(x,y) for x,y in zip(old,new,strict=True) if x!=y]
    check(re.sub(r"\b"+re.escape(diff[0])+r"\b",diff[1],first,count=1)==second,
          "Expected a single word change")
    source = b if same else a
    return ("correction" if same else "disagree"),(diff[int(same)],source["id"])


def histories(root):
    histories = {}
    data = json.loads((root/"public.json").read_bytes())
    for item in data:
        ops = item["operations"]
        arm,target = parse(ops)
        key = item["story"],arm
        check(key not in histories,"Duplicate history")
        histories[key] = dict(operations=ops,target=target)
    stories = sorted({s for s,b in histories})
    arms = {*BRANCHES,"agree","other_event","own_other"}
    check(len(stories)==48 and set(histories)=={(s,b) for s in stories for b in arms},"Missing history")
    for s in stories:
        a,b = (histories[s,k]["operations"] for k in BRANCHES)
        check(a[:2]==b[:2] and dict(a[2],author=b[2]["author"])==b[2] and
              all(dict(x,id=y["id"])==y for x,y in zip(a[3:],b[3:],strict=True)),
              "Something besides the second sender and question IDs changed")
    stream = rows(root/"graphiti.jsonl.gz")
    for batch in zip(*[stream]*5,strict=True):
        last = batch[-1]
        key = last["story"],last["variant"]
        item = histories[key]
        check("hits" not in item and all((r["story"],r["variant"])==key and
              r["id"]==op["id"] and r["op"]==op["op"] for r,op in zip(batch,item["operations"],strict=True)),
              "Graph and public operations differ")
        item["hits"] = last["hits"]
    absent = {k for k,v in histories.items() if "hits" not in v}
    collection = json.loads((root/"run.json").read_bytes())["collection"]
    check(absent=={(x["story"],x["branch"]) for x in collection["failures"]} and
          len(histories)==collection["planned"]==collection["completed"]+len(absent)
          and all(b not in BRANCHES for _,b in absent),"Unaccounted write failure")
    return histories,stories,sorted(set(stories)-{s for s,b in absent}),sorted(absent)


def active(hit):
    a,b = hit["valid_at"],hit["invalid_at"]
    return (not a or datetime.fromisoformat(a)<END) and (not b or datetime.fromisoformat(b)>=END)


def display(ops,hits):
    """Reconstruct the human-readable request, retaining the order used for serialization."""
    start,a,b,early,q = ops
    ids = {k for hit in hits for k in hit["sources"]}
    selected = [r for r in (a,b) if r["id"] in ids]
    labels = {r["id"]:"R"+str(i) for i,r in enumerate(selected,1)}
    check(set(labels)==ids and all(h["unmapped"]==0 for h in hits),"Unmapped report")
    reports = [dict(label=labels[r["id"]],received=r["at"],reporter=r["author"]) for r in selected]
    notes = [dict(reports=[labels[k] for k in h["sources"]],text=h["text"]) for h in hits]
    return dict(zone=start["zone"],now=q["at"],requester=q["reader"],reports=reports,
                evidence=notes,question=q["text"]),labels


def reader_index(root,model):
    index = defaultdict(list)
    calls,answers = (rows(root/(model+"-"+k+".jsonl.gz")) for k in ("calls","answers"))
    for i,(c,a) in enumerate(zip(calls,answers,strict=True),1):
        result = a["result"]
        check(i==c["id"]==result["call"] and c["phase"]==a["token"],"Broken call linkage")
        index[c["input_sha256"],tuple(result["shown"])].append(result)
    return index


def find(index,model,template,packet,labels):
    body = dict(template,model=model)
    system,user = body["messages"]
    body["messages"] = [system,dict(user,content=json.dumps(packet,ensure_ascii=False))]
    digest = sha256(json.dumps(body,ensure_ascii=False).encode()).hexdigest()
    matches = index.get((digest,tuple(labels)),[])
    check(matches and all("reply" in m and m["reply"]==matches[0]["reply"] for m in matches),
          "Missing request or multiple different replies to the same request and source map")
    # Do not resolve identical replays by consulting the original answer key.
    return dict(calls=[m["call"] for m in matches],reply=matches[0]["reply"])


def grade(reply,word,name,source,labels):
    claims = reply["claims"]
    if any(not c["value"].strip() for c in claims):
        return None
    if reply["action"]!="answer" or len(claims)!=1:
        return False
    claim, = claims
    return (claim["value"].strip().casefold()==word.casefold() and
            claim["speaker"].strip().casefold() in ("",name.casefold()) and
            source in labels and claim["sources"]==[source])


def recount(root):
    bank,stories,complete,failed = histories(root)
    manifest = json.loads((root/"requests.json").read_bytes())
    indexes = {m:reader_index(root,m) for m in MODELS}
    out = {}
    for s in stories:
        for b in BRANCHES:
            case = bank[s,b]
            ops = case["operations"]
            word,source = case["target"]
            for view in VIEWS:
                hits = [h for h in case["hits"] if view=="returned" or active(h)]
                packet,labels = display(ops,hits)
                linked = any(source in h["sources"] and re.search(r"\b"+re.escape(word)+r"\b",h["text"],re.I)
                             for h in hits)
                row = out[s,b,view] = dict(linked=linked,label=labels.get(source),word=word,source=source,
                                             display=packet,labels=labels)
                for m in MODELS:
                    result = find(indexes[m],manifest["models"][m],manifest["template"],packet,labels)
                    result["correct"] = grade(result["reply"],word,ops[1]["author"],source,labels)
                    row[m] = result
    return out,bank,stories,complete,failed


def summarize(rows,stories,complete,failed):
    evidence = {}
    for b in BRANCHES:
        a,z = [{s for s in stories if rows[s,b,v]["linked"]} for v in VIEWS]
        lost = sorted(a-z)
        blocked = [s for s in lost if rows[s,b,"filtered"]["label"] is None]
        check(z<=a,"A filter cannot create evidence")
        evidence[b] = dict(start=len(a),kept=len(z),lost=len(lost),blocked=len(blocked),
                           lost_stories=lost,blocked_stories=blocked)
    groups = {}
    for tag,names in (("complete",complete),("paired",stories)):
        results = groups[tag] = dict(n=len(names))
        for m in MODELS:
            counts = results[m] = {}
            for b in BRANCHES:
                pairs = [tuple(rows[s,b,v][m]["correct"] for v in VIEWS) for s in names]
                counts[b] = dict(before=sum(x is True for x,y in pairs),after=sum(y is True for x,y in pairs),
                                 gain=pairs.count((False,True)),loss=pairs.count((True,False)),
                                 ungraded=sum(None in pair for pair in pairs))
            counts["both"] = [sum(all(rows[s,b,v][m]["correct"] for b in BRANCHES) for s in names)
                              for v in VIEWS]
    return dict(situations=len(stories),failed=failed,evidence=evidence,groups=groups)


def show(summary):
    print("The named contributor’s word and source together, before and after filtering")
    for b,v in summary["evidence"].items():
        print(f"  {b:<12}  {v['start']:2} -> {v['kept']:2}    {v['lost']:2} lost, {v['blocked']:2} of those without a label")
    for s,b in summary["failed"]:
        print("Missing graph:",s,b)
    for group,headline in (("complete","All five histories collected"),("paired","Both critical histories collected")):
        data = summary["groups"][group]
        print(f"\n{headline} for {data['n']} stories")
        for m in MODELS:
            print(f"  {m}    correct answers with a direct citation")
            changes = 0
            for b in BRANCHES:
                r = data[m][b]
                changes += r["gain"]+r["loss"]
                print(f"    {b:<12} {r['before']:2} -> {r['after']:2}    {r['gain']:2} gains  "
                      f"{r['loss']:2} losses  {r['ungraded']:2} ungraded")
            a,z = data[m]["both"]
            total = [sum(data[m][b][k] for b in BRANCHES) for k in ("before","after")]
            print(f"    both right   {a:2} -> {z:2}    stories")
            print(f"    total        {total[0]:2} -> {total[1]:2}    {changes:2} individual gains or losses")


def inspect(rows,bank,story):
    for b in BRANCHES:
        case = bank[story,b]
        _,a,z,_,q = case["operations"]
        print(f"\n{story} / {b}")
        for r in (a,z):
            print(r["at"][:10],r["author"],r["text"])
        print(q["text"])
        for v in VIEWS:
            row = rows[story,b,v]
            print(f"\n  {v}   need {row['word']} from {row['label'] or 'a missing source'}")
            for h in row["display"]["reports"]:
                print("   ",h["label"],h["reporter"],h["received"][:10])
            for note in row["display"]["evidence"]:
                print("   ",",".join(note["reports"]),note["text"])
            for m in MODELS:
                r = row[m]
                answer = r["reply"]
                claims = ["{} [{}]".format(c["value"] or "(empty)",
                          ", ".join(row["labels"].get(k,"unmapped") for k in c["sources"]))
                          for c in answer["claims"]]
                print("   ",m,", ".join(claims) or answer["action"],"·",
                      {True:"pass",False:"miss",None:"ungraded"}[r["correct"]],"· calls",*r["calls"])


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--json",action="store_true",help="counts and affected cases")
    mode.add_argument("--story",help="inspect a situation, for example chime")
    mode.add_argument("--rows",action="store_true",help="print all 192 displays and 384 reader outcomes as JSON Lines")
    args = cli.parse_args()
    for line in (HERE/"SHA256SUMS").read_text("utf-8").splitlines():
        value,filename = line.split("  ")
        check(Path(filename).name==filename and sha256((HERE/filename).read_bytes()).hexdigest()==value,
              "Missing or changed file "+filename)
    rows_out,bank,names,complete,missing = recount(HERE)
    summary = summarize(rows_out,names,complete,missing)
    if args.story:
        if args.story not in names:
            cli.error("Choose one of "+", ".join(names))
        inspect(rows_out,bank,args.story)
    elif args.rows:
        for (s,b,v),item in rows_out.items():
            print(json.dumps(dict(story=s,branch=b,view=v,**item),ensure_ascii=False))
    elif args.json:
        print(json.dumps(summary,indent=2))
    else:
        show(summary)
