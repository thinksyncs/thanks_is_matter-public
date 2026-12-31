# The Necessary Irrationality of Saying Thank You

**[ICML-format preprint](paper.pdf)** · [Source](paper.tex) · [Bibliography](refs.bib) · [Detailed report](../alphaxiv.pdf) · [Review record](../reviews/round4/README.md) · [Verified build](https://github.com/thinksyncs/thanks_is_matter-public/actions/runs/52935616156)

This is a 6-page author preprint using the official [ICML 2027 author kit](https://icml.cc/Conferences/2027/AuthorInstructions). The main argument ends on page 4. The appendix starts on page 5. The conference limit is eight pages of main text. The manuscript has not been submitted or accepted. The preprint lists the affiliation as independent research in Japan and uses the public GitHub profile for correspondence. No private email was added. The long-form manuscript and its submission metadata remain separate.

## Editorial choices

- The main text retains the speaker's motivation, the three-person example, the impossibility of inferring incompatible private wishes, the two-history audit and the destination-switch counterexample. The conclusion preserves the author's personal closing.
- Section 3 extends the exact-action criterion from §6.2 to equal counts and per-case caps. Its short constructive explanation covers both directions. Appendix B checks the implementation. See [the enumeration](../../check_icml.py) and [its output](../../data/icml_audit.json).
- The paper opens with the wording effect and reproduces the pending-translation error. It includes every supported and fallback outcome of the two Qwen runs, together with a [model-free baseline](../../check_local.mjs).
- Appendix A reports all whole-message model outcomes. Appendix C covers destination switches and bounded Quint exploration. Appendix D separates the declared-boundary and hosted experiments. Appendix E is a proposed participant study. The reference minimum, population shifts, full mutation tables and extended reproduction notes remain in the [27-page version](../alphaxiv.pdf) and [experiment guide](../../EXPERIMENTS.md). They answer separate questions. We have no human effort measurements.

## Build

Use a clean output directory on Linux with pdfLaTeX, BibTeX, curl, unzip, and sha256sum. The verified Ubuntu 24.04 run installed texlive-latex-extra and texlive-fonts-recommended for typesetting, plus poppler-utils for inspection. From the repository root run

```sh
bash paper/icml/build.sh
python3 -B paper/reviews/round4/verify_packet.py
python3 -B check_icml.py | diff -u data/icml_audit.json -
node check_local.mjs
python3 -B check_natural_results.py
```

The [script](build.sh) downloads the original ZIP, checks its SHA-256, and extracts the unmodified style and bibliography files. It writes a named preprint and an anonymous layout proof under `paper/icml/out/`. The latter uses the template's default review footer and is for inspection only. Do not distribute it as evidence of submission. Confirm venue-specific policies and metadata before any submission. The [build record](build.json) pins the environment and verified PDF.
