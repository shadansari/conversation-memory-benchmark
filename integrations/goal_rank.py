"""Cross changes at rank one with changes in direct answers on exactly the same searches."""
from __future__ import annotations

from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import analyze as journal
import check_stalebench as rules
import crossread
import objectives
from membench.fixtures import canonical, fingerprint
from membench.runner import strict_json
from membench.trace import contains
from reader import context
from receipts import require, load_records

RANK = ("promoted","displaced","kept","absent")
ANSWER = ("gain","loss","pass","miss","ungraded")


def transition(a, b, states):
    if a is None or b is None:
        require(len(states) == 5, "A missing rank must count as absent")
        return states[4]
    gain,loss,both,neither = states[:4]
    if a == b:
        return both if a else neither
    return loss if a else gain


def evidence(job, expected):
    """Read the exact reader input. Preserve duplicated notes and their source assignments."""
    payload, mapping = context(*job["args"])
    claim, = job["gold"]["claims"]
    source, = claim["proofs"][0]
    visible = []
    positions = []
    for pos,entry in enumerate(payload["evidence"],1):
        ids = [mapping[k] for k in entry["reports"]]
        visible.append(fingerprint([entry["text"],ids]))
        if source in ids and contains(entry["text"],claim["value"]):
            positions.append(pos)
    rank = positions[0] if positions else None
    require(len(visible) <= 5 and rank == (expected if expected is not None and expected <= 5 else None),
            "First linked word in displayed notes differs from the selector record")
    return dict(rank=rank,label=source in mapping.values(),notes=visible,headers=payload["reports"],
                question=payload["question"],source=source,token=job["token"])


def compare(before,after,a,b):
    require((before["question"],before["source"]) == (after["question"],after["source"]),
            "Different question or correct report")
    same = before["token"] == after["token"]
    same_notes = sorted(before["notes"]) == sorted(after["notes"])
    same_headers = before["headers"] == after["headers"]
    ordering = "unchanged" if same else "order" if same_notes and same_headers else "content"
    if same:
        require(before == after and a is b, "Identical input with a different result")
    if ordering == "order":
        require(before["notes"] != after["notes"], "Unknown presentation change")
    return dict(first=before["rank"],second=after["rank"],
                rank=transition(before["rank"] == 1,after["rank"] == 1,RANK),
                answer=transition(a,b,ANSWER),presentation=ordering,
                same_notes=same_notes,same_headers=same_headers,
                literal=after["rank"] is not None,label=after["label"],before=a,after=b)


def table(items, scores):
    matrix = {r:{c:[] for c in ANSWER} for r in RANK}
    for story,row in items.items():
        matrix[row["rank"]][row["answer"]].append(story)
    for col,key in (("gain","gains"),("loss","losses"),("ungraded","unknown")):
        require(sorted(s for row in matrix.values() for s in row[col]) == sorted(scores[key]),
                "Answer transitions differ from the question comparison")
    require(len(items) == scores["n"] and sum(r["before"] is True for r in items.values()) == scores["before"]
            and sum(r["after"] is True for r in items.values()) == scores["after"], "Different answer sample")
    return dict(matrix=matrix, cases=items)


def classify(cell, result, key):
    d = dict(call=cell["call"],format=cell["format"])
    if cell["format"] != "scored":
        return d
    reply = result["reply"]
    sources = [s for claim in reply["claims"] for s in claim["sources"]]
    return dict(d, action=reply["action"],claims=reply["claims"],source=key,
                cites_target=key in sources,cites_other=any(s!=key for s in sources))


def build(root,phase):
    folder = root/("readers-goal-"+phase)
    comparison = objectives.build(root,phase)
    require(comparison == strict_json((folder/"comparison.json").read_text("utf-8")),
            "Different primary question results")
    ranks = rules.build(root,phase)
    require(ranks == strict_json((root/phase/"stalebench.json").read_text("utf-8")) and
            comparison["plan"]["revision"] == ranks["revision"], "Different selector revision")
    observed = sorted(comparison["plan"]["observed"])
    ranking = {x["story"]:x["arms"] for x in ranks["rows"]
               if x["deadline"]=="late" and x["branch"]=="disagree"}
    require(observed == sorted(ranking), "Different populations for ranking and responses")
    jobs,_ = crossread.plan(root,"goal-"+phase)
    readers = {}
    for m,r in comparison["readers"].items():
        records = load_records(folder/m,"answers")
        index = {(x["story"],x["target"],x["policy"]):x for x in r["grades"]}
        selections = {}
        for policy in ("valid_first","valid_only"):
            targets = {}
            for target in objectives.TARGETS:
                measure = "named" if target=="first" else "latest"
                rows = {}
                for story in observed:
                    pair = []
                    for p in ("returned",policy):
                        cell = index[story,target,p]
                        item = evidence(jobs[cell["call"]-1],ranking[story][p][measure])
                        require(item["token"] == cell["token"] and item["label"] == cell["available"] and
                                (item["rank"] is not None) == cell["literal"], "Different reader presentation")
                        pair.append((cell,item))
                    (a,first),(b,second) = pair
                    row = compare(first,second,a["cited"],b["cited"])
                    if row["answer"] in ("loss","gain","ungraded"):
                        row["responses"] = [classify(x,records[x["call"]-1]["result"],e["source"]) for x,e in pair]
                    rows[story] = row
                targets[target] = table(rows,r["vs_returned"][policy]["groups"][target])
            selections[policy] = targets
        readers[m] = selections
    return dict(study=phase,observed=observed,missing=comparison["plan"]["missing"],readers=readers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment",required=True,choices=("study","wording"))
    parser.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--out",type=Path)
    action.add_argument("--check",action="store_true")
    args=parser.parse_args()
    data=build(args.reports,args.experiment)
    if args.check:
        path=args.reports/("readers-goal-"+args.experiment)/"ranks.json"
        require(data == strict_json(path.read_text("utf-8")), "Ranking and answer table differs from replay")
    else:
        with args.out.open("xb") as f:
            f.write(journal.safe_payload(canonical(data)+"\n"))
    for name,policy in data["readers"].items():
        table=policy["valid_first"]["any"]["matrix"]["promoted"]
        print(name,"latest report promoted",{k:len(v) for k,v in table.items()})


if __name__ == "__main__":
    main()
