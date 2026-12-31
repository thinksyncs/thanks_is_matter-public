"""Single-input evaluation. The agent observes only the text on each send."""
from itertools import product
from pathlib import Path
import json
from natural import Assistant, RULES, route

CASES = json.loads((Path(__file__).parent / "data/natural_cases.json").read_text(encoding="utf8"))


def run(texts):
    calls, replies = [], []
    def backend(request):
        calls.append(request)
        raw = f"{len(calls)}:{len(request[-1][1])}"
        replies.append(raw)
        return raw

    app = Assistant(backend)
    frames = []
    for text in texts:
        result = app.send(text)
        assert app.transcript[-2:] == (("user", text), ("assistant", result))
        frames.append((app.transcript, app.model, tuple(calls), tuple(replies)))
    return frames


def compare(raw, expected):
    frames = run([raw, "1+2"])
    first = (("user", expected),)
    reply = "1:" + str(len(expected))
    history = first + (("assistant", reply),)
    follow = history + (("user", "1+2"),)
    final = follow + (("assistant", "2:3"),)
    assert frames[0] == ((("user", raw), ("assistant", reply)), history, (first,), (reply,))
    assert frames[1] == (frames[0][0] + (("user", "1+2"), ("assistant", "2:3")),
                         final, (first, follow), (reply, "2:3"))
    return [frame[1:] for frame in frames]


def audit():
    assert len(CASES["supported"]) == 12 and len(CASES["uncovered"]) == 6
    assert len(CASES["literal"]) == 12
    inputs = set()
    for (body, _, _), left, right in product(CASES["supported"], RULES["prefixes"], RULES["suffixes"]):
        raw = left + body + right
        assert raw not in inputs
        inputs.add(raw)
        assert route(raw, False).kind == "task"
        assert compare(raw, body) == compare(body, body)
    assert len(inputs) == 1080

    for body, authored, _ in CASES["supported"]:
        assert authored in inputs and authored != body
        assert compare(authored, body) == compare(body, body)
    for body, authored, _ in CASES["uncovered"]:
        assert route(authored, False).kind == "literal"
        trial, ref = compare(authored, authored), compare(body, body)
        assert trial[0][1][0] != ref[0][1][0] and trial[1][1][-1] != ref[1][1][-1]
    for message in CASES["literal"]:
        assert route(message, False).kind == route(message, True).kind == "literal"
        compare(message, message)

    for thanks in RULES["ack"]:
        compare(thanks, thanks)  # Cold start, no completed work.
        first, local, follow = run(["7+5", thanks, "1+2"])
        plain = run(["7+5", "1+2"])
        assert first[1:] == local[1:] == plain[0][1:]
        assert len(local[0]) == 4 and local[0][-2] == ("user", thanks)
        assert follow[1:] == plain[1][1:]

    # Duplicate the *same* observation with two conflicting hidden intentions.
    # Neither implementation sees these labels, nor can both be satisfied.
    hits = {"task_assistant": 0, "literal_relay": 0}
    for body, authored, _ in CASES["supported"]:
        request = run([authored])[0][2][0]
        for target in (body, authored):
            hits["task_assistant"] += int(request == (("user", target),))
            hits["literal_relay"] += int(authored == target)
    assert set(hits.values()) == {12}
    return dict(prefixes=len(RULES["prefixes"]), suffixes=len(RULES["suffixes"]),
                distinct_inputs=len(inputs), decorated_inputs=len(inputs) - 12,
                matched_backend_through_followup=len(inputs),
                acknowledgments_no_extra_call=len(RULES["ack"]),
                cold_start_literal=len(RULES["ack"]), protected_literal=len(CASES["literal"]),
                uncovered_sent_full=len(CASES["uncovered"]), uncovered_followup_differences=6,
                balanced_hidden_intentions=dict(trials=24, correct=hits))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use assertions")
    print(json.dumps(audit(), indent=2))
