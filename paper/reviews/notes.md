# Release notes for the reviewed preprint

The [PDF](../alphaxiv.pdf) and [source](../alphaxiv.tex) are the version supplied for review. The following clarifications and test are separate from the manuscript and were not part of the review packet.

## What does a successful audit establish?

At the start of each test the fixture knows the requested task and the selected closing. In the cyclic control, [the driver](../../check_history.py) changes that closing **before** passing it to `send_parts`. The adapter can then record its own input perfectly while the speaker's actual selection is lost. The test catches this because its reference starts one step earlier.

In this experiment “display” means the in-memory transcript. These tests do not establish what appeared on a real screen, whether a person freely made a selection or how often someone would notice a substitution.

## Whose effort is being saved?

An explicit local field can reduce model input while asking someone to inspect an extra control. Checking the boundary may take time even for a speaker who leaves it blank. If both choices incur an extra common cost, that cost cancels from the difference in Section 6.1. It still matters when comparing this design with a conventional single text box. A study of that cost would need a baseline interface and people using both kinds of interface.

The design principle motivates a requirement. The implementation demonstrates a conditional input invariant. Whether people experience the interaction as a freely chosen act of courtesy remains an empirical question.

## Can a correct final answer conceal a broken history?

Astra proposed a control that waits until after the fifth and final reply. We ran it after the review. The backend returns the call number. The faulty adapter shows “5” correctly but stores “1” as its last reply. The previous four exchanges and all five requests are unchanged.

| Adapter | Transcript passes | Request sequence passes | Committed history passes | All three pass |
| --- | ---: | ---: | ---: | ---: |
| Unchanged | 81/81 | 81/81 | 81/81 | 81/81 |
| Wrong last reply in history | 81/81 | 81/81 | 0/81 | 0/81 |

Run `python3 -B paper/reviews/probe_final_commit.py` from the root. The [test](probe_final_commit.py) compares every prefix to the independent reference and checks that the final stored answer is the only difference. It uses a scripted backend. Its results are separate from Table 6.

A sixth request using the stored history would expose the mistake, but the system could make another mistake after that reply. Checking the committed history when the exchange ends addresses this particular observation gap.
