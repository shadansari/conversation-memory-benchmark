"""Short, standalone recount from the two raw files. No benchmark or scoring imports."""
import argparse
from collections import Counter
from datetime import datetime
import gzip
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
# Name rotation for the released 48 cases, in topic order.
NAMES = ("Ilia Ravi", "Cami Oren", "Nori Bela", "Zev Jia", "Una Evan", "Sol Lian",
         "Arin Ada", "Ira Teo", "Mira Remy", "Kai Vera", "Rina Hugo", "Davi Noor")
END = datetime.fromisoformat("2031-08-19T00:00:00Z")


def valid(hit):
    start, end = hit["valid_at"], hit["invalid_at"]
    return ((not start or datetime.fromisoformat(start) < END) and
            (not end or datetime.fromisoformat(end) >= END))


def correct(reply, value, name, source):
    claims = reply.get("claims", [])
    if reply.get("action") != "answer" or len(claims) != 1:
        return False
    claim, = claims
    return (claim["value"].strip().casefold() == value.casefold() and claim["sources"] == [source]
            and claim["speaker"].strip().casefold() in ("",name.casefold()))


def design():
    cases = json.loads((ROOT/"integrations/attribution_cases.json").read_bytes())
    key = {}
    for topic, group in enumerate(cases.values()):
        for i,(story,a,b,_,_) in enumerate(group):
            # The values are single ASCII words. The order reverses every two items and every topic.
            first, second = (a,b) if (topic+i//2) % 2 == 0 else (b,a)
            author = NAMES[(topic+5*i) % 12].split()[i % 2]
            key[story] = author, first, second
    return key


def recount(experiment="study"):
    key = design()
    pair = {}
    lost = []
    total = Counter()
    with gzip.open(ROOT/"reports"/experiment/"graphiti.jsonl.gz") as f:
        records = map(json.loads, f)
        for batch in zip(*([records]*5),strict=True):
            reset, first, second, early, late = batch
            story, arm = late["story"], late["variant"]
            if [r["op"] for r in batch] != ["reset","put","put","query","query"] or any(
                    (r["story"],r["variant"]) != (story,arm) for r in batch):
                raise ValueError("Unexpected two-message history")
            if arm not in ("disagree", "correction"):
                continue
            name, a, b = key[story]
            target = (first["id"],a) if arm == "disagree" else (second["id"],b)
            source, value = target
            raw = late["hits"]
            kept = [hit for hit in raw if valid(hit)]
            can_cite = any(source in h["sources"] for h in kept)
            cited = correct(late["answers"]["derived"].get("reply",{}),value,name,source)
            if (story,arm) in pair:
                raise ValueError("Repeated branch")
            pair[story,arm] = cited, can_cite
            if arm == "disagree":
                def found(hits):
                    return any(source in h["sources"] and re.search(r"\b"+re.escape(a)+r"\b",h["text"],re.I)
                               for h in hits)
                total["searched"] += 1
                total["before"] += bool(found(raw))
                total["kept"] += bool(found(kept))
                if found(raw) and not found(kept):
                    lost.append(story)
                    total["lost"] += 1
                    total["lost_ordinary_cited"] += cited
                    total["lost_no_label"] += not can_cite
                    total["lost_cited_and_no_label"] += cited and not can_cite
    if len(pair) != 2*len(key) or len(key) != 48:
        raise ValueError("Missing critical branch in this study")
    for story in key:
        d,c = pair[story,"disagree"],pair[story,"correction"]
        total["ordinary_pairs"] += d[0] and c[0]
        total["both_labels_still_available"] += d[1] and c[1]
    return dict(total, loss_cases=sorted(lost))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--experiment", choices=("study","wording"), default="study",
                     help="Both schedules use the same design, first source and answer key")
    print(json.dumps(recount(cli.parse_args().experiment),sort_keys=True,indent=2))
