"""Additional reviewer checks on the Section 6 fixture at 49c51d0.

Run python3 -B paper/reviews/probe_49c51d0.py from the repository root.
Synthetic inputs only. No external models or stored customer data.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
from random import Random
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import check_history as audit
from courtesy import Chat


class CommitOnError(Chat):
    """A deliberately faulty adapter which commits the failed user message."""

    def _deliver(self, decision):
        try:
            return super()._deliver(decision)
        except TimeoutError:
            self.model += (("user", decision.prompt),)
            raise


def timeout_case(path, fail_at, adapter):
    attempts, shown, calls = [], [], []
    history = ()

    def backend(request):
        attempts.append(request)
        if len(attempts) == fail_at + 1:
            raise TimeoutError
        return str(len(attempts))

    chat = adapter(backend)
    for i, (body, choice) in enumerate(zip(audit.BODIES, path + (0,), strict=True)):
        req = history + (("user", body),)
        after = audit.CLOSINGS[choice]
        if i == fail_at:
            calls.append(req)
            try:
                chat.send_parts(body, after=after)
            except TimeoutError:
                pass
            else:
                raise AssertionError("missing timeout")
            assert (attempts, chat.display) == (calls, shown)
            if chat.model != history:
                return "changed history on error"

        calls.append(req)
        result = chat.send_parts(body, after=after)
        reply = ("assistant", str(len(calls)))
        assert result == reply[1]
        history = req + (reply,)
        shown.extend([("user", body + after), reply])
        assert (attempts, chat.display, chat.model) == (calls, shown, history)

        chat.send("Thank you.", mode="ack", complete=True)
        shown.extend([("user", "Thank you."), ("assistant", "You're welcome.")])
        assert (attempts, chat.display, chat.model) == (calls, shown, history)
    assert attempts[fail_at] == attempts[fail_at + 1] and len(attempts) == 6
    return "pass"


def rotate(path):
    return tuple((c + 1) % 3 for c in path)


def weights_check():
    rng = Random(20261231)
    paths = list(product(range(3), repeat=4))
    orbits = [(p, rotate(p), rotate(rotate(p))) for p in paths if p[0] == 0]
    replies = tuple(map(str, range(1, 6)))
    pairs = {
        key: {p: tuple(audit.observe(key, p, replies))[-1][:2] for p in paths}
        for key in ("declared", "cycle")
    }
    assert len(set(pairs["declared"].values())) == 81
    assert all(pairs["declared"][rotate(p)] == pairs["cycle"][p] for p in paths)
    for i in range(1000):
        w = {p: rng.randrange(20) for p in paths}
        if i % 2 == 0:
            for a, b, c in orbits:
                w[b] = w[c] = w[a]
        total = sum(w.values())
        left, right = Counter(), Counter()
        for p, count in w.items():
            left[pairs["declared"][p]] += count
            right[pairs["cycle"][p]] += count
        tv = Fraction(sum(abs(left[k] - right[k]) for k in set(left) | set(right)), 2 * total)
        expected = Fraction(sum(max(map(w.get, o)) - min(map(w.get, o)) for o in orbits), total)
        assert tv == expected
        assert (tv == 0) == all(w[a] == w[b] == w[c] for a, b, c in orbits)


def unpaired_observations():
    """Compare a fixed population with an unconstrained, shifted population."""
    paths = list(product(range(3), repeat=4))
    replies = tuple(map(str, range(1, 6)))
    weights = {p: 2 if p[0] == 0 else 1 for p in paths}
    shifted = {rotate(p): w for p, w in weights.items()}

    def observations(policy, w):
        counts = Counter()
        for p, mass in w.items():
            shown, requests, _ = tuple(audit.observe(policy, p, replies))[-1]
            counts[(shown, requests)] += mass
        assert sum(counts.values()) == 108
        return counts

    def distance(left, right):
        return Fraction(sum(abs(left[k] - right[k]) for k in set(left) | set(right)), 216)

    good = observations("declared", weights)
    wrong = observations("cycle", weights)
    alternate = observations("declared", shifted)
    assert distance(good, wrong) == Fraction(1, 4)
    assert wrong == alternate
    assert audit.score("cycle", replies)["display"] == 0
    print("TV at the same weights:", distance(good, wrong))
    print("TV after changing the faithful population:", distance(alternate, wrong))
    print("Cycle paths matching their declared displays: 0/81")


def boundary_check():
    """One ambiguity and one unambiguous two-field case."""
    def observe(before, after):
        calls = []

        def backend(request):
            calls.append(request)
            return "reply"

        chat = Chat(backend)
        chat.send_parts("X", before=before, after=after)
        return chat.display, calls, chat.model

    left = observe("X", "")
    right = observe("", "X")
    assert left == right
    assert left[0][0] == ("user", "XX")
    both = observe("please ", " Thank you.")
    assert both[0] == [("user", "please X Thank you."), ("assistant", "reply")]
    assert both[1:] == left[1:] == ([(("user", "X"),)], (("user", "X"), ("assistant", "reply")))
    print("Two local fields preserved. Symmetric field placement was indistinguishable.")


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    results = audit.check()
    assert results == json.loads((ROOT / "data/history_audit.json").read_text(encoding="utf-8"))
    print("Table 6 and controls match data/history_audit.json")
    unpaired_observations()
    boundary_check()
    weights_check()
    print("TV identity and zero-distance criterion verified for 1000 weight vectors")
    for adapter, expected in [(Chat, "pass"), (CommitOnError, "changed history on error")]:
        counts = Counter(timeout_case(p, i, adapter) for p in audit.PATHS for i in range(5))
        assert counts == {expected: 405}, counts
        print(adapter.__name__, dict(counts))


if __name__ == "__main__":
    main()
