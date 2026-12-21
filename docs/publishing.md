# Publication options for an independent researcher

Venue calls checked 19 December 2026, US Pacific time. Research positioning updated 20 December. This is a planning note. Nothing has been posted, submitted or promised to a venue. Recheck the live calls before making a public release.

## Which contribution is strongest?

**Whose account survives a temporal filter?** Begin with [StaleBench, Table 20](https://arxiv.org/pdf/2611.19752v1#page=26) on current-value retrieval. Its author [reports acceptance to Findings of EACL 2027](https://arxiv.org/abs/2611.19752v1). The [matched follow-up](../reports/matched.md) changes which source is required by changing only a sender. Show a case in which a correct, cited answer becomes impossible with the supplied labels. Give the joint scores on disagreement and correction, include the failures of the proposed guard, and explain why a direct source lookup can solve the simple examples.

Another useful precedent is [SocialMemBench](https://arxiv.org/abs/2605.17789v2), whose author reports acceptance to the EACL 2027 main conference. Its [review procedure](https://arxiv.org/pdf/2605.17789v2#page=5) combines synthetic data with a human check on every question. [GroupAssistBench, Appendix A.4](https://arxiv.org/pdf/2611.04867v2#page=16) helps define the gap. Its M3 examples admit a dispute between members once the group resolves it. A question about one member’s testimony can be answered while that dispute is still open. These precedents do not predict acceptance.

There is also a concrete example of an independent researcher publishing a related paper. The [NORA 2026 proceedings](https://aclanthology.org/2026.nora-1.10/) include Dev D. Goyal’s study of speaker links. The [title page](https://aclanthology.org/2026.nora-1.10.pdf#page=1) identifies the author as an independent researcher. The published [gain and loss analysis](https://aclanthology.org/2026.nora-1.10.pdf#page=4) makes a small total change a weak claim to novelty. Lead with the sender contrast and the point where a required source becomes unavailable. This workshop precedent gives no assurance about a future venue or call.

A concise paper should lead with the 48-situation study. Keep the four-story development run and its planted cache violations separate. A claim about deployment prevalence needs independently authored scenarios, a separately adjudicated key and external replication. The [trial](design.md) implements access enforcement outside the stores. The [evidence register](paper.md) and [prior work](position.md) set out the claim boundaries.

The authors of [When Retrieval Is Not Enough](https://arxiv.org/abs/2610.36308v1) report acceptance to the [2026 PALM workshop at NeurIPS](https://palm-neurips-2026.github.io/). Their [controlled comparison](https://arxiv.org/pdf/2610.36308v1#page=3) is a useful model for a focused workshop study. They keep the evidence size fixed and replace just one competing statement. In our paper, the single change to lead with is the identity of the second sender. PALM’s 2026 call was non-archival. This is a publication precedent, with no assumption of a later edition.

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

From a committed Git checkout the following command creates a local source and evidence archive. It does not upload files. It reads the committed tree, skips package and maintainer files, removes references to local Git revisions from the planning notes, checks for unresolved file links, identifying strings and email addresses, and repeats the offline verification inside a fresh extraction. The normal checkout and package retain maintainer credit. The [system-blind rating forms](review.md) have a different purpose and are excluded.

```sh
python3.11 -ISB integrations/review_copy.py --out .runs/review-copy.zip
```

Inspect the contents and every external link before using a review copy. A mechanical check cannot ensure anonymity after public release or meet every venue's disclosure requirements. Confirm the scope of AI assistance, licensing of third-party material, acknowledgement rules and whether a link to any previous version is required.
