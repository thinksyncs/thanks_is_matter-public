# The Necessary Irrationality of Saying Thank You

*When Can Courtesy Add Zero Model Input Tokens?*  
**[ICML-format preprint](paper.pdf)** · [Source](paper.tex) · [Bibliography](refs.bib) · [Table checker](check_tables.py) · [Clean rebuilds](https://github.com/thinksyncs/thanks_is_matter-public/actions/runs/52950310427) · [Release checks](https://github.com/thinksyncs/thanks_is_matter-public/actions/runs/52950501121)

This author preprint uses the official [ICML 2027 author kit](https://icml.cc/Conferences/2027/AuthorInstructions). It has not been submitted or accepted. The author is listed as an independent researcher in Japan. Correspondence goes to the public GitHub profile.

## Reading guide

The question is whether people can write as they ordinarily would while the service handles the cost of courtesy. The opening example compares “7+5 Thank you.” with “7+5 Thanks.” Only the first gets the saving. Even a single text box can create work for the writer.

| Pages | Contents |
| --- | --- |
| 1–2 | The speaker's motivation, three choices and a counterexample to substituting a predicted closing for a person's own words. Section 2 translates the premise into design requirements. Section 3 locates earlier work on gratitude and compression. |
| 2–4 | Section 4 separates hidden intentions, missed dialogue state and insufficient budgets. Section 5 and Figure 1 show how to compare the visible record with the submission and the model request with its intended task. |
| 4–6 | Scripted faults, model results, remaining work for the speaker, limitations and personal conclusion. |
| 7 | References. |
| 8 | A and B. Single-message data, scoring and an independent count of policies over 185,220 finite settings. |
| 9 | C. Proposition 3 of the detailed report, mixed destinations and the scope of the bounded Quint checks. All 625 paths run. The minimum number of paths requiring both reference records directly is 81 under the stated coverage rule. |
| 10 | D. Earlier experiments with declared boundaries, including “please”, bilingual tasks, ChatGPT web and Gemini 3.5 Flash. |
| 11 | E. Proposed participant study with first-attempt delivery, budget compliance, reformulations and abandonment. No human effort data have been collected. |

## Interpreting the results

On each Qwen model, the single text box reproduced the plain input and generated IDs on all 12 supported items. The six deliberately uncovered items went through literally. The complete set therefore cost 27 input tokens more than Plain and 62 fewer than Full on **each** model. Request equality alone does not establish answer quality or remove the need to measure the writer's effort. The hosted runs used explicit boundaries. ChatGPT web did not expose token counts.

See the [experiment guide](../../EXPERIMENTS.md) for the underlying records and [review record](../reviews/round4/README.md) for the scope of the earlier critiques. This revision is an editorial synthesis. The numerical tables were checked against archived observations or replayed controls, without new model inference.

## Other editions

- [Six-page preprint](archive/six-page.pdf) · [Source and build record at 89c2899](https://github.com/thinksyncs/thanks_is_matter-public/tree/89c2899c3eae5a0e148bfece9cfb6f67a47a1fdd/paper/icml)
- [Detailed report, 27 pages](../alphaxiv.pdf) · [Source](../alphaxiv.tex). The section numbers in the older reviews refer to the edition under review.

## Build

Use a clean output directory on Linux with pdfLaTeX, BibTeX, curl, unzip, and sha256sum. The verified Ubuntu 24.04 run installed texlive-latex-extra, texlive-fonts-recommended and texlive-pictures for typesetting, plus poppler-utils for inspection. From the repository root run

```sh
bash paper/icml/build.sh
python3 -B paper/reviews/round4/verify_packet.py
python3 -B check_icml.py | diff -u data/icml_audit.json -
node check_local.mjs
python3 -B check_natural_results.py
python3 -B paper/icml/check_tables.py
```

The [script](build.sh) downloads the original ZIP, checks its SHA-256, and extracts the unmodified style and bibliography files. It writes a named preprint and an anonymous layout proof under `paper/icml/out/`. The latter uses the template's default review footer and is for inspection only. Do not distribute it as evidence of submission. Confirm venue-specific policies and metadata before any submission. The [build record](build.json) pins the environment and verified PDF.
