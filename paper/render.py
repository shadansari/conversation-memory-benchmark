"""Deterministic local typesetting and optional page proofs. No model or service required."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
STAMP = 1797811200  # 21 December 2026, 00:00 UTC. Avoid per-machine build timestamps.


def compile_file(typst, source, fmt, ppi):
    result, warnings = typst.compile_with_warnings(
        source, root=ROOT, format=fmt, ppi=ppi, timestamp=STAMP, ignore_system_fonts=True)
    if warnings:
        raise ValueError("\n".join(f"{w.message} {w.diagnostic}" for w in warnings))
    return result


def inspect_pdf(pypdf, data, pages, strict, source):
    doc = pypdf.PdfReader(io.BytesIO(data), strict=True)
    text, web = [], set()
    for i, page in enumerate(doc.pages):
        if page.mediabox.width != 612 or page.mediabox.height != 792:
            raise ValueError(f"Unexpected page dimensions on page {i + 1}")
        body = page.extract_text()
        text.append(body)
        print(f"{i + 1:2}  {len(body.split()):3} words  " + " ".join(body.split())[:74])
        if strict and len(body.split()) < 65:
            raise ValueError("Check for an empty page or column overflow")
        for ref in page.get("/Annots", []):
            annotation = ref.get_object()
            action = annotation.get("/A", {})
            if "/URI" in action:
                target = action["/URI"]
                if not target.startswith("https://"):
                    raise ValueError("Only public source URLs may appear in the draft")
                web.add(target)
    if pages and len(doc.pages) != pages:
        raise ValueError(f"Page count {len(doc.pages)} differs from expected {pages}")
    whole = "\n".join(text)
    if any(word in whole.lower() for word in ("todo", "fixme", "/users/", "/private/", "@gmail.", "�")):
        raise ValueError("Unexpected content in paper")
    if strict and source == ROOT/"explained.typ":
        required = ("Qwen", "Ministral", "Ilia", "Ravi", "Disagreement", "Correction", "fictional")
        expected = {"https://arxiv.org/pdf/2611.19752v1#page=26"}
        if len(doc.pages) != 1 or not all(word in whole for word in required) or web != expected:
            raise ValueError("Unexpected explanation length, content or source")
        print("Checked one-page explanation")
        return text
    if strict and not all(word in whole for word in ("Qwen", "Ministral", "synthetic", "References")):
        raise ValueError("Missing content")
    if strict:
        sections = [d for d in doc.outline if not isinstance(d, list)]
        pages_in_order = [doc.get_destination_page_number(d) for d in sections]
        if pages_in_order != list(range(len(doc.pages))) or not all(d.title.strip() for d in sections):
            raise ValueError("Check page breaks and top-level bookmarks")
        if source == ROOT/"report.typ":
            letters = [d.title.split()[1] for d in sections if d.title.startswith("Appendix ")]
            if not letters or "".join(letters) != "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:len(letters)]:
                raise ValueError("Check appendix order against the bookmarks")
        works = json.loads((ROOT / "references.json").read_text("utf-8"))
        if source == ROOT/"main.typ":
            sys.path.insert(0, str(ROOT))
            from bibliography import article_keys
            works = {k:works[k] for k in article_keys()}
        missing = [k for k,v in works.items() if v["url"] not in web]
        if missing:
            raise ValueError(f"Missing reference links {missing}")
        data = json.loads((ROOT / "evidence.json").read_text("utf-8"))
        if not any(data["ranking"]["revision"] in link for link in web):
            raise ValueError("Missing pinned selection code")
    print(f"{len(web)} distinct public references")
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packages", type=Path, help="optional local wheel installation directory")
    parser.add_argument("--source", type=Path, default=ROOT / "main.typ")
    parser.add_argument("--proofs", type=Path, help="new local directory for PDF, text and page PNG files")
    parser.add_argument("--ppi", type=int, default=105)
    parser.add_argument("--pages", type=int)
    parser.add_argument("--draft", action="store_true", help="skip final content tests on partial drafts")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--output", type=Path, help="write a fresh local PDF")
    group.add_argument("--check", type=Path, help="compare a fresh build with the specified PDF")
    args = parser.parse_args()
    if args.draft and args.check:
        parser.error("A comparison must use the final checks")
    if args.packages:
        sys.path.insert(0, str(args.packages.resolve(strict=True)))
    import typst
    import pypdf
    if (typst.__version__, pypdf.__version__) != ("0.15.2", "7.4.2"):
        parser.error("Use the pinned versions in requirements.txt")
    source = args.source.resolve(strict=True)
    try:
        data = compile_file(typst, source, "pdf", args.ppi)
    except typst.TypstError as exc:
        raise SystemExit(exc.diagnostic)
    texts = inspect_pdf(pypdf, data, args.pages, not args.draft, source)
    if args.check and args.check.read_bytes() != data:
        raise ValueError("Published PDF and new build differ")
    if args.proofs:
        args.proofs.mkdir(mode=0o700, parents=True, exist_ok=False)
        (args.proofs / "draft.pdf").write_bytes(data)
        rendered = compile_file(typst, source, "png", args.ppi)
        images = [rendered] if isinstance(rendered, bytes) else rendered
        for n, (image, body) in enumerate(zip(images, texts, strict=True), 1):
            (args.proofs / f"{n}.png").write_bytes(image)
            (args.proofs / f"{n}.txt").write_text(body, encoding="utf-8")
    if args.output:
        with args.output.open("xb") as f:
            f.write(data)
    print("SHA-256", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
