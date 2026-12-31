"""These tests measure request identity. The recording backend is NOT an LLM."""
from itertools import product
import unittest

from courtesy import Chat, project


class Tests(unittest.TestCase):
    def test_task(self):
        pairs = [
            ("Please calculate 1+2.", "Calculate 1+2."),
            ("ありがとう。1+2は？", "1+2は？"),
            ("Please copy this exact phrase: Thank you.", "Copy this exact phrase: Thank you."),
            ("Please explain X.", "Explain X."),
            ("Copy this exact phrase: Thank you.", "Copy this exact phrase: Thank you."),
            ("ありがとう。「お礼」。お願いします。", "「お礼」。お願いします。"),
            ("Thanks. Reply with X.", "Reply with X."),
            ("Please extract the word 'please'.", "Extract the word 'please'."),
            ("ありがとう。でも桁が違う", "でも桁が違う"),
        ]
        for raw, base in pairs:
            d = project(raw, mode="task")
            self.assertEqual((d.shown, d.prompt), (raw, base))

    def test_marked_edges_only(self):
        for text, mode, expected in (
            ("ありがとうございます。Aを選んで。お願いします。", "both", "Aを選んで。"),
            ("Please sort A, C, B. Thanks!", "both", "Sort A, C, B."),
            ("Please return X. Thank you.", "suffix", "Please return X."),
            ("Please return A.", "both", "Please return A."),
            ("Thanks. Return X. Thanks!", "suffix", "Thanks. Return X."),
            ("Return X. Thank you.", "suffix", "Return X."),
            ("Aを選んで。お願いします。", "suffix", "Aを選んで。"),
            ("No, thanks.", "suffix", "No, thanks."),
        ):
            self.assertEqual(project(text, mode=mode).prompt, expected)

    def test_must_reach_model(self):
        # Some inputs *are* acknowledgments only if we know what question was asked.
        for text in ("Yes, please.", "No, thanks.", "お願いします", "ありがとう。続けて",
                     "ありがとう。結構です。", "Thank you. Cancel.", "Please stop.",
                     "Please do it.", "「ありがとう」を英訳して", "Please", "No, thank you.",
                     "Please print `please`.", "Please return X.\nThank you.",
                     "Please do not send it.", "ありがとう、でも送信しないで"):
            self.assertEqual(project(text, mode="ack", complete=True).prompt, text)
            self.assertEqual(project(text, mode="literal", complete=True).prompt, text)
        for text in ("Yes, please.", "No, thanks.", "ありがとう。続けて", "Please stop.",
                     "「ありがとう」を英訳して", "Please return X.\nThank you.", "お願いします"):
            self.assertEqual(project(text, mode="task").prompt, text)
        self.assertEqual(project("Please do not send it.", mode="task").prompt, "do not send it.")

    def test_ack_requires_both_conditions(self):
        for text in ("Thank you", "ありがとう！", "Thanks.", "ありがとうございます。"):
            for mode, complete in product(("literal", "task", "suffix", "both", "ack"), (False, True)):
                p = project(text, mode=mode, complete=complete)
                self.assertEqual(p.prompt is None, mode == "ack" and complete)
                self.assertEqual(p.local_reply is not None, p.prompt is None)

    def test_history(self):
        # Enumerate three tasks with four ways to write each and three options after each.
        def run(choices):
            requests = []
            def echo(history):
                requests.append(history)
                return "answer " + str(len(requests))
            chat = Chat(echo)
            for k, (variant, ack) in enumerate(choices):
                base = f"Return {k}."
                text = (base, f"Please return {k}.", "ありがとう。" + base, base + " Thanks!")[variant]
                chat.send(text, mode="suffix" if variant == 3 else "task")
                self.assertEqual(chat.display[-2], ("user", text))
                if ack:
                    before = chat.model
                    chat.send(ack, mode="ack", complete=True)
                    self.assertEqual(chat.display[-2], ("user", ack))
                    self.assertEqual(chat.model, before)
            return requests, chat.model
        baseline = run([(0, None)] * 3)
        self.assertEqual(len(baseline[0]), 3)
        for choices in product(list(product(range(4), (None, "ありがとう", "Thanks!"))), repeat=3):
            self.assertEqual(run(choices), baseline, choices)

    def test_literal_is_default(self):
        chat = Chat(lambda history: history[-1][1])
        self.assertEqual(chat.send("ありがとう", complete=True), "ありがとう")
        self.assertEqual(chat.send("Please calculate 1+2."), "Please calculate 1+2.")

    def test_corpus(self):
        # No tokenizer or model dependencies. The real tokenizer is tested separately.
        from measure import measure
        from benchmark import suite, summary
        data = measure(lambda s: list(s.encode("utf8")))
        self.assertEqual(data["matches"]["projected"], 24)
        self.assertEqual(data["matches"]["polite"], 0)
        def record(messages):
            return dict(answer="?", prompt_ids=list(str(messages).encode()), new_ids=[63])
        report = summary(suite(record))
        self.assertEqual(report["single"]["arms"]["plain"]["calls"], 24)
        self.assertEqual(report["follow"]["arms"]["plain"]["calls"], 4)
        self.assertEqual(report["follow"]["arms"]["polite"]["calls"], 6)
        for row in report.values():
            self.assertEqual(row["input_mismatch"], [])
            self.assertEqual(row["output_mismatch"], [])

    def test_error_keeps_history(self):
        def fail(history):
            raise RuntimeError("backend down")
        chat = Chat(fail)
        with self.assertRaises(RuntimeError):
            chat.send("Please return A.", mode="task")
        self.assertEqual((chat.display, chat.model), ([], ()))
        for value in ("", "  "):
            with self.assertRaises(ValueError):
                chat.send(value)


if __name__ == "__main__":
    unittest.main()
