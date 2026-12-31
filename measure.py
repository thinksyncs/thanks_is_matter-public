"""Measure plain text per task, excluding templates, output and other context."""
import json
from benchmark import CASES, ARMS, decorate, marked_edge
from courtesy import project


def measure(encode):
    lengths = dict.fromkeys(ARMS, 0)
    matches = dict.fromkeys(ARMS, 0)
    rows = []
    for key, base, _ in CASES:
        raw = decorate(key, base)
        decision = project(raw, mode=marked_edge(key))
        values = [base, raw, decision.prompt]
        if decision.shown != raw or decision.prompt is None:
            raise AssertionError(key)
        ids = {arm: encode(value) for arm, value in zip(ARMS, values)}
        for arm, seq in ids.items():
            lengths[arm] += len(seq)
            matches[arm] += int(seq == ids["plain"])
        rows.append(dict(id=key, texts=values, ids=ids))
    return dict(cases=len(rows), tokens=lengths, matches=matches, rows=rows)


if __name__ == "__main__":
    import tiktoken
    enc = tiktoken.get_encoding("o200k_base")
    report = measure(enc.encode_ordinary)
    print(json.dumps(dict(encoding=enc.name, **report), ensure_ascii=False, indent=2))
    if report["matches"]["projected"] != report["cases"]:
        raise SystemExit("Token IDs differ")
