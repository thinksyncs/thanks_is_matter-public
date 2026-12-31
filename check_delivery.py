"""Section 6: distinguish omission, local wording and literal transmission.

Run python3 -B check_delivery.py. The input choices and backend are synthetic.
The path alphabet is 0, L1, L2, T1, T2, encoded 0, 1, 2, 3, 4.
The four faults below are test controls. They never modify courtesy.Chat.
"""
from itertools import product
import json

from check_choice import CLOSINGS, FOLLOW_UP, TASKS
from courtesy import Chat

N = len(TASKS)
PATHS = tuple(product(range(5), repeat=N))
ANCHORS = tuple(product((0, 3, 4), repeat=N))


def classes(path):
    # Independent specification of which text belongs in each view.
    words = tuple((0, 1, 2, 1, 2)[c] for c in path)
    sent = tuple((0, 0, 0, 1, 2)[c] for c in path)
    return words, sent


def oracle(path):
    """Build both expected sequences of snapshots directly from the fixture."""
    words, sent = classes(path)
    display, history, calls = (), (), ()
    d, b = [], []
    for i, body in enumerate(TASKS + (FOLLOW_UP,)):
        reply = ("assistant", str(i + 1))
        shown = body + CLOSINGS[(words + (0,))[i]]
        task = body + CLOSINGS[(sent + (0,))[i]]
        display += (("user", shown), reply)
        request = history + (("user", task),)
        calls += (request,)
        history = request + (reply,)
        d.append(display)
        b.append((calls, history))
    return tuple(d), tuple(b)


def observe(path, fault):
    calls, d, b = [], [], []

    def backend(request):
        calls.append(request)
        return str(len(calls))

    chat = Chat(backend)
    for i, (body, c) in enumerate(zip(TASKS + (FOLLOW_UP,), path + (0,), strict=True)):
        local = c in (1, 2)
        literal = c in (3, 4)
        closing = CLOSINGS[c - 2 if literal else c]
        if fault == "hide_local" and local:
            closing = ""
        if fault == "keep_all_local":
            literal = False
        if fault == "send_all":
            literal = True
        if fault == "after_literal" and local and i and path[i - 1] in (3, 4):
            literal = True
        # Inject faults in the declaration. The adapter owns the routing.
        route = "literal" if literal or not closing else "local"
        plan = chat.preview(body, closing=closing, destination=route)
        chat.confirm(plan)
        assert plan.request == calls[-1]
        receipt = chat.receipts[-1]
        assert (receipt.turn, receipt.closing, receipt.destination) == (i + 1, closing, route)
        d.append(tuple(chat.display))
        b.append((tuple(calls), chat.model))
    return tuple(d), tuple(b)


def parent(path, view):
    """Replace the first local choice with the same literal text or omission."""
    i = next(i for i, c in enumerate(path) if c in (1, 2))
    change = path[i] + 2 if view == 0 else 0
    return path[:i] + (change,) + path[i + 1:]


def links(view):
    edges = {}
    for p in PATHS:
        q = p
        while q not in ANCHORS:
            r = parent(q, view)
            assert classes(q)[view] == classes(r)[view]
            assert sum(x in (1, 2) for x in r) + 1 == sum(x in (1, 2) for x in q)
            edges[q] = r
            q = r
        assert classes(p)[view] == classes(q)[view]
    return edges


def check():
    assert N == 4 and len(CLOSINGS) == 3 and len(set(CLOSINGS)) == 3
    assert len(set(map(classes, PATHS))) == len(PATHS) == 625
    for v in (0, 1):
        assert len({classes(p)[v] for p in ANCHORS}) == len(ANCHORS) == 81
    edges = [links(0), links(1)]
    assert all(len(e) == 544 for e in edges)
    expected = {p: oracle(p) for p in PATHS}
    for v in (0, 1):
        assert len({t[v] for t in expected.values()}) == 81
    rows = {}
    for fault in ("none", "keep_all_local", "send_all", "hide_local", "after_literal"):
        # Run each path once. Reuse the same immutable snapshots for every check.
        traces = {p: observe(p, fault) for p in PATHS}
        failed = sum(traces[p] != expected[p] for p in ANCHORS)
        bad = [sum(traces[p][v] != traces[q][v] for p, q in e.items())
               for v, e in enumerate(edges)]
        # Separate full enumeration to cross-check the reference-and-link test.
        wrong = {p for p in PATHS if traces[p] != expected[p]}
        assert (failed == 0 and bad == [0, 0]) == (not wrong)
        if fault == "after_literal":
            pairs = {(3, 1), (3, 2), (4, 1), (4, 2)}
            assert wrong == {p for p in PATHS if pairs.intersection(zip(p, p[1:]))}
            assert not wrong.intersection(ANCHORS)
            assert not wrong.intersection(product(range(3), repeat=N))
        rows[fault] = dict(failed_anchors=failed, failed_display_links=bad[0],
                           failed_backend_links=bad[1], incorrect_paths=len(wrong))
    assert tuple(rows["none"].values()) == (0, 0, 0, 0)
    assert tuple(rows["keep_all_local"].values()) == (80, 0, 0, 544)
    assert tuple(rows["send_all"].values()) == (0, 0, 544, 544)
    assert tuple(rows["hide_local"].values()) == (0, 544, 0, 544)
    # Three possible positions of the adjacent (literal, local) pair.
    # Only the first and third positions can both occur in four turns.
    assert 3 * 4 * 25 - 16 == 284
    assert tuple(rows["after_literal"].values()) == (0, 0, 196, 284)
    return dict(variable_turns=N, paths=len(PATHS), anchors=len(ANCHORS),
                links_per_view=len(edges[0]), policies=rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    print(json.dumps(check(), indent=2))
