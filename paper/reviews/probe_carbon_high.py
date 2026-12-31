"""Reproduce the Gemini Carbon HIGH review checks on 49c51d0, offline.

Run python3 -B paper/reviews/probe_carbon_high.py from the repository root.
No benchmark answers are regenerated, and no service is contacted.
"""
import json
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import check_history as audit
import courtesy

TYPO = "thank you so mach, I am really appreciated it."
UNSEEN = ("Thanks again. Your explanation helped.", "ありがとうございました。\n疑問が解けました。")


def read(name):
    return json.loads((ROOT / "data" / (name + ".json")).read_text(encoding="utf-8"))


def field_trial(rows):
    records = []
    for item, opening, body, closing, _ in rows:
        calls = []

        def record(req):
            calls.append(req)
            return "script"

        chat = courtesy.Chat(record)
        chat.send_parts(body, before=opening, after=closing)
        assert chat.display == [("user", opening + body + closing), ("assistant", "script")]
        assert calls == [(("user", body),)]
        assert chat.model == calls[0] + (("assistant", "script"),)
        records.append((item, chat.display, calls, chat.model))
    return records


def standalone(text, complete=True, mode="ack"):
    calls = []

    def record(req):
        calls.append(req)
        return "script"

    chat = courtesy.Chat(record)
    chat.send(text, mode=mode, complete=complete)
    assert chat.display[0] == ("user", text)
    if calls:
        assert calls == [(("user", text),)]
    else:
        assert chat.model == ()
    return len(calls)


def routing():
    rows = read("expressions") + read("reasoning")
    assert len(rows) == 18
    before = field_trial(rows)
    assert any(TYPO in x + y for _, x, _, y, _ in rows)
    assert any(TYPO in b and target == "mach" for _, _, b, _, target in rows)
    assert standalone(TYPO) == 0
    assert standalone(TYPO, complete=False) == standalone(TYPO, mode="literal") == 1
    assert TYPO.casefold() in courtesy._LONG_ACK
    with patch.object(courtesy, "_LONG_ACK", courtesy._LONG_ACK - {TYPO.casefold()}):
        assert standalone(TYPO) == 1
        assert field_trial(rows) == before
    print("Typo entry removed in memory: 18/18 field traces unchanged, standalone calls 0 -> 1")
    for text in UNSEEN:
        assert standalone(text) == 1
        field_trial([("novel", "", "Return X.", text, "X")])
    print("Two unseen standalone messages forwarded. As local suffixes both sent only the body.")


def stale():
    # Stop after four tasks, then repeat with the fixed follow-up. Compare
    # only displayed exchanges and actual calls in the black-box checks.
    replies = tuple(map(str, range(1, 6)))
    counts = []
    for steps, columns in ((4, 2), (5, 2), (4, 3), (5, 3)):
        matches = 0
        for path in audit.PATHS:
            expected = audit.reference(path, replies)
            seen = audit.observe("stale", path, replies)
            checks = [next(expected)[:columns] == next(seen)[:columns] for _ in range(steps)]
            matches += all(checks)
        counts.append(matches)
    assert counts == [9, 3, 3, 3], counts
    print("Stale control, passing paths / 81: D,R 9 -> 3. D,R,H 3 -> 3.")


def previous_reply():
    # Demonstrates what the service can see, without predicting an LLM response.
    calls = []

    def backend(req):
        calls.append(req)
        return "X" if len(calls) == 1 else "script"

    chat = courtesy.Chat(backend)
    chat.send("Return X.")
    chat.send("Thank you.", mode="ack", complete=True)
    assert len(calls) == 1
    last_visible = chat.display[-1]
    chat.send("Quote your last reply.")
    last_sent = calls[-1][-2]
    assert last_visible == ("assistant", "You're welcome.")
    assert last_sent == ("assistant", "X")
    print("Latest assistant turn before quote request: display = You're welcome. / model = X")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    routing()
    stale()
    previous_reply()
