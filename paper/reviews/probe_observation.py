"""Post-review scope check for Section 6. Synthetic fixtures only.

Run python3 -B paper/reviews/probe_observation.py from the project root.
The simulated rendering step maps an in-memory transcript to text. This
does not exercise a browser, a model or a human participant.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import check_history as audit


def render(transcript, faulty):
    """Translate the stored messages to a synthetic output, one turn at a time."""
    if not faulty:
        return transcript
    rows = list(transcript)
    # Rotate just the four variable suffixes. Preserve the quoted task,
    # the fixed follow-up, all assistant replies and the recorded messages.
    for i, body in enumerate(audit.TASKS):
        if 2 * i >= len(rows):
            break
        role, value = rows[2 * i]
        assert role == "user" and value.startswith(body)
        j = audit.CLOSINGS.index(value[len(body):])
        rows[2 * i] = (role, body + audit.CLOSINGS[(j + 1) % 3])
    return tuple(rows)


def check(fault, selected, replies):
    # The independent test driver knows the original synthetic selection.
    # The adapter's audit only knows what was recorded at its input.
    recorded = audit.cycle(selected) if fault == "before_record" else selected
    policy = "cycle" if fault == "after_record" else "declared"
    actual = tuple(audit.observe(policy, recorded, replies))
    expected = tuple(audit.reference(recorded, replies))
    original = tuple(audit.reference(selected, replies))
    assert len(actual) == len(original) == 5
    assert all(a[1:] == o[1:] for a, o in zip(actual, original, strict=True))
    views = [render(a[0], fault == "render") for a in actual]
    matches = all(v == o[0] for v, o in zip(views, original, strict=True))
    for i in range(4):
        assert (views[-1][2*i] == original[-1][0][2*i]) == (fault == "none")
    return actual == expected, matches


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    replies = ("1", "2", "3", "4", "5")
    assert len(audit.PATHS) == 81
    for defect, expected in (("none", (81, 81)), ("before_record", (81, 0)),
                             ("after_record", (0, 0)), ("render", (81, 0))):
        outcomes = [check(defect, p, replies) for p in audit.PATHS]
        counts = tuple(map(sum, zip(*outcomes, strict=True)))
        assert counts == expected, (defect, counts)
        print(defect, "internal passes", counts[0], "end-to-end passes", counts[1])


if __name__ == "__main__":
    main()
