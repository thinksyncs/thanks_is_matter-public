"""Editorial checks of Proposition 3. No imports of the published oracle.

Run from the repository root with Python 3.10+. This uses observe() for the
system and injected policies only. The fixture, script and declarations have
the meanings specified in the paper. Each observation is captured once.
"""
from itertools import product
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from check_choice import CLOSINGS, TASKS, FOLLOW_UP
from check_delivery import observe


def project(path, display):
    # Use the label of the no-local path representing each intended view.
    if display:
        return tuple(x + 2 if x in (1, 2) else x for x in path)
    return tuple(0 if x in (1, 2) else x for x in path)


def graph(n):
    """Check the triangular form and count distinct paths realizing each edge."""
    edges = [(project(p, True), project(p, False)) for p in product(range(5), repeat=n)]
    assert len(set(edges)) == len(edges) == 5 ** n
    words, delivery = (set(side) for side in zip(*edges))
    assert words == delivery and len(words) == 3 ** n
    order = sorted(words, key=lambda p: (n - p.count(0), p))
    index = {p: i for i, p in enumerate(order)}
    assert all(index[a] >= index[b] for a, b in edges)
    assert {a for a, b in edges if a == b} == words
    return tuple(order)


def reference(p):
    """A direct reference on a path with no local choices, built once."""
    assert not set(p).intersection((1, 2))
    shown, backend, messages, calls = [], [], (), ()
    for j, (body, x) in enumerate(zip(TASKS + (FOLLOW_UP,), p + (0,), strict=True), 1):
        suffix = "" if not x else CLOSINGS[x - 2]
        request = messages + (("user", body + suffix),)
        calls += (request,)
        messages = request + (("assistant", str(j)),)
        shown.append(messages)
        backend.append((calls, messages))
    return tuple(shown), tuple(backend)


def links(paths, view):
    edges = []
    for p in paths:
        i = next((i for i, x in enumerate(p) if x in (1, 2)), None)
        if i is not None:
            replacement = 0 if view else p[i] + 2
            q = p[:i] + (replacement,) + p[i + 1:]
            assert project(p, view == 0) == project(q, view == 0)
            edges.append((p, q))
    return edges


def corrupt_final_history(trace):
    display, backend = trace
    calls, history = backend[-1]
    assert history[-1] == ("assistant", "5")
    bad = history[:-1] + (("assistant", "1"),)
    return display, backend[:-1] + ((calls, bad),)


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    for n in range(1, 5):
        anchors = graph(n)
        print("triangular graph", n, "paths", 5**n, "diagonal", len(anchors))
    assert len(TASKS) == 4 and len(set(CLOSINGS)) == 3
    paths = tuple(product(range(5), repeat=4))
    refs = {p: reference(p) for p in anchors}
    assert len(refs) == 81
    for v in (0, 1):
        assert len({r[v] for r in refs.values()}) == 81
    edges = [links(paths, v) for v in (0, 1)]
    assert [len(e) for e in edges] == [544, 544]
    archived = json.loads((ROOT / "data/delivery_audit.json").read_text(encoding="utf-8"))
    blank = (0, 0, 0, 0)
    for fault in (*archived["policies"], "unanchored"):
        policy = "none" if fault == "unanchored" else fault
        traces = {p: observe(p, policy) for p in paths}
        if fault == "unanchored":
            # Give every member of one backend class the same wrong final
            # history. Earlier snapshots and all requests remain unchanged.
            for p in paths:
                if project(p, False) == blank:
                    traces[p] = corrupt_final_history(traces[p])
        failed = {p for p in anchors if traces[p] != refs[p]}
        broken = [sum(traces[p][v] != traces[q][v] for p, q in pairs)
                  for v, pairs in enumerate(edges)]
        # A competing baseline. Reuse the two directly specified records
        # separately, instead of comparing observations to their parents.
        bad = {p for p, (d, b) in traces.items()
               if (d, b) != (refs[project(p, True)][0], refs[project(p, False)][1])}
        row = (len(failed), *broken, len(bad))
        if fault == "unanchored":
            assert failed == {blank} and row == (1, 0, 0, 81)
            assert all(traces[p] == refs[p] for p in anchors if p != blank)
        else:
            expected = archived["policies"][fault]
            keys = ("failed_anchors", "failed_display_links",
                    "failed_backend_links", "incorrect_paths")
            assert row == tuple(expected[k] for k in keys)
        print(fault, row)


if __name__ == "__main__":
    main()
