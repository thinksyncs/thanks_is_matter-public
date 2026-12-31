"""Verify the two Qwen3 archives without retrieving weights."""
import hashlib
from pathlib import Path
import json
from expressions import cases, score, batch, message

ROOT = Path(__file__).resolve().parent / "data"
ARMS = "ABCR"


def check(name):
    experiment = json.loads((ROOT / name).read_text(encoding="utf-8"))
    rows = cases()
    individual = experiment["unit"] == "single"
    records = experiment["records"]
    assert [r["id"] for r in records] == ([r[0] for r in rows] if individual else ["batch"])
    if not individual:
        assert len(experiment["output_ids"]) == records[0]["A"][1]
        assert experiment["output_ids"][-1] == experiment["eos_observed"]
        for key, arm in (("plain", "A"), ("literal", "B")):
            assert hashlib.sha256(batch(rows, arm)[1].encode()).hexdigest() == experiment["sha256"][key]
    else:
        hashes = experiment["trace_sha256"]
        assert hashes["A"] == hashes["C"] == hashes["R"] != hashes["B"]
        assert sum(r[a][1] for r in records for a in ARMS) == experiment["forward_steps"]
    for idx, r in enumerate(records):
        assert r["ac_input_equal"] and r["ac_output_equal"]
        assert r["ar_input_equal"] and r["ar_output_equal"]
        assert r["A"] == r["C"] == r["R"]
        for arm in ARMS:
            i, o, answer = r[arm]
            assert i > 0 and 0 < o <= experiment["cap"] and isinstance(answer, str)
        texts = [message(rows[idx], a)[1] if individual else batch(rows, a)[1] for a in ARMS]
        assert texts[0] == texts[2] == texts[3] and texts[0] != texts[1]
    for arm in ARMS:
        if individual:
            hits = [r[arm][2].strip() == row[4] for r, row in zip(records, rows)]
        else:
            hits = score(rows, records[0][arm][2])
        print(name, arm, "input", sum(r[arm][0] for r in records),
              "generated", sum(r[arm][1] for r in records),
              "correct", sum(hits), "limit", sum(r[arm][1] == experiment["cap"] for r in records))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    for fn in ("qwen3_single.json", "qwen3_batch.json"):
        check(fn)
