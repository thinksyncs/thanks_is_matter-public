# When Can Courtesy Add Zero Model Input Tokens?

*A Decision Test and Paired Audit for AI Assistants*

**Akira Okutomi** · Research preprint and reproducibility materials · 31 December 2026

**[ICML 2027 format · 6 pages of main text · 11 pages total](paper/icml/paper.pdf)** · [LaTeX and build instructions](paper/icml/README.md) · [Review of the 27-page edition and new controls](paper/reviews/round4/README.md)

[arXiv source archive](paper/icml/thanks-is-matter-arxiv.tar.gz) · [Submission details](paper/icml/ARXIV.md) · [Independent AI critiques and revisions](paper/reviews/arxiv/README.md)

**The necessary irrationality of saying thank you.** A person may choose the effort of saying thanks. Learning which closing saves tokens is work the interface creates. Section 2 derives design requirements from this distinction. Sections 4 and 5 give a feasibility criterion and a paired audit of what the speaker wrote and what reached the model. Section 6 counts successes and fallbacks together. Section 7 asks what the audit misses before the person presses Send.

The [new analysis](data/observation_audit.json) asks whether more information could resolve a failed decision. Even when the assistant can distinguish all cases, 106,590 of 115,488 initially infeasible specifications still fail. Section 7 discusses why a possible energy saving cannot by itself justify requiring speakers to omit thanks.

References are on page 7. Appendices A–E occupy pages 8–11 and include a proposed study of human effort. No participant data have been collected. The [earlier six-page preprint](paper/icml/archive/six-page.pdf) remains available. Section and table numbers below refer to the detailed report.

[Detailed report (27-page PDF)](paper/alphaxiv.pdf) · [TeX](paper/alphaxiv.tex) · [Reviews of the previous 24-page edition](paper/reviews/round3/README.md) · [Experiments](EXPERIMENTS.md) · [日本語](README.ja.md)

> The burden of optimization should fall on the machine, not on the human practice that gives the interaction meaning.

A person may want to thank whoever helped them, even when the recipient has no need for thanks. Someone else may prefer to say nothing. A system that tries to save tokens should protect both choices.

## Write the whole message and send it once

[Try the offline demo](natural-demo.html) · [Rules, counterexamples and model runs](NATURAL.md) · [Code](natural.py)

Requiring people to split a sentence, select a destination and inspect a preview shifts the work back to them. The [revised Section 6](paper/alphaxiv.tex#L884-L958) starts with a single text box. The assistant receives the full message. For supported arithmetic and copying tasks it sends the exact task to the model. In `please copy [please]` the word inside the brackets reaches the model. The opening stays with the assistant. A listed thank-you after completion requires no call. There is no separate classification model.

**The recipient matters.** If the same “Thank you.” in the same context must sometimes go to the model and sometimes stay local, no rule can always recover the hidden preference. This assistant offers a fixed convention. Unrecognized or ambiguous text goes through in full. A service promising the model will receive every word must honor that promise.

- All 1,080 constructed inputs, including 12 plain baselines, matched the corresponding plain requests through a scripted follow-up.
- In [Table 10](paper/alphaxiv.tex#L1431-L1490), Qwen2.5 0.5B and Qwen3 4B each matched the plain input and output IDs on all 12 supported pairs. Six uncovered variants added 27 input tokens in total on each model.
- Qwen3 got 10 of the 12 supported tasks exactly right with either plain or single-box input and 9 with full delivery. Which tasks it missed changed. These runs establish neither general quality equivalence nor the effort people experience when using the interface.

The tests below vary a destination explicitly so that changes to a person's choice can be detected. The single-box assistant asks for none of those steps.

## Three correct answers, three misrepresented speakers

In the opening example of [Section 6](paper/alphaxiv.tex#L805-L833), three people ask the same question in separate chats. All receive **12** in answer to **7 + 5**. A faulty interface rotates the closings.

| Speaker | Closing chosen | Closing attributed to the speaker |
| --- | --- | --- |
| A | *Blank* | Thank you. |
| B | Thank you. | ありがとうございました。 |
| C | ありがとうございました。 | *Blank* |

Both columns contain one blank, one English closing and one Japanese closing. Only the comparison across each row reveals that the interface changed every choice.

The [synthetic test](check_history.py) makes the same mistake deliberately across four tasks, with three possible closings per task. It uses “とても助かりました。” for the Japanese choice. The correct policy passes 81 of 81 paths. The rotation passes zero, even though the collection of complete transcripts paired with model request sequences matches exactly under equal weights.

## What follows from giving speakers the choice?

If the act matters to its author, the interface must let the author decide whether to speak. Where the service offers a per-turn choice of destination, it must honor that choice. The diagnostic client exposes a preview so we can test this. Keeping model input fixed is an additional design goal. Together they give two checks for a closing marked local. **The speaker's words should match literal transmission. The requests and model history should match omission.**

In [Section 6.3](paper/alphaxiv.tex#L1034-L1168) we let the speaker change that decision on every turn. The [test](check_delivery.py) runs all 625 paths with scripted replies. The adapter honored every declaration. We then introduced a fault that sent a local closing only when it immediately followed a literal one. Both fixed settings passed. Allowing changes exposed [284 incorrect paths](data/delivery_audit.json).

Proposition 3 asks how many paths need independent references for both records. Under its coverage rule, the 81 paths with only omissions and literal transmissions form the unique smallest set. The remaining 544 paths each need a comparison for the transcript and another for the backend. All paths still run, with 1,250 record comparisons. The result gives no general speed or memory guarantee. We also checked all 625 directly to validate the procedure.

## What if the preview agrees with the request but the speaker chose something else?

Run `python3 -B choice_cli.py` to try the [separate diagnostic client](choice_cli.py). Leave the closing blank, keep it local, or send it literally. Inspect your words and the full outgoing request. Edit either field, switch the destination or cancel. Only `send` commits the preview. The demonstration answers with the turn number.

In [Table 9](paper/alphaxiv.tex#L1269-L1310), a script recorded its choices **before** typing them. The client honored all 625 paths. We then reversed each nonempty destination just before preview. Every speaker's words still matched. Every preview still predicted the actual request. Yet **624 paths violated the original choice**. Only the all-blank path was unaffected. The script always confirmed. How often a person would notice the error remains an open question.

The [third round of independent AI reviews](paper/reviews/round3/README.md) examines the previous 24-page edition. Carbon recommended major revision and Astra recommended minor revision. Both supported Proposition 3 within its stated scope. The [follow-up experiments](paper/reviews/round3/checks.md) tested changes to a receipt alone, an altered backend reply and an extra line attributed to the speaker. See the [response to the earlier reviews](paper/reviews/revision.md) for the changes since the 21-page edition.

## What the tests establish

- **Choice.** The test records each selection before the adapter can change it and compares it with the in-memory transcript. It separately checks every attempted request and the history committed for the next turn against an independent reference.
- **Input.** If the speaker marks a closing as local, adding it leaves the task input unchanged under the stated conditions. The speaker can also send the full text. A quoted “thank you” in a translation task must reach the model. In the original explicit protocol, local acknowledgments require a recognized form, an explicit role and a completed task. The single-box service supplies the role by convention.
- **Limits.** Supplying and checking a boundary can itself take work. The experiments did not measure that effort, real screen rendering, perceived authorship, or later behavior toward people. The input result gives no general guarantee about generated tokens, charges or task performance.

[Hosted tests](HOSTED.md) cover two bilingual batches totaling 18 questions. Gemini reported 729 input tokens with full text and 620 with either plain or projected inputs. ChatGPT web exposed no token counts. Both services scored 18/18 on full and projected requests. Repeated identical plain requests on ChatGPT scored 15/18 and 18/18. See also the [Qwen3 checks](QWEN3.md).

## Reproduce the audit

Use Python 3.10 or newer from the repository root. These commands need only the standard library and use synthetic inputs.

```sh
python3 -B -m unittest
python3 -B check_natural.py | diff -u data/natural_audit.json -
python3 -B check_natural_results.py
python3 -B check_delivery.py | diff -u data/delivery_audit.json -
python3 -B check_history.py | diff -u data/history_audit.json -
python3 -B paper/reviews/probe_49c51d0.py
python3 -B paper/reviews/probe_carbon_high.py
python3 -B paper/reviews/probe_final_commit.py
python3 -B paper/reviews/probe_observation.py
python3 -B paper/reviews/verify_packet.py
```

Section 6.4 reports the last-reply and observation tests. Older probes refer to the current Table 7 as Table 6. The last command checks the archived first round. See the [second round](paper/reviews/round2/checks.md) for its verification commands. The [formal model](spec/README.md) has its own bounded checks. Open [the single-box demo](natural-demo.html) locally. An [earlier demo](courtesy-demo.html) exposes the separate fields for comparison.

## Build the paper

With Node.js 22 or 24 and npm, run the following from the repository root.

```sh
npm pack texlive@1.2.0 --ignore-scripts --silent
node paper/build.mjs texlive-1.2.0.tgz paper/alphaxiv.tex out
```

The [build script](paper/build.mjs) checks the package digest and runs pdfTeX twice. Use the default timestamp to compare the PDF with the [build record](paper/reviews/build-7e66926.json).

The [second round of independent AI reviews](paper/reviews/round2/README.md) examines the 21-page edition. Carbon recommended major revision and Astra recommended minor revision. Both accepted the proof under the stated coverage rule. An earlier [follow-up test](paper/reviews/round2/checks.md) swapped destinations before recording. All 625 transcripts matched while 624 backend records disagreed with the original choice. A separate [literature check](paper/reviews/round2/prior-art.md) relates the uniqueness proof to an existing matching criterion.

The [archived 18-page edition](paper/reviews/reviewed/alphaxiv.pdf) corresponds to the TeX that Carbon and Astra read along with seven supporting files. The author commissioned these AI critiques. In the first round, Carbon received additional questions listed in the [method record](paper/reviews/method.json). Both first-round reports predate Proposition 3 and the mixed-destination test. The 27-page report includes the author's statement and AI disclosure on page 25. Its build record pins the public verification commit. No venue has issued a decision through these reviews.
