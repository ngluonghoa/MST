from dataclasses import replace
import unittest
from swing_trading.synthetic_forward859 import Quality861, State861
from test_synthetic_forward860 import schedule860
from test_synthetic_temporal809 import day


def quality861(index=0, state=State861.READY):
    s = schedule860().scans[index]
    return Quality861(s, state, s.scheduled_at, "a"*64 if state is State861.READY else None)


class Quality861Tests(unittest.TestCase):
    def test_unknown_not_ready_and_causal(self):
        q = quality861()
        for changes in ({"known_at": day(15)}, {"source_digest": None}, {"source_digest": "x"*64},
                        {"state": State861.ERROR}, {"state": "READY"}):
            with self.assertRaises(ValueError):
                replace(q, **changes)
        for state in (State861.MISSING, State861.STALE, State861.ERROR):
            self.assertIsNone(quality861(state=state).source_digest)
