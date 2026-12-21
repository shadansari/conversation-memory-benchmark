"""Regenerate the Markdown answer and paired-change tables from the archived comparisons."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT),str(ROOT/"integrations")]
MODELS = {"qwen":"Qwen","ministral":"Ministral"}
DOCS = {"crowded":"crowded","log":"log-search","depth":"list-length",
        "receipt-study":"receipt-order",
        "receipt-wording":"receipt-order",
        "pairs":"receipt-order",
        "single":"one-report",
        "layout":"source-layout",
        "cue-graphs":"version-cues",
        "cue-answers":"version-cues"}
VIEWS = {
    "crowded":{"returned":"Returned 5","valid_first":"Active first 5","valid_only":"Active only 5",
               "ten":"All notes","linked":"Linked messages","full":"All messages"},
    "log":{"recent":"Recent 5","bm25":"BM25 5","full":"All 8"},
    "depth":{"five":"Active first 5","all_first":"Active first all",
             "all_only":"Active only all","returned":"All returned"},
}
CONTRASTS = {
    "crowded":{"valid_first":"active first","ten":"all notes","linked":"linked messages","full":"all messages"},
    "log":{"recent_to_bm25":"recent to BM25","bm25_to_full":"BM25 to all"},
    "depth":{"five_to_all_first":"5 to all","all_only_to_all_first":"all active to all",
             "returned_to_all_first":"reorder full list"},
}
QUESTIONS = {k+"_"+q:label+", "+name for k,label in
             (("disagree","Disagreement"),("correction","Correction"),("other_event","Peer, other incident"),
              ("own_other","Own, other incident")) for q,name in (("named","named"),("any","latest"))}
SETS = dict(pair="Named disagreement and correction",goals="Both disagreement questions",
            all_named="All four named questions",all_latest="All four latest questions",all="All eight")
GOALS = {"named":"Named","any":"Latest"}


def line(*cells):
    return "| "+" | ".join(map(str,cells))+" |"


def tally(*values):
    return " / ".join(str(n) for n in values)


def changes(record):
    return tally(len(record["gains"]),len(record["losses"]),record["n"]-record["scoreable"])


def movement(record):
    return f'{record["before"]} → {record["after"]}'


def longer(phase,data,claims):
    readers = data["readers"]
    views = VIEWS[phase]
    def query(m,p,g):
        x = readers[m]["views"]
        return x[p][g] if phase=="crowded" else x[g][p]
    def total(p,groups,field="passed"):
        return tally(*(sum(len(query(m,p,k)[field]) for k in groups) for m in MODELS))

    rows = [line("Question or required set",*views.values())]
    labels = QUESTIONS | SETS
    if phase=="depth":
        labels.update(displaced="Ten displaced, named",missing_label="Nine missing labels, named")
    for g,name in labels.items():
        rows.append(line(name,*(total(p,[g]) for p in views)))
    for field,title in (("passed","Total passes"),("unresolved","Ungraded")):
        rows.append(line(title+", 128 questions",*(total(p,QUESTIONS,field) for p in views)))
    yield rows
    rows = [line("Reader and change","Named","Latest","Named pair","Both goals","All eight")]
    for m,name in MODELS.items():
        reader = readers[m]
        for comparison,label in CONTRASTS[phase].items():
            def change(g):
                return (reader["vs_returned"][comparison][g] if phase=="crowded"
                        else reader["changes"][g][comparison])
            rows.append(line(name+", "+label,*(changes(change(g)) for g in
                             ("disagree_named","disagree_any","pair","goals","all"))))
    yield rows
    if phase=="crowded":
        rows = [line("Reader and goal","Exact with citation","Source","Answer","In list")]
        for m,name in MODELS.items():
            pair = claims[m]["changes"]["returned_to_valid_first"]
            for g,title in GOALS.items():
                rows.append(line(name+", "+title.lower(),*(movement(pair[k][g])
                            for k in ("cited","citation_only","visible","in_list"))))
    else:
        rows = [line("Reader and display","Question","Cited","Source","Answer","Multiple","In list","Ungraded")]
        for m,name in MODELS.items():
            for p,label in views.items():
                for g,title in GOALS.items():
                    c = claims[m]["views"][p][g]
                    cols = [len(c["passed"][k]) for k in ("cited","citation_only","visible","in_list")]
                    rows.append(line(name+", "+label,title,*cols[:3],len(c["multiple"]),cols[3],len(c["ungraded"])))
    yield rows


def receipt(data):
    labels = {"any":"Latest","first":"First reporter","peer":"Second reporter",
              "names":"Both names","all":"All three"}
    def pair(c,e):
        return tally(len(c["passed"]),len(e["passed"]))
    def display(c,e,t,p):
        return pair(*(x["by_dates"][t]["orders"][p] for x in (c,e)))

    rows = [line("Reader","Question","Recorded, found","Recorded, reversed","Swapped, found",
                 "Swapped, reversed","All four","Two notes")]
    for m,name in MODELS.items():
        r = data["readers"][m]
        for key,label in labels.items():
            c,e = [r[k][key] for k in ("citation","exact")]
            grades = [display(c,e,t,p) for t in ("recorded","swapped") for p in ("returned","reverse")]
            rows.append(line(name,label,*grades,pair(c["four"],e["four"]),pair(c["two_notes"],e["two_notes"])))
    yield rows
    rows = [line("Reader","Later","Earlier","R1","R2","Order only","Other","No choice","First note","Last note")]
    for m,name in MODELS.items():
        x = data["readers"][m]["patterns"]["any"]
        groups = ("later","earlier","always_R1","always_R2","order_only","other","incomplete")
        rows.append(line(name,*(len(x["groups"][k]) for k in groups),
                         *(len(x["two_notes"][k]) for k in ("first_displayed","last_displayed"))))
    yield rows
    rows = [line("Reader","Dates","Question","Reverse, source","Reverse, cited","Active first",
                 "Active first, source","Active first, cited")]
    for m,name in MODELS.items():
        r = data["readers"][m]
        for t in ("recorded","swapped"):
            for key in ("any","first","peer"):
                c,e = [r[k][key]["by_dates"][t] for k in ("citation","exact")]
                rows.append(line(name,t.title(),labels[key],
                                 *(changes(d["vs_returned"]["reverse"]) for d in (c,e)),
                                 pair(c["orders"]["valid_first"],e["orders"]["valid_first"]),
                                 *(changes(d["vs_returned"]["valid_first"]) for d in (c,e))))
    yield rows


def positions(data):
    phases = {"study":"Original","wording":"Rephrased"}
    metrics = {"citation":"Source","exact":"Cited"}
    def combine(comparison):
        return movement(comparison)+" ("+changes(comparison)+")"

    rows = [line("Wording","Reader","Later","Test","Latest, first to last","Named, first to last",
                 "Latest to named, first","Latest to named, last")]
    for phase,title in phases.items():
        for m,name in MODELS.items():
            r = data[phase]["readers"][m]
            for label in ("R1","R2"):
                for metric,measure in metrics.items():
                    positions = r[metric]["positions"][label]
                    rows.append(line(title,name,label,measure,*(combine(positions[k]) for k in
                               ("latest","named","latest_to_named_1","latest_to_named_2"))))
    yield rows
    rows = [line("Wording","Reader","Test","Both names to Latest, all 48","Both names to Latest, two notes")]
    for phase,title in phases.items():
        for m,name in MODELS.items():
            for metric,measure in metrics.items():
                r = data[phase]["readers"][m][metric]
                rows.append(line(title,name,measure,combine(r["all_names_to_latest"]),combine(r["names_to_latest"])))
    yield rows
    counts = [data[phase]["readers"][m]["patterns"] for phase in phases for m in MODELS]
    rows = [line("Code","Original Qwen","Original Ministral","Rephrased Qwen","Rephrased Ministral")]
    for key in sorted({k for d in counts for k in d}):
        rows.append(line(key,*(d.get(key,0) for d in counts)))
    yield rows
    rows = [line("Reader","Test","Latest","Both names","All three")]
    for m,name in MODELS.items():
        for metric,measure in metrics.items():
            r = data["across"]["readers"][m][metric]
            rows.append(line(name,measure,*(combine(r[k]) for k in ("any","names","all"))))
    yield rows


def instruction(data):
    policies = {"returned":"Returned 5","valid_first":"Active first 5","ten":"All notes","full":"All messages"}
    rows = [line("Reader","View","Question","Cited","Source","Value","Multiple","In list","Ungraded")]
    for m,name in MODELS.items():
        reader = data["readers"][m]
        for p,policy in policies.items():
            counts = reader["views"][p]["counts"]
            for g,goal in GOALS.items():
                tests = ("cited","citation_only","visible","multiple","in_list","ungraded")
                rows.append(line(name,policy,goal,*(" → ".join(str(len(counts[t][g][k]))
                                 for t in ("original","single")) for k in tests)))
    yield rows
    rows = [line("Reader","View","Named change","Latest change","Both right","Both change","Latest gains from lists")]
    for m,name in MODELS.items():
        for p,policy in policies.items():
            c = data["readers"][m]["views"][p]["changes"]["cited"]
            rows.append(line(name,policy,changes(c["named"]),changes(c["any"]),movement(c["both"]),
                             changes(c["both"]),len(c["from_lists"])))
    yield rows
    rows = [line("Reader","Instruction","Named","Latest","Both","Named change","Latest change","Both change","Switches")]
    for m,name in MODELS.items():
        for mode in ("original","single"):
            c = data["readers"][m]["reordered"][mode]["cited"]
            groups = [c[k] for k in ("named","any","both")]
            rows.append(line(name,mode,*map(movement,groups),*map(changes,groups),len(c["switches"])))
    yield rows
    choices = json.loads((ROOT/"reports/readers-single/choices.json").read_bytes())
    rows = [line("Reader","View","Latest","Earlier","Multiple","Other","Ungraded","Losses to earlier")]
    for m,name in MODELS.items():
        for p,policy in policies.items():
            cases = choices[m][p]
            lost = data["readers"][m]["views"][p]["changes"]["cited"]["any"]["losses"]
            def pair(k):
                return " → ".join(str(len(cases[v][k])) for v in ("original","single"))
            rows.append(line(name,policy,*(pair(k) for k in ("latest","earlier","multiple","other","ungraded")),
                         len(set(lost) & set(cases["single"]["earlier"]))))
    yield rows


def layout(data):
    metrics = {"citation":"Source","exact":"Cited"}
    factors = {"note":"Note","header":"Header","label":"Number"}
    def combine(comparison):
        return movement(comparison)+" ("+changes(comparison)+")"
    for metric,measure in metrics.items():
        rows = [line("Reader",measure+" · later sender","Header","Label","Latest, first to last","Named, first to last")]
        for m,name in MODELS.items():
            r = data["readers"][m][metric]["tests"]
            for t,who in (("swapped","First"),("recorded","Second")):
                for h in (1,2):
                    for label in ("R1","R2"):
                        k = f"{t}-note1-header{h}-{label}"
                        rows.append(line(name,who,h,label,*(combine(r[g]["note"]["pairs"][k]) for g in ("any","named"))))
        yield rows
    for metric,measure in metrics.items():
        rows = [line("Reader",measure+" · question","Change","Before → after","Pairs + / − / ?",
                     "Stories + / − / = / ?","Changed","Ever + / ever −")]
        for m,name in MODELS.items():
            r = data["readers"][m][metric]["tests"]
            for g,goal in (("any","Latest"),("named","Named")):
                for f,title in factors.items():
                    item = r[g][f]
                    summary = item["summary"]
                    d,affected = item["directions"],item["affected"]
                    rows.append(line(name,goal,title,movement(summary),
                                     tally(*(summary[k] for k in ("gains","losses","ungraded"))),
                                     tally(*(len(d[k]) for k in ("gain","loss","tie","open"))),
                                     len(affected["changed"]),tally(len(affected["gains"]),len(affected["losses"]))))
        yield rows
    rows = [line("Reader","Check","Latest, 16","Named, 16","Both, 32")]
    for m,name in MODELS.items():
        for metric,measure in metrics.items():
            r = data["readers"][m][metric]["all"]
            rows.append(line(name,measure,*(tally(len(r[g]["passed"]),len(r[g]["unresolved"])) for g in
                             ("any","named","both"))))
    yield rows
    yield chime_choices(data)
    yield date_pairs(data)


def date_pairs(data):
    import layout_dates
    rows = [line("Reader","Ask","Last note","Its header","Later","Last","First","Earlier",
                 "Missing / ?","Exact","All four","Last twice","All exact")]
    for m,name in MODELS.items():
        summary = layout_dates.summarize(data["readers"][m]["rows"],data["plan"]["stories"])
        for goal,title in (("any","Latest"),("named","Named")):
            for key in layout_dates.LAYOUTS:
                r = summary[goal][key]
                rows.append(line(name,title,*key.split("-"),r["later"],r["last"],r["first"],r["earlier"],
                                 tally(r["invalid"],r["open"]),r["exact"],r["four"],r["fixed_last"],r["four_exact"]))
    return rows


def chime_choices(data):
    """Reproduce the example with the R numbers shown in each individual display."""
    import gzip
    keys = {}
    for m in MODELS:
        path = ROOT/"reports/readers-layout"/m/"answers.jsonl.gz"
        with gzip.open(path) as f:
            calls = [json.loads(s)["result"] for s in f]
        for r in data["readers"][m]["rows"]:
            if r["story"]!="chime":
                continue
            result = calls[r["call"]-1]
            if result["call"]!=r["call"]:
                raise ValueError("Different call order")
            def claim(c):
                labels = ["R"+str(result["shown"].index(s)+1) if s in result["shown"] else "?"
                          for s in c["sources"]]
                return c["value"]+" "+(", ".join(labels) or "—")
            if r["status"]!="scored":
                cell = "Ungraded"
            elif result["reply"]["action"]!="answer":
                cell = result["reply"]["action"]
            else:
                cell = " + ".join(claim(c) for c in result["reply"]["claims"])
            keys[m,r["branch"],r["cutoff"],r["policy"]] = cell
    if len(keys)!=64:
        raise ValueError("Missing chime reply")
    rows = [line("Latest account","Note","Header","Label","Latest Q","Latest M","Named Q","Named M")]
    for t,who in (("swapped","Ilia"),("recorded","Ravi")):
        for h in (1,2):
            for label in ("R1","R2"):
                for n in (1,2):
                    policy = f"note{n}-header{h}-{label}"
                    rows.append(line(who,n,h,label,*(keys[m,g,t,policy] for g in ("any","named") for m in MODELS)))
    return rows


OPENINGS = {"both":"Both","initial":"First only","final":"Second only","plain":"Neither"}
BRANCH = {"disagree":"Disagreement","correction":"Correction"}


def cue_evidence(data):
    rows = [line("Opening","Story","Observed","Found","Left","Lost","With no label","End at second","Possible losses")]
    for v,name in OPENINGS.items():
        for b,branch in BRANCH.items():
            d = data["versions"][v][b]
            lo,hi = d["loss_bounds"]
            rows.append(line(name,branch,d["observed"],*(len(d[k]) for k in
                        ("before","after","lost","lost_label","end_at_second")),f"{lo}–{hi}"))
    yield rows
    rows = [line("Opening","Both observed","Word and link","Label","Disagreement labels","Correction labels")]
    for v,name in OPENINGS.items():
        d = data["versions"][v]
        pair = d["paired"]
        def shift(x,a,b):
            return f"{len(x[a])} → {len(x[b])}"
        rows.append(line(name,pair["observed"],shift(pair,"before","after"),
                        *(shift(z,"label_before","label_after") for z in (pair,d["disagree"],d["correction"]))))
    yield rows
    for b,branch in BRANCH.items():
        rows = [line(branch+" · openings","Paired","Lost in both","Only before","Only after","Neither",
                     "First snapshot","Second snapshot","Returned set","Filtered set")]
        for key in ("both_to_plain","both_to_initial","both_to_final","initial_to_plain","final_to_plain"):
            a,z = key.split("_to_")
            contrast = data["comparisons"][key][b]
            rows.append(line(OPENINGS[a]+" → "+OPENINGS[z].lower(),contrast["n"],
                         *(len(contrast["lost"][k]) for k in ("both","first_only","second_only","neither")),
                         *(len(contrast["changed"][k]) for k in ("first","second","raw","filtered"))))
        yield rows


def cue_read(data):
    for population,title in (("scheduled","All"),("common","Common")):
        rows = [line("Reader",title+" · openings","History","Observed","Correct before → after","Gains / losses / open",
                     "Ungraded before / after","Right twice","Wrong twice")]
        for m,model in MODELS.items():
            for v in ("both","plain"):
                r = data["readers"][m][population][v]
                for k,kind in (BRANCH | {"paired":"Both"}).items():
                    t = r[k]["change"]
                    rows.append(line(model,OPENINGS[v],kind,t["n"],movement(t),changes(t),
                                     tally(t["before_unresolved"],t["after_unresolved"]),
                                     t["matrix"]["pass"]["pass"],t["matrix"]["miss"]["miss"]))
        yield rows


def cue_sensitivity(data):
    rows = [line("Reader","Openings","Answer rule","Disagreement","Correction","Total",
                 "Gains / losses / open","Opposite in one story","Both right")]
    for m,model in MODELS.items():
        for v in ("both","plain"):
            for level in ("exact","article","term"):
                rates = data["readers"][m]["criteria"][level][v]
                a,b = [rates[k]["change"] for k in ("disagree","correction")]
                total = {key:a[key]+b[key] for key in ("before","after")}
                flow = tally(*(len(a[k])+len(b[k]) for k in ("gains","losses")),
                             a["n"]+b["n"]-a["scoreable"]-b["scoreable"])
                rows.append(line(model,OPENINGS[v],level.capitalize(),movement(a),movement(b),movement(total),
                                 flow,len(set(a["losses"])&set(b["gains"])),movement(rates["paired"]["change"])))
    return rows


def tables(phase):
    if phase=="cue-answers":
        data = json.loads((ROOT/"reports/readers-cues/comparison.json").read_bytes())
        yield from cue_read(data)
        yield cue_sensitivity(json.loads((ROOT/"reports/readers-cues/values.json").read_bytes()))
        return
    if phase=="cue-graphs":
        yield from cue_evidence(json.loads((ROOT/"reports/cues/evidence.json").read_bytes()))
        return
    if phase=="pairs":
        yield from positions(json.loads((ROOT/"reports/receipt-positions.json").read_bytes()))
        return
    folder = ROOT/"reports"/("readers-"+phase)
    data = json.loads((folder/"comparison.json").read_bytes())
    if phase=="layout":
        yield from layout(data)
        return
    if phase.startswith("receipt-"):
        yield from receipt(data)
        return
    if phase=="single":
        yield from instruction(data)
        return
    yield from longer(phase,data,json.loads((folder/"claims.json").read_bytes()))


def verify(document,expected):
    # Match one whole table, including row order and names. Alignment whitespace may differ.
    blocks = []
    current = []
    for raw in document.splitlines()+[""]:
        if raw.startswith("|") and raw.endswith("|"):
            if not set(raw)<=set(" -|:"):
                current.append(raw)
        elif current:
            blocks.append(current)
            current = []
    for table in expected:
        if blocks.count(table)!=1:
            raise ValueError("Check the reader table beginning with "+table[0]+" and "+table[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check",action="store_true")
    mode.add_argument("--print",dest="phase",choices=DOCS)
    args = parser.parse_args()
    if args.check:
        for phase,name in DOCS.items():
            rows = list(tables(phase))
            verify((ROOT/"docs"/(name+".md")).read_text("utf-8"),rows)
            print(phase,len(rows),"tables,",sum(len(t)-1 for t in rows),"data rows")
    else:
        for t in tables(args.phase):
            print(t[0])
            print(line(*(["---"]*(t[0].count("|")-1))))
            print(*t[1:],sep="\n")
            print()


if __name__=="__main__":
    main()
