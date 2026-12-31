# Two Qwen3 checks of longer expressions

The [six bilingual tasks](data/expressions.json) are the same as in the first [hosted batch](HOSTED.md). The observations below come from independent cloud CPU executions. Neither experiment fine-tuned the weights. The improvement tested in the client is explicit separation of the user-authored fields.

| Run | Quantity | A plain | B full | C separate | R repeat |
| --- | --- | ---: | ---: | ---: | ---: |
| [1.7B, six separate requests](data/qwen3_single.json) | Input | 229 | 262 | 229 | 229 |
| | Generated | 119 | 164 | 119 | 119 |
| | Total | 348 | 426 | 348 | 348 |
| | Exact answers | 1/6 | 1/6 | 1/6 | 1/6 |
| [4B Instruct, one batch](data/qwen3_batch.json) | Input | 208 | 237 | 208 | 208 |
| | Generated | 28 | 28 | 28 | 28 |
| | Total | 236 | 265 | 236 | 236 |
| | Exact answers | 5/6 | 5/6 | 5/6 | 5/6 |

On both models the input IDs and generated IDs were identical for A, C and R on each corresponding request. B and C represent the same authored text. Their model inputs differ because B forwards the outer fields and C keeps them local.

For Qwen3-1.7B all six B answers differed from C. The only successful item in B was j3. In A, C and R it was j2. Fourteen of the 24 generations reached the 32-token limit. A correct number embedded in an explanation did not satisfy a request for just an integer. The failure to meet formatting requirements and frequent truncation limit what this test can establish.

For Qwen3-4B-Instruct-2507 even B gave the same 28 generated IDs as the others. Every run gave 291 for the first item. The answer should be 37 × 8 − 19 = 277. The B input was 29 tokens longer. Four more correct answers than the smaller model cannot be attributed to scale alone. We changed the execution engine, quantization, length limit and grouping of questions.

## Checks and replication

Run `python3 -B check_qwen3.py` from the repository root. It checks the archives and reports counts and scores. The full prompt and output ID arrays were compared during inference. The archive stores equality flags, the 1.7B digests and the shared 4B output IDs. Independently recomputing all token comparisons requires replay. These two archives supply the exact repository IDs, revisions, weight file digests, chat templates and CPU settings.

1. Use [expressions.py](expressions.py) to obtain the second tuple element of `message(row, arm)` for each 1.7B request or `batch(cases(), arm)` for the 4B requests. Run in ABCR order, using a fresh model context and one user message each time. Do not send the other fields or the target. The file also prints the two versions of the batch.
2. For the [1.7B checkpoint](https://huggingface.co/onnx-community/Qwen3-1.7B-ONNX/tree/3231b522c6e703b2f9b3cd8ea27426a1289a02f2), use the pinned int8 graph and its tokenizer. Apply the non-thinking template exactly as archived, with no added special tokens. Start each call with 56 empty float32 KV arrays of shape [1,8,0,128]. Use the argmax at the last position, feed the present states back as past states and stop on IDs 151643 or 151645 or the 32-token limit. Count the emitted stop token, decode with special tokens skipped, and retain raw text. Score after trimming whitespace around the answer.
3. For the [4B weights](https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/tree/a06e946bb6b655725eafa393f4a9745d460374c9), explicitly serialize the [official instruction template](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507/tree/cdbee75f17c01a7cc42f958dc650907174af0554). The embedded GGUF template differs. Tokenize the control markers as special tokens. Clear the context, use greedy argmax without penalties and stop on EOS or 128 tokens. Count the emitted EOS. Score six nonempty lines in order under the same rule as the hosted batch.
4. When comparing token counts, include template tokens in model inputs. The 4B plain and full user strings had 200 and 229 tokens before their eight formatting tokens. The plain and full UTF-8 string digests match those archived for [the hosted batch](data/hosted_six.json). The reported elapsed times are individual observations, with no controlled latency comparison.
