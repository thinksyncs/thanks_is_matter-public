# Editorial checks of the two reviews

These notes concern the archived 18-page version. Table 6 in that version is Table 7 in the [revised paper](../alphaxiv.pdf). The later [mixed-destination experiment](../../check_delivery.py) is a separate test.

[Carbon](carbon.md) and [Astra](astra.md) both recommend minor revision. The [PDF](reviewed/alphaxiv.pdf) and [source](reviewed/alphaxiv.tex) remain the version they reviewed. This page separates the reports from checks performed afterward.

## What changes if the phrase “necessary irrationality” disappears?

Carbon's objection holds for the formal results. Neither the request-equivalence proof nor the cyclic counterexample needs a premise about the value of courtesy. The argument about courtesy instead explains **why the designer should require fidelity to a person's words at all**.

Consider a system that always discards the closing, even from the speaker's own transcript. It can match every plain model request. It passes the request check on all 81 paths and preserves the selected transcript on only one. A system that always appends English thanks has the same scores. The [archived controls](../../data/history_audit.json) show exactly what an input-only objective leaves unspecified. A speaker who values the choice has a reason to reject both systems. Other values, such as accurate authorship, could motivate the same requirement.

The next draft could state the principle in these terms.

> A speaker may have good reason to spend effort on an act that a narrow efficiency measure treats as waste. Voluntary courtesy requires a genuine opportunity both to express thanks and to decline. That premise motivates checking what happened to each speaker's words even when the model received the right task.

Carbon's proposed “token-only” wording needs qualification. [Section 6.1](reviewed/alphaxiv.tex#L814-L849) holds model input fixed. Counting **only** those tokens gives a tie. Omission wins when the evaluator counts the extra effort of writing thanks, assumes that effort is positive and ignores the value of the act. The paper's utility difference is consistent with ordinary rational choice. The title is defensible as a description of that tension. The evidence does not establish that courtesy is necessary for everyone or that it sustains a culture.

## Checking Carbon's four release priorities

1. **Abstract and conclusion.** Say that a speaker who places an optional closing in a local field can preserve the task input. The time and attention needed to choose the field remain unmeasured. Total token use can rise relative to sending the full message.
2. **Choice and destination.** The Python [adapter](../../courtesy.py) takes the fields as given. The caller can preview the task before invoking it. The adapter cannot enforce a preview or measure whether the speaker understood it. The separate [local demo](../../courtesy-demo.html) labels both destinations, shows the task, and copies it only on request. It was outside the review packet. A prefilled closing that is hard to remove illustrates a risk. Whether that default compromises a particular user's choice requires evidence.
3. **Section 6.1.** Distinguish the value of having a choice from the cost of exercising it. The opportunity is necessary for *voluntary* courtesy. The formal argument imposes no duty to thank.
4. **Reproduction.** The reviewed PDF refers to a private project. The public snapshot already contains the [six items](../../data/expressions.json), [twelve items](../../data/reasoning.json), [Qwen driver](../../reproduce_onnx.py), [SmolLM2 driver](../../reproduce_smol.py), [evaluation instructions](../../EXPERIMENTS.md) and [bounded checks](../../spec/README.md). A future revision can point to the public snapshot. Archive checks cannot recreate a past hosted service.

## Which token comparison answers which question?

A is the plain task. B sends the entire polite message. C presents the same wording as B and sends the task alone. A versus C checks the construction. B versus C measures the consequences of withholding the local words.

| Archived run | Input B → C | Total B → C | Change in total |
| --- | ---: | ---: | ---: |
| [Qwen, isolated “please”](../../data/please_qwen.json) | 512 → 500 | 550 → 561 | +11 |
| [Gemini, six items](../../data/hosted_six.json) | 226 → 195 | 1,321 → 1,067 | −254 |
| [Gemini, twelve items](../../data/hosted_twelve.json) | 503 → 425 | 3,119 → 3,343 | +224 |
| Gemini, both batches | 729 → 620 | 4,440 → 4,410 | −30 |

Astra's combined figure and Carbon's second-batch example agree. Gemini used 109 fewer input tokens, 79 more reasoning tokens and the same number of answer tokens. These are observed differences. The two batches do not identify a causal effect of removing courtesy. ChatGPT web supplied no usage counts. A plain repeat moving from 15/18 to 18/18 weakens a causal interpretation of the score gap. It cannot rule out every effect of courtesy.

The [hosted checker](../../check_hosted.py) and [history audit](../../check_history.py) reproduced the archived totals and Table 6. An independent Python enumeration of the fault-free transition rules found 1, 33, 711 and 14,307 newly reached states at depths 0 to 3. Expanding the first three levels with 64 choices gives 47,680 transitions and 15,052 states including the root, consistent with the [archived Quint results](../../spec/check.json). This count check did not rerun Quint or any inference benchmark.

Carbon's proposed unbatched comparison is a useful follow-up. The suggested 100 tasks and five percentage points are reviewer proposals. A study would need a justified margin, a sample-size calculation for paired outcomes and uncertainty intervals. An increase in total tokens from B to C would challenge a general savings claim while leaving the input identity between A and C intact.

## What does a successful audit establish?

At the start of each test the fixture knows the requested task and the selected closing. In the cyclic control, [the driver](../../check_history.py) changes that closing **before** passing it to `send_parts`. The adapter can then record its own input perfectly while the speaker's actual selection is lost. The test catches this because its reference starts one step earlier.

In this experiment “display” means the in-memory transcript. These tests do not establish what appeared on a real screen, whether a person freely made a selection or how often someone would notice a substitution.

## Whose effort is being saved?

An explicit local field can reduce model input while asking someone to inspect an extra control. Checking the boundary may take time even for a speaker who leaves it blank. If both choices incur an extra common cost, that cost cancels from the difference in Section 6.1. It still matters when comparing this design with a conventional single text box. A study of that cost would need a baseline interface and people using both kinds of interface.

The design principle motivates a requirement. The implementation demonstrates a conditional input invariant. Whether people experience the interaction as a freely chosen act of courtesy remains an empirical question.

## Can a correct final answer conceal a broken history?

Astra proposed a control that waits until after the fifth and final reply. A separate run tested that control. The backend returns the call number. The faulty adapter shows “5” correctly but stores “1” as its last reply. The previous four exchanges and all five requests are unchanged.

| Adapter | Transcript passes | Request sequence passes | Committed history passes | All three pass |
| --- | ---: | ---: | ---: | ---: |
| Unchanged | 81/81 | 81/81 | 81/81 | 81/81 |
| Wrong last reply in history | 81/81 | 81/81 | 0/81 | 0/81 |

Run `python3 -B paper/reviews/probe_final_commit.py` from the root. The [test](probe_final_commit.py) compares every prefix to the independent reference and checks that the final stored answer is the only difference. It uses a scripted backend. Its results are separate from Table 6.

A sixth request using the stored history would expose the mistake, but the system could make another mistake after that reply. Checking the committed history when the exchange ends addresses this particular observation gap.

## What if the error occurs outside the audit?

The independent [boundary test](probe_observation.py) keeps the task, replies and rotation fixed. Only the point at which the four variable closings are changed moves. The original synthetic selection is available to the outer test driver. The internal audit can see only the selection recorded at its input. The last step is a simulated text renderer.

| Location of the substitution | Internal checks pass | Output text matches original choices |
| --- | ---: | ---: |
| No substitution | 81/81 | 81/81 |
| Before the selection is recorded | 81/81 | 0/81 |
| After recording, before the adapter | 0/81 | 0/81 |
| After the adapter, during simulated rendering | 81/81 | 0/81 |

The internal checks compare all prefixes of the in-memory transcript, outgoing requests and committed history against the reference derived from the recorded choice. The outer check compares the resulting text at every prefix with the original synthetic choice. All four conditions preserve the expected requests and committed histories.

For example, suppose C chose Japanese. If the recorder first sees a blank because the substitution has already taken place, it expects a blank. If the record says Japanese but the renderer drops it, the stored transcript can still pass. Either fault defeats a claim about what C actually sees. Neither contradicts Proposition 2, which concerns requests and history under stated assumptions. Section 6.2 already acknowledges the need for a trusted observation. The test makes the consequence of moving that observation concrete.

Run `python3 -B paper/reviews/probe_observation.py` from the repository root. The test manipulates strings in memory and does not establish any rate of failure in real interfaces. It is an editorial follow-up, separate from the reviewer reports and Table 6.
