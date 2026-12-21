"""Reconstruct the layout comparison solely from the exported prompts, message words and replies."""
import argparse
from datetime import datetime
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from verify_displays import MODELS, check, exported, facts, grade, latest, screen


def by_source(data):
    """Erase arbitrary numbering before comparing two displays. Keep each literal note intact."""
    headers = data["display"]["reports"]
    notes = data["display"]["evidence"]
    labels = data["labels"]
    check(len(headers) == len(notes) == 2, "Expected a pair of reports and a pair of notes")
    header_ids = [labels[h["label"]] for h in headers]
    links = [labels[n["reports"][0]] for n in notes if len(n["reports"]) == 1]
    check(len(links) == 2 and set(links) == set(header_ids) == set(labels.values()), "Lost source")
    text = dict(zip(links,[n["text"] for n in notes],strict=True))
    return header_ids,links,text


def recount(rows,original):
    words = json.loads((HERE/"attribution_cases.json").read_bytes())
    eligible = {}
    for group in words.values():
        for s,x,y,*_ in group:
            messages = original[s,"any","late","full"]
            known = facts(messages,[x,y])
            found = original[s,"any","late","returned"]
            if screen(found["display"],found["labels"],known):
                eligible[s] = known
    check(len(eligible)==34 and len(rows)==32*len(eligible),"Different sample")
    results = {m:[] for m in MODELS}
    for key,item in rows.items():
        story,goal,assignment,policy = key
        known = eligible[story]
        display,labels = item["display"],item["labels"]
        ids,links,text = by_source(item)
        headers = {labels[h["label"]]:h for h in display["reports"]}
        later = max(headers,key=lambda k:datetime.fromisoformat(headers[k]["received"]))
        expected = latest(known,display["question"],headers)
        check(later == expected[0], "Named the wrong contributor")
        code = headers[later]["label"]
        dates = {k:v["received"] for k,v in headers.items()}
        given = {k:v[2] for k,v in known.items()}
        check(sorted(given.values()) == sorted(dates.values()), "New dates")
        check(assignment == ("recorded" if given == dates else "swapped"), "Wrong receipt assignment")
        order = sorted(known,key=lambda k:datetime.fromisoformat(known[k][2]))
        question = ("any" if "from any contributor," in display["question"] else
                    ("first" if later==order[0] else "peer"))
        check(goal == ("any" if question=="any" else "named"), "Wrong question")
        prior = original[story,question,"late","returned"]
        check(by_source(prior)[2] == text and
              display == dict(prior["display"],reports=display["reports"],evidence=display["evidence"]),
              "A note, question or context changed")
        check(policy == f"note{links.index(later)+1}-header{ids.index(later)+1}-{code}",
              "Wrong displayed position or source number")
        for m in MODELS:
            scores = grade(item["readers"][m]["result"],expected)
            def score(k):
                return None if "ungraded" in scores else k in scores
            results[m].append([*key,score("citation_only"),score("cited")])
    policies = {f"note{a}-header{b}-R{c}" for a,b,c in product((1,2),repeat=3)}
    check(set(rows)==set(product(eligible,("any","named"),("recorded","swapped"),policies)),
          "Incomplete crossing")
    return {m:sorted(rows) for m,rows in results.items()}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("layout",type=Path)
    cli.add_argument("--originals",type=Path,required=True)
    args = cli.parse_args()
    tag,rows = exported(args.layout)
    before,source = exported(args.originals)
    check(tag=="layout" and before=="goal-study","Expected the layout comparison and original messages")
    print(json.dumps(recount(rows,source),sort_keys=True))


if __name__=="__main__":
    main()
