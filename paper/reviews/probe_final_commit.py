"""Post-review test. Corrupt only history after the last observed reply.

Run python3 -B paper/reviews/probe_final_commit.py from the project root.
This separate synthetic control was not used to produce Table 6.
"""
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import check_history as audit
from courtesy import Chat


class CorruptLastCommit(Chat):
    def _deliver(self, decision):
        answer = super()._deliver(decision)
        if len(self.model) == 2 * len(audit.BODIES):
            self.model = self.model[:-1] + (self.model[1],)
        return answer


def run():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    n = len(audit.PATHS)
    assert n == 81 and len(audit.BODIES) == 5
    replies = ("1", "2", "3", "4", "5")
    baseline = audit.score("declared", replies)
    assert baseline["all_three"] == n
    with patch.object(audit, "Chat", CorruptLastCommit):
        broken = audit.score("declared", replies)
        for path in audit.PATHS:
            expected = tuple(audit.reference(path, replies))
            actual = tuple(audit.observe("declared", path, replies))
            assert len(actual) == len(expected) == 5
            assert actual[:-1] == expected[:-1]
            assert actual[-1][:2] == expected[-1][:2]
            assert actual[-1][2][:-1] == expected[-1][2][:-1]
            assert actual[-1][2][-1] == ("assistant", "1")
            assert expected[-1][2][-1] == ("assistant", "5")
    assert broken["display"] == broken["requests"] == n
    assert broken["same_unpaired_multiset"] is True
    assert broken["history"] == broken["all_three"] == 0
    for name, result in (("baseline", baseline), ("corrupt_last_commit", broken)):
        print(name, {k: result[k] for k in ("display", "requests", "history", "all_three")})


if __name__ == "__main__":
    run()
