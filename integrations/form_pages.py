"""Generate standalone reviewer worksheets containing only the blinded, blank assignment."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE)]
import blind
import state_review
from membench.fixtures import canonical, fingerprint
from receipts import require


def assignment(items, task, reviewer):
    require(task in state_review.LABELS and reviewer in ("a","b"), "Unknown assignment")
    sequence = sorted(items,key=lambda k:fingerprint([reviewer,k]))
    rows = []
    for code in sequence:
        values = items[code]["content"]
        require(set(values)==set(state_review.FIELDS[task]), "Unexpected fields in blind assignment")
        rows.append(dict(item=code,**{k:blind.field(v) for k,v in values.items()}))
    return dict(task=task,reviewer=reviewer,fields=state_review.fields(task),rows=rows,
                steps=list(state_review.LABELS[task]),labels=state_review.LABELS[task])


def render(data):
    template = (HERE/"form-template.html").read_text("utf-8")
    require(template.count("@@ASSIGNMENT@@") == 1, "Wrong form template")
    raw = canonical(data).replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    return template.replace("@@ASSIGNMENT@@",raw).encode("utf-8")


def pages(root):
    output = {}
    assignments = (("focus","key","questions"),("focus","evidence","evidence"),("focus","reply","replies"),
                   ("crowded","key","messages"),("crowded","evidence","support"))
    for scope,question,title in assignments:
        items = state_review.material(root,question,scope)
        task = state_review.assignment_task(scope,question)
        for r in ("a","b"):
            data = assignment(items,task,r)
            output[title+"-"+r+".html"] = render(data)
    return output


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reports",type=Path,default=HERE.parent/"reports")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--out",type=Path)
    action.add_argument("--check",type=Path)
    args = cli.parse_args()
    output = pages(args.reports)
    if args.out:
        args.out.mkdir(mode=0o700,parents=True,exist_ok=False)
    for name,raw in output.items():
        if args.check:
            require((args.check/name).read_bytes() == raw, "Different worksheet "+name)
        else:
            with (args.out/name).open("xb") as f:
                f.write(raw)
        print(name,len(raw),"bytes")
