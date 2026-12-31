# The Necessary Irrationality of Saying Thank You

*When Can a Speaker Add “please” at No Extra Model Input Token Cost?*  
**Akira Okutomi** · Research preprint and reproducibility materials · 31 December 2026

[Paper (18-page PDF)](paper/alphaxiv.pdf) · [TeX](paper/alphaxiv.tex) · [Independent AI reviews and follow-up](paper/reviews/README.md) · [Experiments](EXPERIMENTS.md) · [日本語](README.ja.md)

> The burden of optimization should fall on the machine, not on the human practice that gives the interaction meaning.

A person may want to thank whoever helped them, even when the recipient has no need for thanks. Someone else may prefer to say nothing. A system that tries to save tokens should protect both choices.

## Three correct answers, three misrepresented speakers

In the opening example of [Section 6](paper/alphaxiv.tex#L783-L812), three people ask the same question in separate chats. All receive **12** in answer to **7 + 5**. A faulty interface rotates the closings.

| Speaker | Closing chosen | Closing attributed to the speaker |
| --- | --- | --- |
| A | *Blank* | Thank you. |
| B | Thank you. | ありがとうございました。 |
| C | ありがとうございました。 | *Blank* |

Both columns contain one blank, one English closing and one Japanese closing. Only the comparison across each row reveals that the interface changed every choice.

The [synthetic test](check_history.py) makes the same mistake deliberately across four tasks, with three possible closings per task. It uses “とても助かりました。” for the Japanese choice. The correct policy passes 81 of 81 paths. The rotation passes zero, even though the collection of complete transcripts paired with model request sequences matches exactly under equal weights.

## What the tests establish

- **Choice.** The test records each selection before the adapter can change it and compares it with the in-memory transcript. It separately checks every attempted request and the history committed for the next turn against an independent reference.
- **Input.** If the speaker marks a closing as local, adding it leaves the task input unchanged under the stated conditions. The speaker can also send the full text. A quoted “thank you” in a translation task must reach the model. Standalone local acknowledgments require a recognized form, an explicit role and a completed task.
- **Limits.** Supplying and checking a boundary can itself take work. The experiments did not measure that effort, real screen rendering, perceived authorship, or later behavior toward people. The input result gives no general guarantee about generated tokens, charges or task performance.

[Hosted tests](HOSTED.md) cover two bilingual batches totaling 18 questions. Gemini reported 729 input tokens with full text and 620 with either plain or projected inputs. ChatGPT web exposed no token counts. Both services scored 18/18 on full and projected requests. Repeated identical plain requests on ChatGPT scored 15/18 and 18/18. See also the [Qwen3 checks](QWEN3.md).

## Reproduce the audit

Use Python 3.10 or newer from the repository root. These commands need only the standard library and use synthetic inputs.

```sh
python3 -B -m unittest
python3 -B check_history.py | diff -u data/history_audit.json -
python3 -B paper/reviews/probe_49c51d0.py
python3 -B paper/reviews/probe_carbon_high.py
python3 -B paper/reviews/probe_final_commit.py
python3 -B paper/reviews/probe_observation.py
python3 -B paper/reviews/verify_packet.py
```

The final-history and observation tests are follow-ups separate from Table 6. The last command checks the reviewed files and the saved reports. The [formal model](spec/README.md) has its own bounded checks. Open [the demo](courtesy-demo.html) locally to inspect the task and local fields without contacting a model.

## Build the paper

With Node.js 24 and npm, run the following from the repository root.

```sh
npm pack texlive@1.2.0 --ignore-scripts --silent
node paper/build.mjs texlive-1.2.0.tgz paper/alphaxiv.tex out
```

The [build script](paper/build.mjs) checks the package digest and runs pdfTeX twice. Use the default timestamp to compare the PDF with the [build record](paper/reviews/build-cbce2ff.json).

This public snapshot contains the paper as reviewed, selected research artifacts and two independent AI reports. Development commit IDs in archived records describe provenance and are outside this repository’s history. The author’s statement and AI-use disclosure are on page 17. The author commissioned these AI critiques. Both reviewers saw the same eight files. Carbon received additional critical questions, listed in the [method record](paper/reviews/method.json). No journal, conference or preprint service has issued a decision through this process.
