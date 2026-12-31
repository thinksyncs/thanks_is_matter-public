"""Contract tests for the serial preview, confirm and cancel interface."""
from dataclasses import FrozenInstanceError, replace
import unittest

from courtesy import Chat, Decision, project


class ConfirmationTests(unittest.TestCase):
    def setUp(self):
        self.calls = []

        def backend(request):
            self.calls.append(request)
            return str(len(self.calls))

        self.chat = Chat(backend)

    def test_exact_fields_and_immutable_receipts(self):
        chat = self.chat
        body, words = "  Copy `thank you`. ", "\nありがとうございました。"
        local = chat.preview(body, closing=words, destination="local")
        self.assertEqual((local.shown, local.prompt), (body + words, body))
        with self.assertRaises(FrozenInstanceError):
            local.prompt = "different"
        self.assertFalse(self.calls)
        self.assertEqual(chat.confirm(local), "1")
        chat.display.clear()
        self.assertEqual(chat.transcript, (("user", body + words), ("assistant", "1")))
        first = chat.receipts
        with self.assertRaises(FrozenInstanceError):
            first[0].destination = "literal"
        literal = chat.preview(body, closing=words)
        self.assertEqual(literal.request, (("user", body), ("assistant", "1"),
                                           ("user", body + words)))
        self.assertEqual(chat.confirm(literal), "2")
        self.assertEqual(self.calls, [local.request, literal.request])
        self.assertEqual(len(first), 1)
        self.assertEqual([r.destination for r in chat.receipts], ["local", "literal"])

    def test_only_current_plan_in_its_own_chat(self):
        c = self.chat
        first = c.preview("Q")
        current = c.preview("Q")
        for stale in (first, replace(current), replace(current, prompt="R"),
                      Chat(c.backend).preview("Q"), None):
            with self.assertRaises(ValueError):
                c.confirm(stale)
        self.assertEqual(self.calls, [])
        c.confirm(current)
        with self.assertRaises(ValueError):
            c.confirm(current)
        self.assertEqual(len(self.calls), 1)

    def test_cancel_and_change_of_history(self):
        c = self.chat
        old = c.preview("Q")
        c.cancel(old)
        with self.assertRaises(ValueError):
            c.confirm(old)
        self.assertFalse(c.receipts or c.model or self.calls or c.transcript)
        for action in (lambda: c.send("Other"),
                       lambda: c.send("Thanks!", mode="ack", complete=True)):
            old = c.preview("Q")
            action()
            with self.assertRaises(ValueError):
                c.confirm(old)
        self.assertEqual(len(self.calls), 1)
        old = c.preview("Q")
        c.model = ()
        with self.assertRaises(ValueError):
            c.confirm(old)
        self.assertEqual(len(self.calls), 1)

    def test_failure_consumes_plan_and_preserves_commits(self):
        c = self.chat
        c.confirm(c.preview("first"))
        prior = c.transcript, c.model, c.receipts
        old_backend = c.backend
        for error in (TimeoutError, TypeError):
            def fail(req):
                self.calls.append(req)
                if error is TimeoutError:
                    raise TimeoutError()
                return None
            c.backend = fail
            plan = c.preview("second", closing="!", destination="local")
            with self.assertRaises(error):
                c.confirm(plan)
            with self.assertRaises(ValueError):
                c.confirm(plan)
            self.assertEqual(prior, (c.transcript, c.model, c.receipts))
        c.backend = old_backend
        c.confirm(c.preview("second", closing="!", destination="local"))
        self.assertEqual(len(self.calls), 4)
        self.assertEqual(self.calls[1:], [plan.request] * 3)
        self.assertEqual(c.receipts[-1].turn, 2)

    def test_reply_length_is_outside_the_transcript_premise(self):
        from itertools import product
        from check_choice import CLOSINGS, TASKS, FOLLOW_UP

        def run(path):
            calls = []
            def answer(request):
                calls.append(request)
                return f"{len(calls)}:{len(request[-1][1])}"
            c = Chat(answer)
            snapshots = []
            for task, x in zip(TASKS + (FOLLOW_UP,), path + (0,), strict=True):
                closing = CLOSINGS[x - 2 if x > 2 else x]
                route = "local" if x in (1, 2) else "literal"
                plan = c.preview(task, closing=closing, destination=route)
                reply = c.confirm(plan)
                self.assertEqual(plan.request, calls[-1])
                self.assertEqual(c.transcript[-1], ("assistant", reply))
                snapshots.append((c.transcript, tuple(calls), c.model))
            return tuple(snapshots)

        results = {p: run(p) for p in product(range(5), repeat=4)}
        checked = 0
        for path, observed in results.items():
            i = next((j for j, x in enumerate(path) if x in (1, 2)), None)
            if i is None:
                continue
            literal = results[path[:i] + (path[i] + 2,) + path[i + 1:]]
            omitted = results[path[:i] + (0,) + path[i + 1:]]
            for actual, full, plain in zip(observed, literal, omitted, strict=True):
                self.assertEqual(actual[0][::2], full[0][::2])
                self.assertEqual(actual[1:], plain[1:])
            self.assertNotEqual(observed[i][0], literal[i][0])
            checked += 1
        self.assertEqual(checked, 544)

    def test_invalid_arguments_and_template_fallback(self):
        c = self.chat
        for call in (lambda: c.send_task(None), lambda: c.send_task("Q", opening=1),
                     lambda: c.preview("Q", closing=None), lambda: c.preview(3)):
            with self.assertRaises(TypeError):
                call()
        for call in (lambda: c.preview("Q", destination="guess"), lambda: c.preview("  "),
                     lambda: c._deliver(Decision("bad", None))):
            with self.assertRaises(ValueError):
                call()
        self.assertFalse(self.calls)
        for s in ("Thanks again.", "ありがとうございました。"):
            self.assertEqual(project(s, mode="ack", complete=True).prompt, s)
        self.assertIsNone(project("Thanks.", mode="ack", complete=True).prompt)
        for sep in ("\n", "\r", "`"):
            text = "Calculate" + sep + "1+1. Thank you."
            self.assertEqual(project(text, mode="suffix").prompt, text)


if __name__ == "__main__":
    unittest.main()
