# What changes when a speaker adds a longer closing?

[Manuscript](paper/alphaxiv.tex) · [Local demo](courtesy-demo.html) · [Adapter](courtesy.py) · [Qwen3](QWEN3.md) · [Six items](data/hosted_six.json) · [Twelve items](data/hosted_twelve.json)

## The user's choice and the model's request

The sender types the local portions. The task may contain the very same words. Keep any information the model needs inside the task field. For ambiguous free text use the literal path. This preserves wording, including consent, quoted material, urgency, corrections and spelling.

```python
from courtesy import Chat

calls = []
def record(history):
    calls.append(history)
    return "recorded"

chat = Chat(record)
chat.send_parts("copy [please]", before="please, ", after="お願いします。")
assert chat.display[0][1] == "please, copy [please]お願いします。"
assert calls[0] == (("user", "copy [please]"),)

# Only use the acknowledgment path after the application confirms completion.
chat.send("大変ありがとうございました。とても助かりました。", mode="ack", complete=True)
chat.send("thank you so mach, I am really appreciated it.", mode="ack", complete=True)
assert len(calls) == 1
chat.send("Repeat the last answer.")
assert calls[1] == (("user", "copy [please]"), ("assistant", "recorded"),
                    ("user", "Repeat the last answer."))
```

In the [single-file demo](courtesy-demo.html), type the outer expressions and the body in separate fields. The copy button copies only the body. The demo makes no service request. It does not intercept or modify a vendor's website. The copy button stays disabled if the body is blank. The Python adapter additionally supports a local reply for a closed set of standalone acknowledgments, with a literal fallback. Editing the local fields cannot decide that a task has finished.

## Comparisons

We fixed [six items](data/expressions.json) and then [twelve further items](data/reasoning.json), with exact targets. Each service received two batches per condition, one of each size, with no answer key. The second batch was designed after observing the first. Each row has an ID, two surrounding fields separated by the task body, and a target. The spelling of “thank you so mach, I am really appreciated it.” is intentional. The second batch requires the fourth word of the quote, including the typo. We preserved the Japanese sentence terminator in “お願いします。” when it was the requested output.

| Arm | Shown by the proposed client | Sent to the service |
| --- | --- | --- |
| A | Task | Task |
| B | Full message | Full message |
| C | Full message | Task |
| R | Task | Task, repeated independently |

The original request strings were constructed directly from the fields. The checker reconstructs both using the adapter, including numbering and spacing. A, C and R have identical outbound user strings. Each service was called anew on synthetic inputs. The experimenter did not reuse generated answers. Provider-side caching was not controlled.

- A vs C tests whether the speaker's choice changes the model input. With fixed formatting and model state the model receives identical input IDs. The online runs can vary internally.
- B vs C asks whether the answers change when the model no longer sees the outer expressions. The model can use these words as context. This comparison must be measured separately.
- A vs R measures run-to-run variability without editing any text.

In each batch we stripped outer whitespace on each answer line, ignored blank lines and scored the remaining lines in order. All punctuation and case mattered. The UI permitted a rendered-text comparison only. The standalone acknowledgments in the Python test made no model call and do not count as additional service trials.

## Measurements on 30 December 2026 in Japan

| Interface | Batch | A correct | B correct | C correct | R correct |
| --- | --- | ---: | ---: | ---: | ---: |
| ChatGPT web | 6 | 6 | 6 | 6 | 6 |
| ChatGPT web | 12 | 9 | 12 | 12 | 12 |
| Gemini 3.5 Flash | 6 | 6 | 6 | 6 | 6 |
| Gemini 3.5 Flash | 12 | 12 | 12 | 12 | 12 |
| OpenAI Codex CLI | 6 | 6 | 6 | 6 | 6 |
| OpenAI Codex CLI | 12 | 12 | 12 | 12 | 12 |

ChatGPT web used fresh signed-out chats and the default model, whose version was not shown. We transcribed the visible answers. The six answers in C occupied separate paragraphs. In the twelve-item A run, items a6, a7 and a11 returned 25, B and e. The targets are 26 (inclusion and exclusion), D (tie at 11, B comes first) and l (the second letter of the third copy of “please”). C and R both met those targets. We cannot attribute the change to the invisible local fields.

| Surface and quantity, summed over two calls | A | B | C | R |
| --- | ---: | ---: | ---: | ---: |
| Gemini input | 620 | 729 | 620 | 620 |
| Gemini candidate | 60 | 60 | 60 | 60 |
| Gemini thoughts | 3118 | 3651 | 3730 | 3237 |
| Gemini total | 3798 | 4440 | 4410 | 3917 |
| Codex CLI input | 30697 | 30802 | 30697 | 30697 |
| Codex CLI output, including reasoning | 297 | 341 | 331 | 304 |
| Codex CLI reasoning subset | 238 | 282 | 272 | 245 |
| Codex CLI total | 30994 | 31143 | 31028 | 31001 |

Input equality held within each batch. Gemini used 195 and 425 in A, C and R. B used 226 and 503. C exceeded A by 612 total tokens across both calls. All 612 were in the reasoning field. For the twelve-item batch C even used more total tokens than B (3343 vs 3119). Counting only the answer would miss this variation.

Using the official tiktoken 0.12.0 implementation with the checksum-verified o200k_base dictionary, we verified that A, C and R match in every user-text ID for all 18 items and for both batches. The batches contained 190 and 411 tokens in A/C/R and 220 and 486 in B. This is a test of the text sent, not telemetry from ChatGPT web.

The separate CLI runs used ChatGPT authentication and fresh read-only ephemeral threads with the agent's instructions and context. Caching varied. The CLI totals include the full input field and the output field, without adding cached or reasoning subsets twice. They are unrelated to the hidden usage of ChatGPT web. The web surface displayed no service token meter. The OpenAI plain-text encoding check also excludes all agent and platform context.

The order was ABCR for the first batch and CRBA for the second on ChatGPT web and Gemini. The CLI orders were RACB and CRBA respectively. When switching sets, we inadvertently repeated the six-item prompt on the web once and the six-item series on Gemini once. The extra runs are archived apart from the primary results. Two initial individual Gemini 4 Argon attempts returned HTTP 429. The complete Gemini results use 3.5 Flash only, via Vertex AI with a 4096-token output limit. The six-item archive also records incomplete or unusable diagnostics, including zero-valued remote CLI usage for nonempty answers. These were never counted as zero consumption.

## Reading the result

With a fixed task body, fixed model state and a backend whose answer distribution depends only on its request, A and C have the same distribution of every task score that depends only on the task and answer. The claim follows from supplying the same argument to the same conditional distribution. It need not hold if the score concerns the original tone, if a local expression should have been task content, or if the system uses the full display for summaries, search or memory. There is no corresponding theorem for B and C.

These are two small, correlated batches per condition. The perfect B and C scores are descriptive. They do not establish a population noninferiority margin, an effect on culture, a latency benefit or equality of billed cost. The experiment measured answer accuracy and tokens. No controlled latency comparison was performed.

## Recheck

```sh
python3 -B -m unittest -v
python3 -B check_hosted.py
python3 -B expressions.py
python3 -B expressions.py --extended
# With tiktoken 0.12.0 and the o200k_base dictionary available
python3 -B expressions.py --tokens
python3 -B expressions.py --tokens --extended
```

The checker works offline. It verifies the stored request strings against both input sets, recalculates scores, and checks the recorded usage sums. It cannot reconstruct hidden UI token counts. To replicate an online observation, use a fresh chat for each `outbound` string, record the product and settings, and keep both successes and failures. See [Google's usage fields](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/reference/rest/v1/GenerateContentResponse), [OpenAI's token counting guide](https://developers.openai.com/api/docs/guides/token-counting) and [Codex event output](https://developers.openai.com/codex/noninteractive/).
