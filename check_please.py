"""Recompute per-item comparisons from the compact reports. No weights needed."""
import hashlib
import json
import re
import sys
from pathlib import Path
from please_probe import payloads


def verify(report):
    rows = report["rows"]
    assert [r[0] for r in rows] == [k for k, _, _ in payloads()]
    assert len(rows) == 12
    for row in rows:
        name, ai, ao, bi, bo, ci, co, same_input, same_output, same_text, bc_text, hit = row
        assert all(type(n) is int and n > 0 for n in row[1:7])
        assert (ai, ao, ai + ao) == (ci, co, ci + co), name
        assert (same_input, same_output, same_text) == (1, 1, 1), name
        assert re.fullmatch("[01]{3}", hit) and hit[0] == hit[2]
        assert bc_text in (0, 1) and (not bc_text or hit[1] == hit[2])
    assert report["totals"] == [sum(r[j] for r in rows) for j in range(1, 7)]
    assert report["matches"] == [sum(r[j] for r in rows) for j in range(7, 11)]
    assert report["correct"] == [sum(int(r[-1][j]) for r in rows) for j in range(3)]
    da, db, dc = report["trace_sha256"]
    assert all(re.fullmatch("[0-9a-f]{64}", d) for d in (da, db, dc))
    assert da == dc and da != db
    if "traces" in report:
        # --full replay can verify token-level comparisons from the IDs themselves.
        a, b, c = report["traces"]
        assert a == c and len(a) == len(b) == 12
        for trace, digest in zip((a, b, c), (da, db, dc)):
            packed = json.dumps(trace, separators=(",", ":")).encode()
            assert hashlib.sha256(packed).hexdigest() == digest
        for row, triplet in zip(rows, zip(a, b, c)):
            assert all(len(pair) == 2 for pair in triplet)
            assert row[1:7] == [len(ids) for pair in triplet for ids in pair]
    return dict(totals=report["totals"], exact=report["correct"],
                raw_input_delta=[r[3] - r[1] for r in rows],
                raw_answer_changes=sum(1 - r[10] for r in rows),
                raw_total_changes=sum(r[3] + r[4] != r[1] + r[2] for r in rows))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    data = Path(__file__).resolve().parent / "data"
    paths = [Path(name) for name in sys.argv[1:]] or [
        data / "please_qwen.json", data / "please_smol.json"
    ]
    for path in paths:
        print(path.name, verify(json.loads(path.read_text(encoding="utf-8"))))
