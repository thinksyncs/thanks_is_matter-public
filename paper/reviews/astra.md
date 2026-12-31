## Verdict — Minor revision

The preprint is suitable for public release after two clarifications about what the system preserves and what the audit observes. Section 6 makes the strongest contribution. Its three speakers give the reader a reason to care about a distinction that token counts and even complete conversation records can miss. The mathematics and supplied audit artifacts support the central counterexample.

### Release priorities

**1. Sections 1, 6.1 and 7 — Account for the work of declaring a boundary.** The strongest objection is that the proposed interface still asks the speaker to do some of the optimization work. Typing into a separate field, checking the destination and deciding whether the model needs the closing can all change the practice the author wants to protect. C’s having to select English to obtain Japanese makes the principle vivid. A correctly functioning field could still impose a smaller, consequential burden. The opening question about preserving how people speak deserves an explicit answer. I suggest adding to the conclusion, “The design preserves the chosen wording at zero incremental model input cost when the speaker supplies the boundary. Whether supplying and checking that boundary changes how people write remains unmeasured.”

The utility calculation in Section 6.1 is correct. Token cost alone gives a tie. A positive effort difference favors omission under the narrow objective, and a sufficiently large expressive benefit reverses that ranking. The prefilled example usefully reverses the effort difference itself. The title risks suggesting a stronger philosophical result than this establishes. Bring the distinction forward in the abstract with “Choice is necessary for voluntary courtesy. Irrationality is apparent only under an objective that omits the speaker’s reason for acting.”

**2. Abstract and Section 6.2 — Identify the observation boundary in the headline finding.** The cyclic control transforms the fixture’s selection before passing it to `send_parts`. The adapter faithfully records the substituted value. The independent fixture retains the original choice, which makes detection possible. The measured display is an in-memory transcript. There is no check of a rendered screen or capture of a human selection. Replace “A faulty interface changed every closing” with “A simulated fault substituted every closing after the test fixture recorded the choice.” Section 6.2 already explains the trust assumption well. This change would carry it into the most widely read claim.

### Technical assessment

The Section 6.3 table agrees with the archived counts and the audit logic. With indexed replies, storing the first reply again is harmless on turn one. Through four requests, turns one and four remain unrestricted, giving nine passing paths. The fifth request exposes turn four, leaving three. Inspecting committed history exposes that corruption immediately. Constant replies remove the distinguishing signal. The timeout probe covers \(81\times5=405\) placements per adapter and records attempts before raising. Its conclusions appropriately stop at the mediator.

Section 6.4’s range identity follows because each three-cycle contributes all three pairwise absolute differences. The 27 triples yield \(27/108=1/4\) under the stated skew. Changing the faithful population recovers distance zero. The injective rendering assumption matters, as the repeated-X example in Section 6.2 illustrates.

Proposition 2 is a conditional induction. Exact recovery carries much of the engineering burden. The Python fallback examples make that limitation concrete. Quint checks attempted prefixes, committed state and authored user strings, with a shared decision observer. It abstracts away displayed answers and field boundaries. Section 4.2 accurately limits the verification claim.

### Contribution and optional improvements

Given the precedents described in Section 2, local acknowledgment, filtering, and comparing paired executions all have antecedents. The defensible contribution is combining a trusted choice record, an independent task reference and fault controls that separate individual fidelity from aggregate agreement. State that synthesis explicitly in Section 2. An additional useful control would corrupt only the history committed after the fifth reply. It would pass every recorded request check while failing the history check.

Section 5 distinguishes plain-versus-projected equality from performance on complete messages. Gemini’s 109 fewer input tokens coexist with only 30 fewer total tokens across the two batches. ChatGPT’s plain repeat and the small models’ errors reinforce the limits on causal and quality claims. The proposed human study could estimate the effect of offering each interface. Voluntary uptake would complicate attributing later behavior to typing thanks itself.

I inspected the supplied manuscript, code, audit record and specification. I did not execute them, reproduce inference or model-checking runs, inspect hosted-service records, or independently verify the cited literature or priority claims.
