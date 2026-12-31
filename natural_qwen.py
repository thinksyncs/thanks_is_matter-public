"""Run three independent model calls per example, including every fallback."""
import hashlib
import json
from pathlib import Path
import platform

from natural import Assistant


def run(generate, metadata):
    path = Path(__file__).resolve().parent / "data/natural_cases.json"
    cases = json.loads(path.read_text(encoding="utf8"))
    rows = []
    for group in ("supported", "uncovered"):
        for i, (plain, authored, target) in enumerate(cases[group], 1):
            arms = {}
            for arm in ("plain", "full", "single"):
                observed = []
                def backend(messages):
                    assert len(messages) == 1 and messages[0][0] == "user"
                    result = generate([{"role": r, "content": x} for r, x in messages])
                    observed.append((messages[0][1], result))
                    return result["answer"]
                if arm == "single":
                    client = Assistant(backend)
                    answer = client.send(authored)
                    assert client.transcript == (("user", authored), ("assistant", answer))
                else:
                    backend((("user", plain if arm == "plain" else authored),))
                assert len(observed) == 1
                body, result = observed[0]
                assert body == (plain if arm == "plain" or (arm == "single" and group == "supported") else authored)
                arms[arm] = result
            ref = "plain" if group == "supported" else "full"
            assert arms["single"]["prompt_ids"] == arms[ref]["prompt_ids"]
            rows.append(dict(group=group, index=i, target=target, arms=arms))
    return dict(metadata=dict(**metadata, python=platform.python_version(),
                              cases_sha256=hashlib.sha256(path.read_bytes()).hexdigest()),
                records=rows)


def summarize(report):
    for group in ("supported", "uncovered"):
        rows = [r for r in report["records"] if r["group"] == group]
        for key in ("plain", "full", "single"):
            a = [r["arms"][key] for r in rows]
            b = [r["arms"]["plain"] for r in rows]
            stat = (sum(len(x["prompt_ids"]) for x in a),
                    sum(len(x["new_ids"]) for x in a),
                    sum(x["answer"] == r["target"] for x, r in zip(a, rows)),
                    sum(x["prompt_ids"] == y["prompt_ids"] for x, y in zip(a, b)),
                    sum(x["new_ids"] == y["new_ids"] for x, y in zip(a, b)))
            print(group, key, "inputs outputs exact same_input_ids same_output_ids", *stat)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    report = json.loads((root / "data/natural_qwen.json").read_text(encoding="utf-8"))
    assert report["metadata"]["cases_sha256"] == hashlib.sha256(
        (root / "data/natural_cases.json").read_bytes()).hexdigest()
    summarize(report)
