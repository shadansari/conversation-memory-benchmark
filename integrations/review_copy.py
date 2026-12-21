"""Build and replay a local reviewer archive from a committed checkout. No publication."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import posixpath
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import zipfile

ROOT = Path(__file__).resolve().parents[1]
INCLUDE = {"membench", "integrations", "schema", "tests", "docs", "reports", "adapters"}
EXCLUDE = {"docs/publishing.md", "integrations/review_copy.py"}
EXTRA = {"tests/worksheet_ui.js"}
ROOT_FILES = {"README.md", "DATA-LICENSE.md", "LICENSE"}


def source_files():
    # Export committed objects, never a working directory, private profiles or log files.
    blob = subprocess.check_output(["git", "archive", "--format=tar", "HEAD"], cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:") as source:
        for entry in source:
            path = Path(entry.name)
            if path.is_absolute() or ".." in path.parts or not entry.isfile():
                continue
            if (entry.name not in ROOT_FILES and path.parts[0] not in INCLUDE) or entry.name in EXCLUDE:
                continue
            if entry.name not in ROOT_FILES|EXTRA and path.name != "finished" and not (
                    path.suffix in {".json", ".md", ".py", ".html", ".txt"} or path.name.endswith(".jsonl.gz")):
                raise ValueError("Inspect new file type before sharing " + entry.name)
            yield entry.name, source.extractfile(entry).read()


def review_content(name, payload, identifiers):
    decoded = gzip.decompress(payload) if name.endswith(".gz") else payload
    text = decoded.decode("utf-8")
    if name == "README.md":
        text = text.partition("## Project boundary")[0].strip()
        text = text.replace(" · [Publication options](docs/publishing.md)", "")
        text = text.replace("[Read the one-page explanation](paper/explained.pdf) or [try the two-message example]",
                            "[Try the two-message example]")
        text = text.replace("[Working paper](paper/memory-benchmark.pdf) · "
                            "[Paper sources and reproduction](paper/README.md) · ", "")
        text += ("\n\n## Review copy\n\nThis local source snapshot omits maintainer contact details, "
                 "package metadata, publication planning and version control history. Run from the extracted "
                 "directory. Software uses [Apache 2.0](LICENSE). Original scenarios and documentation "
                 "use [CC BY 4.0](DATA-LICENSE.md). An AI coding assistant helped with design, "
                 "synthetic examples, code, analysis and documentation.\n")
    if name.endswith(".md"):
        text = text.replace(" and [publication options](publishing.md)", "")
        text = text.replace("[prior work](roadmap.md), [trial results]", "[prior work](roadmap.md) and [trial results]")
        text = re.sub(r"frozen in \x60(?:270811c6ffeebe77db80202fddaddc5e325a7f5b|64b243a)\x60",
                      "frozen in an earlier local revision", text)
        text = text.replace("Design revision `e8aca4c`", "The recorded design")
        text = text.replace("specified in revision `7ee0de0`", "specified in the separate reader plan")
        # Keep the selection chronology explicit even in the copy without repository history.
        text = text.replace("in local revision `5a6c7f6`", "in a local design note")
        text = text.replace("uses revision `537b007`", "uses the planned supplementary screens")
        text = text.replace("Revision `ab908c1` records", "A prior local revision records")
        text = text.replace("The design is in revision `0a628d8`.", "The design was recorded locally.")
        text = text.replace("The first plan in revision `f315eec` used", "The first plan used")
        text = text.replace("are in revisions `f315eec` and `b635aae`", "were recorded in separate local revisions")
    for marker in identifiers:
        if marker.casefold() in text.casefold() or marker.casefold() in name.casefold():
            raise ValueError("Inspect identifying information in " + name)
    if re.search(r"(?:/Users/|/home/)[\w.-]+/|[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", text, re.I):
        raise ValueError("Inspect path or address in " + name)
    return payload if name.endswith(".gz") else text.encode("utf-8")


def check_documents(files):
    """Keep links usable and catch local revision identifiers added in new notes."""
    revisions = set(subprocess.check_output(["git","rev-list","HEAD"],cwd=ROOT,text=True).splitlines())
    short = {h[:7] for h in revisions}
    folders = {posixpath.dirname(path) for path in files}
    for name,body in files.items():
        if not name.endswith(".md"):
            continue
        text = body.decode("utf-8")
        for token in re.findall(r"(?<![a-f0-9])[0-9a-f]{7,40}(?![a-f0-9])",text):
            if token[:7] in short and any(r.startswith(token) for r in revisions):
                raise ValueError("Inspect local revision in " + name)
        for link in re.findall(r"\]\(([^)]+)\)",text):
            if link.startswith(("https://","#")):
                continue
            dest = posixpath.normpath(posixpath.join(posixpath.dirname(name),link.partition("#")[0]))
            if dest not in files and dest not in folders:
                raise ValueError(f"Unresolved review link in {name} to {link}")


def archive(out):
    metadata = tomllib.loads(subprocess.check_output(
        ["git", "show", "HEAD:pyproject.toml"], cwd=ROOT, text=True))["project"]
    markers = {v for k in ("authors", "maintainers") for row in metadata[k] for v in row.values()}
    files = {name: review_content(name, raw, markers) for name, raw in source_files()}
    if not {"reports/review.html", "integrations/reproduce.py", "reports/trial/analysis.json"} <= files.keys():
        raise ValueError("Commit the verified receipts and report first")
    check_documents(files)
    files["SHA256SUMS"] = "".join(hashlib.sha256(files[name]).hexdigest() + "  " + name + "\n"
                                  for name in sorted(files)).encode()
    memory = io.BytesIO()
    with zipfile.ZipFile(memory, "w") as packed:
        for name, content in sorted(files.items()):
            info = zipfile.ZipInfo("review/" + name, date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            packed.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with tempfile.TemporaryDirectory() as td:
        with zipfile.ZipFile(memory) as packed:
            packed.extractall(td)
        subprocess.run([sys.executable, "-ISB", "integrations/reproduce.py"],
                       cwd=Path(td) / "review", check=True)
    out.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with out.open("xb") as f:
        f.write(memory.getvalue())
    print("Local review copy", out)
    print("SHA-256", hashlib.sha256(memory.getvalue()).hexdigest())
    print("Inspect manually against the venue's current anonymity and disclosure rules before sharing.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    archive(cli.parse_args().out)
