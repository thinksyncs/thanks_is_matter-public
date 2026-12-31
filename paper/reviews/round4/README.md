# Round 4 · Can people really write as usual?

[27-page manuscript](../../alphaxiv.pdf) · [Original §6.2](../../alphaxiv.tex#L884-L958) · [Question and source identifiers](method.json) · [Astra report](astra.md) · [Six-page revision](../../icml/archive/six-page.pdf) · [Later 11-page preprint](../../icml/paper.pdf)

The subject of this review is the public [27-page edition at 92d1a57](https://github.com/thinksyncs/thanks_is_matter-public/tree/92d1a576d2474348d3ff500fb57c26fedc9307c6). The shorter paper incorporates editorial changes and additional tests. No reviewer was asked to approve that new paper. These are author-commissioned AI critiques. No conference decision is involved.

## Independent requests

- **GPT-6.3 Astra, xhigh.** [Report](astra.md). Reject in its current form for the ICML main track. Astra accepted the proof on its stated domain, judged the underlying mathematics elementary, and emphasized the lack of evidence about the work left to users.
- **Gemini Carbon, High.** Google Cloud Studio showed a generation in progress and subsequently reported no response from the server. No report was available in the session or the saved library. Execution and billing are unknown. No verdict or agreement is attributed to Carbon. Its earlier assessment of the [24-page edition](../round3/carbon.md) is separate.

The two requests used the same substantive question and the same twelve files. Neither was supplied the other's answer, earlier reports, the new experiments below, or this editorial response. The 27-page manuscript itself discloses previous AI assistance. Astra was given a clean context and read the pinned files through GitHub. Carbon received the question followed by the source bytes in one text attachment plus a short handling instruction. The interfaces differ. Neither request included the model weights or the raw token archives. The PDF digest identifies the edition. The source TeX was the review input.

### Separate editorial consultation

A later request about moving results to an appendix was prepared for Gemini Carbon with the original §6.2 excerpt and a preliminary short draft. The connection ended during attachment, before submission. No editorial answer or independent endorsement of the short paper is available. The disposition below is the editor's synthesis of the evidence, Astra's report and the earlier [Carbon critique of the 24-page edition](../round3/carbon.md). The latter identified the work imposed by splitting a message, choosing a recipient and inspecting the preview.

## What survives and what changes

**Scope of the proof.** Section 6.2 is correct for exact actions at one decision point. For any two cases with the same observed state, a deterministic policy must choose the same action. Required action equalities have the same consequence. A path of either kind forces constancy. Each connected group must have a common permitted action. Choosing one per group gives a function because no observation belongs to two groups. This assumes a complete specification of relevant cases, independent permissions, and an unrestricted choice of function. The proof cannot recover a missing human intention.

**Equal requests and equal counts.** Same-length strings can require different actions. A cap of eleven admits ten and eleven without making them equal. The short paper extends the construction. First filter by caps and intersect actions where observations or exact requests must agree. Then intersect attainable lengths among those groups that must agree on cost. A closed expression counts the policies on represented observations. [An independent enumerator](../../../check_icml.py) matched the count in every one of [185,220 labeled settings](../../../data/icml_audit.json). This checks finite instances, with no claim of a new general technique for constraint solving.

**What the user must learn.** The app takes one send. It recognizes `7+5 Thank you.` as a task with a closing and sends `7+5 Thanks.` in full. A post-send display cannot prevent unintended transmission. Holding the desired outcome fixed, the current grammar achieved it for 2/8 attached and 2/4 standalone variants in the punctuation and separator check. Those are deliberately constructed trials, with no estimate of language coverage.

**What can be fixed.** We reproduced the proposed pending translation failure. The scripted reply “Send the source text.” led the application to mark the task complete. The subsequent “Thank you.” was answered locally even though the test required translation. In a later quotation task the backend remembered “Send the source text.” while the last visible answer was “You're welcome.” This is a documented failure of a successful-call completion rule. A production system should carry an explicit pending-input state supplied by the application. Even that state cannot resolve two *identical* observations with incompatible private wishes. We preserved the reviewed implementation so the counterexample remains reproducible.

**A cheaper baseline.** Running the local [demo solver](../../../check_local.mjs) on the same 18 authored inputs after the same routing step yields 12/12 supported and 0/6 uncovered exact answers with no inference. These cases test the delegation path. They cannot justify using a language model for the supported tasks on efficiency grounds.

**What remains unmeasured.** A study should collect natural wording before revealing the grammar, randomize the interface and independently record the intended delivery. Include silence, pending questions, corrections, abandonment and follow-up references. Measure successful delivery and budget compliance jointly on the first attempt, and report time, edits, mistaken beliefs about the recipient and repair calls. Set acceptable losses before the study. No participant data support a conclusion that effort has disappeared.

## Replay

From the repository root, use Python 3.10+ and Node.js 22+. The scripts make no external requests.

```sh
python3 -B paper/reviews/round4/verify_packet.py
python3 -B check_icml.py | diff -u data/icml_audit.json -
node check_local.mjs
python3 -B check_natural_results.py
```

The first command checks the reviewed source files, packet framing, edition PDF and available report digests. If the implementation changes, pass the root of a checkout of the pinned public revision as the verifier's argument. Run the new experiments from the newer checkout. The digest establishes reproducibility of the captured inputs and saved text. It cannot certify provider execution.

## 日本語の要約

Astraは、27ページ版の第6.2節の証明を、許容される送信内容がすでに与えられた一時点の問題として支持した。ICML本会議向けには現状で不採択を勧告した。数学的な新規性と、人間の負担が減ったという証拠が足りない。Carbonは通信エラーで査読文を取得できず、今回の判定は未取得である。付録への振り分けについても、別途用意した相談を送信する前に接続が切れた。以前のCarbonの指摘と今回のAstraの査読を参考に、編集上の判断で構成を決めた。

短縮版では「同じリクエストを送る」「トークン数を同じにする」「上限を超えない」を区別した。入力欄を一つにしても、利用者が節約できる書き方を覚えるなら、負担は残る。翻訳を待っている状態で英文のお礼が消える事例は、待機状態を受け渡す設計で改善できる。一方、観測できる情報が完全に同じ二人が異なる受け手を望む場合は、分類器の精度だけでは必ずしも解決できない。
