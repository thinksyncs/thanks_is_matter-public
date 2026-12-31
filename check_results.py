"""Replay aggregate tables offline. Raw ID equality and logits require inference."""
from pathlib import Path
import hashlib
import json

import audit
import benchmark


def read(name):
    return json.loads((Path(__file__).resolve().parent / name).read_text(encoding="utf8"))


def check_generation(kind):
    run = read("data/" + kind + ".json")
    rows = run["records"]
    expected = {key: gold for key, _, gold in benchmark.CASES}
    expected.update({"en-follow": "5", "ja-follow": "5"})
    assert [row[0] for row in rows] == list(expected)
    if kind == "smol" and "records_sha256" in run["metadata"]:
        packed = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode()
        assert hashlib.sha256(packed).hexdigest() == run["metadata"]["records_sha256"]
    for key, plain, polite, projected in rows:
        assert plain == projected, key
        assert [len(plain), len(polite)] == ([2, 3] if key.endswith("-follow") else [1, 1])
    totals = []
    for j, arm in enumerate(benchmark.ARMS, start=1):
        results = []
        for name, group in [("single", rows[:24]), ("follow", rows[24:])]:
            calls = [call for r in group for call in r[j]]
            d = dict(calls=len(calls), inputs=sum(x[0] for x in calls),
                     outputs=sum(x[1] for x in calls),
                     correct_last=sum(r[j][-1][2].strip() == expected[r[0]] for r in group))
            assert d == run["summary"][name]["arms"][arm], (kind, name, arm, d)
            results.append(d)
        totals.append([sum(d[k] for d in results) for k in ("calls", "inputs", "outputs")] +
                      [d["correct_last"] for d in results])
    changed = sum(b[0][2] != c[0][2] for _, a, b, c in rows[:24])
    shorter = sum(sum(b[0][:2]) < sum(c[0][:2]) for _, a, b, c in rows[:24])
    print(kind, totals, "changed B vs C", changed, "B shorter", shorter)
    return totals, changed, shorter


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python without -O")
    assert audit.main() == read("data/audit.json")
    a, b = [28, 1243, 258, 7, 0], [30, 1456, 280, 6, 0]
    assert check_generation("qwen") == ([a, b, a], 13, 4)
    a, b = [28, 1510, 411, 0, 0], [30, 1912, 487, 0, 0]
    assert check_generation("smol") == ([a, b, a], 17, 1)
    print("All offline checks passed")
