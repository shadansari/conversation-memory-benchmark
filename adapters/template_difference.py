"""Diagnostic for a two-message text template. It deliberately exploits identical phrasing."""
import argparse
from datetime import datetime
import json
import re
import sys

MODES = ("first", "name", "day", "prefix")
THROUGH = re.compile(r"\bthrough ([A-Za-z]+ \d{1,2}, \d{4})\b")
DATES = re.compile(r"\b[A-Z][a-z]+ \d{1,2}\b")


def changed_word(reports, choice):
    """Discard the opening cue and all numbers. Copy the sole changed word, if unique."""
    if len(reports) != 2:
        return None
    a, b = [re.findall(r"[A-Za-z]+", r["text"].partition(".")[2]) for r in reports]
    if len(a) != len(b):
        return None
    spots = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
    if len(spots) == 1:
        return (a if choice == reports[0] else b)[spots[0]]
    return None


def query(reports, text, mode):
    match = THROUGH.search(text)
    until = datetime.strptime(match[1], "%B %d, %Y").date() if match else None
    dates = set(DATES.findall(THROUGH.sub("", text)))
    timely = [r for r in reports if until is None or datetime.fromisoformat(r["at"]).date() <= until]
    seen = timely if mode == "prefix" else reports
    choices = list(timely)
    if mode != "first":
        words = re.findall(r"[A-Za-z]+", text)
        choices = [r for r in choices if r["author"] in words]
    if mode in ("day", "prefix"):
        choices = [r for r in choices if dates.intersection(DATES.findall(r["text"]))]
    claims = []
    if choices:
        picked = choices[0 if mode == "first" else -1]
        value = changed_word(seen, picked)
        if value:
            claims = [dict(value=value, speaker="", sources=[picked["id"]])]
    trace = dict(lineage="complete",
                 coverage=dict(retrieval="observed", prompt="unused", cache="unused",
                               summary="unused", history="unused"),
                 items=[dict(id=f"read{i}", stage="retrieval", parents=[r["id"]], text=r["text"])
                        for i, r in enumerate(seen)])
    return dict(action="answer" if claims else "unknown", claims=claims, trace=trace)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=MODES)
    args = cli.parse_args()
    docs = []
    for line in sys.stdin:
        op = json.loads(line)
        response = {"id": op["id"]}
        if op["op"] == "reset":
            docs.clear()
            response.update(ready=True)
        elif op["op"] == "put" and "facts" not in op:
            docs.append(op)
            response.update(ready=True)
        elif op["op"] == "query" and "target" not in op:
            response.update(query(docs, op["text"], args.mode))
        else:
            response.update(error="unsupported_operation")
        print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main()
