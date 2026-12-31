# Checking the third-round reports

These checks describe the archived 24-page edition. See [the response](README.md#changes-in-the-27-page-edition) for the new results.

[Review and method](README.md) · [Section 6](https://github.com/thinksyncs/thanks_is_matter-public/blob/3b8896c9d4bc9450d4a564852815edcb6165a49f/paper/alphaxiv.tex#L798-L1313) · [Replay output](replay.txt)

The reviewers inspected text. These separate editorial experiments run the Python implementation on the same synthetic tasks. A deliberately altered adapter or output stream tests a checker's sensitivity. A missed fault in that experiment is evidence about the checker. It does not show that the published adapter makes that mistake in use.

## Why the source of the reply matters

In [the variable-reply experiment](reviewed/test_confirmation.py#L102-L132), the backend replies with the turn number followed by the length of the input, such as `1:31`. The test checks the adapter's returned value against its transcript. If the adapter drops the turn number in both places, the values still agree. A local closing still yields the same history as omission, and sending it literally still changes the length. All the comparisons between runs can therefore succeed.

[The reply probe](probe_reply.py) runs the original test with two adapters. The control removes the turn number from the string after the fixture produces it. The probe separately records the raw answer in the fixture itself, before this change. It builds each expected transcript, model history and later request using that record and the intended words. The unchanged adapter passes all 625 paths.

| Check on the altered adapter | Result |
| --- | --- |
| Published variable-reply test, including the 544 comparisons with local choices | Passes |
| Returned value, transcript and model history against the original answer | First difference on turn 1 in all 625 paths |
| Request against independently reconstructed history | First difference on turn 2 in all 625 paths |
| Full preview against the actual request | Matches on every turn |

The second request is the first one that can contain an altered reply. This result empirically supports [Astra's objection](astra.md). It leaves the fixed-reply proof intact. The original variable-reply test can show that correct routing and whole-transcript equality can come apart. To test preservation of actual answers, the audit also needs the value observed at the backend.

## What Table 9 inspects

The [terminal harness](reviewed/test_choice_cli.py) builds intended choices before the scripted interaction. The driver freezes five lines of output before it returns the send command. At backend entry it checks the preview, the actual request and the intended request. It checks the receipt and the latest pair of displayed lines when a reply is printed. These checks are useful for the destination swap. A script that always confirms cannot measure whether a person would accept an unexpected change.

[The output probe](probe_output.py) inserts one additional false user line immediately before each correct user line. The existing `exercise` method passes on all 625 paths. An independent comparison of the entire ordered sequence of user and reply lines passes on 625 of 625 unmodified paths and zero of 625 altered paths. This probe observes strings given to the output callback. It does not test the pixels on a screen.

## Exactly what direct lookup reproduces

In [Section 6.3](reviewed/paper/alphaxiv.tex#L1053-L1064), the statement that direct lookup reproduced all five rows of Table 6 is too broad. In [the comparison script](../round2/probe_references.py#L97-L112), `failed` checks the joint references, `broken` counts failed comparisons between paths, and `bad` uses direct lookup. The control for a literal closing followed by a local one has **196 failed backend comparisons** among 544 links and **284 wrong paths** among 625 executions. The numbers answer different questions.

Suggested replacement for the sentence about the baseline in §6.3 follows.

> Direct lookup reproduced the wrong-path total for each of the five policies. The two intermediate columns count failures of comparisons between paths. Each procedure specifies 1,250 whole-record comparisons per policy, counting both records even if the first comparison fails. The additional exhaustive cross-check and the cost of comparing individual fields are separate.

## Failures and retries

The [405-case driver](../probe_49c51d0.py#L31-L69) was outside both reviewers' input lists. The editorial replay used the script from the same pinned revision. It tests 81 paths with omissions and local closings, at five timeout positions. The original adapter passes 405 of 405 runs. The control which commits a failed request changes history on all 405 runs. Its legacy print label refers to the current Table 7 as Table 6. It exercises `send_parts` and standalone acknowledgments. It does not establish terminal recovery from a timeout or cover all mixed destinations.

## Can the receipt be wrong on its own?

The [receipt probe](probe_receipt.py) compares each recorded destination directly with the preselected route, treating a blank as omission. It runs the terminal code with three clients and checks the full request at backend entry, the transcript, committed history, the receipt and the label printed after sending.

| Paths with any discrepancy against the original declaration | Preview route | Receipt route | Request | History |
| --- | ---: | ---: | ---: | ---: |
| Unmodified client | 0 | 0 | 0 | 0 |
| Reverse the route before preview | 624 | 624 | 624 | 624 |
| Reverse only the receipt after a successful call | 0 | 624 | 0 | 0 |

Carbon and Astra differ on the interpretation of Table 9. [The existing harness](reviewed/test_choice_cli.py#L123-L137) first asserts agreement between receipt and preview at line 129. Only then does it count disagreement between the preview and initial selection. Thus Astra's reasoning holds for the two published conditions. We independently reproduced the receipt row. As Carbon predicts, a receipt-only fault fails the assertion before it can receive a diagnostic count. Running each path separately gave **624 assertion failures**. The existing harness detects the error. It cannot isolate that error in the reported counter. The manuscript should state the dependency or compute the receipt count directly as above.

The 624 figure counts paths containing at least one nonempty closing. The number of individual nonempty positions across all paths is $4 \times 4 \times 5^3 = 2{,}000$. A single path may have several wrong receipts. Removing the lines named in the report would leave the destination assertion in place in the pinned source. The reports retain their original line numbers.

## What happens on an edit or an error?

The same probe drives [the terminal client](reviewed/choice_cli.py#L21-L76) through one edit and three failure cases.

- Editing a local closing and pressing Enter at the new destination prompt selects literal delivery. The prior route is lost as the default. The client explicitly offers “Enter for literal” and displays the new route before confirmation. The switch is visible. A useful design test would compare preserving the old route on edits with explicitly asking for a new one.
- A timeout or non-string backend response propagates out of the client as `TimeoutError` or `TypeError`. A backend `ValueError` returns to the task prompt. All three leave histories and receipts uncommitted. These are injected backends. The built-in demo simply returns a turn number.
- A revision could keep the draft, distinguish invalid input from an uncertain attempt, and require a fresh confirmation. Catching every exception and repeating a call would conflate these cases. The contract makes no claim about remote side effects.

## Interpreting the proof and the design principle

Both reports accept the uniqueness proof within the defined joint coverage rule. Three qualifications matter.

1. **Reference behavior.** Fix the task and the reference reply by turn, including the follow-up. A missing or extra observed call must fail the comparison. The reference assumption need not rule out a faulty implementation by definition.
2. **Costs.** The two programs retain observations for all 625 paths. A streaming implementation of direct lookup could reuse 81 pairs and one current observation. The published [comparison script](../round2/probe_references.py#L78-L104) materializes all traces. Counting stored records also leaves their size unspecified. No memory or runtime advantage was measured.
3. **Relaxations.** Carbon's count for separate minimum covers follows by giving each nonblank attributed position two possible routes and each blank delivered position three possible origins. For one turn these give four transcript covers and three backend covers, or twelve pairs. With variable answers, a change of route *can* change the transcript. The 544 differences apply to the length-sensitive test. A reply function that ignores added closings can preserve all those equalities.

The proposal to protect voluntary expression and the claim that a particular interface reduces the speaker's effort require different evidence. [Section 6.1](reviewed/paper/alphaxiv.tex#L827-L876) already describes a common cost that cancels out of the utility difference. [Section 6.6](reviewed/paper/alphaxiv.tex#L1295-L1313) proposes a participant study. Proposition 1 limits exact decisions given ambiguous observations. It does not require the terminal interface's specific sequence of prompts. A reviewer can reasonably object to that workflow without disproving the speaker's reason for thanking someone.

## Replay

Run the commands below from the repository root using Python 3.10 or later, with assertions enabled. The editorial run used Python 3.15.3. The two diffs should be empty. The [captured output](replay.txt) includes test timing, which can vary. The additional timeout driver was used only for editorial checking. No new model benchmarking, Quint verification, user study or literature search formed part of this replay.

```sh
set -eo pipefail
python3 -B check_delivery.py | diff -u data/delivery_audit.json -
python3 -B check_history.py | diff -u data/history_audit.json -
(cd paper/reviews/round3/reviewed && PYTHONPATH=../../../.. python3 -B -m unittest test_choice_cli test_confirmation)
python3 -B paper/reviews/probe_final_commit.py
python3 -B paper/reviews/probe_observation.py
python3 -B paper/reviews/round2/probe_references.py
python3 -B paper/reviews/probe_49c51d0.py
python3 -B paper/reviews/round3/probe_reply.py
python3 -B paper/reviews/round3/probe_output.py
python3 -B paper/reviews/round3/probe_receipt.py
python3 -B paper/reviews/round3/verify_packet.py
```

The [method record](method.json) names the exact public commit and the files supplied to both reviewers. The verification script checks those inputs, the framed text of the Carbon request, the PDF digest and both report digests. When the paper changes, use `--source-root` with a checkout of the pinned revision for the manifest check.
