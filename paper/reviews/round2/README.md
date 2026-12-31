# Independent reviews of the 21-page revision

31 December 2026 · [PDF](https://github.com/thinksyncs/thanks_is_matter-public/blob/33a68e0fe41cb3b658a5741305e9d40a2bfab9ee/paper/alphaxiv.pdf) · [Proposition 3 and Table 6](https://github.com/thinksyncs/thanks_is_matter-public/blob/33a68e0fe41cb3b658a5741305e9d40a2bfab9ee/paper/alphaxiv.tex#L941-L1042) · [Review method](method.json) · [日本語の要約](#日本語の要約)

**Version note.** This page records the review of the [archived 21-page paper](reviewed/paper/alphaxiv.pdf). The [response and new tests](../revision.md) concern the subsequent [24-page paper](../../alphaxiv.pdf).

**The reviewers agree on the proof and counts. They disagree on how much must change before publication.** Both read the same TeX and ten supporting files. Neither saw the other's report. Both assessments are advisory AI reviews commissioned by the author.

| Independent report | Recommendation | Main concern |
| --- | --- | --- |
| [Gemini 4 Carbon · HIGH](carbon.md) | **Major revision** | The test driver selects the destination. Distinguish what the adapter implements from the choice and preview that the interface owes the speaker. Limit claims about savings. |
| [GPT-6.3 Astra · Max](astra.md) | **Minor revision** | State the exact cost of the comparisons, align the acknowledgment rule with the code, and test whether the destination can change invisibly. |

[Editorial checks and reproducible controls](checks.md) · [Technical precedents and suggested claim](prior-art.md) · [Replay output](replay.txt) · [First round on the 18-page edition](../README.md)

## The main decision for the author

Keep the speaker's right to choose as the motivating premise. Treat an unchanged model request for local words as a second requirement. Test the two together by comparing the speaker's words to literal delivery and the model's record to omission. An accurate transcript alone cannot establish that those words went where the speaker chose.

Both reports accept the uniqueness proof for **one joint reference set covering every intended record on both sides**. If the two sets can be chosen separately, uniqueness no longer follows. If replies depend on the request, full transcripts can differ even under correct routing. The paper acknowledges these boundaries in §6.3. Making them explicit in the statement and introduction would help.

For four turns, 81 joint references and 544 comparisons per side still require all 625 executions and 1,250 record comparisons. A direct lookup using the same 81 reference pairs reproduced all five rows of Table 6. The bound gives no general speed or memory guarantee. The [literature comparison](prior-art.md) explains why a classical matching criterion already implies uniqueness in this setting. The strongest contribution is the application to voluntary, changeable delivery choices and a test that distinguishes several ways to violate them.

## Revision priorities

1. **§§1 and 6.3.** State distinct strings including separators, a fixed sequence of successful calls with replies fixed by turn, immutable observations and a joint coverage rule. Separate counts of paths, reference pairs and comparisons. Use the individual speaker's words for the attribution comparison when replies vary.
2. **§§3.1 and 6.2, R2 and R9.** Identify where the original declaration is observed. Test an actual destination selector and outgoing preview before claiming that an interface honors the choice. Until then, bound the claim to a caller using two explicit methods. Document the recognized forms for standalone messages and the template fallback for multiline text.
3. **§2 and §5.** Position the result alongside metamorphic testing, ordered tests and unique perfect matchings. Preserve the distinction between request identity, quality relative to literal delivery and the human effort of making a choice. The last two require their own evidence.
4. **Implementation follow-up.** Consider a single explicit destination argument and immutable public records. Check invalid argument types and local reply invariants consistently. These changes were proposed, not made in this review commit.

## 日本語の要約

Carbonは**大幅修正**、Astraは**軽微な修正**を勧告した。両者とも、命題3の前提内で証明を崩す反例は見つけず、表6〜8の数値を支持した。評価が分かれたのは、現状の試験からどこまで利用者の選択を守れたと言えるか、公開前に何を実装すべきかという点だ。

- **命題3**　81通りに絞れるのは、本人の発言とモデル側の記録の両方について正解を直接用意する経路だ。実行は625通り、記録単位の比較は1,250回。81通りだけを動かせばよいという意味にはならない。
- **Astraの反例**　手元に残すか全文を送るかの指定だけを、記録の前に逆転させた。本人の言葉は625通りすべてで正しく見え、内部検査も全件合格した。元の指定と送信記録を直接比べると624通りで誤りが見つかった。
- **Carbonの反例**　入力の長さによって返答を変えると、正しく振り分けても会話全体の比較は544組すべてで不一致になった。本人の言葉に限れば不一致は0件。返答を固定できない環境では、利用者の発言と各回の実際の応答を別々に確認する必要がある。
- **技術的な新規性**　最小集合の一意性は既存のグラフ理論からも導ける。独自性を主張するなら、同じ「ありがとう」でも本人がその都度送り先を選べるようにし、その選択が記録・表示・送信・次回の履歴のどこで失われたかを切り分ける試験に焦点を置く。

「必要な非合理性」は、本人が感謝を言葉にする機会をなぜ効率より先に守るかを説明する。その価値判断とは別に、手元に残すと指定した言葉でモデル入力を増やさないという要件を置く。今回の追試は合成データに故障を入れたもので、実サービスの誤送信率や人間への効果を測ったものではない。

## Provenance

The [method record](method.json) pins public commit `33a68e0`, the common question, file identities, model settings and report digests. The manuscript disclosed earlier AI use, so the exercise was independent but not author-blind. The reports are reproduced as received, including any inaccurate line references. The [checks](checks.md) distinguish reproduced observations from contested interpretations. The reviewers did not execute the tests or search the literature. The separate editorial checks followed their critiques. The review commit left the manuscript, reviewed inputs and first-round reports unchanged. Later revisions preserve changed inputs under [reviewed/](reviewed/). No venue decision is implied.

Run `python3 -B paper/reviews/round2/verify_packet.py` from the repository root to check the inputs, the PDF and both reports. Use the [replay instructions](checks.md#reproduce) to repeat the tests.
