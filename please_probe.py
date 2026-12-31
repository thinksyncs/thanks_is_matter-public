"""Single-variable 'please ' test. Each arm makes a fresh model call."""
import hashlib
import json
from benchmark import CASES
from courtesy import Chat

OPENING = "please "  # seven ASCII characters including the separator


def payloads():
    for key, original, gold in CASES:
        if key.startswith("en"):
            # This transformation is identical for all three arms.
            yield key, original[0].lower() + original[1:], gold


def run(generate, *, full=False):
    """A = no opening, B = ordinary full message, C = authored opening field."""
    if not __debug__:
        raise RuntimeError("assertions required")
    rows, traces = [], [[], [], []]
    for key, body, gold in payloads():
        calls = []
        for arm in range(3):
            def backend(history):
                expected = (OPENING if arm == 1 else "") + body
                assert history == (("user", expected),)
                g = generate([dict(role=role, content=text) for role, text in history])
                calls.append(g)
                return g["answer"]

            chat = Chat(backend)
            if arm == 1:
                answer = chat.send(OPENING + body)
            else:
                answer = chat.send_task(body, opening=OPENING if arm == 2 else "")
            shown = (OPENING if arm else "") + body
            assert chat.display == [("user", shown), ("assistant", answer)]
            assert len(calls) == arm + 1
            traces[arm].append([calls[-1]["prompt_ids"], calls[-1]["new_ids"]])
        a, b, c = calls
        counts = [n for g in calls for n in (len(g["prompt_ids"]), len(g["new_ids"]))]
        rows.append([key, *counts, int(a["prompt_ids"] == c["prompt_ids"]),
                     int(a["new_ids"] == c["new_ids"]), int(a["answer"] == c["answer"]),
                     int(b["answer"] == c["answer"]),
                     "".join(str(int(g["answer"].strip() == gold)) for g in calls)])
    assert len(rows) == 12
    digest = [hashlib.sha256(json.dumps(t, separators=(",", ":")).encode()).hexdigest()
              for t in traces]
    result = dict(rows=rows, trace_sha256=digest,
                  totals=[sum(r[i] for r in rows) for i in range(1, 7)],
                  matches=[sum(r[i] for r in rows) for i in range(7, 11)],
                  correct=[sum(int(r[11][j]) for r in rows) for j in range(3)])
    if full:
        result["traces"] = traces
    return result
