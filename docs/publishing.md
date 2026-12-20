# Publication options for an independent researcher

Checked 19 December 2026, US Pacific time. This is a planning note. Nothing has been posted, submitted or promised to a venue. Recheck the live calls before making a public release.

## Which contribution is strongest?

Start with one question. **How often does an answer that correctly reports two people's recollections also preserve the evidence for each account?** The smallest useful exhibit walks through a disagreement, an author-specific correction and a later reader change. Show the claim, the exact retrieved evidence, the source cited, the representation before and after the write, and a counterexample where the representation survives. Separate what was observed from the seeded cache failures. Use [the evidence register](paper.md) to drop claims that fail replication.

A four-story development study can illustrate a mechanism. For a claim about prevalence or improvements, add independent synthetic stories, an independently checked key, a second reader family and an adjudicated error audit. Keep source attribution, temporal selection and privacy as separate dimensions. The [trial](design.md) puts access enforcement outside the stores.

## A practical first target

The [Agents in the Wild workshop at ICLR 2027](https://agentwild-workshop.github.io/iclr2027/) explicitly invites focused early results on evaluation, factuality and privacy, including submissions by practitioners. Its short track allows four pages of main content. It is peer reviewed and non-archival. Accepted papers are public on OpenReview and presented as posters. A workshop acceptance should be described as such.

| Milestone | What to prepare |
|---|---|
| Early January | Check the author's [OpenReview profile](https://docs.openreview.net/getting-started/creating-an-openreview-profile/entering-institutional-data). It offers an Independent Researcher position. The workshop asks authors to create profiles at least two weeks ahead, by January 18 for this deadline. |
| By mid-January | Decide if the result survives blinded review and new synthetic examples. If it does, prepare a human-written four-page analysis with a minimal counterexample and reproducible counts. If it does not, release a development note or extend the experiment. |
| February 1, 2027, anywhere on Earth | Workshop deadline. Check the current template, author policies and references. Anonymize the PDF, code, links, supplement and metadata. Include the required AI disclosure section, outside the page limit. |
| February 26 and March 25 | Decision and final version dates. Confirm presenter, registration and travel arrangements if accepted. The workshop lists April 29 or 30 in San Francisco. [ICLR plans in-person workshops](https://iclr.cc/Conferences/2027/WorkshopGuidelines). |

This project has substantial AI assistance in research planning, implementation, synthetic scenario development, analysis and documentation. Keep a contribution record. The workshop requires a primarily human-authored submission and disallows AI-generated papers. A human author needs to originate and own the argument, verify the experiments and sources, write the manuscript and disclose assistance accurately. The project notes and scripts are supporting material.

## How other researchers could find and cite it

* **Public software and data.** Publish a tagged GitHub release after an identity, licensing and content review. Archive the exact source, synthetic inputs, scorer and replayable receipts on [Zenodo](https://help.zenodo.org/docs/deposit/about-records/). Publication there registers a DOI. Cite the exact version and code revision. Keep future tests sealed. A DOI establishes a stable citation, independent of peer review.
* **Preprint.** An author can distribute a manuscript on [arXiv](https://info.arxiv.org/help/endorsement.html), subject to its moderation and endorsement process. A first submission or a new category requires endorsement. For a personal email, plan for personal endorsement by an eligible established author. An endorsement carries no judgment of the paper's accuracy. A public technical report on Zenodo is another option.
* **Publication order.** Decide the anonymity strategy before attaching a name or DOI to public materials. Use a separate anonymous export for review. Keep names, email, Git history, identifying links and local paths out of it. Retain all required third-party notices. If a public version already exists, follow the venue's disclosure and citation requirements. Check both venues before any overlapping submission.

## Options for a larger peer-reviewed study

| Route | Use it when | Practical constraints |
|---|---|---|
| [ACL Rolling Review](https://aclrollingreview.org/cfp), then a participating NLP conference | The central result concerns language understanding, attribution or source-sensitive evaluation. Short papers allow four pages and long papers eight. | ARR reviews the work. Authors then commit it to an eligible venue. [ACL 2027](https://2027.aclweb.org/calls/main/) requires submission by January 4 and commitment by March 15, with automatic consideration for Findings. Let this cycle pass. Check [later cycles](https://aclrollingreview.org/dates), profile and ORCID requirements, and the [service policy](https://aclrollingreview.org/sustainable-reviewing-2026). Without a qualified service contributor, review depends on available capacity and a lottery. |
| [Journal of Data-centric Machine Learning Research](https://data.mlr.press/submissions.html) | The durable contribution is benchmark methodology, experimental design, or a validated dataset and scoring procedure. | This journal explicitly covers benchmarking tools. Document licensing, data access, maintenance and broader impact. It allows non-archival presentations and preprints. Disclose prior publications. Expanded versions of published work must add more than 30% new content. |
| [NeurIPS Evaluations & Datasets](https://neurips.cc/Conferences/2026/CallForEvaluationsDatasets) | A mature study shows across systems and independent examples that changing the measurement changes substantive conclusions. | The linked 2026 call is precedent. Check a future call for scope, documentation and dates. |
| [Journal of Open Source Software](https://joss.readthedocs.io/en/latest/submitting.html) | Researchers use the harness as maintained research infrastructure. | A separate software contribution would need evidence of research impact and over six months of active public development. A private repository does not start that clock. |

The most useful path is a focused workshop discussion, a versioned public artifact when anonymity permits, and one substantially expanded archival paper. A direct journal submission is reasonable if the benchmark method becomes the main contribution. Do not count a preprint, workshop and expanded paper as three independent scientific findings.

## Local review materials

From a committed Git checkout the following command creates a local source and evidence archive. It does not upload files. It reads the committed tree, skips package and maintainer files, removes two references to local Git revisions from the planning notes, checks for identifying strings and email addresses, and repeats the offline verification inside a fresh extraction. The normal checkout and package retain maintainer credit. The [system-blind rating forms](review.md) have a different purpose and are excluded.

```sh
python3.11 -ISB integrations/review_copy.py --out .runs/review-copy.zip
```

Inspect the contents and every external link before using a review copy. A mechanical check cannot ensure anonymity after public release or meet every venue's disclosure requirements. Confirm the scope of AI assistance, licensing of third-party material, acknowledgement rules and whether a link to any previous version is required.
