"""Exercise the terminal dialogue with scripted keystrokes and a recording backend."""
from collections import Counter
from itertools import product
import json
import unittest

from check_choice import CLOSINGS, FOLLOW_UP, TASKS
from choice_cli import run
from courtesy import Chat


def script(chat, lines, write, before_send=None):
    keys = iter([*lines, ""])  # Leave at the next task prompt.
    def read(prompt):
        key = next(keys)
        if before_send and key == "send":
            before_send()
        return key

    run(chat, read, write)
    if list(keys):
        raise AssertionError("The client stopped before the script ended")


class FlipBeforePreview(Chat):
    """Inject a route error after the CLI reads the choice, before it is recorded."""
    def preview(self, body, *, closing="", destination="literal"):
        if closing:
            destination = {"literal": "local", "local": "literal"}[destination]
        return super().preview(body, closing=closing, destination=destination)


class ChoiceClientTests(unittest.TestCase):
    def test_edits_and_cancellation(self):
        out, calls = [], []

        def backend(request):
            self.assertIn("Cancelled.", out)
            self.assertEqual(out[-1], 'Full request [["user", "  task  "]]')
            calls.append(request)
            return "recorded"

        chat = Chat(backend)
        script(chat, [
            "unused", "", "cancel",
            "draft", "thanks", "n", "local",
            "task", "  task  ", "closing", " thanks ", "n", "",
            "route", "local", "send",
        ], out.append)
        self.assertEqual(calls, [(("user", "  task  "),)])
        self.assertEqual(len(chat.receipts), 1)
        self.assertIn('Current input "  task   thanks "', out)
        self.assertEqual(out[-2:], ['You [local] "  task   thanks "', 'Reply "recorded"'])
        self.assertEqual(tuple(chat.display), (("user", "  task   thanks "),
                                               ("assistant", "recorded")))

    def test_explicit_send_and_literal_default(self):
        out = []
        chat = Chat(lambda req: "ok")
        script(chat, ["first", "A", "", "local", "send",
                      "second", "B", "", "", "send",
                      "third", "C", "", "literal", "", "unknown", "cancel"], out.append)
        self.assertEqual(chat.model[::2], (("user", "first"), ("user", "secondB")))
        self.assertIn('You [literal] "secondB"', out)
        self.assertEqual(out[-1], "Cancelled.")

    def exercise(self, client, path):
        # Freeze the choices and all expected prefixes before the first input.
        keys, expected = [], []
        history = display = ()
        for n, (body, (suffix, label)) in enumerate(
                zip(TASKS + (FOLLOW_UP,), path + (("", "omitted"),), strict=True), 1):
            keys.append(body)
            if suffix:
                self.assertTrue(suffix.startswith("\n"))
                keys.extend([suffix[1:], "y", label])
            else:
                keys.append("")
            keys.append("send")  # Deliberately confirm even a visibly wrong preview.
            shown = body + suffix
            prompt = shown if label == "literal" else body
            request = history + (("user", prompt),)
            history = request + (("assistant", str(n)),)
            display += (("user", shown), ("assistant", str(n)))
            expected.append((body, suffix, label, shown, prompt, request, display, history))

        outputs, calls, labels, previews = [], [], [], []
        errors = set()

        def field(line, prefix):
            self.assertTrue(line.startswith(prefix))
            return json.loads(line[len(prefix):])

        def before_send():
            # Freeze the output visible before the script chooses to confirm.
            self.assertEqual(len(previews), len(calls))
            previews.append(tuple(outputs[-5:]))

        def backend(request):
            self.assertEqual(len(previews), len(calls) + 1)
            self.assertEqual(previews[-1], tuple(outputs[-5:]))
            body, suffix, label, shown, prompt, ref, _, _ = expected[len(calls)]
            task, route, words, current, full = previews[-1]
            self.assertEqual(field(task, "Task "), body)
            actual_label = route.partition("[")[2].partition("]")[0]
            self.assertIn(actual_label, ("local", "literal") if suffix else ("omitted",))
            self.assertEqual(field(route, f"Closing [{actual_label}] "), suffix)
            self.assertEqual(field(words, "Your words "), shown)
            self.assertEqual(field(current, "Current input "), request[-1][1])
            self.assertEqual(field(full, "Full request "), [list(m) for m in request])
            if actual_label != label:
                errors.add("preview_route")
            if request[-1][1] != prompt:
                errors.add("current_input")
            if request != ref:
                errors.add("backend")
            calls.append(request)
            labels.append(actual_label)
            return str(len(calls))

        def write(line):
            outputs.append(line)
            if line.startswith("Reply "):
                turn = len(calls)
                _, suffix, label, shown, _, _, transcript, committed = expected[turn - 1]
                receipt = chat.receipts[-1]
                self.assertEqual((len(chat.receipts), receipt.turn), (turn, turn))
                self.assertEqual(receipt.closing, suffix)
                self.assertEqual(receipt.destination, "local" if labels[-1] == "local" else "literal")
                if labels[-1] != label:
                    errors.add("confirmed_route")
                self.assertEqual(field(outputs[-2], f"You [{labels[-1]}] "), shown)
                self.assertEqual(field(line, "Reply "), str(turn))
                self.assertEqual(chat.transcript, transcript)
                self.assertEqual(chat.model, calls[-1] + (("assistant", str(turn)),))
                if chat.model != committed:
                    errors.add("history")

        chat = client(backend)
        script(chat, keys, write, before_send)
        self.assertEqual(len(calls), 5)
        self.assertEqual(len(chat.receipts), 5)
        self.assertEqual(sum(line.startswith("Reply ") for line in outputs), 5)
        return errors

    def test_all_625_paths(self):
        options = (("", "omitted"),) + tuple(product(CLOSINGS[1:], ("local", "literal")))
        self.assertEqual((len(options), len(TASKS)), (5, 4))
        fault_counts = Counter()
        checks = {"preview_route", "current_input", "backend", "confirmed_route", "history"}
        for path in product(options, repeat=4):
            with self.subTest(path=path):
                self.assertFalse(self.exercise(Chat, path))
                errors = self.exercise(FlipBeforePreview, path)
                self.assertEqual(errors, checks if any(s for s, _ in path) else set())
                fault_counts.update(errors)
        self.assertEqual(fault_counts, {check: 624 for check in checks})


if __name__ == "__main__":
    unittest.main()
