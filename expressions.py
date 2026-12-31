"""Multilingual authored-text fixtures. No network access, no model calls."""
from pathlib import Path
import json
from courtesy import Chat

BATCH = ("Answer these six independent questions in order. Return only the six "
         "answers, one per line, without numbering or extra text.")


def cases(extended=False):
    name = "reasoning.json" if extended else "expressions.json"
    return json.loads((Path(__file__).resolve().parent / "data" /
                       name).read_text(encoding="utf-8"))


def message(row, arm):
    """Return (display user text, outbound user text) at the actual boundary."""
    _, before, body, after, _ = row
    requests = []
    chat = Chat(lambda history: requests.append(history) or "recorded")
    if arm in ("A", "R"):
        chat.send(body)
    elif arm == "B":
        chat.send(before + body + after)
    elif arm == "C":
        chat.send_parts(body, before=before, after=after)
    else:
        raise ValueError(arm)
    (request,) = requests
    ((role, text),) = request
    assert role == "user"
    return chat.display[0][1], text


def batch(rows, arm):
    """Build the two full versions of the six-question batch."""
    pairs = [message(row, arm) for row in rows]
    header = {6: BATCH, 12: BATCH.replace("six", "twelve")}[len(rows)]
    return tuple(header + "\n\n" + "\n\n".join(
        f"{i}. {s}" for i, s in enumerate(lines, 1)
    ) for lines in zip(*pairs))


def score(rows, answer):
    """Trim and discard empty lines, preserving order and literal punctuation."""
    values = [s.strip() for s in answer.splitlines() if s.strip()]
    if len(values) != len(rows):
        raise ValueError("unexpected number of nonempty answer lines")
    return [value == row[-1] for value, row in zip(values, rows)]


if __name__ == "__main__":
    import sys
    rows = cases("--extended" in sys.argv)
    for arm in "ABCR":
        display, outbound = batch(rows, arm)
        print(json.dumps(dict(arm=arm, display=display, outbound=outbound),
                         ensure_ascii=False))
    if "--tokens" in sys.argv:
        import tiktoken
        enc = tiktoken.get_encoding("o200k_base")
        for item in [*rows, None]:
            def ids(arm):
                raw = message(item, arm) if item else batch(rows, arm)
                return enc.encode(raw[1])
            a, b, c, r = map(ids, "ABCR")
            print(item[0] if item else "batch", len(a), len(b), len(c), len(r),
                  "A=C=R", a == c == r)
