# Can people keep typing as usual?

[Paper, Sections 6.2 and 6.6–6.7](paper/alphaxiv.pdf) · [Offline demo in Japanese](natural-demo.html) · [Exact rules](natural_rules.json) · [Test inputs](data/natural_cases.json) · [Response to round 3](paper/reviews/round3/README.md)

A person wants to say thank you. A client that asks them to split the sentence, select a recipient and check a preview has given them a new job. The single-box prototype takes **one message and one send**. It asks for no setup or annotation. The application receives the complete message, preserves it in the session transcript and delegates a task under a fixed rule. No other model classifies the text.

Download [natural-demo.html](https://github.com/thinksyncs/thanks_is_matter-public/raw/refs/heads/main/natural-demo.html) and open it in a browser. It runs offline with simulated answers. The record shown after sending is optional to inspect. The actual model runs below used the [Python implementation](natural.py).

| Submitted to the application | Delegated to the model |
| --- | --- |
| `7+5を計算して。お願いします。` | `7+5を計算して。` |
| `please copy [please]` | `copy [please]` |
| `「ありがとう。」をそのまま返して。お願いします。` | `「ありがとう。」をそのまま返して。` |
| `大変ありがとうございました。とても助かりました。` after a completed task | No request. The assistant replies locally. |
| The same acknowledgment at the start of a session | Entire message |
| `7+5、いつも本当に助かっています` | Entire message |
| `Translate 'Thank you.' into Japanese.` | Entire message |

```python
from natural import Assistant

requests = []
def backend(history):
    requests.append(history)
    return "12"

app = Assistant(backend)
app.send("7+5を計算して。お願いします。")
app.send("大変ありがとうございました。とても助かりました。")
assert requests == [(("user", "7+5を計算して。"),)]
assert app.transcript[0][1] == "7+5を計算して。お願いします。"
assert app.transcript[2][1] == "大変ありがとうございました。とても助かりました。"
assert app.model == (("user", "7+5を計算して。"), ("assistant", "12"))
```

## What the service can promise

The application delegates arithmetic and copying. It requires a unique match of the entire message to an opening, a task and an ending. Only the task substring is delegated, exactly as written. An empty opening and ending are allowed. For a completed task, a separately submitted acknowledgment on the list stays in the application. A successful backend reply ends a task by definition here. A failed call clears that status without committing a new history. A service awaiting consent or a translation cannot assume that every answer ends the task.

Otherwise the full message goes through, even when the user might have preferred local handling. There is **no general confidentiality guarantee**. This is a convention for a limited assistant. A chat service that promises literal delivery to its model should send the entire message. This prototype does not offer independent per-message control of the recipient.

The baseline is the **same task without the opening or closing** in the same model history, with the same template, settings and tools. Identical requests yield identical model input IDs for a fixed tokenizer. Matched outcomes maintain the same subsequent model history. An omitted standalone turn means no call and no model history update. A later request to quote a local reply requires access to the application transcript. Client work, total energy and provider billing are outside the count.

## Why a better classifier cannot settle every case

After the same answer, two speakers type exactly “Thank you.” One intends a local acknowledgment. The other wants those exact words in the model context. If every observation is the same, a policy cannot satisfy both with certainty. Even known intent cannot make a mandatory literal request fit a smaller token budget when its measured length exceeds that budget.

[Section 6.2](paper/alphaxiv.tex#L884-L958) gives a finite test at one decision point. Join cases with identical observations and cases required to produce identical model requests. Every connected group must have at least one action permitted by **all** its members. This is necessary because the chosen action must agree along every link. It suffices because one common action per group defines a function of observations. Permitted actions are specified independently. This test does not infer them. Equal lengths alone do not imply equal requests.

The [tests](test_natural.py) enumerate all 343 assignments of nonempty subsets of three actions on a three-case chain. A separate control duplicates each of twelve observations with conflicting hidden requirements. Both literal relay and the assistant satisfy 12/24, failing opposite halves. The imposed balance says nothing about what fraction of people would object.

## What we checked

- [Scripted backend](check_natural.py) and [observations](data/natural_audit.json) — 12 task bodies × 9 openings × 10 endings give 1,080 distinct inputs including 12 undecorated baselines. All 1,068 decorated inputs and all baselines matched their plain requests through a follow-up. This crosses a declared grammar with selected bodies. It does not estimate coverage of human conversations.
- Nine standalone forms avoided an extra call after completion and went through at cold start. Twelve literal controls survived intact. Six deliberately uncovered expressions were passed through, changing the input on the follow-up too.
- A separate [four-turn test](test_natural.py) checks all 625 paths over five whole messages against independently specified histories. These differ from the 625 paths of explicit destination choices in [Table 6](check_delivery.py). [Table 9](test_choice_cli.py) concerns the diagnostic terminal. The earlier Quint model does not verify the new parser.
- [Browser checks](check_natural_demo.mjs) exercise the embedded routing logic and its agreement with the fixture rules. They cannot measure a person's reading effort or perception of delivery.

## Two model runs, including every fallback

Each item has three separate calls with fresh history. **Plain** sends the concise task. **Full** sends the entire message to the model. **Single** gives the same entire message to the assistant with no labels. Each model ran 54 calls. A cell gives input IDs / generated IDs / exact answers. Counts include prompt templates and generated stop tokens. Exact scoring compares the entire decoded answer after excluding the stop, without trimming.

| Model and set | Plain | Full | Single | Single matches both plain ID sequences |
| --- | ---: | ---: | ---: | ---: |
| Qwen2.5 0.5B, supported | 421 / 165 / 0 | 483 / 188 / 1 | 421 / 165 / 0 | 12/12 |
| Qwen2.5 0.5B, uncovered | 207 / 72 / 0 | 234 / 93 / 0 | 234 / 93 / 0 | 0/6 |
| Qwen3 4B, supported | 649 / 38 / 10 | 711 / 42 / 9 | 649 / 38 / 10 | 12/12 |
| Qwen3 4B, uncovered | 321 / 18 / 5 | 348 / 18 / 5 | 348 / 18 / 5 | 0/6 |

Across **all 18 items**, single used 655 vs 628 input tokens on the smaller model and 997 vs 970 on the larger. Each spent 27 more than plain and 62 fewer than full. Among supported items, Qwen3 single corrected English copies 7 and 8 relative to full, and missed Japanese copy 9 by adding quotation marks. Identical performance to plain can include identical mistakes. No noninferiority claim against full delivery follows.

The first run used a 20-token cap. In response to low exact scores, the second used a fixed answer-format instruction in all three arms and a cap of 32. Model, runtime, instructions and budget changed together. Both used greedy decoding. We make no attribution to model size. The earlier [hosted measurements](HOSTED.md) used a different protocol.

## Replay

Run from the repository root. The record checks need only Python 3.10+ and Node.js. They verify the fixture digest, re-evaluate the selected body, compare archived ID arrays and answers item by item, and recompute totals. They do not regenerate the answers.

```sh
python3 -B -m unittest test_natural
python3 -B check_natural.py | diff -u data/natural_audit.json -
python3 -B check_natural_results.py
node check_natural_demo.mjs
```

For new inference, use the exact Ubuntu 24.04 commands in the pinned workflows below. In a fresh Python 3.12 environment provide a writable temporary directory as `RUNNER_TEMP`. Direct regenerated JSON to a new file to preserve the archives. Model downloads are required. Different builds and processors may change generation.

| Records with per-item IDs, answers and settings | Commands and model revision | GitHub Actions |
| --- | --- | --- |
| [Qwen2.5-0.5B-Instruct ONNX](data/natural_qwen.json) | [Runtime, assets and inference](https://github.com/thinksyncs/thanks_is_matter-public/blob/cddec3fff54343581163012734073b9c92d1454f/.github/workflows/natural.yml) | [54 calls](https://github.com/thinksyncs/thanks_is_matter-public/actions/runs/52924048137) |
| [Qwen3-4B-Instruct-2507 Q4_K_M](data/natural_qwen3.json) | [Runtime, assets and inference](https://github.com/thinksyncs/thanks_is_matter-public/blob/d113b658b343302f8214809c9761b7531eb3618e/.github/workflows/natural.yml) | [54 calls](https://github.com/thinksyncs/thanks_is_matter-public/actions/runs/52924348913) |

With the assets already present and the respective dependencies installed, use the two entry points separately.

```sh
python3 -B reproduce_onnx.py "$RUNNER_TEMP/model_q4.onnx" "$RUNNER_TEMP" --natural > "$RUNNER_TEMP/qwen-new.json"
python3 -B natural_qwen3.py "$RUNNER_TEMP/model.gguf" > "$RUNNER_TEMP/qwen3-new.json"
```

[Verified build and replay](https://github.com/thinksyncs/thanks_is_matter-public/actions/runs/52925344496) · [Build record](paper/reviews/build-7e66926.json)

## The remaining human question

A user who has to memorize our phrases or guess who received a message may still be doing the optimization. Compare ordinary chat, this service and the explicit interface on shared tasks and freely chosen turns. Measure time, corrections, mistaken beliefs about delivery and perceived authorship. Record the choices each interface cannot express. No participant study has been run. The design succeeds only in removing required operations within the stated service. Its effect on the practice of thanking remains open.
