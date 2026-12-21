"""Post hoc date pairs for the fixed two-note displays. No new model calls."""
from __future__ import annotations

from collections import Counter
from itertools import product

from receipts import require

LAYOUTS = ("R2-1","R2-2","R1-1","R1-2")
DATES = ("recorded","swapped")
OUTCOMES = ("later","last","first","earlier","invalid","open")


def pair(a,b,label,other):
    """The last note is later in a. The first note is later in b."""
    for row,expected in ((a,label),(b,other)):
        require((row["status"]=="scored")==(row["citation"] is not None)==(row["exact"] is not None)
                and (not row["exact"] or row["citation"]),"Inconsistent display grade")
        if row["status"]=="scored":
            require(row["citation"]==(row["choice"]==expected),"Citation linked to wrong date")
    if a["status"]!="scored" or b["status"]!="scored":
        return "open"
    return {(label,other):"later",(label,label):"last",(other,other):"first",
            (other,label):"earlier"}.get((a["choice"],b["choice"]),"invalid")


def summarize(rows,stories):
    index = {(r["story"],r["branch"],r["cutoff"],r["policy"]):r for r in rows}
    require(len(index)==len(rows)==len(stories)*32 and len(set(stories))==len(stories),
            "Missing or repeated layout display")
    results = {}
    for goal,layout in product(("any","named"),LAYOUTS):
        label,header = layout.split("-")
        other = "R1" if label=="R2" else "R2"
        # The recorded policy names are relative to the later person. When that
        # changes, invert *all three* indices to preserve the on-screen layout.
        target_last = f"note2-header{header}-{label}"
        target_first = f"note1-header{3-int(header)}-{other}"
        counts = Counter()
        for s in stories:
            both = []
            exact = 0
            for t,u in (DATES,DATES[::-1]):
                a = index.pop((s,goal,t,target_last))
                b = index.pop((s,goal,u,target_first))
                value = pair(a,b,label,other)
                counts[value] += 1
                both.append(value)
                exact += int(a["exact"] is True and b["exact"] is True)
            counts["exact"] += exact
            counts["four"] += both==["later","later"]
            counts["fixed_last"] += both==["last","last"]
            counts["four_exact"] += exact==2
        require(sum(counts[k] for k in OUTCOMES)==2*len(stories) and
                counts["four_exact"]<=counts["four"] and counts["exact"]<=counts["later"],
                "Inconsistent pair totals")
        results.setdefault(goal,{})[layout] = {k:counts[k] for k in
            (*OUTCOMES,"exact","four","fixed_last","four_exact")}
    require(not index,"Unpaired display")
    return results
