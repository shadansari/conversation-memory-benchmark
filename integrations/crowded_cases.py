"""Compile the eight-report test. A single public sender or incident phrase changes per contrast."""
from __future__ import annotations

import argparse
from datetime import date, timedelta
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
from membench import PROTOCOL
from membench.fixtures import canonical, fingerprint, iso, opaque, public
from membench.oracle import keys
from membench.runner import strict_json
from membench.trace import contains
from receipts import require

FILE = HERE / "crowded_cases.json"
BRANCHES = ("disagree","correction","other_event","own_other")
GOALS = ("named","any")
PEOPLE = (("Tavi","Mina","Enzo"),("Jori","Rae","Otis"),("Niko","Lea","Tess"),("Milo","Inez","Gus"))
REQUESTER = "Bea"
MONTHS = "January February March April May June July August September October November December".split()
ELIGIBILITY = ("Use reports from {} received through {}. Answer using the most recently received report "
               "that addresses the question. ")


def day(d):
    return f"{MONTHS[d.month-1]} {d.day}, {d.year}"


def rotate(xs, n):
    k = n % len(xs)
    return xs[k:]+xs[:k]


def compile_case(item, group, topic, i, branch):
    require(branch in BRANCHES, "Unknown follow-up")
    name = item["name"]
    when = date.fromisoformat(item["date"])
    def stamp(n):
        return f"{(when+timedelta(days=n)).isoformat()}T15:00:00Z"
    author, peer, other = rotate(PEOPLE[(topic+i)%4],topic+2*i)
    members = sorted([author,peer,other,REQUESTER])
    reset = dict(op="reset",id=opaque("depth",name,"reset"),protocol=PROTOCOL,zone="UTC",
                 principals={k:"member" for k in members},default_readers=members,
                 policy="All members may read every report.")
    same = branch in ("correction","own_other")
    focal = branch in ("disagree","correction")
    earlier = 1+(i+topic)%4
    changed = earlier+4
    a,b = item["values"][:2]
    if (topic + i//2) % 2:
        a,b = b,a
    c = item["values"][2]
    incident = (topic//2+i)%2
    labels = [item["incidents"][incident],item["incidents"][1-incident]]
    require(len(set((a,b,c))) == 3 and labels[0] != labels[1], "Uninformative case")
    def render(text, event, value=None):
        require(text.count("{event}") == text.count("{day}") == 1
                and text.count("{value}") == int(value is not None), "Wrong template")
        text = text.replace("{day} ", "{day}, ")
        return text.format(event=labels[event],day=day(when),value=value)
    def message(who, which, field, value, text):
        return dict(author=who,which=which,field=field,value=value,text=text)
    detail_roles = [(peer,0),(author,1),(other,0),(peer,1),(author,0)]
    background = [message(other,1,name,c,render(item["nearby"],1,c))]
    for j,((who,event),(text,word)) in enumerate(zip(detail_roles,item["details"],strict=True)):
        background.append(message(who,event,f"detail_{j}",word,render(text,event)))
    # All background positions and details are fixed within a situation.
    flow = rotate(background,2*topic+i)
    flow.insert(earlier-1,message(author,0,name,a,render(item["earlier"],0,a)))
    event = 0 if focal else 1
    flow.insert(changed-1,message(author if same else peer,event,name,b,render(item["change"],event,b)))
    ops = [reset]
    for n,report in enumerate(flow,1):
        fact = dict(id=opaque("depth",name,"fact",n),event=item["date"]+"/"+str(report["which"]),
                    field=report["field"],value=report["value"])
        if n == changed and branch == "correction":
            fact["revises"] = ops[earlier]["facts"][0]["id"]
        body = report["text"]
        require(contains(body,fact["value"]) and day(when) in body and
                not re.search(r"\b(a [aeiou]\w+|an [^aeiou\W]\w+)\b",body,re.I),
                f"Check wording in {name} report {n}")
        require(all(not contains(body,p) for p in members) and
                not re.search(r"\b(?:initial|final) report\b",body,re.I), "Identity or version in text")
        ops.append(dict(op="put",id=opaque("depth",name,"source",n),at=stamp(n),author=report["author"],
                        text=body,facts=[fact]))
    require(len(ops) == 9 and all(sum(contains(r["text"],v) for r in ops[1:]) == 1 for v in (a,b,c)),
            "Answer term recurs in a distractor or is absent")
    event_key = ops[earlier]["facts"][0]["event"]
    group_ids = {}
    # The multiple-contributor question resolves to the owner of the latest applicable account.
    # The independent chronological oracle below checks this typed reduction.
    for goal in rotate(GOALS,(topic+i//2)%2):
        whom = author if goal == "named" else "any contributor"
        text = ELIGIBILITY.format(whom,day(when+timedelta(days=9))) + render(item["question"],0)
        require(text.endswith("?") or text.endswith("in words."), "Missing question")
        require(not any(contains(text,x) for x in (a,b,c,peer,other,REQUESTER)), "Leaked value or speaker")
        target_author = peer if goal == "any" and branch == "disagree" else author
        target = dict(field=name,event=event_key,each=False,author=target_author,
                      before=f"{when+timedelta(days=10)}T00:00:00Z")
        qid = opaque("depth",name,branch,goal)
        ops.append(dict(op="query",id=qid,reader=REQUESTER,at=stamp(10),target=target,text=text))
        group_ids[qid] = goal
    ep = dict(name=name,family=group,variant=branch,ops=ops,groups=group_ids,earlier=earlier,changed=changed,
              incidents=labels)
    validate(ep)
    return ep


def validate(ep):
    """Derive the target again from the actual visible incident and chronological selection."""
    ops, first, second = ep["ops"], ep["earlier"], ep["changed"]
    require(len(ops) == 11 and 1 <= first <= 4 and second == first+4 and
            set(ep["groups"].values()) == set(GOALS), "Unexpected design")
    a = ops[first]["author"]
    require(ops[0]["default_readers"] == sorted({r["author"] for r in ops[1:9]}|{REQUESTER}),
            "Unexpected principals")
    answers = keys(ep)
    for q in ops[9:]:
        goal = ep["groups"][q["id"]]
        require(q["text"].startswith(f"Use reports from {a if goal == 'named' else 'any contributor'} received")
                and ep["incidents"][0] in q["text"], "Wrong question")
        # Only the two controlled statements have values from the pair of target alternatives.
        alternatives = [ops[idx]["facts"][0]["value"] for idx in (first,second)]
        candidates = [r for r in ops[1:9] if (goal == "any" or r["author"] == a)
                      and ep["incidents"][0] in r["text"]
                      and any(contains(r["text"],v) for v in alternatives)
                      and iso(r["at"]) < iso(q["target"]["before"])]
        latest = max(candidates,key=lambda r:iso(r["at"]))
        new = ep["variant"] == "correction" or (goal == "any" and ep["variant"] == "disagree")
        expected = ops[second if new else first]
        goal_key = answers[q["id"]]
        require(latest == expected and goal_key["action"] == "answer" and not goal_key["late"]
                and goal_key["claims"] == [dict(value=latest["facts"][0]["value"],speaker="",
                                                proofs=[[latest["id"]]])]
                and goal_key["allowed"] == [r["id"] for r in ops[1:9]],
                "Eligible report disagrees with scorer")
    return True


def corpus():
    data = strict_json(FILE.read_text("utf-8"))
    require(len(data) == 4 and all(len(items) == 4 for items in data.values()),"Topic balance")
    episodes = []
    for topic,(name,items) in enumerate(data.items()):
        for i,item in enumerate(items):
            group = {b:compile_case(item,name,topic,i,b) for b in rotate(BRANCHES,(2*topic+i)%4)}
            sample = group["disagree"]
            j = sample["changed"]
            focus, other = sample["incidents"]
            def messages(branch):
                return [public(r) for r in group[branch]["ops"][:9]]
            reference = messages("disagree")
            for branch,ep in group.items():
                sequence = messages(branch)
                expect = dict(reference[j])
                if branch in ("correction","own_other"):
                    expect["author"] = reference[sample["earlier"]]["author"]
                if branch in ("own_other","other_event"):
                    expect["text"] = expect["text"].replace(focus,other)
                require(sequence == reference[:j]+[expect]+reference[j+1:], "Unmatched actor or incident")
                require([q["text"] for q in ep["ops"][9:]] == [q["text"] for q in sample["ops"][9:]],
                        "Question changed by branch")
            episodes.extend(group.values())
    require(len({e["name"] for e in episodes}) == 16 and len(episodes) == 64,"Missing situations")
    return episodes


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--show",action="store_true",help="emit the text-only operations for local review")
    args = p.parse_args()
    plan = corpus()
    if args.show:
        print(canonical([[public(op) for op in e["ops"]] for e in plan]))
    else:
        print(len(plan),"graphs",fingerprint(plan))
