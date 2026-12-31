"""
Qwen ONNX予備実験の再現用。ネットワーク取得処理は含まない。

必要な通常のpipパッケージ:
    onnxruntime==1.22.0
    tokenizers==0.21.1
    numpy==2.3.5

予備実験時点を再現するには 588119e92f5f12833e2a2debdb85c37ca4988f2a
の benchmark.py と courtesy.py を同じディレクトリに置く。手順は RESULTS.md。

使用例:
    python -B reproduce_onnx.py \
        /cloud/model/onnx/model_q4.onnx \
        /cloud/model

第2引数のディレクトリに必要なファイル:
    tokenizer.json
    config.json
    generation_config.json

実行済みモデル:
    onnx-community/Qwen2.5-0.5B-Instruct
    revision: 22942cb7d7ba4cc81bb4673549ca4d4614469b5e
    file: onnx/model_q4.onnx
    SHA256:
    09235a3b1c135cd04ef570e5053b5c079e028078a2cc5f76ba6a251e91bf3296

実行時から変更した点:
1. メモリ内の配布物取得・特殊importを、通常のpipパッケージimportに変更。
2. モデルbytes・JSON文字列の読込みを、引数で渡すローカルファイルに変更。
3. 手動で展開していたsuite相当のループを benchmark.suite(generate) に変更。
   集計は実行時と同じ benchmark.summary を使用。
4. モデルのSHA-256照合を追加。ケースごとの進捗ログを省き、metadata・summary・runsをJSONで標準出力。

維持した生成処理:
- CPUExecutionProvider、intra_op=2、inter_op=1、ORT_SEQUENTIAL。
- 当時の固定文字列templateをそのまま使用。Jinja評価は行わない。
- argmaxによるgreedy生成、最大20 token、KVキャッシュ使用。
- generation_config.jsonから使うのはEOSだけ。
  repetition_penalty等は適用しない（実効repetition_penalty=1.0）。
- new_idsには生成されたEOSを含む。answerは特殊tokenを除去し、stripしない。

当時の環境:
    Python 3.12.14、Intel Xeon Platinum 8573C。
この整理版自体は未実行。
"""

import argparse
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import onnxruntime as ort
import tokenizers

import benchmark


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model", type=Path, help="ローカルのmodel_q4.onnx")
    parser.add_argument("assets", type=Path, help="tokenizer/configのディレクトリ")
    parser.add_argument("--please", action="store_true", help="Run only the exact please prefix test")
    parser.add_argument("--full", action="store_true", help="Include ID arrays in the please test")
    parser.add_argument("--natural", action="store_true", help="Single-message input experiment")
    args = parser.parse_args()

    def read_json(name):
        return json.loads((args.assets / name).read_text(encoding="utf-8"))

    cfg = read_json("config.json")
    gcfg = read_json("generation_config.json")
    tok = tokenizers.Tokenizer.from_file(
        str(args.assets / "tokenizer.json")
    )

    with args.model.open("rb") as f:
        model_sha256 = hashlib.file_digest(f, "sha256").hexdigest()

    if model_sha256 != "09235a3b1c135cd04ef570e5053b5c079e028078a2cc5f76ba6a251e91bf3296":
        parser.error("Unexpected ONNX file. Use the model revision in RESULTS.md.")

    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    options.log_severity_level = 3

    sess = ort.InferenceSession(
        str(args.model),
        sess_options=options,
        providers=["CPUExecutionProvider"],
    )
    inputs = sess.get_inputs()
    outputs = sess.get_outputs()

    stop = gcfg.get("eos_token_id", [151645, 151643])
    stop = [stop] if isinstance(stop, int) else stop

    def template(messages):
        text = ""
        if messages[0]["role"] != "system":
            text = (
                "<|im_start|>system\n"
                "You are Qwen, created by Alibaba Cloud. "
                "You are a helpful assistant.<|im_end|>\n"
            )
        for message in messages:
            text += (
                "<|im_start|>"
                + message["role"]
                + "\n"
                + message["content"]
                + "<|im_end|>\n"
            )
        return text + "<|im_start|>assistant\n"

    def generate(messages):
        ids = tok.encode(
            template(messages), add_special_tokens=False
        ).ids

        new = []
        cur = np.asarray([ids], dtype=np.int64)
        cache = {}
        past = 0

        for inp in inputs:
            if inp.name.startswith("past_key_values"):
                shape = [
                    1,
                    cfg["num_key_value_heads"],
                    0,
                    cfg["hidden_size"] // cfg["num_attention_heads"],
                ]
                dtype = (
                    np.float16
                    if inp.type == "tensor(float16)"
                    else np.float32
                )
                cache[inp.name] = np.zeros(shape, dtype=dtype)

        for _ in range(20):
            seq = cur.shape[1]
            feed = {
                "input_ids": cur,
                "attention_mask": np.ones(
                    (1, past + seq), dtype=np.int64
                ),
                "position_ids": np.arange(
                    past, past + seq, dtype=np.int64
                )[None, :],
                **cache,
            }
            feed = {inp.name: feed[inp.name] for inp in inputs}
            out = sess.run(None, feed)

            next_id = int(np.argmax(out[0][0, -1]))
            new.append(next_id)
            if next_id in stop:
                break

            for output, value in zip(outputs[1:], out[1:]):
                name = output.name.replace(
                    "present.", "past_key_values."
                )
                cache[name] = value

            past += seq
            cur = np.asarray([[next_id]], dtype=np.int64)

        return {
            "prompt_ids": ids,
            "new_ids": new,
            "answer": tok.decode(new, skip_special_tokens=True),
        }

    if args.natural:
        from natural_qwen import run
        metadata = {
            "model": "onnx-community/Qwen2.5-0.5B-Instruct",
            "revision": "22942cb7d7ba4cc81bb4673549ca4d4614469b5e",
            "model_sha256": model_sha256,
            "tokenizer_sha256": hashlib.sha256((args.assets / "tokenizer.json").read_bytes()).hexdigest(),
            "numpy": np.__version__, "onnxruntime": ort.__version__, "tokenizers": tokenizers.__version__,
            "providers": sess.get_providers(), "intra_op_threads": 2, "inter_op_threads": 1,
            "greedy": True, "max_new_tokens": 20, "eos_token_ids": stop,
        }
        print(json.dumps(run(generate, metadata), ensure_ascii=False, indent=2))
        return

    if args.please:
        from please_probe import run
        print(json.dumps(run(generate, full=args.full)))
        return

    rows = benchmark.suite(generate)
    totals = benchmark.summary(rows)

    report = {
        "metadata": {
            "model": "onnx-community/Qwen2.5-0.5B-Instruct",
            "revision": "22942cb7d7ba4cc81bb4673549ca4d4614469b5e",
            "model_sha256": model_sha256,
            "python": platform.python_version(),
            "numpy": np.__version__,
            "onnxruntime": ort.__version__,
            "tokenizers": tokenizers.__version__,
            "providers": sess.get_providers(),
            "intra_op_threads": 2,
            "inter_op_threads": 1,
            "greedy": True,
            "max_new_tokens": 20,
            "repetition_penalty": 1.0,
            "eos_token_ids": stop,
        },
        "summary": totals,
        "runs": rows,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
