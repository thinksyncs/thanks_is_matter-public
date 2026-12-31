"""Third-round editorial control for Section 6.4, Python >=3.10, no services.

Use the published test unchanged. A test-only adapter removes the call
number immediately after the fixture returns. On these string replies
this is equivalent to removing it after the string type check.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
# These controls characterize the reviewed 24-page edition.
sys.path.insert(0, str(Path(__file__).resolve().parent / "reviewed"))
from check_choice import CLOSINGS, TASKS, FOLLOW_UP
from courtesy import Chat
import test_confirmation


class LoseCallNumber(Chat):
    def __init__(self, backend):
        def receive(request):
            reply = backend(request)
            return reply.rsplit(":", 1)[-1]
        super().__init__(receive)


def original_test(adapter):
    name = "test_reply_length_is_outside_the_transcript_premise"
    suite = test_confirmation.ConfirmationTests(name)
    with patch.object(test_confirmation, "Chat", adapter):
        result = suite.run()
    if not result.wasSuccessful() or result.testsRun != 1 or result.skipped:
        raise AssertionError((result.errors, result.failures, result.skipped))
    return "PASS"


def check_path(adapter, path):
    calls, answers = [], []
    def answer(request):
        calls.append(request)
        raw = f"{len(calls)}:{len(request[-1][1])}"
        answers.append(raw)
        return raw

    chat = adapter(answer)
    display = history = ()
    first = {}
    for turn, (body, choice) in enumerate(
            zip(TASKS + (FOLLOW_UP,), path + (0,), strict=True), 1):
        suffix = CLOSINGS[(0, 1, 2, 1, 2)[choice]]
        sent = CLOSINGS[(0, 0, 0, 1, 2)[choice]]
        route = "local" if choice in (1, 2) else "literal"
        expected = history + (("user", body + sent),)
        plan = chat.preview(body, closing=suffix, destination=route)
        returned = chat.confirm(plan)
        assert len(calls) == len(answers) == turn
        raw = answers[-1]
        history = expected + (("assistant", raw),)
        display += (("user", body + suffix), ("assistant", raw))
        for key, ok in (
            ("return", returned == raw),
            ("transcript", chat.transcript == display),
            ("history", chat.model == history),
            ("request", calls[-1] == expected),
            ("preview_vs_request", plan.request == calls[-1]),
        ):
            if not ok:
                first.setdefault(key, turn)
    return first


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    for adapter in (Chat, LoseCallNumber):
        legacy = original_test(adapter)
        rows = [check_path(adapter, p) for p in product(range(5), repeat=4)]
        first = Counter(tuple(sorted(row.items())) for row in rows)
        expected = {} if adapter is Chat else {
            "return": 1, "transcript": 1, "history": 1, "request": 2,
        }
        assert first == {tuple(sorted(expected.items())): 625}
        print(adapter.__name__, "old variable-reply test", legacy,
              "paths", len(rows), "first mismatches", dict(next(iter(first))))


if __name__ == "__main__":
    main()
