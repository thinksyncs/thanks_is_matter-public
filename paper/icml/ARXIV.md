# arXiv submission details

[Source archive](thanks-is-matter-arxiv.tar.gz) · [Reference PDF](paper.pdf) · [Build record](build.json) · [Independent AI checks](../reviews/arxiv/README.md)

The archive contains the named preprint. Upload only the `tar.gz` at [arXiv](https://arxiv.org/submit). The top-level file is `paper.tex`. Select pdfLaTeX and use TeX Live 2023 to match the tested release family. The precompiled `paper.bbl` supplies the references. Keep all four styles from the ICML author kit. The figure is drawn in TeX. The archive excludes the PDF, review reports, experiments and this page.

## Title

When Can Courtesy Add Zero Model Input Tokens? A Decision Test and Paired Audit for AI Assistants

## Authors

Akira Okutomi

## Abstract

Can an AI assistant let people say thank you without adding model input tokens or asking them to mark which words to send? We study routing under partial observation of the speaker's intent. For a finite set of cases, we characterize when a deterministic policy can meet delivery and input constraints at one decision. We tested 37,044 sets of constraints under five observation patterns each, including one that distinguished all cases. Of the 185,220 combinations, 115,488 admitted no policy. Giving the policy full information made 8,898 of these feasible without changing the constraints. A paired audit checks what the speaker sees and what the model receives. On two Qwen models, routed and plain requests produced identical input and output token sequences on 12/12 supported items. Six uncovered messages added 27 input tokens per model in total. A separate translation test lost the source text. Even without extra controls, writers may have an incentive to change their wording.

## Comments

11 pages, 1 figure, 7 tables. Code and reproducibility materials at https://github.com/thinksyncs/thanks_is_matter-public

## Classification

| Field | Selection |
| --- | --- |
| Primary category | **cs.AI** (Artificial Intelligence) |
| Cross-list | **None**. Leave all secondary categories blank. |

The paper asks whether a dialogue policy can satisfy delivery and input constraints when the assistant observes only part of the speaker's intent. The [review record](../reviews/arxiv/README.md) documents the classification discussion.

Leave journal reference, external DOI and report number empty unless they actually apply. This is an independent preprint. The ICML template implies no submission or acceptance.

## Author checks before submission

Check the manuscript, citations, stated contributions and AI disclosure. Choose a license you have authority to grant. Compare the arXiv preview against the reference PDF, in particular Figure 1, the equations in Section 4, the reference to McKenzie et al. on page 6 and the last appendix. The author must make the submission declarations. No submission has been made from this repository.

[TeX upload guidance](https://info.arxiv.org/help/submit_tex.html) · [Metadata](https://info.arxiv.org/help/prep.html) · [TeX Live](https://info.arxiv.org/help/faq/texlive.html) · [Moderation](https://info.arxiv.org/help/moderation/index.html)
