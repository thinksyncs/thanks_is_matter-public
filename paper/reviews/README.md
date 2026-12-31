# Independent AI reviews

**[Round 4 · 27-page preprint](round4/README.md)** · [Astra](round4/astra.md) · [Method and status](round4/method.json) · [Six-page version](../icml/archive/six-page.pdf) · [Current preprint](../icml/paper.pdf)

**[Detailed 27-page paper](../alphaxiv.pdf)** · [Response to the third round](round3/README.md#changes-in-the-27-page-edition) · [Whole-message experiments](../../NATURAL.md) · [Build record](build-7e66926.json)

The reports below concern earlier editions. See round 4 for the scope of the new review and the additional controls. Neither ICML-format revision is the subject of these reports. No venue decision is implied.

**[Round 3 · 24-page preprint](round3/README.md)** · [Carbon](round3/carbon.md) · [Astra](round3/astra.md) · [Checks and qualifications](round3/checks.md)

[Response and new tests in the 24-page edition](revision.md) · [24-page PDF](round3/reviewed/paper/alphaxiv.pdf)

**[Round 2 · 21-page revision](round2/README.md)** · [Carbon](round2/carbon.md) · [Astra](round2/astra.md) · [Follow-up tests](round2/checks.md) · [Technical precedents](round2/prior-art.md)

The second round covers Proposition 3 and Tables 6–8. The reports and checks below concern the preceding edition.

## Round 1 · 18-page preprint

31 December 2026 · [Archived PDF](reviewed/alphaxiv.pdf) · [Reviewed TeX](reviewed/alphaxiv.tex) · [Questions and inputs](method.json) · [Evidence checks](notes.md) · [日本語の要約](#日本語の要約)

**Version note.** Both reviewers inspected the archived TeX and seven supporting files. The [21-page paper](round2/reviewed/paper/alphaxiv.pdf) incorporates the follow-up controls and a new mixed-destination test. Both additions postdate the first round. The original file names in [method.json](method.json) identify the review packet. The [old build record](build-cbce2ff.json) describes the archived PDF.

| Reviewer | Verdict | Main challenge |
| --- | --- | --- |
| [GPT-6.3 Astra · Max](astra.md) | Minor revision | Declaring a local field may transfer work to the speaker. The test observes an in-memory transcript. |
| [Gemini 4 Carbon · HIGH](carbon.md) | Minor revision | The mathematics survives removal of “necessary irrationality.” What does that idea contribute, and can a compliant adapter still undermine the speaker's choice? |

Both reports recommend changes. Carbon labels four items as release blockers despite its overall minor-revision verdict. The two reports assess the same preprint. The [editorial notes](notes.md) check their claims without changing the reviewed source or PDF. No venue issued these judgments.

## What each reviewer received

The two reviewers read the same eight files, including the TeX source, Python code, archived audit counts and Quint specification. The source identifies the author and discloses earlier AI assistance. Each reviewer received a common question. Carbon also received an explicit request for a third-person critique, a counterexample, an assessment of novelty without the central phrase, and a test that could change the verdict. Neither received the other's report or the follow-up notes. Different prompts and model settings limit comparisons of the verdicts.

Both reports use inspection only. The runs described in the [notes](notes.md) are separate editorial checks. The Carbon report came from a completed EU request. Earlier incomplete attempts supplied no review text.

## What survives scrutiny?

The three speakers make an important point. A system can preserve aggregate transcript statistics and still misrepresent every speaker. Comparing the recorded choice with the transcript, outgoing requests and committed history exposes that particular fault. Whether someone could comfortably decline an automatic closing or knew where the words would go requires additional evidence.

From the repository root, use Python 3.10 or later.

```sh
python3 -B paper/reviews/verify_packet.py
python3 -B paper/reviews/probe_final_commit.py
python3 -B paper/reviews/probe_observation.py
```

The first command checks file integrity. The two probes use scripted replies. The revised paper reports both in Section 6.4, including the simulated rendering check in Table 8. See the [21-page build record](build-6dfb63e.json) for the replay.

## 日本語の要約

初回は両者とも判定は**軽微な修正**。Carbonは公開前に直すべき点を4件挙げた。2件の講評は独立に取得した。原稿と資料は共通で、Carbonにはさらに、第三者の視点で主張を崩し得る反例と、判定を変える実験条件を問うた。学会や投稿サービスの審査結果ではない。

- **Astra** は、礼語を別欄に指定する作業そのものが人の負担になる点を指摘した。会話記録が正しくても、本人が実際に何を見たかまでは分からない。
- **Carbon** は、「必要な非合理性」という表現を外しても定理と検査が成立すると指摘した。独自性の候補として、本人が指定した範囲に従う処理と、選択・表示・実際の送信・確定履歴を各段階で照合する検査を組み合わせた点を挙げた。
- **検証結果**として、選択の記録前や表示用の文字列を作る段階で文末を変更すると、内部検査が81通りすべてに合格しても、元の選択と最終表示の一致は0通りになった。これは合成試験であり、実際の画面や人の意思を測った結果ではない。

[照合結果と修正案](notes.md)では、入力トークンと総トークンの違い、礼儀が余分に見える評価条件、利用者の選択を確認できる範囲を分けている。査読対象の18ページ版は上記リンクに保存した。この旧版の表6は改訂版の表7にあたる。改訂版の命題3と625通りの検査は初回査読の後に追加し、[第2回の独立査読](round2/README.md#日本語の要約)で検討した。
