**Verdict: Minor revision** prior to public preprint release.

On the strongest charitable reading, the paper tackles a real design tension: speakers may value typing "please" or "thank you" voluntarily, whereas sending task-irrelevant courtesy to a model spends input tokens and perturbs outputs. The author proposes a dual-history mediator (`courtesy.py`) separating visible display (D) from model history (H) via explicit role declarations, proves conditional request equivalence with a plain-task reference (Proposition 2), and shows in Section 6 why unpaired transcript-and-request audits miss systematic misrepresentation of individual choices.

Several attempted objections fail on inspection. Repeating plain prompts (`R` scoring 18/18 vs. `A`'s 15/18, Table 5) refutes attributing ChatGPT's gap to courtesy, and `literal` defaults with `_DEPENDENT` guards (`courtesy.py`) protect "Please stop." and quoted "Thank you." Independent checks confirm the formal and quantitative claims: `courtesy.qnt` evaluates `(1+33+711)×64=47,680` transitions through depth three; Table 5's Gemini subtotals match 3,798, 4,440, 4,410, and 3,917; and in Sections 6.3–6.4 (`check_history.py`, `history_audit.json`), `StaleReply` passes `3×1³=3/81` paths while partitioning `3⁴=81` paths into 27 fixed-point-free 3-cycles yields total variation `∑_O(max_O q − min_O q)`, reproducing 0, 0, `27/108=1/4`, and 0.

**Section 6, "Necessary Irrationality," and Novelty.**
The three-speaker cyclic shift clarifies why per-row auditing matters, but nothing nontrivial follows from *"necessary irrationality."* In Section 6.1, `U(1)−U(0)=b−(c₁−c₀)>0` models ordinary rational choice under expressive or ritual utility `b` (Wong [1]; desirable friction, Zohar et al. [18]), or negative net effort (`c₁<c₀`) when inhibiting habitual courtesy is cognitively costly. Thanks look wasteful only to a misspecified objective omitting `b`, and *"necessary"* modifies the opportunity to choose, not irrationality; removing the phrase leaves every theorem, bound, and audit intact. Relative to Promptsciously [13], `@ty` [14], and Zim-Inn's `/thanks` proposal [15], local courtesy handling is not new. What remains original and defensible is combining explicit boundary routing (Proposition 1's collision bound; Section 3.4's m-bit memory bound) with Section 6's prefix-paired `(choice, D, R, H)` noninterference audit.

**Strongest Objection: Audit-Passing Counterexample and Scope Shifts.**
A simple counterexample passes all **81/81** Section 6.2–6.3 checks yet defeats the human purpose: an interface that prefills "Thank you." with deletion friction (`c₀>c₁`), or offers a closing box without disclosing non-delivery. Because `Chat._deliver` renders `before + body + after` identically to literal turns—ignoring `send_parts`'s docstring requirement to preview the outgoing body—and the audit begins at the post-selection API call, both designs satisfy `D=(x∥w,y)`, `R=R*`, and `H=H*` while violating Section 1's voluntary-choice and destination-transparency principles. This violates no premise of Proposition 2 and falsifies no theorem; it exposes a gap between verified adapter dataflow and upstream human agency.

Three scope shifts could make headlines misleading:
1. *Speech vs. split fields:* The Abstract asks about saving input tokens *"without asking people to change how they speak"* (cf. Section 7, *"the way they write"*), yet zero input overhead requires manually splitting text across fields (`send_parts`) or matching three hardcoded strings/regexes (`_ACK`, `_LONG_ACK`), while `mode="task"` fails to recase unlisted verbs like `"translate"` (Section 3.1).
2. *Input vs. total tokens:* Input parity (`C=A`) obscures that relative to literal polite prompts (`B`), stripping "please" *increased* total tokens on Qwen (Table 3: 561 vs. 550) and Gemini Batch 2 (Section 5.4: 3,343 vs. 3,119).
3. *History vs. quality:* Passing `H=H*` breaks visible-history queries ("Quote your last reply", Section 6.5), and `C≈B` quality rests on two batched prompts per hosted service while small local runs hit 0/12 and 1/6 floors under 20–32 token caps.

**What Would Change the Verdict.**
Run `N≥100` unbatched single- and multi-turn tasks (including pragmatic requests, without short caps) on a pinned model (`Qwen3-4B-Instruct-2507` or fixed-seed Gemini Flash), comparing literal polite baseline `B` against projected `C` on paired accuracy `ΔAcc = Acc(C) − Acc(B)` and total tokens `ΔT = (I_C+O_C) − (I_B+O_B)`. Observing `ΔAcc < −5%` or mean `ΔT > 0` while retaining efficiency/parity framing would shift the verdict to major revision.

**Prioritized Fixes.**
- *Release blockers:*
  1. **Abstract & Section 7:** Replace *"without asking people to change how they speak"* with *"when speakers place courtesy in explicit local fields,"* and note in the Abstract that total tokens can exceed literal polite calls.
  2. **Sections 1, 6.2 & `courtesy.py`:** State prominently that the audit verifies *post-declaration adapter routing*, not voluntary choice or destination disclosure; align `Chat` with `send_parts`'s outgoing-preview docstring.
  3. **Section 6.1:** Clarify that *"necessary irrationality"* is shorthand for expressive utility omitted from a token-only objective.
  4. **Section "Reproduction and authorship":** Publish the *"private project repository"* artifacts (`expressions.json`, `reasoning.json`, drivers) or qualify reproducibility claims.
- *Optional improvements / new research:* Record assistant replies in `courtesy.qnt` (`d`), run the unbatched `B`-vs.-`C` benchmark, and test perceived authorship (Section 6.5).

**Verification Limits.**
The evidence was reviewed by inspection without executing Python or Quint, running models or APIs, inspecting unsupplied JSON fixtures, or resolving external URLs/DOIs.
