"""Build or check the anonymous draft offline using the official ICLR style archive."""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unicodedata
import zipfile

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent
STYLE_SHA256 = "0d940dfa9398ae99a18f24a85a8a683f367204b6af6d17d2899e60a67102529e"
STYLE_FILES = ("iclr2027_conference.bst", "iclr2027_conference.sty", "natbib.sty", "fancyhdr.sty")


def sources(archive):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != STYLE_SHA256:
        raise ValueError("Unexpected style archive. Review the new venue files before updating the pin.")
    with zipfile.ZipFile(archive) as z:
        files = {name: z.read("iclr2027/" + name) for name in STYLE_FILES}
    manuscript = ("main.tex", "appendix.tex")
    files.update({name: (HERE / name).read_bytes() for name in manuscript})
    files["results.tex"] = subprocess.check_output([sys.executable, "-ISB", str(HERE / "results.py")])
    refs = [ref for path in (PAPER / "references.bib", HERE / "additional.bib")
            for ref in path.read_text(encoding="utf-8").strip().split("\n\n")]
    tex = b"\n".join(files[name] for name in manuscript)
    keys = set(re.findall(rb"\\cite[tp](?:\[[^]]*\])?{([a-z]+)}", tex))
    selected = [ref for ref in refs if ref.split("{", 1)[1].split(",", 1)[0].encode() in keys]
    if not keys or len(selected) != len(keys):
        raise ValueError("Check the cited keys against the paper bibliography")
    files["references.bib"] = ("\n\n".join(selected) + "\n").encode()
    return files


def compile_pdf(files):
    env = dict(os.environ, SOURCE_DATE_EPOCH="1797811200", FORCE_SOURCE_DATE="1", TZ="UTC")
    latex = ["pdflatex", "-halt-on-error", "-file-line-error", "-no-shell-escape",
             "-interaction=nonstopmode", "main.tex"]
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name, content in files.items():
            (root / name).write_bytes(content)
        for command in (latex, ["bibtex", "main"], latex, latex):
            run = subprocess.run(command, env=env, cwd=root, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True)
            if run.returncode:
                raise ValueError(run.stdout[-2300:])
        log = run.stdout + (root / "main.blg").read_text()
        if re.search(r"Overfull|Warning:|Warning--|undefined references|Missing character:", log):
            raise ValueError("\n".join(line for line in log.splitlines()
                                       if re.search(r"Overfull|Warning|undefined|Missing character", line)))
        return (root / "main.pdf").read_bytes()


def inspect(data, files):
    import io
    from pypdf import PdfReader
    doc = PdfReader(io.BytesIO(data), strict=True)
    pages = [" ".join(p.extract_text().split()) for p in doc.pages]
    headings = ("INTRODUCTION", "EXPERIMENTAL DESIGN", "RESULTS", "CONCLUSION", "AI USE STATEMENT",
                "READER PROTOCOL AND WORKED EXAMPLE", "ADDITIONAL RESULTS AND SENSITIVITY CHECKS")
    if len(pages) != len(headings) or any((p.mediabox.width, p.mediabox.height) != (612, 792)
                                         for p in doc.pages):
        raise ValueError("Expected four main pages, disclosure and references, and two appendix pages")
    for i, (page, heading) in enumerate(zip(pages, headings, strict=True), 1):
        if heading not in page or "Working draft" not in page or "??" in page:
            raise ValueError(f"Review page {i} for reflow, status or references")
    text = " ".join(pages) + str(doc.metadata)
    if (doc.metadata.author or "REFERENCES" not in pages[4] or "Anonymous authors" not in pages[0]
            or re.search(r"under review|published as|double-blind review|/Users/|/private/|@", text, re.I)):
        raise ValueError("Check status, anonymity and bibliography")
    urls = {a.get_object().get("/A", {}).get("/URI") for page in doc.pages
            for a in page.get("/Annots", [])} - {None}
    if urls != set(re.findall(r"url = \{(https://[^}]+)}", files["references.bib"].decode())):
        raise ValueError("Check the destinations of the PDF links")
    source = files["results.tex"].decode()
    blocks = dict(re.findall(r"\\newcommand\{\\([A-Za-z]+Rows)\}\{\n(.+?)\n\}", source, re.S))
    # Map the generated blocks to their PDF page index and expected number of rows.
    tables = {"EdgeRows": (2, 2), "EvidenceRows": (2, 5), "ReaderRows": (3, 8),
              "SourceRows": (6, 4), "ScoreRows": (6, 4)}
    if blocks.keys() != tables.keys():
        raise ValueError("Check the set of tables in results.tex")
    total = 0
    for name, (page, count) in tables.items():
        rows = [s.split(r"\\")[0].replace(" & ", " ").strip()
                for s in blocks[name].splitlines() if " & " in s]
        if len(rows) != count:
            raise ValueError(f"Check row count for {name}")
        offset = 0
        for row in rows:
            at = pages[page].find(row, offset)
            if at < 0:
                raise ValueError(f"Missing or reordered row on page {page+1} in {name}: {row}")
            offset = at + len(row)
        total += count
    prompt = re.search(r"\\newcommand\{\\ReaderPrompt\}\{([^}]+)\}", source)
    if not prompt or prompt[1] not in unicodedata.normalize("NFKC", pages[5]).replace("’", "'"):
        raise ValueError("Check the system instructions in the appendix against the reader")
    print(f"Verified 4 main pages, disclosure and references, 2 appendix pages, "
          f"{total} rows, the reader prompt and {len(urls)} sources.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", type=Path, required=True, help="Official iclr-2027-style-files.zip")
    parser.add_argument("--packages", type=Path, help="Directory containing the pinned pypdf")
    parser.add_argument("--sources", type=Path, help="Optional new standalone LaTeX ZIP")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--output", type=Path, help="Write a new PDF")
    target.add_argument("--check", type=Path, help="Rebuild and check an existing PDF byte for byte")
    args = parser.parse_args()
    if args.packages:
        sys.path.insert(0, str(args.packages.resolve(strict=True)))
    files = sources(args.template)
    data = compile_pdf(files)
    inspect(data, files)
    if args.check and data != args.check.read_bytes():
        raise ValueError("PDF differs. Check the sources and local TeX versions.")
    if args.output:
        with args.output.open("xb") as fp:
            fp.write(data)
    if args.sources:
        with zipfile.ZipFile(args.sources, "x") as z:
            for name, content in sorted(files.items()):
                item = zipfile.ZipInfo(name, date_time=(2026, 12, 21, 0, 0, 0))
                z.writestr(item, content, compress_type=zipfile.ZIP_DEFLATED)
    print("PDF SHA-256", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
