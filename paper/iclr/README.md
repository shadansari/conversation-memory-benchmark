# When Is a New Message a Correction?

[ICLR-format draft](../iclr-draft.pdf) · [Illustrated version](../memory-benchmark.pdf) · [Technical report](../technical-report.pdf) · [Study history](../design-history.md)

This working draft is for feedback. It has not been submitted. The four main pages cover the sender example, related work and methods, results, then interpretation and limits. Page 5 contains the AI use statement and references. Use the line numbers in the margin when commenting. A reader who has seen the results should be kept separate from the [blind review](../../docs/review.md#focused-audit-for-the-paper).

The [Agents in the Wild call](https://agentwild-workshop.github.io/iclr2027/) checked on 21 December 2026 specifies the [ICLR 2027 LaTeX files](https://iclr.cc/Conferences/2027/AuthorGuidelines). Its workshop-specific version is pending. The builder copies the official style and bibliography files unchanged. Two local replacements in [main.tex](main.tex) identify this as a draft instead of claiming it is under review. The layout retains anonymous authors, line numbers and the template dimensions. The [AI policy](https://iclr.cc/Conferences/2027/AIPolicyForAuthors) requires disclosure. The workshop requires primarily human authorship. This AI-generated working draft still needs the author's own analysis, verification and writing. Revisit the live call, authorship and anonymity before any submission.

## Reproduce the PDF

Start at the repository root. Use Python 3.11 with the [paper dependencies](../requirements.txt), pdfLaTeX and BibTeX. This version was built with TeX Live 2026, pdfTeX 1.40.29 and BibTeX 0.99e. A minimal TeX installation needs the Times, Helvetica and Courier fonts plus `psnfss`, `eso-pic`, `booktabs`, `etoolbox` and `hyperref` and their dependencies. Store the [official archive](https://media.iclr.cc/Conferences/ICLR2027/iclr-2027-style-files.zip) outside the checkout. The [builder](build.py) checks its SHA-256 before use. All build steps run locally.

~~~sh
python3.11 -ISB paper/tables.py --check
python3.11 -ISB paper/bibliography.py --check
python3.11 -IB paper/iclr/build.py --template /path/to/iclr-2027-style-files.zip \
  --check paper/iclr-draft.pdf --sources /path/to/new-source.zip
~~~

`--check` requires byte identity. A different TeX version may change the PDF. For an edited copy use `--output /path/to/new-draft.pdf` in place of `--check paper/iclr-draft.pdf`. The output and optional ZIP paths must be new. The checks cover the five-page layout, status, bibliography links and 13 table rows. They are mechanical checks. The [author brief](../author-brief.md) describes the remaining research review.

The optional ZIP is self-contained. After extraction, compile `main.tex` with pdfLaTeX, run `bibtex main` and run pdfLaTeX twice more. The ZIP contains a snapshot of the tables and only the cited bibliography entries. In the checkout, edit `main.tex` and regenerate the ZIP. [results.py](results.py) reads the same [evidence](../evidence.json) as the other papers. The values are specific to this study. Check the inline prose and denominators again if the data change.
