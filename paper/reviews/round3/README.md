# Third independent review of the 24-page preprint

31 December 2026 · [Reviewed PDF](https://github.com/thinksyncs/thanks_is_matter-public/blob/3b8896c9d4bc9450d4a564852815edcb6165a49f/paper/alphaxiv.pdf) · [Section 6](https://github.com/thinksyncs/thanks_is_matter-public/blob/3b8896c9d4bc9450d4a564852815edcb6165a49f/paper/alphaxiv.tex#L798-L1313) · [Method and inputs](method.json) · [Editorial checks](checks.md) · [日本語の要約](#日本語の要約)

**Both reviewers accept the proof of Proposition 3 under its stated coverage rule. They disagree on the significance of the remaining gap between a working audit and a usable interface.**

| Independent advisory report | Recommendation | Principal concern |
| --- | --- | --- |
| [Gemini 4 Carbon · HIGH](carbon.md) | Major revision | An interface can preserve the choice and still shift the work of optimization onto the person. Separate receipt errors from preview errors and address edits and failures. |
| [GPT-6.3 Astra · Max](astra.md) | Minor revision | A test can miss the same corrupted reply in the return value, transcript and model history. Correct the description of direct lookup. |

The author commissioned both reports. Each reviewer received the same question and fifteen public text files from [commit 3b8896c](https://github.com/thinksyncs/thanks_is_matter-public/blob/3b8896c9d4bc9450d4a564852815edcb6165a49f/paper/alphaxiv.tex). Neither received earlier reports or the other's answer. The paper itself discloses previous AI assistance. Both reviews were based on static inspection. The PDF identifies the edition. The reviewers read its TeX source. Neither report constitutes a venue decision.

## Why the disagreement matters

The paper starts from a reason a person might choose courtesy even when the recipient has no need for it. It asks the system to honor that choice and, separately, to keep words marked local out of model input. The terminal client lets a speaker choose a destination. It also asks the speaker to mark a boundary and confirm a preview. Carbon sees a major unresolved tension in this extra work. Astra considers the narrower specification and fault-injection study defensible.

The strongest technical claim common to both reports is a way to check **which words were attributed to the speaker and which words the speaker wanted delivered**, even when that decision changes from turn to turn. Neither report establishes priority for a new mathematical technique. Section 6.3 already acknowledges the matching criterion. Removing the phrase *necessary irrationality* would leave the mathematics intact. Its role is to explain why the speaker's authority over each choice matters.

## Priorities for the next revision

1. **Keep an independent record of the reply at its source.** [Astra's proposed fault](probe_reply.py) passed the current variable-reply test. The separate check detected it on the first turn of all 625 paths. Also compare the [complete sequence of user and reply lines](probe_output.py).
2. **Report each stage separately.** [Carbon's receipt-only control](probe_receipt.py) failed the published assertion on 624 paths. Comparing the receipt directly with the initial choice isolates the error. The original Table 9 counts still hold. Revisit the default on edits and preserve a draft after failed delivery.
3. **Tighten the statement and baseline in §6.3.** Fix the reference tasks and answers by turn. All 625 paths run. The 81 joint references concern coverage. The 196 broken links and 284 wrong paths count different events. Direct lookup reproduces the final column of Table 6. No performance gain follows from the count.
4. **Separate the design goal from its evaluation.** State early that the terminal client tests fidelity to an explicit declaration. It has yet to show whether ordinary typing becomes easier. Compare effort for declining, keeping a closing local and sending it, including edits and misunderstandings of the destination.

[What was reproduced and what was qualified](checks.md) · [Replay output](replay.txt) · [Earlier 21-page review](../round2/README.md) · [Response to the earlier reports](../revision.md)

## 日本語の要約

Carbonは**大幅修正**、Astraは**軽微修正**を勧告した。両者とも命題3の前提内で証明を崩す反例を挙げていない。81通りという下限は、発言と送信の両方を同じ経路の集合で直接検査する場合に成り立つ。全625通りを実行し、記録単位で1,250回比較する。

Carbonが最も重く見たのは、礼儀を選ぶ自由を守るために、本人に文章の切り分けや送信先の指定、確認を毎回求めるという矛盾だ。第6.1節はこの負担を認め、第6.6節は測定方法を提案している。実際の利用者による検証はまだ行っていない。「必要な非合理性」は、効率の尺度から外れる営みを本人が選べるようにする理由を説明する。現行の端末操作がその負担を減らすかどうかは別に確かめる必要がある。

**査読後の追試**

- **応答の書き換え**　Astraの提案どおり、返答の通し番号を消す故障を入れた。従来の可変応答テストは合格した。返答を生成した地点で原文を別に記録すると、625通りすべてで初回から不一致を検出した。次のリクエストに誤りが現れたのは2回目だった。
- **本人が書いていない発言の追加**　正しい発言の直前に余分な発言を入れた。従来の確認は625通りとも合格したが、発言と応答をすべて順に照合すると全件で検出できた。
- **送信後の記録だけを変更**　Carbonの提案に従い、確認画面と送信内容を保ったまま、送信後の記録に残る送信先だけを逆にした。既存テストも624通りで異常を検出した。課題は、確認画面の誤りと記録単独の誤りを別々に集計することにある。表9の元の値は独立に再現できた。
- **編集と失敗**　文末を編集した後、送信先の再指定でEnterを押すと全文送信が選ばれる。新しい既定値は画面に表示される。タイムアウト時に履歴は保たれるが、端末の対話は終了する。

いずれも合成入力を用いた検査で、意図的な故障の件数を実サービスの発生率と解釈することはできない。原稿と本体コードは査読対象のまま保存し、追試だけをこのディレクトリに追加した。
