# Bounded checks of a two-history dialogue policy

Read [the contract](contract.md) first. The finite input alphabet has eight
roles. Each step also selects a backend success bit, a completion bit and
one of two answer symbols. All 64 combinations are offered in every state.
Some have the same successor, e.g. the backend flags have no effect on a
local acknowledgment. The transport records failed attempts as well.

For the [optional opening](contract.md) the abstract inputs are the plain task (0) and decorated task (1). Both project to body 1. The existing model uses a generic decoration to distinguish the visible strings. It does not count tokens or verify how a caller marks a prefix. [Python tests](../test_please.py) check the concrete boundary over four turns. The [model experiment](../EXPERIMENTS.md) checks token IDs.

## Reproduction

Use Node.js 24.22.3. From this directory run

```sh
npm install --no-save --ignore-scripts @informalsystems/quint@0.35.1 antlr4ts@0.5.0-alpha.4
node check.cjs courtesy.qnt
```

The cloud run loaded the official package in RAM. The driver uses Quint's
JavaScript front end and evaluator, not a reimplementation in JavaScript.
The first stage parses, resolves names, checks types and effects, runs a
positive test and simulates the four step definitions. Next it appends
one explicit action per input assignment in memory. A breadth-first search
restores each full state, evaluates a transition and checks the invariant
using the official evaluator. The visited key omits syntax node IDs. The
reported edge count is the number of transition evaluations, including edges
whose destination was already reached. Compare the printed diagnostics to
[check.json](check.json). Negative controls are **expected** to violate the
invariant. The driver reports results to stdout, so exit status alone is
insufficient to establish success.

| Experiment | Result |
| --- | --- |
| Type/effect analysis and reachability trace | No errors. Positive trace reaches local reply, pending reply, assent, refusal, quoted data, correction, failure and retry. |
| Simulation, seed 1 | No violation in 1,000 traces of up to 20 steps |
| Exhaustive through 3 transitions | 15,052 distinct states including the initial state, 47,680 transitions |
| Suppress a pending acknowledgment | Counterexample at depth 1, the reference attempts a call |
| Commit despite backend failure | Counterexample at depth 1, the model histories diverge |
| Insert a display sentinel into the next request | Counterexample at depth 2, requests diverge |

At depth 3 these are all reachable states under the specified abstraction.
The unbounded result in the manuscript is a separate induction under an
explicit input contract. No SMT-backed proof, liveness verification,
natural-language recognition or end-to-end Python refinement is implied.
The consent register is a **specification observer** for typed decisions.
The Python adapter forwards decisions and has no authority to act on them.

| Requirement | Quint observation | Python observation |
| --- | --- | --- |
| R1 | agent.d equals authored | chat.display after every successful interaction |
| R2 | local step, consent, requests, done | zero new backend calls and a visible reply |
| R3 | reference and agent request sequences | paired raw-text challenges and guard fixtures |
| R4 | full history included in each request | independent recording backend, all three generation arms |
| R5 | atomic, histories and requests | forced TimeoutError, unchanged histories, then retry |
| R6–R7 | Plain and decorated symbols, no tokenizer or parser | Exact fields, serialized requests and separate input-ID checks |
| R8 | Requests and committed abstract histories | Transcript, backend and final reply checked separately |
| R9–R12 | No preview, receipt, or terminal in this model | [Confirmation](../test_confirmation.py) and [terminal controls](../test_choice_cli.py) |
| R13–R16 | No single-input grammar in this model | [Natural input](../test_natural.py) and [whole messages](../check_natural.py) |

Input symbol 7 stands for a local decoration around literal thanks. Its displayed wording differs from symbol 4, while both have intended body 4. This cannot establish verbatim forwarding of an independently decorated literal. The additional Python tests do not extend the bounded Quint result.
