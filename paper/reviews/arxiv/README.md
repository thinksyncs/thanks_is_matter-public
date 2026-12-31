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

- The title and abstract now lead with the decision problem. Section 2 retains necessary irrationality as a design premise. Section 8 keeps a brief first-person statement and ends with a limitation of the audit.
- Section 4 asks when extra state could resolve a conflict. In Section 6 and Appendix B, distinguishing every case restores feasibility in 8,898 of the 115,488 initially infeasible specifications. All delivery constraints, equality links and budgets remain fixed. The [enumeration](../../../check_observations.py) and [results](../../../data/observation_audit.json) let readers reproduce the distinction.
- Table 2 checks visible roles and text. The no-call control knows the script and can produce the expected assistant messages. Separately logged backend calls expose the discrepancy.
- Section 7 identifies one tip in a multi-part lesson. The authors of that study proposed no ban. This paper rejects making omission a general rule and treats long-term cultural harm as an untested possibility.
- The AI disclosure specifies the author's design contributions and the extensive assistance used. No claim of individual manual verification was added without evidence.

## Follow-up and remaining uncertainty

A fresh GPT-6.3 Astra instance checked [revision 7a32371](https://github.com/thinksyncs/thanks_is_matter-public/tree/7a323711fdd8780ab5a620eec2305a8103b50e9b) and the observation checks without seeing the reports. It judged the revised decision problem suitable for cs.AI. Its two wording suggestions were applied to the abstract and conclusion. Gemini did not assess the new enumeration or the final wording. Its original hold remains on record. The [classification](https://arxiv.org/category_taxonomy) remains debatable because the auditing method is also relevant to software engineering and the interface to human-computer interaction.

## 日本語の要約

同じ原稿への独立した模擬審査で、Astra は原著性を認め、Gemini 4 Carbon は保留とした。両モデルとも当初は cs.SE を有力視した。改訂では、識別できる情報を増やした場合にどの失敗を解消できるかを全列挙で調べ、表示検査の限界と、節電を理由に礼儀表現の省略を強いることへの反論を明確にした。別の Astra セッションは追加集計を再現し、改訂稿を cs.AI に適合すると評価した。Gemini による改訂後の再判定はない。いずれも arXiv の判定や学会の査読ではない。
