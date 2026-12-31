# Independent AI review of the 18-page preprint

31 December 2026 · [Reviewed PDF](../alphaxiv.pdf) · [Source](../alphaxiv.tex) · [Question and eight source files](method.json) · [Clarifications and follow-up](notes.md)

These are requested technical critiques. They are separate from any venue's evaluation. Each request uses the same manuscript, supporting code, stored results, Quint specification and review question. The manuscript identifies the author and discloses earlier AI assistance. The reviewers receive no previous reports or responses to this round.

| Reviewer | Status | Main concern |
| --- | --- | --- |
| [GPT-6.3 Astra](astra.md) | Minor revision | People still have to mark what stays local. The test observes a recorded choice and a transcript in memory. |
| Gemini 4 Carbon | No report available | The connection timed out before any response was received. No verdict is attributed. |

### Reading the results

The [report](astra.md) assesses the preprint by inspection. The [follow-up control](probe_final_commit.py) was run separately after Astra proposed it. The paper and its original data are preserved. See [the notes](notes.md) for what the results show about the limits of the audit.

### 日本語の要約

Astraの判定は**軽微な修正**。第6節の3人の例と、集計が一致しても一人ずつの選択がすべて変わり得るという反例を評価した。要旨では、記録済みの選択を入力直前に入れ替える合成試験であることを明示し、結論では入力欄を選び分ける負担が未測定であることを補うよう求めている。

査読後に行った追試では、5回目の回答を正しく表示した直後に、次の会話用の履歴だけを故意に書き換えた。表示と送信列は81通りすべてで正しかった。確定した履歴を調べると、81通りすべての誤りが分かった。これは表6には含めていない追加実験である。

Carbonの応答は通信のタイムアウトで取得できず、判定は記載していない。
