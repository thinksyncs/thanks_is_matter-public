# Independent checks before an arXiv submission

[Current preprint](../../icml/paper.pdf) · [Draft reviewed by both models](candidate.tex) · [Bibliography](../../icml/refs.bib) · [Astra](astra.md) · [Gemini](carbon.md) · [Astra follow-up](astra-followup.md)

These are simulated moderation reports from AI systems requested by the author. Only arXiv can determine the manuscript's disposition or category. The reports convey no peer review, acceptance or endorsement.

## Common draft

GPT-6.3 Astra (fresh context) and Gemini 4 Carbon (Vertex AI, EU, HIGH) received the same question, draft TeX, bibliography and short source note. Each assessed the work without the other model's response. They had no raw model traces or participant data. The [source article, p. 386](https://openaccess-api.cms-conferences.org/articles/download/979-8-950676-14-7_36#page=4) was checked directly for the revision. The two reports relied on the supplied note. [Record of the inputs and outputs](method.json).

| Question | Astra | Gemini 4 Carbon |
| --- | --- | --- |
| Original research? | Yes. The test and the faults stand on their own. | Hold. The personal and normative claims risk dominating the technical result. |
| Best primary category for this draft? | cs.SE. Consider cs.HC. | cs.SE or cs.HC. |
| Finite test | Sound within the single-decision scope. | Internally consistent, elementary and limited to specified cases. |
| What should change? | Explain how an adapter with no backend calls passes the display check. Lead with the technical question. | Separate a voluntary suggestion from an imposed restriction. Clarify authorship and shorten the personal conclusion. |

## Changes after the two reports

- The title and abstract now lead with the decision problem. Section 2 retains necessary irrationality as a design premise. At this stage, Section 8 kept a short personal statement and ended with a limitation of the audit.
- Section 4 asks when extra state could resolve a conflict. In Section 6 and Appendix B, distinguishing every case restores feasibility in 8,898 of the 115,488 initially infeasible specifications. All delivery constraints, equality links and budgets remain fixed. The [enumeration](../../../check_observations.py) and [results](../../../data/observation_audit.json) let readers reproduce the distinction.
- Table 2 checks visible roles and text. The no-call control knows the script and can produce the expected assistant messages. Separately logged backend calls expose the discrepancy.
- Section 7 identifies one tip in a multi-part lesson. The authors of that study proposed no ban. This paper rejects making omission a general rule and treats long-term cultural harm as an untested possibility.
- The AI disclosure specifies the author's design contributions and the extensive assistance used. No claim of individual manual verification was added without evidence.

## Follow-up and remaining uncertainty

A fresh GPT-6.3 Astra instance checked [revision 7a32371](https://github.com/thinksyncs/thanks_is_matter-public/tree/7a323711fdd8780ab5a620eec2305a8103b50e9b) and the observation checks without seeing the reports. It judged the revised decision problem suitable for cs.AI. Its two wording suggestions were applied to the abstract and conclusion.

### Carbon follow-up and submission copy

Gemini 4 Carbon HIGH independently assessed the [11-page preprint at 089842e](https://github.com/thinksyncs/thanks_is_matter-public/tree/089842e854170fac8c961a127c9925ccbb79191f/paper/icml) with the finite enumeration and its results. It received no earlier verdicts. It considered the paper original research suitable for a preprint and recommended cs.HC as the primary category. It questioned whether cs.AI would be retained. The author chose cs.AI alone for the decision problem under partial observation. arXiv determines the final classification.

The [next revision](https://github.com/thinksyncs/thanks_is_matter-public/tree/a0a4e76a2d01d328ba75d7cd35698584f02f5733/paper/icml) incorporated two editorial changes after that assessment. The abstract counts each of 37,044 constraint settings under five observation patterns, including full information. The same setting can therefore contribute several combinations. The conclusion frames equal courtesy and silence as choices the interface should protect. The current preprint also shortens the AI use disclosure on page 6. It identifies the author's role in framing the question and requirements, the assistance with research and drafting, the independent critiques and the author's responsibility. Neither model assessed these three edits. The [submission details](../../icml/ARXIV.md) reproduce the updated abstract.

## 日本語の要約

初稿の模擬審査で Astra は原著性を認め、Gemini 4 Carbon は保留とした。追加検証後、別の Astra は cs.AI に適合すると評価した。Carbon も改訂稿を原著研究と認めたが、主カテゴリには cs.HC を推奨した。今回の投稿準備では部分観測下の意思決定を研究対象として cs.AI 単独を選んだ。Carbon の指摘を受け、要旨に集計の単位を明記し、結論では礼儀を示す自由と何も言わない自由を設計要件として表現した。その後、6ページのAI利用開示を4文に短縮した。これらの審査は AI による模擬審査であり、arXiv の判定や学会の査読ではない。
