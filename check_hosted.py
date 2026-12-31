"""Offline checks. No authentication, service calls or private inputs."""
import hashlib
import json
from pathlib import Path
from expressions import batch, cases, score

ARMS = "ABCR"
DATA = Path(__file__).resolve().parent / "data"


def verify(extended=False):
    rows = cases(extended)
    path = DATA / ("hosted_twelve.json" if extended else "hosted_six.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    plain, literal = data["plain_request"], data["literal_request"]
    assert plain != literal
    for arm in ARMS:
        shown, sent = batch(rows, arm)
        assert shown == (literal if arm in "BC" else plain)
        assert sent == (literal if arm == "B" else plain)
    if "sha256" in data:
        for key, text in [("plain", plain), ("literal", literal)]:
            assert hashlib.sha256(text.encode()).hexdigest() == data["sha256"][key]

    scores = {}
    for name in ("chatgpt", "vertex", "codex"):
        table = data[name]["observations"]
        assert set(table) == set(ARMS)
        inputs, generated, totals, marks, normalized = [], [], [], [], {}
        for arm in ARMS:
            obs = table[arm]
            answer = "\n".join(obs["nonempty_lines"]) if name == "chatgpt" else obs["answer"]
            marks.append(sum(score(rows, answer)))
            normalized[arm] = [s.strip() for s in answer.splitlines() if s.strip()]
            if name == "chatgpt":
                assert "usage" not in obs
                continue
            u = obs["usage"]
            if name == "vertex":
                i, o = u["promptTokenCount"], u["candidatesTokenCount"]
                total = u["totalTokenCount"]
                assert total == i + o + u.get("thoughtsTokenCount", 0)
            else:
                i, o = u["input_tokens"], u["output_tokens"]
                assert 0 <= u["cached_input_tokens"] <= i
                assert 0 <= u["reasoning_output_tokens"] <= o
                total = i + o
            inputs.append(i)
            generated.append(o)
            totals.append(total)

        if inputs:
            assert inputs[0] == inputs[2] == inputs[3] and inputs[0] > 0
        diffs = {arm: [r[0] for r, x, y in zip(rows, normalized["A"], normalized[arm])
                       if x != y] for arm in "BCR"}
        scores[name] = marks
        print(len(rows), name, ARMS, "exact", marks, "changed from A", diffs,
              "input", inputs, "output", generated, "total", totals)
    return scores


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    small, large = verify(), verify(True)
    for service in small:
        print(service, "scores out of 18", ARMS,
              [a + b for a, b in zip(small[service], large[service])])
