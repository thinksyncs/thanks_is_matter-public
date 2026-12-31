# The Necessary Irrationality of Saying Thank You

*When Can a Speaker Add “please” at No Extra Model Input Token Cost?*  
**Akira Okutomi** · Research preprint and reproducibility materials · 31 December 2026

[Paper (24-page PDF)](paper/alphaxiv.pdf) · [TeX](paper/alphaxiv.tex) · [Reviews of this edition](paper/reviews/round3/README.md) · [Experiments](EXPERIMENTS.md) · [日本語](README.ja.md)

> The burden of optimization should fall on the machine, not on the human practice that gives the interaction meaning.

A person may want to thank whoever helped them, even when the recipient has no need for thanks. Someone else may prefer to say nothing. A system that tries to save tokens should protect both choices.

## Three correct answers, three misrepresented speakers

In the opening example of [Section 6](paper/alphaxiv.tex#L798-L825), three people ask the same question in separate chats. All receive **12** in answer to **7 + 5**. A faulty interface rotates the closings.

| Speaker | Closing chosen | Closing attributed to the speaker |
| --- | --- | --- |
| A | *Blank* | Thank you. |
| B | Thank you. | ありがとうございました。 |
| C | ありがとうございました。 | *Blank* |

Both columns contain one blank, one English closing and one Japanese closing. Only the comparison across each row reveals that the interface changed every choice.

The [synthetic test](check_history.py) makes the same mistake deliberately across four tasks, with three possible closings per task. It uses “とても助かりました。” for the Japanese choice. The correct policy passes 81 of 81 paths. The rotation passes zero, even though the collection of complete transcripts paired with model request sequences matches exactly under equal weights.

## What follows from giving speakers the choice?

If the act matters to its author, the interface must let the author decide whether to speak. It must also show what will be sent and let the author change it. Keeping model input fixed is an additional design goal. Together they give two checks for a closing marked local. **The speaker's words should match literal transmission. The requests and model history should match omission.**

In [Section 6.3](paper/alphaxiv.tex#L959-L1084) we let the speaker change that decision on every turn. The [test](check_delivery.py) runs all 625 paths with scripted replies. The adapter honored every declaration. We then introduced a fault that sent a local closing only when it immediately followed a literal one. Both fixed settings passed. Allowing changes exposed [284 incorrect paths](data/delivery_audit.json).

Proposition 3 asks how many paths need independent references for both records. Under its coverage rule, the 81 paths with only omissions and literal transmissions form the unique smallest set. The remaining 544 paths each need a comparison for the transcript and another for the backend. All paths still run, with 1,250 record comparisons. The result gives no general speed or memory guarantee. We also checked all 625 directly to validate the procedure.

## What if the preview agrees with the request but the speaker chose something else?

Run `python3 -B choice_cli.py` to try the [offline client](choice_cli.py). Leave the closing blank, keep it local, or send it literally. Inspect your words and the full outgoing request. Edit either field, switch the destination or cancel. Only `send` commits the preview. The demonstration answers with the turn number.

In [Table 9](paper/alphaxiv.tex#L1185-L1235), a script recorded its choices **before** typing them. The client honored all 625 paths. We then reversed each nonempty destination just before preview. Every speaker's words still matched. Every preview still predicted the actual request. Yet **624 paths violated the original choice**. Only the all-blank path was unaffected. The script always confirmed. How often a person would notice the error remains an open question.

The [third round of independent AI reviews](paper/reviews/round3/README.md) examines this 24-page edition. Carbon recommended major revision and Astra recommended minor revision. Both supported Proposition 3 within its stated scope. The [follow-up experiments](paper/reviews/round3/checks.md) tested changes to a receipt alone, an altered backend reply and an extra line attributed to the speaker. See the [response to the earlier reviews](paper/reviews/revision.md) for the changes since the 21-page edition.

## What the tests establish

- **Choice.** The test records each selection before the adapter can change it and compares it with the in-memory transcript. It separately checks every attempted request and the history committed for the next turn against an independent reference.
- **Input.** If the speaker marks a closing as local, adding it leaves the task input unchanged under the stated conditions. The speaker can also send the full text. A quoted “thank you” in a translation task must reach the model. Standalone local acknowledgments require a recognized form, an explicit role and a completed task.
- **Limits.** Supplying and checking a boundary can itself take work. The experiments did not measure that effort, real screen rendering, perceived authorship, or later behavior toward people. The input result gives no general guarantee about generated tokens, charges or task performance.

[Hosted tests](HOSTED.md) cover two bilingual batches totaling 18 questions. Gemini reported 729 input tokens with full text and 620 with either plain or projected inputs. ChatGPT web exposed no token counts. Both services scored 18/18 on full and projected requests. Repeated identical plain requests on ChatGPT scored 15/18 and 18/18. See also the [Qwen3 checks](QWEN3.md).

## Reproduce the audit

Use Python 3.10 or newer from the repository root. These commands need only the standard library and use synthetic inputs.

```sh
python3 -B -m unittest
python3 -B check_delivery.py | diff -u data/delivery_audit.json -
python3 -B check_history.py | diff -u data/history_audit.json -
python3 -B paper/reviews/probe_49c51d0.py
python3 -B paper/reviews/probe_carbon_high.py
python3 -B paper/reviews/probe_final_commit.py
python3 -B paper/reviews/probe_observation.py
python3 -B paper/reviews/verify_packet.py
```

Section 6.4 reports the last-reply and observation tests. Older probes refer to the current Table 7 as Table 6. The last command checks the archived first round. See the [second round](paper/reviews/round2/checks.md) for its verification commands. The [formal model](spec/README.md) has its own bounded checks. Open [the demo](courtesy-demo.html) locally to inspect the task and local fields without contacting a model.

## Build the paper

With Node.js 22 or 24 and npm, run the following from the repository root.

```sh
npm pack texlive@1.2.0 --ignore-scripts --silent
node paper/build.mjs texlive-1.2.0.tgz paper/alphaxiv.tex out
```

The [build script](paper/build.mjs) checks the package digest and runs pdfTeX twice. Use the default timestamp to compare the PDF with the [build record](paper/reviews/build-0dcc6da.json).

The [second round of independent AI reviews](paper/reviews/round2/README.md) examines the 21-page edition. Carbon recommended major revision and Astra recommended minor revision. Both accepted the proof under the stated coverage rule. An earlier [follow-up test](paper/reviews/round2/checks.md) swapped destinations before recording. All 625 transcripts matched while 624 backend records disagreed with the original choice. A separate [literature check](paper/reviews/round2/prior-art.md) relates the uniqueness proof to an existing matching criterion.

The [archived 18-page edition](paper/reviews/reviewed/alphaxiv.pdf) corresponds to the TeX that Carbon and Astra read along with seven supporting files. The author commissioned all three rounds of AI critiques. In the first round, Carbon received additional questions listed in the [method record](paper/reviews/method.json). Both first-round reports predate Proposition 3 and the mixed-destination test. The 24-page paper includes the author's statement and AI disclosure on page 22. Development commit IDs in the build records identify sources outside this repository's history. No venue has issued a decision through these reviews.
