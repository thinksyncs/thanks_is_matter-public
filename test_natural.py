"""Natural input requires no boundary, role or confirmation."""
from itertools import product
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from natural import Assistant, route, RULES
from check_natural import audit


class SingleInputTests(unittest.TestCase):
    def test_exhaustive_fixture(self):
        expected = json.loads((Path(__file__).parent / "data/natural_audit.json").read_text())
        self.assertEqual(audit(), expected)

    def test_boundary_and_ambiguity(self):
        for phrase in ("please", "お願いします。", "Thank you.", "please calculate 7+5."):
            body = f"copy [{phrase}]"
            self.assertEqual(route(f"please {body} Thank you.", False).body, body)
        for raw in (" please 2+6", "7 + 5\n", "7+5\r", "7+5\u200b", "2+6; please", "a copy [b]"):
            self.assertEqual(route(raw, True).body, raw)
        # A synthetic second parse. Never choose arbitrarily.
        with patch.dict(RULES, prefixes=["", "1"]):
            self.assertEqual(route("12+3", True).kind, "literal")
        with self.assertRaises(TypeError):
            route(None, False)
        with self.assertRaises(ValueError):
            route("  ", False)

    def test_whole_paths(self):
        # The input stream contains no labels. The expected actions are
        # fixed outside the service and never derived from its own choices.
        scenarios = [("please 7+5", "7+5"), ("7+5", "7+5"),
                     ("「ありがとう。」をそのまま返して。", "「ありがとう。」をそのまま返して。"),
                     ("Thank you.", None), ("2+6 Thanks a million!", "2+6 Thanks a million!")]
        for path in product(scenarios, repeat=4):
            expected, display, requests, actual = (), (), [], []
            def backend(req):
                actual.append(req)
                return f"reply {len(actual)}"
            app = Assistant(backend)
            for raw, body in path:
                if body is None and not requests:
                    body = raw
                if body is None:
                    answer = "You're welcome."
                else:
                    requests.append(expected + (("user", body),))
                    answer = f"reply {len(requests)}"
                    expected = requests[-1] + (("assistant", answer),)
                display += (("user", raw), ("assistant", answer))
                self.assertEqual(app.send(raw), answer)
                self.assertEqual((actual, app.model, app.transcript), (requests, expected, display))

    def test_failure_clears_completion(self):
        calls = []
        def backend(req):
            calls.append(req)
            if len(calls) == 2:
                raise TimeoutError
            return "ok"
        app = Assistant(backend)
        app.send("please 7+5")
        saved = app.model, app.transcript
        with self.assertRaises(TimeoutError):
            app.send("copy [Thanks.]")
        self.assertFalse(app.completed)
        self.assertEqual((app.model, app.transcript), saved)
        app.send("Thanks.")
        self.assertEqual(calls[-1], saved[0] + (("user", "Thanks."),))

    def test_compatibility_requires_a_common_choice(self):
        # Pairwise agreement on a graph cannot replace global intersection.
        sets = [{"a", "b"}, {"b", "c"}, {"a", "c"}]
        self.assertTrue(all(left & right for left, right in product(sets, repeat=2)))
        self.assertFalse(set.intersection(*sets))
        # Exhaust all 7^3 assignments of nonempty sets on a three-node chain.
        options = [{a for i, a in enumerate("abc") if mask >> i & 1} for mask in range(1, 8)]
        for triple in product(options, repeat=3):
            feasible = any(x == y == z for x, y, z in product(*triple))
            self.assertEqual(feasible, bool(set.intersection(*triple)))


if __name__ == "__main__":
    unittest.main()
