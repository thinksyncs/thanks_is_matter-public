**Simulated Moderation Verdict**
Hold. Do not post in `cs.AI` without primary reclassification and revisions removing unrefereed position-paper advocacy, correcting Section 7.2 citation framing, and specifying human authorship.

**Research vs. Position Paper & Strongest Reason to Hold**
CS moderation requires documented peer-reviewed acceptance for position papers; this `[preprint]` lacks acceptance. Although Sections 4–6 and Appendices A–D present verification artifacts, Sections 1, 2, 7.2, and 8 advance normative advocacy, ending in a first-person manifesto (Section 8).
**Strongest reason to hold:** Unrefereed position-paper advocacy dominating elementary non-AI mechanics, compounded by an AI disclosure attributing most writing, code, formalization, and analysis beyond the premise to language models.

**Substantive Contribution & Category**
For `cs.AI`, technical substance is thin. The router (Section 5.1) uses hardcoded string matching over nine openings, ten endings, two-operand arithmetic, and bracketed copy templates, explicitly without model classification. Reclassification risk out of `cs.AI` is high; primary fit is `cs.SE` (paired-history sequence/metamorphic auditing, Quint checks) or `cs.HC` (interface agency), with `cs.CL` or `cs.AI` at most secondary.

**Finite Proofs & Empirical Support**
Section 4.2 and Appendix B formulate single-step feasibility via connected components and set intersections (185,220 enumerated cases). While internally consistent, this reduces to lookup-table existence on pre-labeled sets and omits multi-turn loss. Appendix C.1's $3^n$ joint-reference bound is a narrow ternary-string property.
Empirical support (Section 6; Appendices A, D) is weak: 1,080 conformance cases derive from the rules themselves; LLM runs test 18 synthetic prompts under greedy decoding where identical token IDs trivially yield identical outputs on 12 supported items; 0.5B (0/12 accuracy) and 4B runs confound model, prompt, quantization, and caps; non-neural code solves all 12 supported tasks; hosted runs use two contexts; and human data are absent (Appendix E).

**AI Disclosure**
The `AI Disclosure Statement` credits the author only with the premise and goal, while ChatGPT, Codex, and Gemini handled literature searches, code, Quint specifications, experiments, analysis, figures, critiques, and "most of the English writing," raising threshold concerns over human-executed scholarship.

**Section 7 Criticism**
Section 7.2 (`\paragraph{Should people stop saying thank you?}`) matches the source note that `\citet[p.~386]{mckenzie}` advised avoiding "please" and "thank you" without isolating savings, and states "Offering advice leaves a choice." However, omitting that this was the final tip in a multi-tip sustainability lesson while pivoting to rejecting "a general rule," "Requiring omission," and "Repeated pressure" unfairly implies McKenzie et al. favored a mandate or ban.

**Required Revisions**
1. **Category:** Reclassify primary category from `cs.AI` to `cs.SE` or `cs.HC`.
2. **Section 8 (`\paragraph{A personal commitment.}`):** Delete the subheading and both paragraphs ("No one is obliged... will not compromise.").
3. **Section 7.2 (`\paragraph{Should people stop saying thank you?}`):** Replace "In a lesson..." through "...freedom of expression." with: `"In a multi-tip sustainability lesson, \citet[p.~386]{mckenzie} ended with a tip to avoid ``please'' and ``thank you'' on cumulative energy grounds, without isolating savings or mandating omission. Voluntary tips preserve choice; interface-enforced omission restricts expression."`
4. **`AI Disclosure Statement`:** Specify which proofs, code, audits, and prose the author personally wrote and verified.

**Optional Improvements**
1. **Section 2 title & Section 2.1 (`samepage` block):** Reframe "Necessary Irrationality as a Design Principle" as "Authorship and Input-Parity Constraints."
2. **Appendix E:** Condense the unexecuted human protocol into Section 7.2.
