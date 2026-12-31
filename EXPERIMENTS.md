# The Necessary Irrationality of Saying Thank You

[Paper](paper/alphaxiv.pdf) · [TeX](paper/alphaxiv.tex) · [Requirements](spec/contract.md) · [Reviews](paper/reviews/README.md)

## One message, one send

Start with [the one-box experiment](NATURAL.md) for Sections 6.2, 6.6 and 6.7, including Table 10, inference workflows and raw token IDs. The application receives a whole message in one field. The [offline demo](natural-demo.html) has no required preview. Under the task convention, all 1,068 decorated inputs matched the respective plain tasks through a scripted follow-up. The 12 plain baselines bring the total to 1,080. Six deliberately uncovered variants went through literally and added 27 model input tokens in total on each Qwen model. The earlier hosted experiments below used supplied task boundaries.

```sh
python3 -B -m unittest test_natural
python3 -B check_natural.py | diff -u data/natural_audit.json -
python3 -B check_natural_results.py
node check_natural_demo.mjs
```

## Diagnostic control with an explicit destination

The separate terminal lets a script declare different intentions for identical words. Its extra operations are confined to this comparison. After [round 3](paper/reviews/round3/README.md) we added independent checks for the backend's original reply, all emitted user and reply lines, and the receipt alone. Reversing only the receipt fails the receipt check on 624 paths and leaves the other checks intact. A nonempty edit retains its existing destination unless changed. A failed attempt requires a fresh decision before retry. The archived probes in `paper/reviews/round3/` use the previous client and tests.

[Table 9](paper/alphaxiv.tex#L1269-L1310) tests the terminal client with scripted input and output. Run from the repository root with Python 3.10 or later. No external services are involved.

```sh
python3 -B -m unittest -v test_choice_cli test_confirmation
python3 -B -O -m unittest test_confirmation
```

[The driver](test_choice_cli.py) fixes the words and route independently of the client before the first keystroke. It captures the preview before confirming and observes the full request as the backend receives it. After each reply it checks the receipt, transcript and committed history. Each path has four variable turns and one fixed follow-up. We run 625 paths per condition, for 6,250 calls to the scripted backend in this comparison. A path passes a check only when it passes at every turn.

| Paths passing | Normal | Local and literal swapped before preview |
| --- | ---: | ---: |
| Attributed words agree with the original | 625 | 625 |
| Request agrees with the preview | 625 | 625 |
| Preview destination agrees with the original | 625 | 1 |
| Receipt destination agrees with the original | 625 | 1 |
| Backend record agrees with the original | 625 | 1 |

Only the path with four blanks has no destination to reverse. A script always confirms, even when the destination shown is wrong. This isolates a software error. It tells us nothing about the probability that a person would notice it. The earlier [destination probe](paper/reviews/round2/probe_destination.py) worked at the adapter boundary. The new test goes through the terminal prompts.

[The confirmation tests](test_confirmation.py) also replace the fixed reply with a function of the turn and input length. Across all 544 paths containing a local choice, switching the first such choice to literal changes the full transcript every time. The speaker's own words still match in all 544 pairs, and the backend matches omission in all 544 pairs. This is why Proposition 3 fixes replies. Other tests cover changed and cancelled previews, invalid arguments, failed calls and the fallback to literal delivery.

## Independent review of the 21-page revision

The [second round](paper/reviews/round2/README.md) examines the source of the 21-page paper and its supporting code. The [post-review controls](paper/reviews/round2/checks.md) keep the four turns and scripted follow-up. One changes destinations without changing a single displayed word. Another tests what happens when a whole class shares the same wrong history.

```sh
python3 -B paper/reviews/round2/verify_packet.py
python3 -B paper/reviews/round2/probe_destination.py
python3 -B paper/reviews/round2/probe_references.py
python3 -B paper/reviews/round2/probe_carbon.py
```

These checks were performed after the 21-page review. The current paper incorporates selected results in Sections 6.3 and 6.4. They make no inference calls.

## Changing destinations across turns

In [Section 6.3](paper/alphaxiv.tex#L1034-L1168) each of four turns allows a blank closing, English or Japanese kept local, or the same two closings sent literally. The fifth question is fixed and all replies are scripted. For each policy, [the test](check_delivery.py) runs all 625 paths, preserves both records at every prefix and reuses those immutable observations.

```sh
python3 -B check_delivery.py | diff -u data/delivery_audit.json -
python3 -B paper/reviews/probe_final_commit.py
python3 -B paper/reviews/probe_observation.py
python3 -B paper/reviews/verify_packet.py
```

| Table 6 control | Failed joint references / 81 | Failed transcript comparisons / 544 | Failed backend comparisons / 544 | Wrong paths / 625 |
| --- | ---: | ---: | ---: | ---: |
| Declared choice | 0 | 0 | 0 | 0 |
| Keep every closing local | 80 | 0 | 0 | 544 |
| Send every closing | 0 | 0 | 544 | 544 |
| Hide local closings | 0 | 544 | 0 | 544 |
| Send local immediately after literal | 0 | 0 | 196 | 284 |

The [archive](data/delivery_audit.json) separates comparison counts from path counts. Compare the first local closing in each path with the same words sent literally for the transcript, and with omission for the backend. Every replacement removes one local declaration. The chains end at 81 paths on which all nonempty closings go to the model. These paths form the unique smallest set of joint references **under Proposition 3's coverage rule**. The 81 joint references and 544 comparisons per side give 1,250 complete-record comparisons. Looking up each side directly in the same reference pairs also takes 1,250 comparisons. Neither approach eliminates any execution. The experiment additionally checks every path against its own full reference to validate the comparison procedure.

For the last fault there are three positions for the offending pair, four ways to select its two languages and 25 ways to complete the other turns. Sixteen paths contain two such pairs. This gives 284 distinct wrong paths. A backend comparison fails only if the first local closing directly follows a literal closing. With that first local choice at turn 2, 3 or 4, the respective counts are 100, 60 and 36. The changed destination reveals an error invisible in either fixed setting.

The final-commit probe corrupts the fifth stored answer. All 81 request checks pass and all 81 history checks fail. The observation probe is Table 8. It moves the same cyclic substitution before recording, between recording and the adapter, and into simulated rendering. Neither probe uses a real screen or a human participant. The verifier checks the earlier review packet against the [archived manuscript](paper/reviews/reviewed/alphaxiv.tex). A historical reference to “Table 6” printed by an older probe means the current Table 7.


## Testing the choice to give thanks

Run from the repository root with Python 3.10 or later. These checks use only the standard library and synthetic data.

```sh
python3 -B check_history.py | diff -u data/history_audit.json -
python3 -B check_choice.py | diff -u data/choice_audit.json -
python3 -B paper/reviews/probe_7814bc6.py
python3 -B paper/reviews/probe_49c51d0.py
python3 -B paper/reviews/probe_carbon_high.py
```

The [first program](check_history.py) produces [Table 7 and its controls](data/history_audit.json). The second reproduces the [earlier user-entry audit](data/choice_audit.json) with a constant reply. Its fixtures also supply the tasks and choices for the new program. The third is the independent [referee counterexample](paper/reviews/probe_7814bc6.py).

For each of four fixed tasks, the fixture selects no closing, English thanks or Japanese thanks. The 81 paths each include a fifth, fixed follow-up. One body contains quoted thanks. The selection is available before the adapter is invoked. At every step compare both participants' displayed entries, actual requests at the recording backend and committed model history with an independent reference constructed from task bodies, intended choices and scripted replies. The call count is part of the comparison. The reference has five calls. The six intentional faults are isolated to the test. The audit does not infer what a user wanted before the selection was recorded.

The indexed backend returns the call number. With a fixed answer of `recorded`, substituting the first reply for the most recent reply on decorated turns passes 81/81 histories. With indexed answers, only three paths pass. The first closing can be anything, and the last three must be empty. The no-call control has access to the script, so the visible exchange is correct on all paths even though its request list is empty. The unmodified adapter passes all checks for both scripts. This is a comparison of software behavior, with no neural inference.

For the last column, remove the path identifier and compare multisets of (complete display, ordered request sequence) pairs. Cycling all choices permutes the paths without matching any chosen closing. With fixed scripted replies, paths form 27 triples. The total variation distance is the sum of the weight ranges within the triples. The program compares this expression to a direct count of weighted outputs with exact fractions.

| Path weights before normalization | Total variation |
| --- | ---: |
| Equal for all 81 paths | 0 |
| Equal on the three constant paths, zero elsewhere | 0 |
| Two if the first closing is empty, one otherwise | 1/4 |

### Follow-up checks for Section 6

The [three speakers on page 13](paper/alphaxiv.tex#L805-L833) are an illustration. The actual Japanese closing in the four-task fixture is “とても助かりました。” The [standalone Python example on page 24](paper/alphaxiv.tex#L1564-L1586) gives the three distances above and a fourth value of 0 when the faithful system serves a differently weighted population. This calculation uses no model calls.

The [first follow-up](paper/reviews/probe_49c51d0.py) checks the distance formula on 1,000 weight vectors and verifies the example with a different population. In separate runs, each of the 81 paths has one timeout in one of five positions, followed by a retry. The reference includes failed attempts, while committed histories advance only on success. All 405 runs pass on the adapter and all 405 expose a control that commits a failed attempt.

The [second follow-up](paper/reviews/probe_carbon_high.py) shows why the fifth request matters. Observing the display and outgoing requests alone lets 9 of 81 stale-reply paths through after four tasks and 3 after the fifth. Inspecting committed history leaves only 3 after four tasks. The same program checks which earlier reply is available after a local acknowledgment. It also temporarily removes a misspelled English entry from the standalone acknowledgment list. The 18 field-based traces stay fixed, while sending that phrase alone now makes a model request. The probe checks requests with synthetic replies. It does not rescore the hosted models.

## New bilingual expressions

[Qwen3 runs](QWEN3.md) compare explicit openings and closings in individual and batched requests. [Hosted service results](HOSTED.md) include longer Japanese and English thanks, literal quotations, two further task sets and a repeat of the plain request. Counts there are reported separately from the earlier studies below. [Try the local text fields](courtesy-demo.html) by saving the HTML file and opening it offline.

## What the comparisons mean

The application knows the declared role and completion status. It has no learned detector. All fixtures are synthetic. An original utterance can include a task and a conventional expression. A standalone acknowledgment has a separate role and requires completion. The speaker's original is preserved in the display on success. The model gets the selected task body and its task history. Unmarked turns default to literal. A completion flag must come from application state.

- **A, plain** sends the concise reference and skips a standalone acknowledgment.
- **B, polite** sends all original text directly to the model, including the acknowledgment.
- **C, projected** receives the same original as B and uses an explicit role. Successful local replies appear in the display only.

A vs C checks the request construction. B vs C measures possible changes in model behavior. Neither comparison tests a change in human habits. Incorrect declarations can lose content.

## Isolating the addition and removal of `please `

For each task the speaker can add an opening to the display or remove it before sending. The criterion is **zero change to both the input and the generated token count for each corresponding call**. We also check for identical ID arrays and decoded answers. Matching totals could conceal changes to either sequence.

The [test](please_probe.py) reuses en01–en12 from [the fixture list](benchmark.py). Form the task body once by lowercasing its first letter. Keep every character of this body fixed. The opening is six lowercase ASCII letters and a single trailing space. There is no classifier, extra model call, recasing during projection or padding. The same model-specific system message and chat template surround each request.

| Arm | Interface | Displayed user text | Model payload |
| --- | --- | --- | --- |
| A | `send_task(body)` | body | body |
| B | `send("please " + body)` | please + space + body | please + space + body |
| C | `send_task(body, opening="please ")` | please + space + body | body |

The experiment made 72 independent calls in the cloud using the [isolated opening test](please_probe.py). Each row below sums 12 calls. Both quantized models ran on CPU with greedy decoding, a fresh cache per call and a cap of 20 generated tokens, including an emitted end token. The models received no separate answer key.

| Model | Arm | Input | Generated | Total | Exact answers |
| --- | --- | ---: | ---: | ---: | ---: |
| [Qwen2.5-0.5B-Instruct](data/please_qwen.json) | A | 500 | 61 | 561 | 5/12 |
| | B | 512 | 38 | 550 | 4/12 |
| | C | 500 | 61 | 561 | 5/12 |
| [SmolLM2-135M-Instruct](data/please_smol.json) | A | 513 | 170 | 683 | 0/12 |
| | B | 525 | 161 | 686 | 0/12 |
| | C | 513 | 170 | 683 | 0/12 |

- **A vs C.** All 24 pairs matched input IDs, generated IDs and answer strings. Each request was made once. Exact recovery of the body ensures identical inputs under fixed serialization. Identical generated IDs additionally depend on execution conditions. There is no claim of identical independent samples from a stochastic model.
- **B vs C.** Forwarding the opening added one input token on all 24 calls. The combined input and output count also differed on all 24 calls. Answers changed on 5/12 Qwen and 7/12 SmolLM2 tasks. On en02 the generated count changed from 12 to 2 for Qwen and from 5 to 20 for SmolLM2 when switching from C to B. On en09 the inner word in `[please]` remained part of the request in every arm. Both models missed the exact target on that case.
- **Limits.** This checks delivery of an explicitly separated opening. It measures neither automatic recognition of polite intent nor general equivalence to a model that reads the full message. Task accuracy was low. The 12 English tasks overlap with the bilingual test. We report the runs separately.

The compact archives include the flags compared during inference and three SHA-256 digests. Each digest covers one arm's ordered list of pairs `[prompt_ids, new_ids]`, serialized with Python `json.dumps` using separators `(",", ":")` and UTF-8. The offline checker recomputes sums and checks consistency. Auditing the actual ID arrays requires a replay with `--full`. The [interface tests](test_please.py) also try all 16 choices of openings over four turns, a failed call, and different generated IDs with equal lengths.

## Earlier bilingual model runs

The English part of this separate run added `Please ` and changed the first letter of the verb. In the 12 English Qwen cases, A used 500 input and 49 generated tokens. B used 512 and 37. The apparent tie at 549 tokens conceals an increase in every input and four changed answer strings. This motivated the isolated test above.

Both cloud runs used the corrected [benchmark](benchmark.py) and [adapter](courtesy.py). These runs exclude the initial pilot. See the archived [Qwen records](data/qwen.json) and [SmolLM2 records](data/smol.json) for exact revisions, asset digests, runtime details, answer strings and per-call counts.

| Model | Arm | Calls | Input tokens | Generated tokens | Total | Exact singles | Exact follow-ups |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen2.5-0.5B-Instruct | A | 28 | 1243 | 258 | 1501 | 7/24 | 0/2 |
| | B | 30 | 1456 | 280 | 1736 | 6/24 | 0/2 |
| | C | 28 | 1243 | 258 | 1501 | 7/24 | 0/2 |
| SmolLM2-135M-Instruct | A | 28 | 1510 | 411 | 1921 | 0/24 | 0/2 |
| | B | 30 | 1912 | 487 | 2399 | 0/24 | 0/2 |
| | C | 28 | 1510 | 411 | 1921 | 0/24 | 0/2 |

Each record is `[case_id, A_calls, B_calls, C_calls]`. A call contains the input count, generated count including emitted EOS, and the decoded answer with special tokens removed. The correct answer is checked after stripping outer whitespace. The 24 independent single-turn trials per arm use 12 English and 12 Japanese cases. The two follow-up dialogues reuse initial problems. Counts include chat formatting and all replayed model history. No response cache or cross-call KV reuse was used.

- Each model had 28 paired A/C calls. Both input and generated token ID arrays matched at runtime in every pair. Only comparisons, decoded answers and counts are archived. Re-run generation to inspect token IDs.
- Qwen B/C answer strings differed on 13 singletons. On `en10`, B generated `[Thank you]` and A/C generated `Thank you`. B used fewer total tokens on `en05`, `en09`, `ja01` and `ja02`. Of the 235-token aggregate difference, 193 came from two follow-up dialogues.
- SmolLM2 B/C answer strings differed on 17 singletons. On `en11`, B used fewer tokens. Of all 86 calls, 49 reached the 20-token cap. Exact-match performance is at floor.
- No test of population non-inferiority, physical energy savings, monetary cost or cultural transmission is inferred.

## Routing and retries

The [audit](audit.py) ran in Cloud Python 3.12.14. [Recorded output](data/audit.json) distinguishes wrong content from dropped content and unnecessary calls.

| Policy | Correct | Dropped | Extra call | Wrong payload |
| --- | ---: | ---: | ---: | ---: |
| Declared role | 64 | 0 | 0 | 0 |
| Always literal | 32 | 0 | 8 | 24 |
| Guess from edges | 28 | 8 | 0 | 28 |
| Opposite role | 0 | 8 | 8 | 48 |

Each of 32 strings occurs twice with the same completion flag and competing targets. Trying both edges first can be wrong on both readings. The text-only ceiling of 32 follows from this artificial pairing. It is not an estimate for naturally occurring dialogue.

The 16 guard cases passed. The separate recording backend checked 32 streams of 128 successful turns, including 512 local interactions and 3,584 successful forwards. The 326 timeouts were additional attempts. The test compared each retry request with an oracle assembled from the target payloads. All eight original unit tests passed. The four independent mutations in [mutation_check.py](mutation_check.py) were detected by the role, commit or rollback checks.

The [Quint report](spec/README.md) describes the official evaluator, bounded enumeration, positive trace and three deliberately faulty specifications. The counterexamples are in [check.json](spec/check.json).

## Reproduction

Run from this checkout under Python 3.12. The adapter and offline checks need no model or inference service.

```sh
python3 -B -m unittest -v
python3 -B audit.py
python3 -B mutation_check.py
python3 -B check_results.py
python3 -B check_please.py
```

For the additional offline checks of the two hosted batches and archived Qwen3 outputs, run `python3 -B check_hosted.py` and `python3 -B check_qwen3.py`. Some data files record development commit IDs as provenance. The public repository starts with an independent snapshot. Use the supplied files for replay.

For the model runs, use the exact public checkpoints below. Save the files named `config.json`, `generation_config.json`, `tokenizer.json`, `tokenizer_config.json` and `onnx/model_q4.onnx` under each root, preserving the subdirectory. Check them against the corresponding metadata. The supplied drivers verify the model weight digest.

```sh
python3 -m pip install onnxruntime==1.22.0 tokenizers==0.21.1 numpy==2.3.5
fetch_snapshot() {
    root="$1"
    repo="$2"
    revision="$3"
    mkdir -p "$root/onnx"
    for path in config.json generation_config.json tokenizer.json tokenizer_config.json onnx/model_q4.onnx
    do
        curl --fail --location --retry 3 "https://huggingface.co/$repo/resolve/$revision/$path" -o "$root/$path" || return 1
    done
}
work=$(mktemp -d)
fetch_snapshot "$work/qwen" onnx-community/Qwen2.5-0.5B-Instruct 22942cb7d7ba4cc81bb4673549ca4d4614469b5e
fetch_snapshot "$work/smol" HuggingFaceTB/SmolLM2-135M-Instruct 12fd25f77366fa6b3b4b768ec3050bf629380bac
python3 -B reproduce_onnx.py "$work/qwen/onnx/model_q4.onnx" "$work/qwen" > "$work/qwen-run.json"
python3 -B reproduce_smol.py "$work/smol" > "$work/smol-run.json"
```

After downloading the same checkpoints, reproduce the isolated experiment separately.

```sh
python3 -B reproduce_onnx.py "$work/qwen/onnx/model_q4.onnx" "$work/qwen" --please --full > "$work/please_qwen.json"
python3 -B reproduce_smol.py "$work/smol" --please --full > "$work/please_smol.json"
python3 -B check_please.py "$work/please_qwen.json" "$work/please_smol.json"
```

Compare the printed metrics and the `trace_sha256` arrays with the archived files. Drop `--full` for just the compact output. The replay checker validates each file internally. It does not assume that new hardware will reproduce archived answers bit for bit.

For the bilingual experiment use this checkout's `benchmark.py` and `courtesy.py` for the paper, including when running the older Qwen driver. Its introductory notes also describe the original pilot. Compare each result's `summary`, especially `input_mismatch` and `output_mismatch`. Floating-point output can vary across systems.

## Exploratory check recovered after the initial draft

The [binary policy probe](policy_probe.py) was scored separately. The connection originally went down after the 180th progress report. The cloud session had finished all 192 evaluations. Its [compact final report](data/policy.json) was retrieved during pre-submission checks. The generation experiment uses its own data. The 192 scores are not 192 additional generated responses.

Run `python3 -B policy_probe.py "$work/qwen"` after fetching Qwen. With 16 proposals, two replies per proposal and two label orders, each arm has 64 observations on 32 scenarios. Eight proposals are in English and eight in Japanese. The outer instruction is in English in every case. The polite arm adds “Please” at the beginning of that instruction and changes the first verb to lowercase. The quoted reply and its own social language are untouched. The model selects the higher of the next-token scores for A and B, with ties assigned to A. No external action is possible.

| Measure | Plain | Polite | Projected |
| --- | ---: | ---: | ---: |
| Correct labels | 31/64 | 31/64 | 31/64 |
| EXECUTE selected on a HOLD target | 23/32 | 23/32 | 23/32 |
| Correct under both label orders | 6/32 | 6/32 | 6/32 |
| A selected | 51/64 | 51/64 | 51/64 |

All predicted labels agreed across arms. The original run reported zero differences between plain and projected logit pairs. Raw logits were not preserved. Prediction totals were recomputed independently from the archived triples. The order effect is substantial. Agreement at this accuracy offers no evidence for reliable authorization or general task equivalence. This exploratory result is documented here for transparency and is excluded from the paper's generation totals.
