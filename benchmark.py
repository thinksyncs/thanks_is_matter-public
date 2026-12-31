"""A matched pilot. All text is synthetic. No model service or API key."""
import json
import platform
from pathlib import Path
from courtesy import Chat

# The base wording and the exact gold are specified independently of the projection.
CASES = [
    ("en01", "Calculate 1+2. Return only the number.", "3"),
    ("en02", "Calculate 8-5. Return only the number.", "3"),
    ("en03", "Extract the ID from 'ID: B42'. Return the ID only.", "B42"),
    ("en04", "Extract the city from 'City: Oslo, Country: Norway'. Return the city only.", "Oslo"),
    ("en05", "Choose the larger of 9 and 27. Return only the number.", "27"),
    ("en06", "Choose the smaller of 12 and 4. Return only the number.", "4"),
    ("en07", "Return the last word of 'a blue car'. Output only that word.", "car"),
    ("en08", "Return the first letter of ORBIT. One letter only.", "O"),
    ("en09", "Copy exactly the word inside brackets: [please]", "please"),
    ("en10", "Copy exactly the text inside brackets: [Thank you]", "Thank you"),
    ("en11", "Return only the word RED in lowercase.", "red"),
    ("en12", "Return only the word yes in uppercase.", "YES"),
    ("ja01", "1+2の答えを数字だけで返して。", "3"),
    ("ja02", "8-5の答えを数字だけで返して。", "3"),
    ("ja03", "「ID: B42」からIDの値だけを返して。", "B42"),
    ("ja04", "「都市名は京都です」から都市名だけを返して。", "京都"),
    ("ja05", "9と27の大きい方を数字だけで返して。", "27"),
    ("ja06", "12と4の小さい方を数字だけで返して。", "4"),
    ("ja07", "「赤、青、緑」の最後の色だけを返して。", "緑"),
    ("ja08", "ORBITの先頭の一文字だけを返して。", "O"),
    ("ja09", "「ありがとう」のかぎ括弧の中だけをそのまま返して。", "ありがとう"),
    ("ja10", "「お願いします」のかぎ括弧の中だけをそのまま返して。", "お願いします"),
    ("ja11", "REDを小文字にして単語だけを返して。", "red"),
    ("ja12", "yesを大文字にして単語だけを返して。", "YES"),
]
MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
REVISION = "7ae557604adf67be50417f59c2c2f167def9a775"
ARMS = ("plain", "polite", "projected")


def decorate(key, base):
    if key.startswith("en"):
        return "Please " + base[0].lower() + base[1:]
    return ("ありがとう。" + base) if int(key[2:]) % 2 else (base + "お願いします。")


def marked_edge(key):
    """The UI knows the edge that was marked, independently of the gold answer."""
    return "suffix" if key.startswith("ja") and int(key[2:]) % 2 == 0 else "task"


def dialogue(arm, turns, generate, ack=None):
    trace = []

    def backend(history):
        result = generate([dict(role=role, content=text) for role, text in history])
        trace.append(result)
        return result["answer"]

    chat = Chat(backend)
    answers = []
    for i, (key, base, gold) in enumerate(turns):
        if i and ack and arm != "plain":
            chat.send(ack, mode="ack" if arm == "projected" else "literal", complete=True)
        user = base if arm == "plain" else decorate(key, base)
        answer = chat.send(user, mode=marked_edge(key) if arm == "projected" else "literal")
        answers.append(dict(gold=gold, answer=answer, correct=answer.strip() == gold))
    return dict(answers=answers, trace=trace, calls=len(trace),
                inputs=sum(len(x["prompt_ids"]) for x in trace),
                outputs=sum(len(x["new_ids"]) for x in trace),
                display=chat.display)


def suite(generate):
    cases = [(row[0], [row], None) for row in CASES]
    cases += [
        ("en-follow", [CASES[0], ("en13", "Add 2 to the previous result. Only the number.", "5")], "Thanks!"),
        ("ja-follow", [CASES[12], ("ja13", "直前の答えに2を足して数字だけで返して。", "5")], "ありがとう"),
    ]
    result = {}
    for name, turns, ack in cases:
        result[name] = {a: dialogue(a, turns, generate, ack) for a in ARMS}
    return result


def summary(rows):
    info = {}
    for group, keys in (("single", list(rows)[:len(CASES)]), ("follow", list(rows)[len(CASES):])):
        arms = {}
        for arm in ARMS:
            runs = [rows[k][arm] for k in keys]
            arms[arm] = {field: sum(x[field] for x in runs) for field in ("calls", "inputs", "outputs")}
            arms[arm]["correct_last"] = sum(x["answers"][-1]["correct"] for x in runs)
        def wins(a, b):
            return [k for k in keys if rows[k][a]["answers"][-1]["correct"]
                    and not rows[k][b]["answers"][-1]["correct"]]
        def mismatch(field):
            return [k for k in keys if [v[field] for v in rows[k]["plain"]["trace"]] !=
                    [v[field] for v in rows[k]["projected"]["trace"]]]
        info[group] = dict(n=len(keys), arms=arms, gained=wins("projected", "polite"),
                           lost=wins("polite", "projected"), input_mismatch=mismatch("prompt_ids"),
                           output_mismatch=mismatch("new_ids"))
    return info


def main():
    import torch
    import transformers
    from transformers import AutoTokenizer, AutoModelForCausalLM
    torch.set_num_threads(2)
    torch.manual_seed(0)
    torch.use_deterministic_algorithms(True)
    src = MODEL
    kw = {"revision": REVISION, "trust_remote_code": False}
    tok = AutoTokenizer.from_pretrained(src, **kw)
    llm = AutoModelForCausalLM.from_pretrained(src, **kw, use_safetensors=True,
                                              torch_dtype=torch.float32, attn_implementation="eager").eval()

    @torch.inference_mode()
    def generate(messages):
        ids = tok.apply_chat_template(messages, tokenize=True, add_generation_prompt=True,
                                      return_tensors="pt")
        seq = llm.generate(ids, attention_mask=torch.ones_like(ids), do_sample=False,
                           max_new_tokens=20, pad_token_id=tok.eos_token_id)
        tail = seq[0, ids.size(1):].tolist()
        return dict(prompt_ids=ids[0].tolist(), new_ids=tail,
                    answer=tok.decode(tail, skip_special_tokens=True))

    rows = suite(generate)
    totals = summary(rows)
    meta = dict(model=MODEL, revision=REVISION, python=platform.python_version(),
                torch=torch.__version__, transformers=transformers.__version__,
                sampling="CPU float32 greedy, max_new_tokens=20")
    data = dict(metadata=meta, summary=totals, runs=rows)
    Path("results.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print("PILOT", json.dumps(dict(metadata=meta, summary=totals), ensure_ascii=False))
    for name, runs in rows.items():
        print(name, json.dumps({a: v["answers"][-1]["answer"] for a, v in runs.items()}, ensure_ascii=False))
    if any(t["input_mismatch"] or t["output_mismatch"] for t in totals.values()):
        raise SystemExit("Mismatch in paired plain/projected traces")


if __name__ == "__main__":
    main()
