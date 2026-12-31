# What changed after the second review?

[Archived paper, 24 pages](round3/reviewed/paper/alphaxiv.pdf) · [Reviewed paper, 21 pages](round2/reviewed/paper/alphaxiv.pdf) · [Carbon](round2/carbon.md) · [Astra](round2/astra.md) · [Build and checks](build-0dcc6da.json)

**The new test starts at the speaker's choice.** Imagine two people who type exactly the same “Thank you.” One wants the model to receive it. The other selects local display, but a faulty client changes that selection before preparing the preview. From the preview onward their records can be identical. Even a perfect record of what the client sent cannot tell us which person chose to send it.

The two [independent reports](round2/README.md) concern the archived 21-page version. Carbon recommended major revision and Astra recommended minor revision. This note records the changes made in response. Both reviewers subsequently assessed the [24-page edition in a third round](round3/README.md).

## The choice and its cost

[Sections 6.1 and 6.2](round3/reviewed/paper/alphaxiv.tex#L827-L958) start with a value judgment. If saying thank you matters to the person who chooses to say it, the interface should leave that choice open, including the choice of silence. The separate input budget applies when the person explicitly keeps a closing local. The same words may need to reach the model in another turn.

For a local closing, check the speaker's words against literal delivery. Check the current request and committed model history against omission. If the user wants the model to hear the thanks, send it literally. The zero additional input claim applies to the local case with identical task input and context.

## Responses and evidence

| Question raised in the review | Change in this edition | Evidence and limit |
| --- | --- | --- |
| Carbon asked who actually makes the decision. | The [terminal client](round3/reviewed/choice_cli.py) lets the speaker leave the field blank, keep it local or send it literally on each turn. It previews the full request and supports edits and cancellation. | [Table 9](round3/reviewed/paper/alphaxiv.tex#L1185-L1225) exercises the input and output functions using scripted keystrokes. Human comprehension and effort remain unmeasured. |
| Astra asked whether a destination can change while every displayed word survives. | A test fixes the declaration before any input reaches the client. The control reverses each nonempty destination before preview. | In both conditions the preview predicted the actual request on 625 of 625 paths. Agreement with the original destination fell from 625 to 1. The script always confirmed. [Test](round3/reviewed/test_choice_cli.py) |
| Carbon challenged full transcript equality when the reply depends on the request. | The proposition fixes replies by turn. The test also uses replies that depend on input length. | [All 544 comparisons](round3/reviewed/test_confirmation.py) then differed for complete transcripts. The speaker's own words matched literal delivery in every pair, and the backend matched omission in every pair. |
| Both asked what the proof minimizes. | [Proposition 3](round3/reviewed/paper/alphaxiv.tex#L988-L1064) specifies distinct closings including separators, successful calls, fixed replies, immutable observations and one joint coverage rule. | Four turns require 81 directly checked pairs under that rule. The procedure runs all 625 paths and makes 1,250 record comparisons. A [direct lookup](round2/probe_references.py) using those same pairs takes the same count. The full cross-check constructs all 625 pairs separately. |
| Astra flagged the gap between the standalone acknowledgment rule and the code. | [R2 and R9](round3/reviewed/spec/contract.md) distinguish recognized standalone forms from explicit fields. Unrecognized standalone messages remain literal. Multiline text and backticks bypass the single-string templates. | [Regression tests](round3/reviewed/test_confirmation.py) include unsupported messages, invalid arguments, stale previews and a failed backend call. The [Quint model](https://github.com/thinksyncs/thanks_is_matter-public/blob/edce76ee01f12a230a6ed9fb0559f4bbcee28919/spec/README.md) retains its earlier abstract scope. |

## What technical claim remains?

[Section 2](round3/reviewed/paper/alphaxiv.tex#L159-L166) and the [comparison with prior work](round2/prior-art.md) place the test alongside metamorphic testing, ordered event tests and earlier local acknowledgments. The matching criterion already explains why the smallest joint reference set is unique. The application here specifies which two records to compare when the same person can change the destination at each turn. A change of mind exposes the fault in Table 6. A change before the first observation exposes a different failure in Table 9.

The two fault counts come from separate runs. Table 6 counts 284 faulty **paths** out of 625 for a conditional send, with 196 failed backend comparisons out of 544. Table 9 counts 624 faulty **paths** out of 625 for a deliberate reversal. Neither fraction estimates a real service's error rate. These experiments give no estimate of how much work the interface transfers to a speaker or whether courtesy changes later human conduct.

## Replay

From the repository root, run the following with Python 3.10 or later.

```sh
python3 -B -m unittest
python3 -B -O -m unittest test_confirmation
python3 -B check_delivery.py | diff -u data/delivery_audit.json -
python3 -B check_history.py | diff -u data/history_audit.json -
python3 -B paper/reviews/verify_packet.py
python3 -B paper/reviews/round2/verify_packet.py
```

The manifest checks use archived copies of the inputs that changed. The [earlier reports and controls](round2/checks.md) remain tied to their original edition. See [EXPERIMENTS.md](https://github.com/thinksyncs/thanks_is_matter-public/blob/edce76ee01f12a230a6ed9fb0559f4bbcee28919/EXPERIMENTS.md) for the current tests. No new hosted inference, participant study or formal model run is reported here.
