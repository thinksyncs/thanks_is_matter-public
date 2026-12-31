"""Editorial check of the terminal output boundary in Table 9. Offline."""
from itertools import product
from pathlib import Path
import sys
import json
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
# These controls characterize the reviewed 24-page edition.
sys.path.insert(0, str(Path(__file__).resolve().parent / "reviewed"))
from check_choice import CLOSINGS, TASKS, FOLLOW_UP
from courtesy import Chat
from choice_cli import run
import test_choice_cli as published


def exercise(extra):
    # Observe every write exposed by the terminal's output callback. Preserve
    # the published harness, including its own choice and request assertions.
    options = (("", "omitted"),) + tuple(product(CLOSINGS[1:], ("local", "literal")))
    case = published.ChoiceClientTests("test_all_625_paths")
    passed = exact = total = 0

    for path in product(options, repeat=len(TASKS)):
        actual, expected = [], []
        for n, (body, (closing, route)) in enumerate(
                zip(TASKS + (FOLLOW_UP,), path + (("", "omitted"),), strict=True), 1):
            expected.extend([f"You [{route}] " + json.dumps(body + closing, ensure_ascii=False),
                             "Reply " + json.dumps(str(n))])

        def instrument(chat, read, write):
            def output(line):
                if line.startswith("You [") and extra:
                    bogus = 'You [literal] "I never selected this."'
                    actual.append(bogus)
                    write(bogus)
                if line.startswith(("You ", "Reply ")):
                    actual.append(line)
                write(line)
            run(chat, read, output)

        with patch.object(published, "run", instrument):
            errors = case.exercise(Chat, path)
        total += 1
        passed += not errors
        exact += actual == expected
        assert len(actual) == (15 if extra else 10)

    return total, passed, exact


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    for extra in (False, True):
        row = exercise(extra)
        assert row == (625, 625, 0 if extra else 625)
        print("extra line", extra, "(paths, published checks passed, exact dialogue passed)", row)
