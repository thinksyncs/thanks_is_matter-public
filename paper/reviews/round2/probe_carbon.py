"""Post-review checks of the scope claims in the Carbon report.

These controls use the unchanged Chat methods and the exchange labels
from Section 6.3. No network, model or real interface is involved.
"""
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
# This probe documents the 21-page edition, including its type errors.
sys.path.insert(0, str(Path(__file__).resolve().parent / "reviewed"))
from check_choice import CLOSINGS, TASKS, FOLLOW_UP
from courtesy import Chat, project

PATHS = tuple(product(range(5), repeat=4))
TEXT = ("", *CLOSINGS[1:], *CLOSINGS[1:])


def run(path, *, reply="index", suffix=False):
    calls, shows, records = [], [], []

    def backend(req):
        calls.append(req)
        if reply == "length":
            return f"{len(calls)}:{len(req[-1][1])}"
        return str(len(calls))

    chat = Chat(backend)
    for code, body in zip(path + (0,), TASKS + (FOLLOW_UP,), strict=True):
        text = TEXT[code]
        if code in (1, 2):
            if suffix:
                chat.send(body + text, mode="suffix")
            else:
                chat.send_parts(body, after=text)
        else:
            chat.send(body + text)
        shows.append(tuple(chat.display))
        records.append((tuple(calls), chat.model))
    return tuple(shows), tuple(records)


def length_control():
    fixed = {p: run(p) for p in PATHS}
    varying = {p: run(p, reply="length") for p in PATHS}
    comparisons = full_mismatch = words_mismatch = backend_mismatch = indistinct = 0
    for p, (display, backend) in varying.items():
        i = next((i for i, c in enumerate(p) if c in (1, 2)), None)
        if i is None:
            continue
        literal = p[:i] + (p[i] + 2,) + p[i + 1:]
        omitted = p[:i] + (0,) + p[i + 1:]
        comparisons += 1
        full_mismatch += display != varying[literal][0]
        words_mismatch += any(a[::2] != b[::2] for a, b in
                              zip(display, varying[literal][0], strict=True))
        backend_mismatch += backend != varying[omitted][1]
        indistinct += fixed[p][0] == fixed[literal][0]
    row = comparisons, full_mismatch, words_mismatch, backend_mismatch, indistinct
    assert row == (544, 544, 0, 0, 544)
    print("pairs, full failures, user failures, backend failures, fixed-reply display ties", row)


def api_control():
    assert all(c.startswith("\n") for c in TEXT[1:])
    different = 0
    for p in PATHS:
        shown, backend = run(p)
        other_shown, other_backend = run(p, suffix=True)
        assert shown == other_shown
        assert (backend != other_backend) == any(c in (1, 2) for c in p)
        different += backend != other_backend
    assert different == 544
    print("paths with a different backend when using suffix templates", different)
    for sep in ("\n", "\r", "`"):
        text = "Calculate" + sep + "1+1. Thank you."
        assert project(text, mode="suffix").prompt == text
    assert project("Calculate 1+1. Thank you.", mode="suffix").prompt == "Calculate 1+1."
    for s in ("Thanks again.", "ありがとうございました。"):
        assert project(s, mode="ack", complete=True).prompt == s
    assert project("Thanks.", mode="ack", complete=True).prompt is None
    chat = Chat(lambda _: "ok")
    chat.send_parts("Do it.", after="ありがとうございました。")
    assert chat.display[0][1] == "Do it.ありがとうございました。"
    assert chat.model[0][1] == "Do it."
    try:
        chat.send_task(None)
    except AttributeError:
        print("non-string body (None) in send_task: AttributeError")
    else:
        raise AssertionError("unexpected result for an invalid body")


def pair_coverage():
    # Split an order-two de Bruijn walk into overlapping four-letter paths.
    pooled = [tuple(map(int, s)) for s in
              "0010 0203 3041 1121 1314 4223 3243 3344 4001".split()]
    # Every pair at every adjacent position. This need not cover a pair
    # of non-adjacent positions and makes no such claim.
    by_position = [(x, y, x, y) for x, y in product(range(5), repeat=2)]
    all_pairs = set(product(range(5), repeat=2))
    for suite in (pooled, by_position):
        pairs = [{p[i:i + 2] for p in suite} for i in range(3)]
        assert set.union(*pairs) == all_pairs
        print("paths, pooled pairs, pairs by adjacent position",
              len(suite), len(set.union(*pairs)), list(map(len, pairs)))
        if suite is pooled:
            assert len(suite) == 9 and all(len(v) < 25 for v in pairs)
        else:
            assert len(suite) == 25 and all(v == all_pairs for v in pairs)
    # A directed pair at turn 1 only. A pooled test can miss the fault.
    def triggers(p):
        return p[:2] == (3, 1)
    assert not any(map(triggers, pooled))
    assert sum(map(triggers, by_position)) == 1
    assert sum(map(triggers, PATHS)) == 25
    print("starts with (3,1), pooled, by position, exhaustive", 0, 1, 25)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    length_control()
    api_control()
    pair_coverage()
