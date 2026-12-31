# Independent review of *The Necessary Irrationality of Saying Thank You*

## Editorial verdict

**Reject in its present form for an ICML main-track paper.** I would encourage revision as a focused systems and human–AI interaction paper. The manuscript identifies a legitimate design problem, gives a correct but elementary feasibility criterion, and develops unusually careful tests for distinguishing authored text from delivered requests. Its central practical aspiration remains untested. The implementation removes an explicit interaction step under a restrictive service convention. Whether it removes the speaker’s work of optimization is an empirical question.

## The central result in §6.2

The criterion is sound within its stated scope. Let \(I\) be the finite case set, \(O\) the observations, \(U\) the common action universe, and \(E\) the required action-equality pairs. The precise question is whether

\[
\exists f:O\to U,\quad
\forall i\in I,\ f(o_i)\in A_i,\qquad
\forall(i,j)\in E,\ f(o_i)=f(o_j).
\]

Equality of observations and required equality of actions both force constancy. Their transitive closure therefore forces a single action throughout each component. Necessity follows immediately. For sufficiency, choose one action in each component intersection and assign it to every represented observation there. The assignment is well-defined. The three-set counterexample and the 343 enumerated cases in `test_natural.py:73–82` correctly illustrate why pairwise overlap is insufficient.

The substantive assumptions deserve equal prominence with the proof. The case set must include every relevant hidden intention for a universal guarantee. Permissible actions must be independently specified, jointly realizable under the chosen representation, and exhaustive of the obligations being claimed. The policy is unrestricted apart from observability and determinism. There are no computational, learning, interface, or cross-component constraints. A lookup table suffices. Randomization cannot repair an empty intersection under probability-one correctness, since its support would have to lie inside that intersection.

The twelve balanced hidden-intention pairs demonstrate the resulting impossibility cleanly. With two incompatible singleton actions and conditional probabilities \(p\) and \(1-p\), optimal error is \(\min(p,1-p)\). The observed 12/24 follows from the stipulated balance. Nothing here estimates \(p\) among actual users.

### Request identity, budgets, and time

The abstract should distinguish the exact-request theorem from the title’s token-cost question. Two different singleton requests of equal serialized length can satisfy count parity while failing the shared-action criterion. Conversely, a mandatory literal request exceeding a fixed plain budget defeats even perfect intent recognition.

The manuscript’s separate budget test works for independently given per-observation bounds. If equality of counts across observations is required and the reference count is itself selectable, further coordination is necessary. Intersect permitted actions within each observation first, then intersect attainable **lengths** across each count-equality component. Observations admitting only lengths 10 and 11 respectively each satisfy a cap of 11, yet cannot achieve parity. Specify whether the objective is equality, an upper bound, or equality of complete token sequences.

The one-step theorem provides no general sequential synthesis result. Suppose both \(a\) and \(b\) are permissible initially, but choosing \(a\) produces a later indistinguishable pair requiring incompatible actions, while choosing \(b\) preserves the needed distinction. Arbitrary component selection can fail despite a viable policy. A sequential extension needs continuation feasibility and a consistent state update.

The manuscript acknowledges this limitation. Proposition 2 correctly propagates exact recovery under synchronized outcomes, initial history, and completion information. It does not establish equivalence when users adapt their next message to the displayed reply. The “Quote your last reply” example in §6.7 is particularly effective and should appear earlier.

## What the implementation establishes

`natural.py:27–45` recognizes a unique grammatical split. `courtesy.py:174–188` uses separate committed histories and updates them after a successful backend response. This is a coherent construction. Preserving the inner occurrence in `please copy [please]` is a useful positive control.

The 1,080 cases comprise twelve bodies crossed with the recognizer’s own nine prefixes and ten suffixes, including twelve plain cases (`check_natural.py:40–54`). They establish combinatorial consistency within that fixture design. They provide no independent estimate of linguistic coverage. `7+5 Thank you.` qualifies, while `7+5 Thanks.` falls back to literal transmission. A speaker wishing to ensure local delivery must learn distinctions of precisely this kind. The browser discloses the general convention and shows routing after submission. By then an unintended transmission has already occurred.

There is another important boundary. `natural.py:75–81` marks every successful backend response complete, including replies to unsupported messages. Imagine asking the assistant to translate the next line, receiving “Please provide it,” and entering `Thank you.` The line is consumed locally. This complies with the declared completion convention but defeats the conversational task. Even the demo’s unsupported-input response sets completion (`natural-demo.html:278–291`).

The model checks are useful regression evidence. The reported twelve supported matches per model, six fallbacks costing 27 additional input tokens per model, and zero supported exact answers for the smaller model illustrate the limits of that evidence. Moreover, the demo’s `mock()` already solves the supported arithmetic and copying tasks locally. A practical efficiency argument should compare against that simple alternative or include tasks genuinely benefiting from model inference.

## Decisive experiment and revision priorities

1. **Test the human claim.** Freeze the grammar and randomize participants across ordinary chat, the single-box assistant, and explicit destination controls. Collect independently authored English and Japanese tasks before revealing the grammar. Include private recipient instructions, free choice, silence, pending clarifications, and later references to the transcript. Record intended delivery independently of the router.
2. **Prespecify failure criteria.** Measure correct delivery and plain-budget compliance jointly over all attempts, including fallback, abandonment, and reformulation. Measure time, edits, and recipient comprehension. Set practical noninferiority margins before collection. A substantial increase in reformulation or recipient errors would falsify the claim that the machine absorbed the work, even with perfect supported-case parity.
3. **Narrow the contribution.** Treat voluntary authorship as a defended normative premise. The mathematics does not establish its value. The strongest technical contribution is the paired audit of attributed words and backend histories, particularly the destination-switch fault escaping separate test suites. The intersection criterion, counting bounds, and matching argument offer limited independent theoretical novelty.

For eight pages, retain the motivating collision, exact and budget formulations, conditional history induction, one destination-switch counterexample, single-box implementation, complete supported and fallback results, and the proposed human evaluation. Move extended model comparisons, exhaustive test tables, population permutations, and reproduction code to supplementary material. Replace the philosophical title with one foregrounding delivery constraints and task delegation.

## Inspection limits

I inspected the specified manuscript source and eleven implementation, fixture, and audit files at commit `92d1a576`. This was a static review. I did not execute the code, inspect the archived model ID arrays, reproduce hosted runs, verify external references, or observe users. The model totals are reported results consistent with the supplied checker’s expectations, without independent reproduction.
