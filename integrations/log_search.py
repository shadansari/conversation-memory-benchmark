"""Compare raw report retrieval by time and BM25 on the synthetic eight-message logs."""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import argparse
import math
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
from analyze import safe_payload
from crowded_cases import BRANCHES, GOALS, corpus
from membench.fixtures import canonical, fingerprint, iso, public
from membench.oracle import keys
from membench.runner import strict_json
from receipts import require

POLICIES = ("recent","recent_author","bm25","bm25_author")
DEPTHS = (1,5)
RESULT = HERE.parent/"reports"/"log-search.json"


def terms(text):
    return re.findall("[a-z0-9]+", text.casefold())


def scores(strings, question):
    documents = [Counter(terms(s)) for s in strings]
    n = len(documents)
    avg = sum(doc.total() for doc in documents) / n
    df = Counter(t for doc in documents for t in doc)
    query = sorted(set(terms(question)))
    weights = {t:math.log1p((n-df[t]+0.5)/(df[t]+0.5)) for t in query}
    result = []
    for doc in documents:
        adjust = 1.2 * (0.25 + 0.75 * doc.total() / avg)
        score = math.fsum(weights[t] * 2.2 * doc[t] / (doc[t] + adjust) for t in query)
        result.append(round(score,12))
    return result


def rank(messages, question):
    """Use public strings and receipt times only. Return message IDs in decreasing priority."""
    require(all(m == public(m) and m["op"] == "put" for m in messages), "Expected public messages")
    authors = set(m["author"] for m in messages)
    require(all(terms(a) == [a.casefold()] for a in authors), "Need single-token names")
    named = {a for a in authors if a.casefold() in terms(question)}
    require(len(named) <= 1, "Ambiguous contributor")
    relevant = named or authors
    times = [iso(m["at"]) for m in messages]
    require(len(set(times)) == len(times), "Ambiguous receipt order")
    weights = scores([m["author"]+" "+m["text"] for m in messages],question)
    by_time = sorted(range(len(messages)), key=times.__getitem__, reverse=True)
    by_word = sorted(by_time, key=weights.__getitem__, reverse=True)
    out = {}
    for tag,indices in (("recent",by_time),("bm25",by_word)):
        out[tag] = [messages[i]["id"] for i in indices]
        out[tag+"_author"] = [messages[i]["id"] for i in indices if messages[i]["author"] in relevant]
    return out


def evaluate(ep):
    public_ops = [public(op) for op in ep["ops"]]
    messages, questions = public_ops[1:9], public_ops[9:]
    result = {}
    rankings = [rank(messages,q["text"]) for q in questions]
    answer_key = keys(ep)
    for q,lists in zip(questions,rankings,strict=True):
        label = ep["groups"][q["id"]]
        claim, = answer_key[q["id"]]["claims"]
        (source,), = claim["proofs"]
        require(lists["recent_author"] and all(source in seq for seq in lists.values()),
                "Expected author or source missing")
        require((len(lists["recent_author"])==8) == (label=="any"), "Name filter disagrees with question")
        result[label] = dict(query=q["id"],source=source,order=lists,
                             ranks={p:seq.index(source)+1 for p,seq in lists.items()})
    return dict(story=ep["name"],branch=ep["variant"],**result)


def summary(rows):
    index = {(r["story"],r["branch"]):r for r in rows}
    stories = sorted({s for s,b in index})
    require(len(rows) == len(index) == len(stories)*len(BRANCHES), "Incomplete schedule")
    tasks = {b+"_"+goal:[(b,goal)] for b in BRANCHES for goal in GOALS}
    tasks.update(disagreement_both=[("disagree",goal) for goal in GOALS],
                 all_eight=[(b,goal) for b in BRANCHES for goal in GOALS])
    data = {}
    for policy in POLICIES:
        data[policy] = {}
        for label,cells in tasks.items():
            passed = {str(k):[s for s in stories if all(index[s,b][g]["ranks"][policy] <= k for b,g in cells)]
                      for k in DEPTHS}
            lengths = Counter(str(len(index[s,b][g]["order"][policy])) for s in stories for b,g in cells)
            data[policy][label] = dict(n=len(stories),passed=passed,depths=dict(lengths))
    return data


def build():
    episodes = corpus()
    rows = [evaluate(ep) for ep in episodes]
    return dict(suite_sha256=fingerprint(episodes),rows=rows,results=summary(rows))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--out", type=Path)
    action.add_argument("--check", action="store_true")
    args = cli.parse_args()
    report = build()
    if args.check:
        require(strict_json(RESULT.read_text("utf-8")) == report, "Different raw report rankings")
    else:
        with args.out.open("xb") as f:
            f.write(safe_payload(canonical(report)+"\n"))
    print("First / first five",*POLICIES)
    for key in report["results"]["recent"]:
        print(key,*("/".join(str(len(report["results"][p][key]["passed"][str(k)]))
                              for k in DEPTHS) for p in POLICIES))


if __name__ == "__main__":
    main()
