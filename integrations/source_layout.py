"""Independently vary the source numbers, header order and note order on the same reader inputs."""
from __future__ import annotations

import argparse
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import crossread
import reader
import receipt_order
from membench.fixtures import fingerprint, iso
from receipts import require

DATES = ("recorded","swapped")
GOALS = ("any","named")
PLACES = (1,2)
LABELS = ("R1","R2")
LAYOUTS = tuple(product(PLACES,PLACES,LABELS))


def name(note,header,label):
    return f"note{note}-header{header}-{label}"


def context(path,op,reset,docs,hits,reverse_headers):
    shown,mapping = reader.context(path,op,reset,docs,hits)
    if reverse_headers:
        shown["reports"].reverse()
    return shown,mapping


def answer(model,path,op,reset,docs,hits,reverse_headers):
    """Reuse the frozen renderer and decoder. Only the order of the header objects may change here."""
    if not reverse_headers:
        return reader.answer(model,path,op,reset,docs,hits)

    class ReverseHeaders:
        @property
        def calls(self):
            return model.calls

        def complete(self,packet):
            system,user = packet["messages"]
            data = json.loads(user["content"])
            data["reports"].reverse()
            require(data == context(path,op,reset,docs,hits,True)[0],"Display and input disagree")
            changed = dict(user,content=json.dumps(data,ensure_ascii=False))
            return model.complete(dict(packet,messages=[system,changed]))

    return reader.answer(ReverseHeaders(),path,op,reset,docs,hits)


def earlier(root):
    jobs,binary = crossread.plan(root,"receipt-study")
    pairs = receipt_order.inventory(jobs,"study")["two_notes"]
    base = {}
    for job in jobs:
        for r in job["occurrences"]:
            s,q,t,p = [r[k] for k in ("story","branch","cutoff","policy")]
            source,named = ("R2","peer") if t=="recorded" else ("R1","first")
            if s not in pairs or q not in ("any",named) or p=="valid_first":
                continue
            labels = pairs[s] if p=="returned" else pairs[s][::-1]
            k = s,("any" if q=="any" else "named"),t,labels.index(source)+1
            require(k not in base,"Duplicate reference")
            base[k] = job
    require(set(base)==set(product(pairs,GOALS,DATES,PLACES)) and len(pairs)==34,"Incomplete baseline")
    return base,binary


def populate(bank,root):
    previous,binary = earlier(root)
    for (s,q,t,note),base in previous.items():
        path,op,reset,docs,hits = base["args"]
        raw = list(docs)
        src = base["gold"]["claims"][0]["proofs"][0][0]
        for header,label in product(PLACES,LABELS):
            order = raw if raw.index(src)+1==int(label[1]) else raw[::-1]
            numbered = {key:docs[key] for key in order}
            reverse = order.index(src)+1 != header
            args = path,op,reset,numbered,hits,reverse
            bank.add(args,numbered,base["gold"],"layout",s,q,t,op["id"],name(note,header,label))
    return binary


def locate(show,labels):
    """Determine all three positions without using the key, prior label or intervention ID."""
    reports = show["reports"]
    notes = show["evidence"]
    require(len(notes)==len(reports)==2 and set(labels)==set(LABELS) and
            len(set(labels.values()))==2 and sorted(r["label"] for r in reports)==list(LABELS) and
            sorted(n["reports"] for n in notes)==[["R1"],["R2"]] and
            len({r["received"] for r in reports})==2,"Malformed pair")
    target = max(reports,key=lambda r:iso(r["received"]))
    label = target["label"]
    return (1+[n["reports"] for n in notes].index([label]), 1+reports.index(target), label)


def check_display(show,mapping,base,header,label):
    """Reconstruct the relabeling directly from the recorded prompt, preserving every other field."""
    old,ids = reader.context(*base["args"])
    target = base["gold"]["claims"][0]["proofs"][0][0]
    wanted = next(k for k in ids if ids[k]==target)
    translation = dict(zip(LABELS,LABELS if wanted==label else LABELS[::-1],strict=True))
    codes = {translation[k]:v for k,v in ids.items()}
    sources = [dict(h,label=translation[h["label"]]) for h in old["reports"]]
    if sources[header-1]["label"] != label:
        sources.reverse()
    notes = [dict(n,reports=[translation[c] for c in n["reports"]]) for n in old["evidence"]]
    require(show==dict(old,reports=sources,evidence=notes) and
            mapping==codes and list(mapping)==list(LABELS) and codes[label]==target,
            "Wrong relabeling, source order or original note content")
    return old==show and mapping==ids


def inventory(root,jobs):
    baseline,_ = earlier(root)
    cells = {}
    controls = []
    for job in jobs:
        link, = job["occurrences"]
        s,q,t = [link[k] for k in ("story","branch","cutoff")]
        shown,mapping = context(*job["args"])
        n,h,label = locate(shown,mapping)
        original = baseline[s,q,t,n]
        code = name(n,h,label)
        key = s,q,t,code
        require(key not in cells and link["section"]=="layout" and link["policy"]==code and
                list(mapping.values())==job["headers"] and original["gold"]==job["gold"],
                "Duplicate assignment or changed answer")
        cells[key] = job["token"]
        unchanged = check_display(shown,mapping,original,h,label)
        require(unchanged==(job["token"]==original["token"]),"Different original control input")
        if unchanged:
            controls.append(job["token"])
    cases = sorted({key[0] for key in baseline})
    expected = set(product(cases,GOALS,DATES,[name(*k) for k in LAYOUTS]))
    require(set(cells)==expected and len({j["digest"] for j in jobs})==len(cells)==1088 and
            set(controls)=={j["token"] for j in baseline.values()} and len(controls)==272,
            "Incomplete or repeated layout comparison")
    return dict(stories=cases,calls=len(jobs),controls=len(controls),
                sha256=fingerprint([(job["token"],job["occurrences"]) for job in jobs]))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    cli.add_argument("--plan",action="store_true",required=True)
    args = cli.parse_args()
    jobs,_ = crossread.plan(args.reports,"layout")
    print(json.dumps(inventory(args.reports,jobs),sort_keys=True))


if __name__=="__main__":
    main()
