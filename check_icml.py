"""Run python3 -B check_icml.py. Synthetic decisions and a recording backend."""
from itertools import combinations, product
import json
from math import prod

from natural import Assistant


# Action 0 is no call. Actions 1 and 2 are distinct requests even when tied.
OPTIONS = [set(s) for n in (1, 2, 3) for s in combinations(range(3), n)]


def components(nodes, edges):
    groups = [{i} for i in nodes]
    for i, j in edges:
        left, right = (next(g for g in groups if k in g) for k in (i, j))
        if left != right:
            left.update(right)
            groups.remove(right)
    return groups


def count(obs, links, allowed, cost, caps):
    """Intersect on exact equality first, then count choices per common length."""
    exact = [(i, j) for i, j in combinations(range(len(obs)), 2) if obs[i] == obs[j]]
    exact.extend(pair for pair, kind in links.items() if kind == "E")
    blocks = components(range(len(obs)), exact)
    owner = {i: b for b, group in enumerate(blocks) for i in group}
    lengths = [(owner[i], owner[j]) for (i, j), k in links.items() if k == "L"]
    choices = [set.intersection(*({a for a in allowed[i] if cost[a] <= caps[i]}
                                  for i in group)) for group in blocks]
    return prod(sum(prod(sum(cost[a] == length for a in choices[b]) for b in group)
                    for length in set(cost))
                for group in components(range(len(blocks)), lengths))


def enumerate_policies(obs, links, allowed, cost, caps):
    """Assign one action to each distinct observation without using components."""
    keys = sorted(set(obs))
    total = 0
    for policy in product(range(3), repeat=len(keys)):
        table = dict(zip(keys, policy))
        a = [table[o] for o in obs]
        if any(x not in allowed[i] or cost[x] > caps[i] for i, x in enumerate(a)):
            continue
        if all(k == "-" or (a[i] == a[j] if k == "E" else cost[a[i]] == cost[a[j]])
               for (i, j), k in links.items()):
            total += 1
    return total


def graphs():
    # Two singleton permissions give a minimal separation. Equal lengths do
    # not resolve conflicting obligations on one indistinguishable input.
    tied = (0, 1, 1)
    # A missing pair still forces the same action on identical observations.
    sparse = ('00', {}, [{1}, {2}], tied, (1, 1))
    assert count(*sparse) == enumerate_policies(*sparse) == 0
    for obs, link, expected in [("01", "L", 1), ("01", "E", 0), ("00", "L", 0)]:
        assert count(obs, {(0, 1): link}, [{1}, {2}], tied, (1, 1)) == expected
    assert count("0", {}, [{2}], (0, 1, 2), (1,)) == 0  # cap alone can fail
    results = []
    for cost, caps in product((tied, (0, 1, 2)), ((2, 2, 2), (0, 1, 2))):
        checked = feasible = policies = 0
        for obs in ("000", "001", "010", "011", "012"):
            for kinds in product("-EL", repeat=3):
                links = dict(zip(combinations(range(3), 2), kinds))
                for allowed in product(OPTIONS, repeat=3):
                    args = obs, links, allowed, cost, caps
                    n = count(*args)
                    assert n == enumerate_policies(*args), args
                    checked += 1
                    feasible += n > 0
                    policies += n
        assert checked == 5 * 27 * 7**3
        results.append(dict(cost=cost, caps=caps, checked=checked,
                            feasible=feasible, policies=policies))
    return results


def delivery():
    # External targets: deliver source text in translation mode. A successful
    # backend reply can still ask for data. This service consumes it locally.
    start = "Translate my next message into Japanese."
    prompt = "Send the source text."
    quote = "Quote your last reply."
    local = "You're welcome."
    calls = []

    def backend(req):
        calls.append(req)
        return prompt if req[-1][1] == start else req[-2][1]

    app = Assistant(backend)
    assert app.send(start) == prompt and app.completed
    prior = (("user", start), ("assistant", prompt))
    assert app.send("Thank you.") == local
    assert calls == [prior[:1]] and app.model == prior
    assert app.transcript == prior + (("user", "Thank you."), ("assistant", local))
    assert app.send(quote) == prompt
    assert calls == [prior[:1], prior + (("user", quote),)]
    assert app.model == calls[-1] + (("assistant", prompt),)

    # Fixed arithmetic target for every spelling. Each standalone closing
    # should add no call, each attached one should send just "7+5".
    body = "7+5"
    plain = (("user", body),)
    attached, standalone = [], []
    for word, mark in product(("Thanks", "Thank you"), (".", "!")):
        closing = word + mark
        requests = []

        def record(req):
            requests.append(req)
            return "12"

        app = Assistant(record)
        app.send(body)
        app.send(closing)
        if requests == [plain]:
            standalone.append(closing)
        else:
            assert requests == [plain, plain + (("assistant", "12"), ("user", closing))]
        for sep in (" ", "\n"):
            requests.clear()
            raw = body + sep + closing
            app = Assistant(record)
            app.send(raw)
            assert app.transcript[0] == ("user", raw)
            if requests == [plain]:
                attached.append(raw)
            else:
                assert requests == [(("user", raw),)]
    assert standalone == ["Thanks.", "Thank you."]
    assert attached == ["7+5 Thank you.", "7+5\nThank you."]
    return dict(pending_source_forwarded=False, visible_last_reply=local,
                backend_last_reply=prompt, attached_matched_of_8=attached,
                standalone_matched_of_4=standalone)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    print(json.dumps(dict(graphs=graphs(), delivery=delivery()), indent=2))
