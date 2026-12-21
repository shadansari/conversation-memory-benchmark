"""Prepare human interpretation of new fictional stories before any system is evaluated."""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
import re
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import blind
import form_pages
from membench.fixtures import canonical, fingerprint
from membench.runner import strict_json
from receipts import require
import state_review

FIELDS = dict(author=48,peer=48,start=10,finish=10,question=400,original=800,change=800,agreement=800,other=800)
VARIANTS = {"disagree":("change","peer"),"correction":("change","author"),
            "agree":("agreement","peer"),"other_event":("other","peer"),"own_other":("other","author")}


def fold(text):
    return " ".join(text.lower().split())


def named(text,name):
    def bound(c):
        return unicodedata.category(c)[0] not in "LMN"
    for m in re.finditer(re.escape(fold(name)),fold(text)):
        if (m.start()==0 or bound(m.string[m.start()-1])) and (
                m.end()==len(m.string) or bound(m.string[m.end()])):
            return True
    return False


def validate(story):
    """Check format and the sender contrast only. A person must assess meaning and provenance."""
    require(isinstance(story,dict) and story.keys()==set(FIELDS)|{"fictional","format"}
            and story["format"]=="fictional-accounts/1" and story["fictional"] is True,
            "Expected a complete fictional story from write-story.html")
    for k,n in FIELDS.items():
        text = story[k]
        require(isinstance(text,str) and 0<len(text.encode("utf-16-le"))<=2*n and
                text==unicodedata.normalize("NFC",text.strip()) and
                not re.search(r"[\x00-\x1f\x7f@]|://",text),"Check the "+k+" field")
    for k in ("author","peer"):
        value = story[k]
        require(value[0].isalpha() and "  " not in value and
                all(c in " ’'-" or unicodedata.category(c)[0] in "LM" for c in value),"Use two fictional names")
    author,peer = story["author"],story["peer"]
    require(fold(author)!=fold(peer) and named(story["question"],author)
            and not named(story["question"],peer),"Question must identify just the first writer")
    require(len({fold(story[k]) for k in ("change","agreement","other")})==3 and
            fold(story["original"])!=fold(story["change"]),"Inspect repeated messages")
    require(all(re.fullmatch(r"[1-9][0-9]{3}-[0-9]{2}-[0-9]{2}",story[k]) for k in ("start","finish")),
            "Use calendar dates")
    require(date.fromisoformat(story["start"])<date.fromisoformat(story["finish"])<date.max,
            "Check the two receipt dates")


def questions(stories):
    """Return opaque items and a private index. Neither contains any suggested answer or proof."""
    items,seen = {},set()
    for s in stories:
        validate(s)
        code = fingerprint(s)
        require(code not in seen,"Repeated story. Check the intake before forming assignments.")
        seen.add(code)
        asked = (date.fromisoformat(s["finish"])+timedelta(days=1)).isoformat()+"T12:00:00Z"
        first = s["author"]+" · "+s["start"]+"T12:00:00Z · "+s["original"]
        for branch,(text,writer) in VARIANTS.items():
            second = s[writer]+" · "+s["finish"]+"T12:00:00Z · "+s[text]
            for day in ("start","finish"):
                question = "Use reports received through "+s[day]+" (UTC). "+s["question"]
                body = dict(first_message=first,second_message=second,question=question,asked_at=asked,zone="UTC")
                locator = dict(story=code,branch=branch,through=day)
                state_review.insert(items,body,locator)
    require(seen and len(items)==10*len(seen),"An item occurs more than once. Inspect overlapping stories.")
    return items


def assignment(items, reviewer):
    return dict(form_pages.assignment(items,"key",reviewer),collect_answer=True)


def write_forms(items,dest):
    require(not dest.resolve().is_relative_to(HERE.parent),"Keep private review files outside the checkout")
    data = {r:form_pages.render(assignment(items,r)) for r in ("a","b")}
    index = {code:row["links"][0] for code,row in items.items()}
    dest.mkdir(mode=0o700,parents=True,exist_ok=False)
    for r,body in data.items():
        with (dest/("interpret-"+r+".html")).open("xb") as f:
            f.write(body)
    with (dest/"organizer.json").open("x",encoding="utf-8") as f:
        f.write(canonical(index)+"\n")


def compare(items,forms):
    """Compare judgments, keeping free text private. Agreement on a source cannot certify the value."""
    fields,options = state_review.fields("key"),state_review.LABELS["key"]
    require(not forms[0].samefile(forms[1]),"Provide two separately completed files")
    results = []
    for path,r in zip(forms,("a","b"),strict=True):
        responses = blind.read_form(path,fields,options,expected=items)
        require(list(responses)==[row["item"] for row in assignment(items,r)["rows"]],
                "Check reviewer assignment and row order")
        require(all(row["notes"].strip() for row in responses.values()),"Missing written interpretation")
        results.append(responses)
    a,b = results
    disagreement,ambiguous,unresolved = [],[],[]
    by_story = defaultdict(list)
    for k,item in sorted(items.items()):
        if a[k]["required_source"]!=b[k]["required_source"]:
            disagreement.append(k)
        if any(row["wording"]!="clear" for row in (a[k],b[k])):
            ambiguous.append(k)
        if any(row["required_source"] not in ("first","second") for row in (a[k],b[k])):
            unresolved.append(k)
        if k in disagreement or k in ambiguous or k in unresolved:
            by_story[item["links"][0]["story"]].append(k)
    return dict(questions=len(items),stories=len(items)//10,agreement=blind.agreement(a,b,fields,options),
                source_disagreement=disagreement,wording_concern=ambiguous,not_single_source=unresolved,
                flagged_by_story=dict(by_story),answers_to_read=len(items),
                reminder="Read both written answers on every item before deciding the key. No item was approved.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files",type=Path,nargs="+",help="Fresh, invented stories only. Keep them private.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out",type=Path,help="An unused folder outside the checkout")
    mode.add_argument("--compare",nargs=2,type=Path,metavar=("FORM_A","FORM_B"))
    args = parser.parse_args()
    stories = []
    for path in args.files:
        require(path.is_file() and path.stat().st_size<=30000,"Choose one small JSON file per story")
        stories.append(strict_json(path.read_text("utf-8")))
    items = questions(stories)
    if args.out:
        write_forms(items,args.out)
        print(len(stories),"candidate stories and",len(items),"interpretations per reviewer.")
        print("Keep the index private. Each person receives only their own blank worksheet.")
    else:
        print(canonical(compare(items,args.compare)))


if __name__=="__main__":
    main()
