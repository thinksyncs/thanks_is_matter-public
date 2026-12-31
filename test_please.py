"""Exact, user-supplied opening. Tests exercise the actual backend boundary."""
import itertools
import unittest
from courtesy import Chat
from check_please import verify
from please_probe import OPENING, run


class PleaseTests(unittest.TestCase):
    def test_literal_and_case(self):
        for body in ["please", "Please stop.", "stop.", "translate A.",
                     "please return X", "copy [please]", "Yes, please.",
                     "  whitespace\t", "a\nb", "ありがとう", "code " + chr(96) + "x" + chr(96)]:
            for prefix in ["", "please ", "Please "]:
                with self.subTest(body=body, prefix=prefix):
                    chat = Chat(lambda h: h[-1][1])
                    self.assertEqual(chat.send_task(body, opening=prefix), body)
                    self.assertEqual(chat.display[0], ("user", prefix + body))
                    self.assertEqual(chat.model[0], ("user", body))
                    direct = Chat(lambda h: h[-1][1])
                    self.assertEqual(direct.send(prefix + body), prefix + body)

    def test_four_turn_combinations(self):
        bodies = ["calculate 1+2.", "add 2.", "copy [please]", "repeat the last word."]

        def trial(openings):
            requests = []

            def record(h):
                requests.append(h)
                return "reply " + str(len(h))

            chat = Chat(record)
            for body, prefix in zip(bodies, openings):
                chat.send_task(body, opening=prefix)
                self.assertEqual(chat.display[-2][1], prefix + body)
            self.assertEqual(len(requests), len(bodies))
            return requests, chat.model

        baseline = trial([""] * len(bodies))
        for choices in itertools.product(["", OPENING], repeat=len(bodies)):
            self.assertEqual(trial(choices), baseline)

    def test_errors_leave_state_intact(self):
        calls = []

        def fail(h):
            calls.append(h)
            raise TimeoutError

        chat = Chat(fail)
        for body, prefix in [("", "please "), ("  ", "please "), ("X", "please delete ")]:
            with self.assertRaises(ValueError):
                chat.send_task(body, opening=prefix)
        self.assertFalse(calls)
        with self.assertRaises(TimeoutError):
            chat.send_task("stop.", opening=OPENING)
        self.assertEqual(calls, [(("user", "stop."),)])
        self.assertEqual((chat.display, chat.model), ([], ()))

    def test_probe_and_negative_control(self):
        # Byte IDs here are synthetic. The published ID comparisons use real tokenizers.
        calls = []

        def fake(messages):
            body = messages[0]["content"]
            calls.append(body)
            return dict(prompt_ids=list(body.encode()), new_ids=[1], answer="1")

        result = run(fake, full=True)
        self.assertEqual(len(calls), 36)
        for i in range(0, 36, 3):
            a, b, c = calls[i:i+3]
            self.assertEqual(b, OPENING + a)
            self.assertEqual(a, c)
        self.assertEqual(result["traces"][0], result["traces"][2])
        self.assertNotEqual(result["traces"][0], result["traces"][1])
        verify(result)
        result["traces"][2][0][1][0] = 2
        with self.assertRaises(AssertionError):
            verify(result)

        def broken(messages):
            g = fake(messages)
            if len(calls) % 3 == 0:
                g.update(new_ids=[2], answer="2")  # same count, different ID
            return g

        self.assertEqual(run(broken)["matches"], [12, 0, 0, 0])


if __name__ == "__main__":
    unittest.main()
