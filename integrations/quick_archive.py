"""Make a small, offline check of the primary counts with no grade or key files."""
from __future__ import annotations

from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import gzip
import json
import subprocess
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(ROOT),str(HERE)]
import analyze
import attribution
import export_displays
import quick_check
from membench.fixtures import public
from receipts import require


def raw(folder,name):
    keys = json.loads((folder/"checksums.json").read_bytes())
    content = (folder/name).read_bytes()
    require(sha256(content).hexdigest()==keys[name],"Changed input "+name)
    analyze.safe_payload((gzip.decompress(content) if name.endswith(".gz") else content).decode("utf-8"))
    return content


def generate(reports):
    messages = [dict(story=ep["name"],operations=[public(op) for op in ep["ops"]])
                for ep in attribution.corpus()]
    metadata = dict(models=export_displays.crossread.MODELS,template=export_displays.template())
    files = {"check.py":(HERE/"quick_check.py").read_bytes(),
             "README.md":(ROOT/"docs/quick-check.md").read_bytes().replace(b"](../",b"]("),
             "LICENSE":(ROOT/"LICENSE").read_bytes(),"DATA-LICENSE.md":(ROOT/"DATA-LICENSE.md").read_bytes()}
    for k,v in (("requests",metadata),("public",messages)):
        files[k+".json"] = analyze.safe_payload(json.dumps(v,ensure_ascii=False,indent=2)+"\n")
    for name in ("graphiti.jsonl.gz","run.json"):
        files[name] = raw(reports/"study",name)
    for m in quick_check.MODELS:
        for name in ("calls.jsonl.gz","answers.jsonl.gz"):
            files[m+"-"+name] = raw(reports/"readers-study"/m,name)
    files["SHA256SUMS"] = "".join(f"{sha256(data).hexdigest()}  {k}\n" for k,data in sorted(files.items())).encode()
    stream = BytesIO()
    with zipfile.ZipFile(stream,"w") as z:
        for name,data in sorted(files.items()):
            item = zipfile.ZipInfo("memory-check/"+name,(2026,12,21,0,0,0))
            item.external_attr = 0o100644<<16
            item.create_system = 3
            z.writestr(item,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return stream.getvalue()


def audit(payload,reports):
    calls,records = export_displays.capture(reports,"study")
    with TemporaryDirectory() as td:
        with zipfile.ZipFile(BytesIO(payload)) as z:
            z.extractall(td)  # Only the internally generated archive.
        directory = Path(td)/"memory-check"
        def run(*args):
            return subprocess.check_output([sys.executable,"-ISB",str(directory/"check.py"),*args],cwd=td)
        summary = json.loads(run("--json"))
        entries = [json.loads(line) for line in run("--rows").splitlines()]
        rows = {(r["story"],r["branch"],r["view"]):r for r in entries}
        require(len(rows)==len(entries)==192 and len(summary["failed"])==1 and
                summary["groups"]["complete"]["n"]==47,"Unexpected scope")
        for story in ("chime","roof","weather"):
            require(story.encode() in run("--story",story),"Missing example")
    n = duplicate = 0
    for r in records:
        if not (r["branch"] in quick_check.BRANCHES and r["cutoff"]=="late"
                and r["policy"] in ("returned","valid_only")):
            continue
        v = "returned" if r["policy"]=="returned" else "filtered"
        row = rows[r["story"],r["branch"],v]
        m = r["reader"]
        saved = calls[r["call"]]
        alt = row[m]
        require(alt["correct"]==r["cited"] and row["word"]==r["answer_key"] and row["source"]==r["required_source"]
                and row["label"]==r["label"] and row["linked"]==(r["first_linked_word"] is not None)
                and row["display"]==saved["display"] and r["call"] in alt["calls"]
                and {v:k for k,v in row["labels"].items()}==saved["labels"]
                and alt["reply"]==saved["readers"][m]["result"]["reply"],"Standalone recount differs")
        n += 1
        duplicate += len(alt["calls"])>1
    require(n==384 and duplicate==12,"Different response or repeated-call count")
    return summary


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out",type=Path,help="new ZIP archive")
    mode.add_argument("--check",action="store_true",help="test in a temporary folder")
    args = parser.parse_args()
    archive = generate(ROOT/"reports")
    audit(archive,ROOT/"reports")
    if args.out:
        with args.out.open("xb") as out:
            out.write(archive)
    print("All 192 displays and 384 reader grades match, including 12 with identical replies on repeat calls")
    print(len(archive),"bytes, SHA-256",sha256(archive).hexdigest())
