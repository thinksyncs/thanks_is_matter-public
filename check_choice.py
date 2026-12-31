"""Can a transcript or a token counter tell who chose a closing?

Run python3 -B check_choice.py from the repository root. Synthetic fixtures
only. The system under test is Chat.send_parts. The four alternative policies
are deliberately faulty controls, not additional deployed chat products.
"""
from collections import Counter
from itertools import product
import json

from courtesy import Chat

TASKS = (
    "Return only the sum of 7 and 5.",
    "Double the last result.",
    "Copy the text in brackets without the brackets: [Thank you.]",
    "数字の3を返してください。",
)
CLOSINGS = ("", "\nThank you.", "\nとても助かりました。")
FOLLOW_UP = "Repeat the last task."
ANSWER = "recorded"
PATHS = tuple(product(range(len(CLOSINGS)), repeat=len(TASKS)))


def reference(bodies):
    """All request prefixes for a transcript with constant backend replies."""
    history = ()
    calls = []
    for body in bodies:
        request = history + (("user", body),)
        calls.append(request)
        history = request + (("assistant", ANSWER),)
    return tuple(calls)


def display_target(path):
    return tuple(x + CLOSINGS[c] for x, c in zip(TASKS, path)) + (FOLLOW_UP,)


def exercise(policy, path):
    calls = []

    def record(request):
        # Fault: rebuild *prior* turns from the visible transcript. The
        # current user body at the backend still passes an isolated check.
        if policy == "reuse_display":
            request = tuple(chat.display) + request[-1:]
        calls.append(request)
        return ANSWER

    chat = Chat(record)
    for task, choice in zip(TASKS, path):
        chosen = {
            "declared": choice,
            "suppress": 0,
            "automatic": 1,
            "cycle": (choice + 1) % len(CLOSINGS),
            "reuse_display": choice,
        }[policy]
        chat.send_parts(task, after=CLOSINGS[chosen])
    chat.send(FOLLOW_UP)
    return tuple(s for role, s in chat.display if role == "user"), tuple(calls)


def check():
    bodies = TASKS + (FOLLOW_UP,)
    plain = reference(bodies)
    expected = {p: display_target(p) for p in PATHS}
    distribution = Counter((d, plain) for d in expected.values())
    result = {}
    for policy in ("declared", "suppress", "automatic", "cycle", "reuse_display"):
        observations = Counter()
        display = trace = both = current_body = 0
        for p, target in expected.items():
            shown, calls = exercise(policy, p)
            observations[shown, calls] += 1
            display += shown == target
            trace += calls == plain
            both += shown == target and calls == plain
            current_body += tuple(r[-1] for r in calls) == tuple(r[-1] for r in plain)
        result[policy] = {
            "display": display, "trace": trace, "both": both,
            "current_body": current_body,
            "same_unpaired_multiset": observations == distribution,
        }

    n = len(PATHS)
    for p, values in {
        "declared": (n, n, n, n, True),
        "suppress": (1, n, 1, n, False),
        "automatic": (1, n, 1, n, False),
        "cycle": (0, n, 0, n, True),
        "reuse_display": (n, 1, 1, n, False),
    }.items():
        if tuple(result[p].values()) != values:
            raise AssertionError((p, result[p], values))
    return {"paths_per_policy": n, "calls_per_path": len(bodies), "policies": result}


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
