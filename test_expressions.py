import itertools
import unittest

from courtesy import Chat
from expressions import batch, cases, message, score

JA = "大変ありがとうございました。とても助かりました。"
EN = "thank you so mach, I am really appreciated it."


class AuthoredTextTests(unittest.TestCase):
    def test_exact_field_boundary_and_controls(self):
        rows = cases()
        self.assertEqual(len(rows), 6)
        for row in rows:
            _, before, body, after, _ = row
            authored = before + body + after
            self.assertNotEqual(authored, body)
            self.assertEqual(message(row, "A"), (body, body))
            self.assertEqual(message(row, "R"), (body, body))
            self.assertEqual(message(row, "B"), (authored, authored))
            self.assertEqual(message(row, "C"), (authored, body))
        self.assertEqual(batch(rows, "A")[1], batch(rows, "C")[1])
        self.assertEqual(batch(rows, "B")[0], batch(rows, "C")[0])
        self.assertNotEqual(batch(rows, "B")[1], batch(rows, "C")[1])
        self.assertIn("[please, thank you]", batch(rows, "C")[1])
        self.assertIn("「お願いします。」", batch(rows, "C")[1])
        self.assertTrue(all(score(rows, "\n\n".join(row[-1] for row in rows))))
        with self.assertRaises(ValueError):
            score(rows, "277")

    def test_reasoning_controls(self):
        rows = cases(extended=True)
        self.assertEqual(len(rows), 12)
        self.assertEqual(batch(rows, "A")[1], batch(rows, "C")[1])
        self.assertEqual(batch(rows, "C")[0], batch(rows, "B")[1])
        self.assertEqual(batch(rows, "A")[1], batch(rows, "R")[1])
        for row in rows:
            self.assertEqual(message(row, "C")[1], row[2])
        self.assertIn("[thank you so mach, I am really appreciated it.]",
                      batch(rows, "C")[1])

    def test_literal_and_mixed(self):
        for text in (EN, JA, "Thank you so much, I really appreciate it."):
            for mode, complete, suffix in [
                ("literal", True, ""), ("ack", False, ""),
                ("ack", True, "\nCancel the order."), ("ack", True, "続けて。")
            ]:
                chat = Chat(lambda h: h[-1][1])
                self.assertEqual(chat.send(text + suffix, mode=mode, complete=complete),
                                 text + suffix)
                self.assertEqual(chat.model[0][1], text + suffix)
        for text in ("please, お願いします。", "お願いします。", "Yes, please."):
            chat = Chat(lambda h: h[-1][1])
            self.assertEqual(chat.send(text, mode="ack", complete=True), text)
        for text in (EN, JA, "  \tcopy\n"+JA, "お願いします。"):
            chat = Chat(lambda h: h[-1][1])
            self.assertEqual(chat.send_parts(text, before=JA, after=EN), text)
            self.assertEqual(chat.display[0][1], JA + text + EN)

    def test_invalid_and_failed(self):
        def fail(h):
            raise TimeoutError
        chat = Chat(fail)
        with self.assertRaises(ValueError):
            chat.send_parts("  ", before=JA)
        with self.assertRaises(TypeError):
            chat.send_parts("x", after=1)
        with self.assertRaises(TimeoutError):
            chat.send_parts("x", before=JA, after=EN)
        self.assertEqual((chat.display, chat.model), ([], ()))

    def test_every_prefix_in_4096_histories(self):
        rows = cases()
        # On each of six tasks choose the authored outer fields independently
        # of whether a separate acknowledgment follows. Alternate languages.
        for choices in itertools.product(range(4), repeat=len(rows)):
            seen, expected, visible = [], (), []
            chat = Chat(lambda h: seen.append(h) or str(len(seen)))
            for i, ((_, p, x, s, _), choice) in enumerate(zip(rows, choices)):
                if not choice & 1:
                    p = s = ""
                expected += (("user", x),)
                chat.send_parts(x, before=p, after=s)
                self.assertEqual(seen[-1], expected)
                expected += (("assistant", str(i+1)),)
                visible.append(p + x + s)
                if choice & 2:
                    text = JA if i % 2 == 0 else EN
                    chat.send(text, mode="ack", complete=True)
                    visible.append(text)
                self.assertEqual(len(seen), i+1)
                self.assertEqual(chat.model, expected)
                self.assertEqual([s for role, s in chat.display if role == "user"], visible)
            chat.send("Repeat the last result.")
            self.assertEqual(len(seen), 7)
            self.assertEqual(seen[-1], expected + (("user", "Repeat the last result."),))


if __name__ == "__main__":
    unittest.main()
