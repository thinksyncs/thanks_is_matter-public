"""Reproduce the referee's counterexample against the Table 6 audit at 7814bc6.

Run from the repository root with python3 -B paper/reviews/probe_7814bc6.py.
No model, private dialogue, or network access is needed. The injected defect
exists only in this test class. The production adapter is unchanged.
"""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import check_choice as audit
from courtesy import Chat


class StaleReply(Chat):
    """On a decorated task reuse reply 1 in H but keep the real reply in D."""

    def _deliver(self, decision):
        reply = super()._deliver(decision)
        if decision.prompt is not None and decision.shown != decision.prompt:
            self.model = self.model[:-1] + (self.model[1],)
        return reply


def probe(adapter, indexed):
    bodies = audit.TASKS + (audit.FOLLOW_UP,)
    replies = tuple(str(i + 1) if indexed else audit.ANSWER for i in range(len(bodies)))
    expected_calls = []
    expected_history = ()
    histories = []
    for task, reply in zip(bodies, replies):
        req = expected_history + (("user", task),)
        expected_calls.append(req)
        expected_history = req + (("assistant", reply),)
        histories.append(expected_history)

    totals = dict(display=0, current=0, requests=0, history=0)
    for path in audit.PATHS:
        calls = []

        def record(req):
            calls.append(req)
            return replies[len(calls) - 1]

        chat = adapter(record)
        visible = []
        visible_ok = history_ok = True
        for i, (body, closing) in enumerate(zip(bodies, path + (0,))):
            after = audit.CLOSINGS[closing]
            if i < len(path):
                chat.send_parts(body, after=after)
            else:
                chat.send(body)
            visible.extend((("user", body + after), ("assistant", replies[i])))
            visible_ok &= chat.display == visible
            history_ok &= chat.model == histories[i]
        totals["display"] += visible_ok
        totals["current"] += [r[-1] for r in calls] == [r[-1] for r in expected_calls]
        totals["requests"] += calls == expected_calls
        totals["history"] += history_ok
    return totals


def run_probe():
    archived = json.loads((ROOT / "data/choice_audit.json").read_text(encoding="utf-8"))
    assert audit.check() == archived
    with patch.object(audit, "Chat", StaleReply):
        assert audit.check() == archived
    results = {}
    for adapter in (Chat, StaleReply):
        for indexed in (False, True):
            key = adapter.__name__ + ("_indexed" if indexed else "_constant")
            totals = probe(adapter, indexed)
            matches = 3 if adapter is StaleReply and indexed else 81
            assert totals == dict(display=81, current=81, requests=matches, history=matches)
            results[key] = totals
    return results


class RefereeTest(unittest.TestCase):
    def test_distinct_replies_reveal_stale_history(self):
        self.assertEqual(run_probe()["StaleReply_indexed"]["requests"], 3)


if __name__ == "__main__":
    print(json.dumps(run_probe(), indent=2))
