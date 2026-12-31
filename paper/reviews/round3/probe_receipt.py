"""Third review. Isolate the receipt, the preview and the actual request.

Run from the repository root with Python 3.10+ and assertions enabled.
Only the synthetic clients below inject faults. No external side effects.
"""
from collections import Counter
from dataclasses import replace
from itertools import product
from pathlib import Path
import json
import sys
import traceback

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
# These controls characterize the reviewed 24-page edition.
sys.path.insert(0, str(Path(__file__).resolve().parent / "reviewed"))
from check_choice import CLOSINGS, TASKS, FOLLOW_UP
from courtesy import Chat
from choice_cli import run
from test_choice_cli import ChoiceClientTests, FlipBeforePreview


class FlipReceiptOnly(Chat):
    def confirm(self, plan):
        answer = super().confirm(plan)
        if plan.closing:
            receipt = self.receipts[-1]
            reverse = {"literal": "local", "local": "literal"}
            wrong = replace(receipt, destination=reverse[receipt.destination])
            self._receipts = self.receipts[:-1] + (wrong,)
        return answer


def independent(adapter, path):
    keys, expected = [], []
    prior = ()
    for i, (body, (closing, route)) in enumerate(
            zip(TASKS + (FOLLOW_UP,), path + (("", "omitted"),), strict=True), 1):
        keys.append(body)
        if closing:
            assert closing.startswith("\n")
            keys.extend([closing[1:], "y", route])
        else:
            keys.append("")
        keys.append("send")
        text = body + closing if route == "literal" else body
        request = prior + (("user", text),)
        prior = request + (("assistant", str(i)),)
        expected.append((route, closing, body + closing, request, prior))

    keys = iter(keys + [""])
    calls, output, previews = [], [], []
    errors = set()

    def read(prompt):
        key = next(keys)
        if key == "send":
            previews.append(tuple(output[-5:]))
        return key

    def backend(request):
        assert len(calls) + 1 == len(previews)
        calls.append(request)
        return str(len(calls))

    def write(line):
        output.append(line)
        if not line.startswith("Reply "):
            return
        i = len(calls) - 1
        route, closing, shown, request, history = expected[i]
        receipt = chat.receipts[i]
        assert receipt.turn == i + 1 and receipt.closing == closing
        receipt_label = receipt.destination if receipt.closing else "omitted"
        preview_label = previews[i][1].partition("[")[2].partition("]")[0]
        assert json.loads(previews[i][4].removeprefix("Full request ")) == [
            list(m) for m in calls[i]]
        assert output[-2] == f"You [{receipt_label}] " + json.dumps(shown, ensure_ascii=False)
        assert chat.transcript[-2:] == (("user", shown), ("assistant", str(i + 1)))
        assert line == "Reply " + json.dumps(str(i + 1))
        for field, ok in (("preview", preview_label == route),
                          ("receipt", receipt_label == route),
                          ("request", calls[i] == request),
                          ("history", chat.model == history)):
            if not ok:
                errors.add(field)

    chat = adapter(backend)
    run(chat, read, write)
    assert list(keys) == [] and len(previews) == len(calls) == len(chat.receipts) == 5
    return errors


def terminal_controls():
    for kind in (TimeoutError, TypeError, ValueError):
        def fail(request):
            if kind is TypeError:
                return None
            raise kind("scripted")
        chat = Chat(fail)
        actions = iter(["task", "", "send", ""])
        prompts, out = [], []
        def read(prompt):
            prompts.append(prompt)
            return next(actions)
        try:
            run(chat, read, out.append)
        except (TimeoutError, TypeError) as exc:
            assert type(exc) is kind
            outcome = "propagated"
        else:
            assert kind is ValueError
            assert out[-1].startswith("Confirmation failed.") and prompts[-1].startswith("Task ")
            outcome = "back to task prompt"
        assert not chat.model and not chat.transcript and not chat.receipts
        print(kind.__name__, outcome, "no commit")

    prompts, out = [], []
    keys = iter(["task", "A", "n", "local", "closing", "B", "n", "", "send", ""])
    def read_edit(prompt):
        prompts.append(prompt)
        return next(keys)
    c = Chat(lambda req: "ok")
    run(c, read_edit, out.append)
    assert sum("Enter for literal" in prompt for prompt in prompts) == 2
    assert 'Closing [local] "A"' in out and 'Closing [literal] "B"' in out
    assert c.model[0] == ("user", "taskB")
    print("edit + Enter", "local -> literal", "new prompt and preview shown")


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    opts = (("", "omitted"),) + tuple(product(CLOSINGS[1:], ("local", "literal")))
    paths = tuple(product(opts, repeat=4))
    for adapter, fields in ((Chat, ()), (FlipBeforePreview, ("preview", "receipt", "request", "history")),
                            (FlipReceiptOnly, ("receipt",))):
        counts = Counter()
        for path in paths:
            errors = independent(adapter, path)
            assert errors == (set(fields) if any(x for x, _ in path) else set())
            counts.update(errors)
        assert counts == {key: 624 for key in fields}
        print(adapter.__name__, "wrong paths by field", dict(sorted(counts.items())))

    # Catch each subcase separately to count the published harness's rejections.
    case = ChoiceClientTests("test_all_625_paths")
    rejected = 0
    for path in paths:
        try:
            errors = case.exercise(FlipReceiptOnly, path)
        except AssertionError as exc:
            frame = next(f for f in traceback.extract_tb(exc.__traceback__)[::-1]
                         if f.name == "write" and f.filename.endswith("test_choice_cli.py"))
            assert "receipt.destination" in frame.line
            rejected += 1
        else:
            assert path == paths[0] and not errors
    assert rejected == 624
    print("published receipt assertion rejected", rejected, "of", len(paths))
    terminal_controls()


if __name__ == "__main__":
    main()
