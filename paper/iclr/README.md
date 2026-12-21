# When Temporal Filtering Hides What a Speaker Said

[ICLR-format draft](../iclr-draft.pdf) · [Illustrated version](../memory-benchmark.pdf) · [Technical report](../technical-report.pdf) · [Study history](../design-history.md)

This anonymous working draft is for feedback. It has not been submitted. The main text occupies pages 1–4. Page 5 contains the AI use statement and references. Pages 6–7 give the chime example, the prompt and additional results. Use margin line numbers when commenting. People who have seen the results should be kept separate from the [blind review](../../docs/review.md#focused-audit-for-the-paper).

## Revise the paper

Edit [main.tex](main.tex) for the argument, Figure 1 and the AI use statement. Edit [appendix.tex](appendix.tex) for the example and supplementary analysis. Both files produce one PDF. The [author brief](../author-brief.md) links each claim to evidence you can inspect.

* **Table 1** follows the same original fact in both variants. The question's required source changes with the sender.
* **Table 2** follows the required source on both dates. A missing link makes a correct citation impossible with the supplied IDs. A missing word alone could reflect a paraphrase.
* **Table 3** compares the planned 47 complete scenarios. Appendix B also gives all 48 observed pairs, separates value from citation scores and breaks down the disagreements by available evidence.

The commands below regenerate counts from the saved synthetic records. Edit the prose and cite the sources you used. Leave the recorded answers, scores and prompt intact.

## Format and disclosure

The [Agents in the Wild call](https://agentwild-workshop.github.io/iclr2027/) checked on 21 December 2026 specifies the [ICLR 2027 LaTeX files](https://iclr.cc/Conferences/2027/AuthorGuidelines). Its workshop-specific version is pending. The builder copies the official style and bibliography files unchanged. Two local replacements in [main.tex](main.tex) identify this as a draft instead of claiming it is under review. The layout retains anonymous authors, line numbers and the template dimensions. The [AI policy](https://iclr.cc/Conferences/2027/AIPolicyForAuthors) requires disclosure. The workshop requires primarily human authorship. This AI-generated working draft still needs the author's own analysis, verification and writing. Revisit the live call, authorship and anonymity before any submission.

## Reproduce the PDF

Start at the repository root. Use Python 3.11 with the [paper dependencies](../requirements.txt), pdfLaTeX and BibTeX. This version was built with TeX Live 2026, pdfTeX 1.40.29 and BibTeX 0.99e. A minimal TeX installation needs the Times, Helvetica and Courier fonts plus `psnfss`, `eso-pic`, `booktabs`, `etoolbox` and `hyperref` and their dependencies. Store the [official archive](https://media.iclr.cc/Conferences/ICLR2027/iclr-2027-style-files.zip) outside the checkout. The [builder](build.py) checks its SHA-256 before use. All build steps run locally.

~~~sh
python3.11 -ISB paper/tables.py --check
python3.11 -ISB paper/bibliography.py --check
python3.11 -IB paper/iclr/build.py --template /path/to/iclr-2027-style-files.zip \
  --check paper/iclr-draft.pdf --sources /path/to/new-source.zip
~~~

`--check` requires byte identity. A different TeX version may change the PDF. For an edited copy use `--output /path/to/new-draft.pdf` in place of `--check paper/iclr-draft.pdf`. The output and optional ZIP paths must be new. The checks cover page layout, status, bibliography links, the system prompt and all 23 table rows. They cannot establish whether a retrieved fact entails an answer.

The optional ZIP is self-contained. After extraction, run `latexmk -pdf main.tex`, or run pdfLaTeX, BibTeX and pdfLaTeX twice more. Make edits in the checkout and regenerate the ZIP to keep one working source.

[results.py](results.py) builds `results.tex` using [evidence.json](../evidence.json), the [graph records](../../reports/study), both [extractors](../../reports/writers), the [reader records](../../reports/readers-study) and the [reader instructions](../../integrations/reader.py). The builder selects the cited entries from [references.bib](../references.bib) and [additional.bib](additional.bib). The ZIP includes these selected references and a snapshot of the generated values. Check the prose and denominators again if the data change.
