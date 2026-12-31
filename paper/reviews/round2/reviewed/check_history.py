"""Reproduce Section 6 with synthetic inputs and a scripted backend.

Run python3 -B check_history.py. The test doubles below are intentional
faults. They do not change courtesy.Chat. No user or service data is read.
"""
from collections import Counter
from fractions import Fraction
import json

from check_choice import CLOSINGS, FOLLOW_UP, PATHS, TASKS
from courtesy import Chat

BODIES = TASKS + (FOLLOW_UP,)


class ReuseDisplay(Chat):
    def _deliver(self, d):
        self.model = tuple(self.display)
        return super()._deliver(d)


class StaleReply(Chat):
    def _deliver(self, d):
        answer = super()._deliver(d)
        if d.shown != d.prompt:
            self.model = self.model[:-1] + (self.model[1],)
        return answer


class NoCall(Chat):
    """Give the display the strongest possible advantage: know the script."""
    def _deliver(self, d):
        answer = self.script[len(self.display) // 2]
        self.display.extend((("user", d.shown), ("assistant", answer)))
        return answer


def cycle(path):
    return tuple((c + 1) % len(CLOSINGS) for c in path)


def reference(path, replies):
    # Construct expected prefixes independently of the mediator's decisions.
    shown, calls, history = (), (), ()
    for task, c, answer in zip(BODIES, path + (0,), replies):
        assistant = ("assistant", answer)
        shown += (("user", task + CLOSINGS[c]), assistant)
        req = history + (("user", task),)
        calls += (req,)
        history = req + (assistant,)
        yield shown, calls, history


def observe(name, path, replies):
    calls = []

    def backend(request):
        calls.append(request)
        return replies[len(calls) - 1]

    adapter = {"reuse_display": ReuseDisplay, "stale": StaleReply,
               "no_call": NoCall}.get(name, Chat)
    chat = adapter(backend)
    if name == "no_call":
        chat.script = replies
    supplied = {"suppress": (0,) * len(path), "automatic": (1,) * len(path),
                "cycle": cycle(path)}.get(name, path)
    for i, task in enumerate(BODIES):
        if i == len(path):
            chat.send(task)
        else:
            chat.send_parts(task, after=CLOSINGS[supplied[i]])
        yield tuple(chat.display), tuple(calls), chat.model


def score(name, replies):
    distribution, observed = Counter(), Counter()
    display = requests = history = all_three = current = 0
    for path in PATHS:
        target = tuple(reference(path, replies))
        seen = tuple(observe(name, path, replies))
        checks = [all(x[k] == y[k] for x, y in zip(target, seen, strict=True))
                  for k in range(3)]
        display += checks[0]
        requests += checks[1]
        history += checks[2]
        all_three += all(checks)
        current += tuple(r[-1] for r in seen[-1][1]) == tuple(("user", s) for s in BODIES)
        distribution[target[-1][:2]] += 1
        observed[seen[-1][:2]] += 1
    return dict(display=display, requests=requests, history=history,
                all_three=all_three, current_body=current,
                same_unpaired_multiset=distribution == observed)


def weighted_check(replies):
    # Compute the distance on the actual unpaired observations and compare
    # with the orbit formula. All probabilities and distances are exact.
    orbits = {frozenset((p, cycle(p), cycle(cycle(p)))) for p in PATHS}
    assert len(orbits) == 27 and all(len(o) == 3 for o in orbits)
    results = {}
    for label, weights in (
        ("uniform", {p: 1 for p in PATHS}),
        ("one_orbit", {p: int(len(set(p)) == 1) for p in PATHS}),
        ("skew", {p: 2 if p[0] == 0 else 1 for p in PATHS}),
    ):
        left, right = Counter(), Counter()
        for p, w in weights.items():
            left[tuple(observe("declared", p, replies))[-1][:2]] += w
            right[tuple(observe("cycle", p, replies))[-1][:2]] += w
        distance = Fraction(sum(abs(left[v] - right[v]) for v in left.keys() | right.keys()),
                            2 * sum(weights.values()))
        ranges = sum(max(weights[p] for p in o) - min(weights[p] for p in o)
                     for o in orbits)
        assert distance == Fraction(ranges, sum(weights.values()))
        results[label] = str(distance)
    assert results == {"uniform": "0", "one_orbit": "0", "skew": "1/4"}
    return results


def check():
    expected = {
        "declared": (81, 81, 81, 81, 81, True),
        "suppress": (1, 81, 81, 1, 81, False),
        "automatic": (1, 81, 81, 1, 81, False),
        "cycle": (0, 81, 81, 0, 81, True),
        "reuse_display": (81, 1, 1, 1, 81, False),
        "no_call": (81, 0, 0, 0, 0, False),
        "stale": (81, 3, 3, 3, 81, False),
    }
    indexed = tuple(str(i + 1) for i in range(len(BODIES)))
    fixed = ("recorded",) * len(BODIES)
    rows = {name: score(name, indexed) for name in expected}
    for name, row in rows.items():
        assert tuple(row.values()) == expected[name], (name, row)
    controls = {name: score(name, fixed) for name in ("declared", "stale")}
    assert controls["declared"] == controls["stale"] == rows["declared"]
    return {"paths_per_policy": len(PATHS), "tasks_including_follow_up": len(BODIES),
            "indexed": rows, "constant": controls, "cycle_total_variation": weighted_check(indexed)}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
