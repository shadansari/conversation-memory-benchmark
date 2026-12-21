"""Account for requests in the portable journals, including separately archived attempts."""
from __future__ import annotations

from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(ROOT),str(HERE)]
from membench.fixtures import canonical
from membench.runner import strict_json
from receipts import load_records, require

MODELS = {"qwen":"Qwen3.5-9B-Q4_K_M","ministral":"Ministral-3-8B-Instruct-2512-Q4_K_M"}
# The extra contrast and pilot readers were run with the primary Qwen settings.
FOLLOWUP = ("contrasts","contrasts/language","contrasts/clocks","recheck/policies")
MEASURES = ("attempts","input","output","missing_usage","errors","limited","ticks")


def read(path):
    return strict_json(path.read_text("utf-8"))


def ticks(value):
    units = Decimal(str(value))*10000
    require(units.is_finite() and units>=0 and int(units)==units,"Unexpected request duration")
    return int(units)


def plus(rows):
    result = {k:0 for k in MEASURES}
    for row in rows:
        for k in result:
            result[k] += row[k]
    return result


def measure(calls):
    result = plus([])
    for row in calls:
        result["attempts"] += 1
        result["ticks"] += ticks(row["seconds"])
        result["errors"] += int("error" in row)
        result["limited"] += int(row.get("finish")=="length")
        if not row.get("usage"):
            result["missing_usage"] += 1
            continue
        usage = row["usage"]
        a,b = usage["prompt_tokens"],usage["completion_tokens"]
        require(all(type(x)==int and x>=0 for x in (a,b)) and a+b==usage["total_tokens"],
                "Inconsistent token count")
        result["input"] += a
        result["output"] += b
    return result


def prefixes(meta,n):
    """Only attempts outside the compact, completed journal live here."""
    failure,interrupted = [],[]
    if "collection" in meta:
        c = meta["collection"]
        require(c["completed"]+len(c["failures"])==c["planned"],"Missing collection unit")
        for row in c["failures"]:
            seq = row["calls"]
            require([r["id"] for r in seq]==list(range(1,len(seq)+1)),"Failed attempt sequence")
            failure.extend(seq)
        require(n+len(failure)==c["original_calls"],"Failure accounting differs")
    if "interruptions" in meta:
        sessions = {r["session"]:r["recorded_calls"] for r in meta["sessions"]}
        seen = set()
        for row in meta["interruptions"]:
            number = row["session"]
            require(number in sessions and number not in seen,"Unexpected interrupted session")
            seen.add(number)
            seq = row["unscored_calls"]
            end = sessions[number]
            require([r["id"] for r in seq]==list(range(end-len(seq)+1,end+1)),
                    "Unscored calls differ from interrupted tail")
            interrupted.extend(seq)
        require(n+len(interrupted)==sum(sessions.values()),"Interrupted session accounting differs")
    return failure,interrupted


def archive(root,path):
    directory = path.parent
    label = directory.relative_to(root).as_posix()
    checks = read(directory/"checksums.json")
    run = directory/"run.json"
    for p in (path,directory/"finished",*([run] if run.exists() else [])):
        require(sha256(p.read_bytes()).hexdigest()==checks[p.name],"Journal mismatch in "+label)
    calls = load_records(directory,"calls")
    n = int((directory/"finished").read_text("ascii"))
    require([r["id"] for r in calls]==list(range(1,n+1)),"Unaccounted calls in "+label)
    meta = read(run) if run.exists() else {}
    failed,stopped = prefixes(meta,n)
    base = measure(calls)
    info = dict(completed=base,failed=measure(failed),interrupted=measure(stopped))
    info["total"] = plus(info.values())
    if label.startswith("readers-"):
        stats = read(directory/"analysis.json")
        require(n==stats["calls"]<=stats["occurrences"] and
                len({r["input_sha256"] for r in calls})==stats["distinct_inputs"] and
                ticks(stats["seconds"])==base["ticks"] and
                (stats["prompt_tokens"],stats["completion_tokens"])==(base["input"],base["output"]) and
                stats["model"]==MODELS[directory.name] and not meta,"Reader usage mismatch in "+label)
        info.update(model=directory.name,presentations=stats["occurrences"],distinct=stats["distinct_inputs"])
    elif label in FOLLOWUP:
        require(not meta,"Unexpected extra run header")
        info.update(model="qwen")
    else:
        name, = (k for k,v in MODELS.items() if v==meta["model"])
        writes = [r for r in calls if r["phase"].endswith("/put")]
        info.update(model=name,completed_writes=measure(writes))
    return info


def build(root):
    records = {}
    for p in sorted(root.rglob("calls.jsonl.gz")):
        records[p.parent.relative_to(root).as_posix()] = archive(root,p)
    require(records and not list(root.rglob("calls.jsonl")),"Expected portable request journals only")
    pairs = {k.split("/")[0] for k in records if k.startswith("readers-")}
    require(pairs and set(FOLLOWUP)<=records.keys(),"Missing groups")
    for experiment in pairs:
        q,m = (records[experiment+"/"+model] for model in MODELS)
        require(q["presentations"]==m["presentations"] and q["total"]["attempts"]==m["total"]["attempts"],
                "Reader schedules differ")
    readers = [v for v in records.values() if "presentations" in v]
    totals = {k:plus(v[k] for v in records.values()) for k in ("completed","failed","interrupted","total")}
    totals["readers"] = plus(v["total"] for v in readers)
    totals["presentations"] = sum(v["presentations"] for v in readers)
    totals["by_model"] = {m:plus(v["total"] for v in records.values() if v["model"]==m) for m in MODELS}
    totals["writes"] = plus(v["completed_writes"] for v in records.values() if "completed_writes" in v)
    require(plus(totals["by_model"].values())==totals["total"]==
            plus(totals[k] for k in ("completed","failed","interrupted")),"Inconsistent partitions")
    totals["main"] = plus(records[k]["total"] for k in
                          ("study","readers-study/qwen","readers-study/ministral"))
    return dict(totals=totals,records=records,models=MODELS)


def markdown(data):
    def fields(s):
        return [f"{s[k]:,}" for k in ("attempts","input","output")]+[f'{s["ticks"]/10000:,.1f}']
    def row(*cols):
        return "| "+" | ".join(map(str,cols))+" |"
    t = data["totals"]
    lines = [row("Journal","Attempts","Input tokens","Output tokens","Request seconds","Missing usage"),
             row("---",*(["---:"]*5))]
    for id,label in (("completed","Completed journals"),("failed","Failed graphs"),
                     ("interrupted","Interrupted prefix"),("total","Total")):
        lines.append(row(label,*fields(t[id]),t[id]["missing_usage"]))
    lines.extend(["",row("Model","Attempts","Input tokens","Output tokens","Request seconds"),
                  row("---",*(["---:"]*4))])
    for name in MODELS:
        lines.append(row(data["models"][name],*fields(t["by_model"][name])))
    a,b = t["readers"]["attempts"],t["presentations"]
    lines.extend(["",f'The paired reader runs used {a:,} calls for {b:,} presentations. '
                  f'Within those runs, {b-a:,} presentations reused an answer. '
                  f'The two models have separate calls. The sum of request times across all journals '
                  f'is {t["total"]["ticks"]/36000000:,.2f} hours.',"",
                  f'The main comparison alone used {t["main"]["attempts"]:,} attempts, '
                  f'{t["main"]["input"]:,} reported input tokens and {t["main"]["output"]:,} output tokens. '
                  f'Its request times sum to {t["main"]["ticks"]/36000000:.2f} hours.',"",
                  "### Per journal","",row("Folder in reports","Model","Attempts","Input tokens",
                                            "Output tokens","Request seconds","Presentations"),
                  row("---","---",*(["---:"]*5))])
    for label,r in data["records"].items():
        size = f'{r["presentations"]:,}' if "presentations" in r else "—"
        lines.append(row(chr(96)+label+chr(96),r["model"],*fields(r["total"]),size))
    return "\n".join(lines)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports",type=Path,default=ROOT/"reports")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check",action="store_true")
    mode.add_argument("--markdown",action="store_true")
    mode.add_argument("--out",type=Path)
    args = parser.parse_args()
    result = build(args.reports)
    if args.check:
        require(read(args.reports/"inference.json")==result,"Different recorded resource use")
        text = (ROOT/"docs/compute.md").read_text("utf-8")
        start = "<!-- archive -->\n"
        end = "\n<!-- end archive -->"
        require(text.count(start)==text.count(end)==1 and
                text.split(start)[1].split(end)[0]==markdown(result),"Usage tables changed")
        print("Verified",len(result["records"]),"journals",result["totals"]["total"])
    elif args.markdown:
        print(markdown(result))
    else:
        with args.out.open("x",encoding="utf-8") as file:
            file.write(canonical(result)+"\n")
