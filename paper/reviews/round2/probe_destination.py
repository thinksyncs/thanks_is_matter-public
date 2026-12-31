"""Post-review destination control suggested by Astra. Synthetic, no model calls.

A speaker's original selection is fixed outside the recorder. We change only
the route of nonempty closings. The recorded words, scripted replies and the
task bodies never change. The after-recording control checks sensitivity.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from check_choice import CLOSINGS, TASKS, FOLLOW_UP
from courtesy import Chat

# An independent declaration is a (wording, deliver) pair. No use of the
# integer routing table, reference builder or fault code in check_delivery.
CHOICES = (("", False),) + tuple(
    (w, send) for w in CLOSINGS[1:] for send in (False, True)
)
BODIES = TASKS + (FOLLOW_UP,)
BLANK = ("", False)


def swap(path):
    return tuple((w, not send) if w else BLANK for w, send in path)


def expected(path):
    """Construct both records from the frozen declaration at every prefix."""
    transcript, requests, history = (), (), ()
    for j, (body, (words, send)) in enumerate(zip(BODIES, path + (BLANK,), strict=True), 1):
        answer = ("assistant", str(j))
        transcript += (("user", body + words), answer)
        task = body + words if send else body
        request = history + (("user", task),)
        requests += (request,)
        history = request + (answer,)
        yield transcript, requests, history


def observe(path, *, echo=False):
    calls = []

    def backend(request):
        calls.append(request)
        return request[-1][1] if echo else str(len(calls))

    chat = Chat(backend)
    for body, (w, send) in zip(BODIES, path + (BLANK,), strict=True):
        if w and not send:
            chat.send_parts(body, after=w)
        else:
            chat.send(body + w)
        yield tuple(chat.display), tuple(calls), chat.model


def audit(fault):
    counts = Counter()
    for original in product(CHOICES, repeat=len(TASKS)):
        recorded = swap(original) if fault == "before" else original
        routed = swap(recorded) if fault == "after" else recorded
        actual = tuple(observe(routed))
        target = tuple(expected(original))
        assert len(actual) == len(target) == 5 and len(actual[-1][1]) == 5
        internal = actual == tuple(expected(recorded))
        wording = all(a[0] == b[0] for a, b in zip(actual, target, strict=True))
        backend = all(a[1:] == b[1:] for a, b in zip(actual, target, strict=True))
        calls = actual[-1][1]
        leaked = withheld = False
        for i, (words, send) in enumerate(original):
            sent_body = calls[i][-1][1]
            assert sent_body in (TASKS[i], TASKS[i] + words)
            leaked |= bool(words and not send and sent_body == TASKS[i] + words)
            withheld |= bool(words and send and sent_body == TASKS[i])
        assert backend == (not leaked and not withheld)
        counts.update(paths=1, internal_pass=internal, wording_pass=wording,
                      original_backend_pass=backend, local_sent=leaked,
                      literal_withheld=withheld, both=leaked and withheld)
    return dict(counts)


def echo_check():
    """Leave the adapter intact and deliberately relax the fixed-reply premise."""
    traces = {p: tuple(observe(p, echo=True)) for p in product(CHOICES, repeat=4)}
    pairs = transcript_failures = user_failures = backend_failures = 0
    for p, actual in traces.items():
        i = next((j for j, (w, send) in enumerate(p) if w and not send), None)
        if i is None:
            continue
        literal = traces[p[:i] + ((p[i][0], True),) + p[i + 1:]]
        omitted = traces[p[:i] + (BLANK,) + p[i + 1:]]
        pairs += 1
        transcript_failures += any(a[0] != b[0] for a, b in zip(actual, literal, strict=True))
        user_failures += any(a[0][::2] != b[0][::2] for a, b in zip(actual, literal, strict=True))
        backend_failures += any(a[1:] != b[1:] for a, b in zip(actual, omitted, strict=True))
    return pairs, transcript_failures, user_failures, backend_failures


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    assert len(CHOICES) == 5 and len(set(CLOSINGS)) == 3 and CLOSINGS[0] == ""
    for fault, row in (
        ("none", (625, 625, 625, 625, 0, 0, 0)),
        ("before", (625, 625, 625, 1, 544, 544, 464)),
        ("after", (625, 1, 625, 1, 544, 544, 464)),
    ):
        result = audit(fault)
        assert tuple(result.values()) == row, (fault, result)
        print(fault, result)
    echo = echo_check()
    assert echo == (544, 544, 0, 0)
    print("echo (pairs, transcript failures, user failures, backend failures)", echo)
