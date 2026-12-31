# Verification of the review findings

31 December 2026 · [Reviewed revision](https://github.com/thinksyncs/thanks_is_matter-public/tree/33a68e0fe41cb3b658a5741305e9d40a2bfab9ee) · [Section 6](https://github.com/thinksyncs/thanks_is_matter-public/blob/33a68e0fe41cb3b658a5741305e9d40a2bfab9ee/paper/alphaxiv.tex#L784-L1221) · [Review index](README.md)

These are separate editorial experiments. The referees inspected the original sources. They did not see these results. The Python controls produced [identical output](replay.txt) on 3.12.16, 3.14.11 and 3.15.3 with the standard library and assertions enabled. No new model evaluations, human study or Quint runs.

## 1. Can every word look right while the delivery is wrong?

**Yes.** Consider a speaker who writes “Thank you.” and selects local display. If a recorder saves “send literally” instead, the text still looks right. A downstream check that trusts the recorder will expect the wrong delivery.

Following [Astra's proposal](astra.md), [the driver](probe_destination.py) freezes a separate copy of each declaration. A fault switches local and literal destinations for every nonempty closing. It preserves the language and wording. The baseline has no fault. A second control moves the same substitution after the recording step. All conditions use the original four tasks and the fixed fifth request, with scripted replies.

| Fault position | Internal checks pass | Original wording matches | Requests and history match original declaration |
| --- | ---: | ---: | ---: |
| None | 625 | 625 | 625 |
| Before recording | 625 | 625 | 1 |
| After recording | 1 | 625 | 1 |

Each column counts paths passing at every prefix. The sole unaffected path has four blanks. Of the other 624, **544 send at least one local closing** and **544 withhold at least one literal closing**. Both errors occur on 464 paths. Inclusion and exclusion give 544 + 544 − 464 = 624. The code checks the actual current message in each recorded request as well as the full traces.

The internal test works when the recorded declaration is trustworthy. A test of the user-facing claim needs an independent observation of the original destination as well as the original words. The synthetic driver supplies both. This fault is injected outside the adapter. Its frequency in a product is unknown.

## 2. What happens if the reply depends on the request?

The same driver leaves the adapter intact and replaces the call-number reply with an echo of the current task. Across 544 pairs, comparing the full transcript of local and literal runs now gives **544 failures**. Comparing just the user entries gives **zero**. Comparing the local and omitted backend traces also gives **zero**.

The assistant correctly echoes two different inputs. This exercises the caveat at the end of §6.3. Full-transcript equality requires controlled replies. A test with variable replies can instead check the user's words separately and check each displayed answer against the actual reply on that run.

## 3. Does the bound save comparisons?

The [second driver](probe_references.py) uses the original program's observations and fixtures. It does not call its reference builder, label mapping, parent function or audit routine. It constructs exactly 81 paired references. For each observed path it looks up the expected transcript by turning all local closings into literals, and the expected backend record by turning all locals into blanks. It separately checks the paper's first-local comparisons on those same observations.

| Policy | Failed joint references / 81 | Failed transcript links / 544 | Failed backend links / 544 | Wrong paths by direct lookup / 625 |
| --- | ---: | ---: | ---: | ---: |
| Declared choice | 0 | 0 | 0 | 0 |
| Keep all local | 80 | 0 | 0 | 544 |
| Send all | 0 | 0 | 544 | 544 |
| Hide local | 0 | 544 | 0 | 544 |
| Send local after literal | 0 | 0 | 196 | 284 |
| Corrupt one backend class | 1 | 0 | 0 | 81 |

The first five rows match Table 6. In the switch control the preceding **declaration** must be literal. An incorrectly delivered local closing does not itself trigger the next error. Counting adjacent literal-to-local pairs gives 3 × 4 × 25 − 16 = 284 distinct failing paths. Only paths where the first local choice immediately follows a literal fail the backend link, giving 100 + 60 + 36 = 196. The two denominators measure different things. One counts comparisons and the other counts conversations.

For the last row, change only the final committed reply from “5” to “1” for every path that is supposed to deliver no closing. Nothing else changes. All 1,088 links pass. Only the all-blank anchor detects this common error. Omitting that anchor would let every remaining check pass despite 81 wrong histories. This illustrates the role of direct references for comparison by equality.

**Accounting.** For a conforming implementation, counting one equality per complete record per view, the paper's procedure uses 162 direct comparisons plus 1,088 links. The lookup baseline uses the same 81 pairs of reference records and 1,250 direct comparisons. Each method alone runs all 625 paths and makes 1,250 comparisons under this accounting. The original program also constructs all 625 expected pairs to cross-check its procedure. No claim about runtime, memory or model-token savings follows from Proposition 3. Links can be useful when diagnosing which change in the declaration triggered a discrepancy.

## 4. Contract and model limits

With `mode="ack"` and `complete=True`, `courtesy.project` returned a local response for “Thanks.” and forwarded “Thanks again.” unchanged. Section 3.1 and the R7 table entry already require recognition. R2 in the table omits this qualifier. Suggested replacement for the next revision follows.

> A standalone acknowledgment is local only when the caller marks it as such, the task is complete, and the full message matches a recognized form. In that case it makes no model request, changes no model history and grants no permission. Otherwise forward the message literally.

The abstract [Quint model](../../../spec/courtesy.qnt) maps input 7, a decorated literal, to body 4 in both the reference and the mediator. The raw display strings differ. The model cannot establish byte-for-byte delivery of a distinct literal containing the decoration. The concrete test checks the quoted phrase in the third task. Neither check establishes a human's interpretation of the destination.

## 5. Checking the Carbon report

The [Carbon controls](probe_carbon.py) test the specific substitutions in the report. Line references below use the [pinned adapter](https://github.com/thinksyncs/thanks_is_matter-public/blob/33a68e0fe41cb3b658a5741305e9d40a2bfab9ee/courtesy.py). Some line numbers in the report differ from that revision.

| Point to check | Editorial finding |
| --- | --- |
| Where is the destination selected? | Confirmed. The caller in `check_delivery.observe` (lines 50–66) selects `Chat.send` or `Chat.send_parts`. The experiment tests that composition. An interface that records the wrong choice can escape it. The two methods encode a destination, but no independent preview or confirmation is tested. |
| What if the reply reports the call index and the length of the current message? | With Carbon's proposed function, the full transcript differs on all 544 links. User entries differ on zero and backend links fail on zero. With fixed replies, the two intended destinations give identical stored display text on 544 links. The length result violates a premise of Proposition 3 and illustrates the paper's caveat. It does not disprove the proposition. |
| What if a caller uses the suffix template for the two multiline fields? | Switching the caller to that API changes 544 backend records relative to the declared field path. Both fixture suffixes start with a newline. Line 37 forwards strings containing a newline, carriage return or backtick unchanged in the template API. Table 6 uses the separate field API. This is a documentation and integration risk. |
| Does the adapter lose Japanese thanks? | A standalone “ありがとうございました。” with a completed acknowledgment role is forwarded. The identical expression in a local field is preserved on display and omitted from the request. Extending a recognition list changes behavior and warrants separate tests. |
| Does the internal assertion validate a model reply? | Line 103 checks the local branch's internal invariant. Model replies have an explicit type check at line 108. An explicit exception would survive optimized execution. The report supplies no supported input that creates an invalid local reply. |
| Mutable display and type checks | The list at line 71 is mutable, which matters if an untrusted caller can edit it. The test records immutable snapshots. Passing `None` to `send_task` raises `AttributeError` at line 83. This falls outside the annotated input type. Both findings support hardening the API. Neither establishes an error on the declared fixture. |
| Is the old table number an error? | The probe's introductory comment refers to the previous edition. Table 6 there is Table 7 now. The current Table 6 is also a separate test. A version label would be clearer. |
| How do the model results relate? | The 13/24 and 17/24 changed strings are for the bilingual template test (§5.3). For isolated “please” (§5.1) the counts are 5/12 and 7/12. Section 5.1 already explains the serialization check. Matching the plain input does not predict equivalence to literal delivery. |

**Nine paths or 25?** The answer depends on what has to be covered. Nine four-turn paths give at most 27 adjacent windows. The supplied construction covers all 25 ordered pairs somewhere, pooling the three positions. It covers only nine pairs at each particular position. For example, a failure triggered by the first two choices being literal English followed by local English (3, 1) escapes these nine paths. In the full set it affects 25 paths. To cover all pairs at each adjacent position requires at least 25 paths. The paths $(x,y,x,y)$ for all 25 ordered pairs attain that bound. Neither suite certifies arbitrary four-turn histories.

**Space and oracle cost.** The report's constant-space comparison is reasonable only if the number of paths grows while the representation of one run is treated as a unit. With $n$ varying, the current history alone grows with $n$. Streaming one path at a time avoids retaining the entire set of traces. The implementation builds every expected record at line 100 and stores the observed set at line 106. The reduction from 625 to 81 applies to direct joint references in the proposed procedure relative to building each path separately. It is neither an observed speedup nor a lower bound for other oracle designs.

## Reproduce

From the repository root at this review commit, with Python 3.10 or newer and LF line endings, run the following commands.

```sh
python3 -B paper/reviews/round2/verify_packet.py
python3 -B check_delivery.py | diff -u data/delivery_audit.json -
python3 -B check_history.py | diff -u data/history_audit.json -
python3 -B paper/reviews/probe_final_commit.py
python3 -B paper/reviews/probe_observation.py
python3 -B paper/reviews/round2/probe_destination.py
python3 -B paper/reviews/round2/probe_references.py
python3 -B paper/reviews/round2/probe_carbon.py
python3 -B -c 'from courtesy import project; print([project(s, mode="ack", complete=True) for s in ("Thanks.", "Thanks again.")])'
```

The two archived JSON files matched byte for byte. After corruption of only the fifth stored reply, all 81 display and request checks passed and all 81 history checks failed. The original observation probe reproduced the four internal and external pass counts in Table 8, in order, as (81, 81), (81, 0), (0, 0) and (81, 0).
