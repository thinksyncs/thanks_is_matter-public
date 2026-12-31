"""Check both archived one-box runs without weights or inference dependencies."""
from hashlib import sha256
import json
from pathlib import Path

from natural import route
from natural_qwen import summarize

DATA = Path(__file__).resolve().parent / "data"
CASES = (DATA / "natural_cases.json").read_bytes()
# Totals in order: input IDs, generated IDs (including stops), exact answers.
EXPECTED = {
    "natural_qwen.json": ((421, 165, 0), (483, 188, 1), (207, 72, 0), (234, 93, 0)),
    "natural_qwen3.json": ((649, 38, 10), (711, 42, 9), (321, 18, 5), (348, 18, 5)),
}


def check(name, totals):
    report = json.loads((DATA / name).read_bytes())
    assert report["metadata"]["cases_sha256"] == sha256(CASES).hexdigest()
    rows = iter(report["records"])
    stats = []
    for group in ("supported", "uncovered"):
        group_rows = []
        for i, (plain, authored, answer) in enumerate(json.loads(CASES)[group], 1):
            row = next(rows)
            assert (row["group"], row["index"], row["target"]) == (group, i, answer)
            arms = row["arms"]
            assert set(arms) == {"plain", "full", "single"}
            ref = "plain" if group == "supported" else "full"
            assert route(authored, False).body == (plain if ref == "plain" else authored)
            assert arms["single"] == arms[ref], (name, group, i)
            assert arms["plain"]["prompt_ids"] != arms["full"]["prompt_ids"]
            group_rows.append(row)
        for key in ("plain", "full"):
            a = [r["arms"][key] for r in group_rows]
            stats.append((sum(len(x["prompt_ids"]) for x in a),
                          sum(len(x["new_ids"]) for x in a),
                          sum(x["answer"] == r["target"] for x, r in zip(a, group_rows))))
    assert next(rows, None) is None
    assert tuple(stats) == totals, (name, stats)
    print(report["metadata"]["model"])
    summarize(report)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    for filename, expected in EXPECTED.items():
        check(filename, expected)
