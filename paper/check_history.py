"""Optional internal check of the content preserved from the initial experimental designs."""
from pathlib import Path
from hashlib import sha256
import ast
import json
import subprocess


ROOT = Path(__file__).resolve().parents[1]
PLAN = "1c40d96bb8c1efb432426509df89cdb5cf15cfe0"
FIXED = ("design","evidence","support","inspect","summarize")


def git(*args):
    return subprocess.check_output(["git","--no-replace-objects",*args],cwd=ROOT)


def at(revision,name):
    return git("show",f"{revision}:{name}")


def same(condition,name):
    if not condition:
        raise ValueError(f"Inspect historical difference in {name}")


def functions(raw):
    return {node.name:ast.dump(node) for node in ast.parse(raw).body if isinstance(node,ast.FunctionDef)}


def main():
    notes = Path(__file__).with_name("design-history.md").read_text("utf-8")
    ids = [token for token in notes.split(chr(96)) if len(token)==7
           and set(token)<=set("0123456789abcdef")]
    history = git("rev-list","--reverse","HEAD").decode().splitlines()
    found = [next(h for h in history if h.startswith(short)) for short in ids]
    same(PLAN in found and found==sorted(set(found),key=history.index),"chronology")
    run = json.loads((ROOT/"reports/study/run.json").read_text("utf-8"))
    plan = at(PLAN,"docs/attribution-study.md").decode()
    same(run["episode_sha256"] in plan and "with all five branches" in plan,"main schedule and unit")
    for name,digest in run["worker_sha256"].items():
        relative = "integrations/"+name
        content = at(PLAN,relative)
        same(sha256(content).hexdigest()==digest and content==(ROOT/relative).read_bytes(),name)
    historical = functions(at(PLAN,"integrations/study.py"))
    active = functions((ROOT/"integrations/study.py").read_bytes())
    for name in FIXED:
        same(historical[name]==active[name],name)
    files = {"906d094":("wording.py","wording_cases.json"),
             "8044216":("crowded_cases.py","crowded_cases.json"),
             "2a6d26b":("crowded.py",),
             "ffd323e":("log_search.py",),
             "4bbaaf4":("log_read.py","crowded_compare.py"),
             "3af84dd":("receipt_order.py",),
             "ed1320c":("list_length.py","depth_read.py"),
             "b9afc09":("one_report.py","answer_sets.py"),
             "3b99289":("date_positions.py",),
             "0dea787":("source_layout.py",),
             "72bb11b":("layout_compare.py","verify_layout.py"),
             "8ba898a":("version_cues.py",),
             "5c8b073":("cue_evidence.py","verify_cues.py"),
             "c4d1d79":("cue_read.py","verify_cue_read.py")}
    for ref,names in files.items():
        for name in names:
            path = "integrations/"+name
            same(at(ref,path)==(ROOT/path).read_bytes(),path)
    ranks = "integrations/crowded.py"
    before = functions(at("00776e7",ranks))
    after = functions(at("2a6d26b",ranks))
    same(before.keys()==after.keys() and {n for n in before if before[n]!=after[n]}=={"transitions"},ranks)
    analysis = "integrations/crowded_compare.py"
    earlier = functions(at("00776e7",analysis))
    current = functions((ROOT/analysis).read_bytes())
    same({n for n in earlier if earlier[n]!=current[n]}=={"read"},analysis)
    for name in ("membench","integrations/locks","integrations/diagnostics.py",
                 "integrations/contrasts.py","integrations/recheck.py","integrations/receipts.py"):
        same(not git("diff","--no-ext-diff","--no-textconv","--name-only",PLAN,"HEAD","--",name),name)
    print(len(ids),"ordered revisions and",len(run["worker_sha256"]),"historical worker digests")
    print("Main schedule, scorer, evidence screens, reader, locks, later inputs and additional analysis files match.")
    print("This local consistency check cannot certify preregistration or the timing of analysis.")


if __name__=="__main__":
    main()
