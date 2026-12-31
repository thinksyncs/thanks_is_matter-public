import sys, json, time, hashlib
from pathlib import Path
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer
import benchmark
a = Path(sys.argv[1])
cfg = json.loads((a / 'config.json').read_text())
gcfg = json.loads((a / 'generation_config.json').read_text())
tok = Tokenizer.from_file(str(a / 'tokenizer.json'))
weights = (a / 'onnx/model_q4.onnx').read_bytes()
assert hashlib.sha256(weights).hexdigest() == '933577110303a2964096d19b6f15d3b4639bef7f99481ac0b61d9f3ad72f392a'
options = ort.SessionOptions()
options.intra_op_num_threads = 2
options.inter_op_num_threads = 1
options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
options.log_severity_level = 3
ort.disable_telemetry_events()
sess = ort.InferenceSession(weights, sess_options=options, providers=['CPUExecutionProvider'])
inputs = sess.get_inputs()
outputs = sess.get_outputs()
stop = gcfg['eos_token_id']
stop = [stop] if isinstance(stop, int) else stop
call_count = ort_run_count = template_checks = 0
expected_calls = 36 if "--please" in sys.argv[2:] else 86
official_renderer = None

def template(messages):
    text = ""
    if messages[0]["role"] != "system":
        text = "<|im_start|>system\nYou are a helpful AI assistant named SmolLM, trained by Hugging Face<|im_end|>\n"
    for message in messages:
        text += "<|im_start|>" + message["role"] + "\n" + message["content"] + "<|im_end|>\n"
    return text + "<|im_start|>assistant\n"

def generate(messages):
    global call_count, ort_run_count, template_checks
    call_count += 1
    rendered = template(messages)
    if official_renderer is not None:
        assert rendered == official_renderer.render(messages=messages, add_generation_prompt=True)
        template_checks += 1
    ids = tok.encode(rendered, add_special_tokens=False).ids
    new = []
    cur = np.asarray([ids], dtype=np.int64)
    cache = {}
    past = 0
    for inp in inputs:
        if inp.name.startswith("past_key_values"):
            shape = [1, cfg["num_key_value_heads"], 0, cfg["hidden_size"] // cfg["num_attention_heads"]]
            dtype = np.float16 if inp.type == "tensor(float16)" else np.float32
            cache[inp.name] = np.zeros(shape, dtype=dtype)
    for _ in range(20):
        seq = cur.shape[1]
        feed = {
            "input_ids": cur,
            "attention_mask": np.ones((1, past + seq), dtype=np.int64),
            "position_ids": np.arange(past, past + seq, dtype=np.int64)[None, :],
            **cache,
        }
        out = sess.run(None, {inp.name: feed[inp.name] for inp in inputs})
        ort_run_count += 1
        assert out[0].dtype == np.float32
        next_id = int(np.argmax(out[0][0, -1]))
        new.append(next_id)
        if next_id in stop:
            break
        for output, value in zip(outputs[1:], out[1:]):
            cache[output.name.replace("present.", "past_key_values.")] = value
        past += seq
        cur = np.asarray([[next_id]], dtype=np.int64)
    if call_count % 6 == 0 or call_count == expected_calls:
        print("PROGRESS", call_count, "of", expected_calls, "ORT_steps", ort_run_count, "seconds", round(time.monotonic()-suite_start, 3), flush=True, file=sys.stderr)
    return {"prompt_ids": ids, "new_ids": new, "answer": tok.decode(new, skip_special_tokens=True)}

suite_start = time.monotonic()
if "--please" in sys.argv[2:]:
    from please_probe import run
    print(json.dumps(run(generate, full="--full" in sys.argv[2:])))
    sys.exit(0)
rows = benchmark.suite(generate)
totals = benchmark.summary(rows)
assert call_count == 86
records = [[name, *[[[len(t['prompt_ids']), len(t['new_ids']), t['answer']] for t in arms[a]['trace']] for a in benchmark.ARMS]] for name, arms in rows.items()]
print(json.dumps({'summary': totals, 'records': records}, ensure_ascii=False))
